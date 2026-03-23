from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
import json
import os

import requests

from ..llm import PromptInput


@dataclass(slots=True)
class DashScopeClient:
    api_key: str
    model: str = "qwen3.5-flash"
    base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    timeout: int = 60
    proxy: str | None = None

    def complete(self, prompt: PromptInput) -> str:
        response = self._post(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": prompt.instruction},
                    {"role": "user", "content": self._build_user_message(prompt)},
                ],
                "temperature": 0.4,
            }
        )
        data = response.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected DashScope response shape: {json.dumps(data, ensure_ascii=False)}") from exc

    def stream_complete(self, prompt: PromptInput) -> Iterable[str]:
        response = self._post(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": prompt.instruction},
                    {"role": "user", "content": self._build_user_message(prompt)},
                ],
                "temperature": 0.4,
                "stream": True,
            },
            stream=True,
        )
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            line = raw_line.strip()
            if not line.startswith("data:"):
                continue
            data_blob = line[5:].strip()
            if data_blob == "[DONE]":
                break
            try:
                payload = json.loads(data_blob)
            except json.JSONDecodeError:
                continue
            delta = self._extract_stream_delta(payload)
            if delta:
                yield delta

    def diagnose(self) -> dict:
        diagnostics = []
        for label, proxy in self._candidate_proxies():
            try:
                response = self._post(
                    {
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "Reply with OK."},
                            {"role": "user", "content": "ping"},
                        ],
                        "temperature": 0,
                    },
                    proxy_override=proxy,
                    raise_on_api_error=False,
                )
                entry = {
                    "route": label,
                    "proxy": proxy,
                    "status_code": response.status_code,
                    "ok": response.ok,
                    "summary": self._summarize_response(response),
                }
            except requests.RequestException as exc:
                entry = {
                    "route": label,
                    "proxy": proxy,
                    "ok": False,
                    "summary": self._summarize_exception(exc),
                }
            diagnostics.append(entry)
        return {
            "base_url": self.base_url,
            "model": self.model,
            "diagnostics": diagnostics,
        }

    def _post(
        self,
        payload: dict,
        proxy_override: str | None = None,
        raise_on_api_error: bool = True,
        stream: bool = False,
    ):
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        with requests.Session() as session:
            session.trust_env = False
            response = session.post(
                url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Connection": "close",
                },
                json=payload,
                proxies=self._build_proxies(proxy_override),
                timeout=self.timeout,
                stream=stream,
            )

        if raise_on_api_error and response.status_code >= 400:
            detail = response.text
            if "AllocationQuota.FreeTierOnly" in detail:
                raise RuntimeError(
                    "DashScope rejected the request because 'use free tier only' is enabled and the free quota is exhausted. "
                    "Disable that option in the DashScope console or switch to a billable configuration."
                )
            raise RuntimeError(f"DashScope request failed with HTTP {response.status_code}: {detail}")
        return response

    def _build_proxies(self, proxy_override: str | None = None) -> dict[str, str | None] | None:
        proxy = proxy_override if proxy_override is not None else self._resolve_proxy()
        if proxy in (None, "direct"):
            return {"http": None, "https": None}
        return {"http": proxy, "https": proxy}

    def _resolve_proxy(self) -> str | None:
        proxy = self.proxy or os.getenv("DASHSCOPE_PROXY")
        if proxy == "auto":
            return None
        return proxy

    def _candidate_proxies(self) -> list[tuple[str, str | None]]:
        explicit = self.proxy or os.getenv("DASHSCOPE_PROXY")
        if explicit and explicit not in {"auto", "direct"}:
            return [("explicit_proxy", explicit)]
        candidates = [("direct", "direct")]
        for proxy in ["http://127.0.0.1:17890", "http://127.0.0.1:8765"]:
            candidates.append((f"proxy_{proxy.rsplit(':', 1)[-1]}", proxy))
        return candidates

    @staticmethod
    def _summarize_response(response: requests.Response) -> str:
        try:
            text = response.text[:300]
        except Exception:
            text = ""
        if response.ok:
            return f"HTTP {response.status_code}: request reached DashScope successfully"
        if "AllocationQuota.FreeTierOnly" in text:
            return "Reached DashScope, but the account is restricted by free-tier-only quota settings"
        return f"HTTP {response.status_code}: {text}"

    @staticmethod
    def _summarize_exception(exc: requests.RequestException) -> str:
        text = str(exc)
        lowered = text.lower()
        if "unexpected eof" in lowered or "ssl" in lowered:
            return "TLS/SSL handshake failed before the API returned a business response"
        if "proxy" in lowered:
            return "Proxy connection failed before reaching DashScope"
        if "10013" in lowered:
            return "Local socket/network policy blocked the connection attempt"
        return text

    @staticmethod
    def _extract_stream_delta(payload: dict) -> str:
        try:
            choice = payload["choices"][0]
        except (KeyError, IndexError, TypeError):
            return ""
        delta = choice.get("delta") or {}
        content = delta.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, dict):
                    text = item.get("text") or item.get("content") or ""
                    if text:
                        parts.append(str(text))
            return "".join(parts)
        return ""

    @staticmethod
    def _build_user_message(prompt: PromptInput) -> str:
        context = json.dumps(prompt.context, ensure_ascii=False, default=str, indent=2)
        task_context = prompt.task.context or ""
        ai_language = prompt.task.ai_language or "zh-CN"
        return (
            f"Task type: {prompt.task.task_type}\n"
            f"Task prompt: {prompt.task.prompt}\n"
            f"Preferred output language: {ai_language}\n"
            f"Optional task context: {task_context}\n"
            f"Module context:\n{context}\n"
            "Return the most useful grounded result for the current module. Distinguish evidence, inference, and creative extrapolation whenever relevant. Follow the preferred output language consistently."
        )

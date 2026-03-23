from __future__ import annotations

import json
import queue
import threading
import time
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
from pathlib import Path
from urllib.parse import urlparse

from .engine import EurekaEngine
from .llm import PromptInput
from .memory.store import JsonMemoryStore
from .models import Task


WEB_DIR = Path(__file__).resolve().parent / "web"
APP_HTML = WEB_DIR / "app.html"
CHAT_INSTRUCTION = (
    "You are helping the user reason about a grounded creativity workflow result. "
    "Answer using the workflow result, selected candidate, evidence, relationships, hypotheses, and agent design. "
    "Be concrete, explain the reasoning, and stay in the requested output language."
)
HEARTBEAT_INTERVAL = 1.5
MESSAGE_COUNTER = count(1)


class AppHandler(BaseHTTPRequestHandler):
    server_version = "EurekaApp/0.3"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in {"/", "/app"}:
            self._serve_html()
            return
        if parsed.path == "/api/health":
            self._send_json({"ok": True, "service": "eureka-app", "provider": self.server.provider_info})  # type: ignore[attr-defined]
            return
        if parsed.path == "/api/config":
            self._send_json({"provider": self.server.provider_info})  # type: ignore[attr-defined]
            return
        if parsed.path == "/api/examples":
            self._send_json(
                {
                    "examples": [
                        {
                            "title": "教育工作流示例",
                            "prompt": "为产品团队设计一个更有用、更透明的创意工作流",
                            "context": "希望先做信息收集，再做信息关联、关系假设、agent 设计和创意生成，并且让每一步都可以看见。",
                            "task_type": "ideation",
                            "ai_language": "zh-CN",
                        },
                        {
                            "title": "Product Workflow Example",
                            "prompt": "Design a more useful and transparent creative workflow for product teams",
                            "context": "Collect information first, then show relationship mapping, hypothesis generation, agent design, and creative generation step by step.",
                            "task_type": "ideation",
                            "ai_language": "en",
                        },
                    ]
                }
            )
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/run":
            self._handle_run()
            return
        if parsed.path == "/api/run-stream":
            self._handle_run_stream()
            return
        if parsed.path == "/api/chat":
            self._handle_chat()
            return
        if parsed.path == "/api/chat-stream":
            self._handle_chat_stream()
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def _serve_html(self) -> None:
        html = APP_HTML.read_text(encoding="utf-8")
        content = html.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _read_json_body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Invalid content length") from exc
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("Body must be valid JSON") from exc

    def _build_task(self, payload: dict) -> Task:
        prompt = str(payload.get("prompt", "")).strip()
        if not prompt:
            raise ValueError("'prompt' is required")
        return Task(
            prompt=prompt,
            context=str(payload.get("context", "")).strip() or None,
            task_type=str(payload.get("task_type", "general")).strip() or "general",
            ai_language=str(payload.get("ai_language", "zh-CN")).strip() or "zh-CN",
        )

    def _handle_run(self) -> None:
        try:
            payload = self._read_json_body()
            task = self._build_task(payload)
        except ValueError as exc:
            self.send_error(HTTPStatus.BAD_REQUEST, str(exc))
            return
        result = self.server.engine.run_dict(task)  # type: ignore[attr-defined]
        result["provider"] = self.server.provider_info  # type: ignore[attr-defined]
        self.server.last_result = result  # type: ignore[attr-defined]
        self.server.chat_history = []  # type: ignore[attr-defined]
        self._send_json(result)

    def _handle_run_stream(self) -> None:
        try:
            payload = self._read_json_body()
            task = self._build_task(payload)
        except ValueError as exc:
            self.send_error(HTTPStatus.BAD_REQUEST, str(exc))
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        event_queue: queue.Queue[dict] = queue.Queue()
        finished = threading.Event()
        worker_error: list[Exception] = []

        def emit(event: dict) -> None:
            blob = (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")
            self.wfile.write(blob)
            self.wfile.flush()

        def worker() -> None:
            try:
                self.server.engine.run_with_events(task, emit=event_queue.put)  # type: ignore[attr-defined]
            except Exception as exc:  # noqa: BLE001
                worker_error.append(exc)
            finally:
                finished.set()

        threading.Thread(target=worker, daemon=True).start()

        try:
            emit({"type": "config", "provider": self.server.provider_info})  # type: ignore[attr-defined]
            self._stream_text(emit, self._run_intro_text(task), channel="run", kind="narration")
            last_heartbeat = time.monotonic()
            while not finished.is_set() or not event_queue.empty():
                try:
                    event = event_queue.get(timeout=0.25)
                except queue.Empty:
                    if time.monotonic() - last_heartbeat >= HEARTBEAT_INTERVAL:
                        emit({"type": "heartbeat", "message": self._heartbeat_text(task)})
                        last_heartbeat = time.monotonic()
                    continue
                last_heartbeat = time.monotonic()
                self._emit_engine_event(emit, task, event)
            if worker_error:
                raise worker_error[0]
        except BrokenPipeError:
            return
        except Exception as exc:  # noqa: BLE001
            try:
                emit({"type": "error", "message": str(exc)})
            except BrokenPipeError:
                return

    def _handle_chat(self) -> None:
        try:
            payload = self._read_json_body()
        except ValueError as exc:
            self.send_error(HTTPStatus.BAD_REQUEST, str(exc))
            return

        question = str(payload.get("question", "")).strip()
        if not question:
            self.send_error(HTTPStatus.BAD_REQUEST, "'question' is required")
            return
        last_result = getattr(self.server, "last_result", None)
        if not last_result:
            self.send_error(HTTPStatus.BAD_REQUEST, "No workflow result is available yet. Run a task first.")
            return

        ai_language = str(payload.get("ai_language", last_result.get("task", {}).get("ai_language", "zh-CN")))
        answer = self._complete_chat(question, ai_language)
        self._append_chat_history(question, answer, ai_language)
        self._send_json({"answer": answer, "provider": self.server.provider_info})  # type: ignore[attr-defined]

    def _handle_chat_stream(self) -> None:
        try:
            payload = self._read_json_body()
        except ValueError as exc:
            self.send_error(HTTPStatus.BAD_REQUEST, str(exc))
            return

        question = str(payload.get("question", "")).strip()
        if not question:
            self.send_error(HTTPStatus.BAD_REQUEST, "'question' is required")
            return
        last_result = getattr(self.server, "last_result", None)
        if not last_result:
            self.send_error(HTTPStatus.BAD_REQUEST, "No workflow result is available yet. Run a task first.")
            return

        ai_language = str(payload.get("ai_language", last_result.get("task", {}).get("ai_language", "zh-CN")))
        prompt_input = self._build_chat_prompt(question, ai_language)

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        answer_parts: list[str] = []

        def emit(event: dict) -> None:
            blob = (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")
            self.wfile.write(blob)
            self.wfile.flush()

        try:
            emit({"type": "config", "provider": self.server.provider_info})  # type: ignore[attr-defined]
            emit({"type": "chat.started", "question": question})
            message_id = self._start_message(emit, channel="chat", kind="answer")
            streamer = getattr(self.server.llm, "stream_complete", None)  # type: ignore[attr-defined]
            if callable(streamer):
                for chunk in streamer(prompt_input):
                    answer_parts.append(chunk)
                    emit({"type": "assistant.message.delta", "channel": "chat", "id": message_id, "delta": chunk})
            else:
                answer = self.server.llm.complete(prompt_input)  # type: ignore[attr-defined]
                answer_parts.append(answer)
                for chunk in self._chunk_text(answer):
                    emit({"type": "assistant.message.delta", "channel": "chat", "id": message_id, "delta": chunk})
            emit({"type": "assistant.message.done", "channel": "chat", "id": message_id})
            answer = "".join(answer_parts)
            self._append_chat_history(question, answer, ai_language)
            emit({"type": "chat.completed", "answer": answer})
        except BrokenPipeError:
            return
        except Exception as exc:  # noqa: BLE001
            try:
                emit({"type": "error", "message": str(exc)})
            except BrokenPipeError:
                return

    def _emit_engine_event(self, emit, task: Task, event: dict) -> None:
        event_type = event.get("type")
        step_type = event.get("step_type", "")
        if event_type == "run.started":
            emit(event)
            return
        if event_type == "step.started":
            emit(event)
            self._stream_text(emit, self._step_started_text(task, step_type, event.get("summary", "")), channel="run", kind="narration")
            return
        if event_type == "artifact":
            emit(event)
            payload = event.get("payload") or {}
            explanation = self._artifact_reasoning_text(task, step_type, payload)
            if explanation:
                self._stream_text(emit, explanation, channel="run", kind="reasoning")
            return
        if event_type == "step.completed":
            emit(event)
            self._stream_text(emit, self._step_completed_text(task, step_type, event.get("output_summary", "")), channel="run", kind="narration")
            return
        if event_type == "run.completed":
            result = event.get("result") or {}
            result["provider"] = self.server.provider_info  # type: ignore[attr-defined]
            self.server.last_result = result  # type: ignore[attr-defined]
            self.server.chat_history = []  # type: ignore[attr-defined]
            emit({"type": "run.completed", "result": result})
            selected = result.get("selected_candidate") or {}
            proposal = selected.get("proposal") or self._final_wrap_text(task)
            self._stream_text(emit, proposal, channel="run", kind="final")
            return
        emit(event)

    def _complete_chat(self, question: str, ai_language: str) -> str:
        prompt_input = self._build_chat_prompt(question, ai_language)
        return self.server.llm.complete(prompt_input)  # type: ignore[attr-defined]

    def _build_chat_prompt(self, question: str, ai_language: str) -> PromptInput:
        last_result = getattr(self.server, "last_result", None) or {}
        history = getattr(self.server, "chat_history", [])  # type: ignore[attr-defined]
        chat_task = Task(prompt=question, context=None, task_type="follow_up_chat", ai_language=ai_language)
        return PromptInput(
            task=chat_task,
            instruction=CHAT_INSTRUCTION,
            context={
                "workflow_result": last_result,
                "selected_candidate": last_result.get("selected_candidate"),
                "question": question,
                "chat_history": history,
            },
        )

    def _append_chat_history(self, question: str, answer: str, ai_language: str) -> None:
        history = getattr(self.server, "chat_history", [])  # type: ignore[attr-defined]
        history.append({"role": "user", "content": question, "ai_language": ai_language})
        history.append({"role": "assistant", "content": answer, "ai_language": ai_language})
        self.server.chat_history = history[-12:]  # type: ignore[attr-defined]

    def _stream_text(self, emit, text: str, *, channel: str, kind: str) -> None:
        if not text:
            return
        message_id = self._start_message(emit, channel=channel, kind=kind)
        for chunk in self._chunk_text(text):
            emit({"type": "assistant.message.delta", "channel": channel, "id": message_id, "delta": chunk})
        emit({"type": "assistant.message.done", "channel": channel, "id": message_id})

    @staticmethod
    def _start_message(emit, *, channel: str, kind: str) -> str:
        message_id = f"msg_{next(MESSAGE_COUNTER)}"
        emit({"type": "assistant.message.start", "channel": channel, "id": message_id, "kind": kind})
        return message_id

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 28) -> list[str]:
        return [text[index:index + chunk_size] for index in range(0, len(text), chunk_size)] or [text]

    @staticmethod
    def _is_zh(task: Task) -> bool:
        return (task.ai_language or "zh-CN").lower().startswith("zh")

    def _run_intro_text(self, task: Task) -> str:
        if self._is_zh(task):
            return "开始执行这次创意工作流。我会先澄清任务，再逐步展示信息收集、关系构建、假设生成、agent 设计和创意生成。"
        return "Starting the workflow now. I will clarify the task first, then show information collection, relationship building, hypothesis generation, agent design, and creative generation step by step."

    def _heartbeat_text(self, task: Task) -> str:
        if self._is_zh(task):
            return "真实模型仍在处理中，我会继续把阶段进度实时推送出来。"
        return "The live model is still working, and I will keep streaming stage progress as it arrives."

    def _final_wrap_text(self, task: Task) -> str:
        if self._is_zh(task):
            return "工作流已完成。现在你可以围绕最终方案继续追问，我会结合整条证据链来回答。"
        return "The workflow is complete. You can now ask follow-up questions, and I will answer against the full evidence chain."

    def _step_started_text(self, task: Task, step_type: str, summary: str) -> str:
        zh = self._is_zh(task)
        mapping = {
            "frame_analysis": ("先理解任务边界，识别现在的问题表述里缺了什么。", "I am grounding the task first and checking what is missing from the current framing."),
            "brief_clarification": ("我会把原始描述整理成结构化 brief，这样后面的研究和创意不会跑偏。", "I am converting the raw request into a structured brief so later stages stay aligned."),
            "research_planning": ("接下来先定义该补哪些外部信息，不直接闭门生成。", "Next I am deciding which external information to gather before ideating."),
            "source_collection": ("现在进入信息收集阶段，重点补用户、替代方案和约束信号。", "I am now collecting source material, especially user, alternative, and constraint signals."),
            "evidence_extraction": ("我会把材料压缩成可复用证据，方便后面做关系构建。", "I am compressing the material into reusable evidence so the next steps can build on it."),
            "relationship_mapping": ("现在把证据连成关系图，重点看支持、冲突和张力。", "I am turning the evidence into a relationship graph and looking for support, tension, and conflict."),
            "hypothesis_generation": ("接下来不是直接出点子，而是先从关系图里提出可验证的关系假设。", "Instead of jumping to ideas, I am first forming testable hypotheses from the relationship graph."),
            "agent_design": ("我会把后续工作拆成多个 agent 角色，让整个链路更透明。", "I am splitting the workflow into explicit agent roles so the chain stays transparent."),
            "creative_triggers": ("在已经有依据的前提下，再准备创意触发器来拉开发散空间。", "With the grounding in place, I can now prepare creative triggers to widen the search space."),
            "reframing": ("我会尝试几种问题重构方式，但会保持和证据链对齐。", "I am testing several reframings while keeping them anchored to the evidence chain."),
            "creative_generation": ("现在开始创意生成，候选方案会一条条出现，并说明它们基于哪些假设。", "Creative generation is starting now. Candidates will appear one by one with their grounding."),
            "grounded_critique": ("接下来评审候选方案，看它们是否真的贴题、可信、可执行。", "Now I am reviewing the candidates for fit, credibility, and feasibility."),
            "selection": ("我会从评审结果里挑出最扎实的方案，而不是最花哨的方案。", "I am selecting the most grounded concept, not just the flashiest one."),
            "reflective_memory": ("最后把这次真正有效的突破模式沉淀下来。", "Finally, I am storing the useful breakthrough pattern from this run."),
        }
        fallback = (summary, summary)
        return mapping.get(step_type, fallback)[0 if zh else 1]

    def _step_completed_text(self, task: Task, step_type: str, output_summary: str) -> str:
        zh = self._is_zh(task)
        label = output_summary or ("本阶段已完成。" if zh else "This stage is complete.")
        prefix_map = {
            "source_collection": ("信息收集完成。当前拿到的材料是：", "Information collection is complete. Here is what I have gathered: "),
            "relationship_mapping": ("关系图已经构建出来。当前最重要的连接是：", "The relationship graph is ready. The key connection is: "),
            "hypothesis_generation": ("关系假设已经形成。当前最值得继续推进的是：", "The hypotheses are ready. The most promising one is: "),
            "creative_generation": ("候选创意已经生成。当前组合出来的是：", "The candidate concepts are ready. The current output is: "),
            "grounded_critique": ("评审完成。当前结论是：", "The critique is complete. The current conclusion is: "),
            "selection": ("最终方案已选出：", "The selected concept is: "),
        }
        prefix = prefix_map.get(step_type, ("本阶段完成：", "This stage is complete: "))[0 if zh else 1]
        return f"{prefix}{label}"

    def _artifact_reasoning_text(self, task: Task, step_type: str, payload: dict) -> str:
        zh = self._is_zh(task)
        if step_type == "relationship_mapping":
            edges = payload.get("relationship_edges") or []
            if edges:
                edge = edges[0]
                return (
                    f"我先把 {edge.get('source_evidence_id')} 和 {edge.get('target_evidence_id')} 连起来，"
                    f"因为它们之间存在 {edge.get('relationship_type')} 关系，这会直接影响后面的机会假设。"
                ) if zh else (
                    f"I am first linking {edge.get('source_evidence_id')} to {edge.get('target_evidence_id')} because their {edge.get('relationship_type')} relationship directly shapes the next hypothesis."
                )
        if step_type == "hypothesis_generation":
            items = payload.get("hypotheses") or []
            if items:
                statement = items[0].get("statement", "")
                return (
                    f"这里的关键不是多想一个点子，而是先把新关系说清楚：{statement}"
                ) if zh else (
                    f"The key move here is not adding another idea but making the new relationship explicit: {statement}"
                )
        if step_type == "agent_design":
            items = payload.get("agent_designs") or []
            if items:
                first = items[0]
                return (
                    f"我先定义 {first.get('name')}，让信息输入和输出边界变清楚，后面每一步都更容易解释。"
                ) if zh else (
                    f"I am defining {first.get('name')} first so the workflow inputs and outputs become explicit and easier to explain."
                )
        if step_type == "creative_generation":
            candidate = payload.get("candidate")
            if candidate:
                proposal = candidate.get("proposal", "")
                excerpt = proposal[:180]
                return (
                    f"新的候选方案出现了。我会保留它与证据和假设的连接，而不是只展示最终口号。{excerpt}"
                ) if zh else (
                    f"A new candidate has arrived. I am keeping its link to evidence and hypotheses visible instead of only showing the final slogan. {excerpt}"
                )
        return ""

    def _send_json(self, data: dict) -> None:
        blob = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(blob)))
        self.end_headers()
        self.wfile.write(blob)


def _provider_info(llm) -> dict[str, str]:
    provider_name = llm.__class__.__name__
    model = getattr(llm, "model", provider_name)
    mode = "mock" if provider_name.lower().startswith("mock") else "live"
    return {"name": provider_name, "model": str(model), "mode": mode}


def serve_app(
    llm,
    memory_path: str | Path = ".eureka-memory.json",
    host: str = "127.0.0.1",
    port: int = 8010,
) -> None:
    engine = EurekaEngine(llm=llm, memory_store=JsonMemoryStore(Path(memory_path)))
    server = ThreadingHTTPServer((host, port), AppHandler)
    server.engine = engine  # type: ignore[attr-defined]
    server.llm = llm  # type: ignore[attr-defined]
    server.provider_info = _provider_info(llm)  # type: ignore[attr-defined]
    server.last_result = None  # type: ignore[attr-defined]
    server.chat_history = []  # type: ignore[attr-defined]
    print(f"Serving Eureka app on http://{host}:{port}")
    print(f"Provider: {server.provider_info['name']} ({server.provider_info['mode']})")
    print("Open the browser UI to run grounded creative workflows with full trace visibility.")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

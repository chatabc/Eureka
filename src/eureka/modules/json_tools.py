from __future__ import annotations

import json
from typing import Any


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    if not text:
        raise ValueError("empty response")

    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("no json object found")

    snippet = text[start : end + 1]
    data = json.loads(snippet)
    if not isinstance(data, dict):
        raise ValueError("json root is not an object")
    return data


def ensure_list_of_str(value: Any, fallback: list[str] | None = None) -> list[str]:
    if not isinstance(value, list):
        return fallback or []
    result: list[str] = []
    for item in value:
        if item is None:
            continue
        text = str(item).strip()
        if text:
            result.append(text)
    return result or (fallback or [])


def ensure_int(value: Any, default: int, minimum: int = 1, maximum: int = 5) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, parsed))


def ensure_str(value: Any, default: str) -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text or default

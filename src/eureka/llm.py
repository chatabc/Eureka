from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Protocol

from .models import Task


@dataclass(slots=True)
class PromptInput:
    task: Task
    instruction: str
    context: dict


class LLMClient(Protocol):
    def complete(self, prompt: PromptInput) -> str:
        """Return a plain-text completion for a module prompt."""

    def stream_complete(self, prompt: PromptInput) -> Iterable[str]:
        """Yield incremental text chunks for a prompt when streaming is available."""

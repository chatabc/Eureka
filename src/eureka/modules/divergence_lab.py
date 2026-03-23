from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import Reframing, Task, Trigger
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class DivergenceLab:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("divergence_lab.txt")

    def run(self, task: Task, triggers: list[Trigger]) -> list[Reframing]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"triggers": triggers},
            )
        )
        try:
            data = extract_json_object(response)
            reframings: list[Reframing] = []
            for item in data.get("reframings", []):
                if not isinstance(item, dict):
                    continue
                reframings.append(
                    Reframing(
                        name=ensure_str(item.get("name"), "reframing"),
                        changed_assumption=ensure_str(item.get("changed_assumption"), "Change the dominant assumption."),
                        description=ensure_str(item.get("description"), "Offer a distinct framing."),
                    )
                )
            if reframings:
                return reframings[:3]
        except Exception:
            pass
        return self._fallback()

    @staticmethod
    def _fallback() -> list[Reframing]:
        return [
            Reframing(
                name="benchmark_first",
                changed_assumption="The core asset is evaluation infrastructure, not raw generation.",
                description="Build the project around measurable creative operations, baselines, and ablations.",
            ),
            Reframing(
                name="memory_first",
                changed_assumption="Creativity improves through accumulated breakthrough patterns, not isolated prompts.",
                description="Focus on reflective memory that stores reusable reframing moves and analogy templates.",
            ),
            Reframing(
                name="research_os",
                changed_assumption="The repo should function as an extensible operating system for creativity experiments.",
                description="Optimize for modular components, prompt swapping, provider backends, and evaluation hooks.",
            ),
        ]

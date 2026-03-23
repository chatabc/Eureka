from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import Analogy, Reframing, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class AnalogyBridge:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("analogy_bridge.txt")

    def run(self, task: Task, reframing: Reframing, context: dict | None = None) -> list[Analogy]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"reframing": reframing, **(context or {})},
            )
        )
        try:
            data = extract_json_object(response)
            analogies: list[Analogy] = []
            for item in data.get("analogies", []):
                if not isinstance(item, dict):
                    continue
                analogies.append(
                    Analogy(
                        source_domain=ensure_str(item.get("source_domain"), "unknown domain"),
                        target_domain=ensure_str(item.get("target_domain"), "target task"),
                        shared_structure=ensure_list_of_str(item.get("shared_structure")),
                        transfer_hypothesis=ensure_str(item.get("transfer_hypothesis"), "Transfer useful structure from source to target."),
                        analogy_type=ensure_str(item.get("analogy_type"), "adjacent"),
                        operational_mapping=ensure_str(item.get("operational_mapping"), "Map the structural lesson into an executable step."),
                    )
                )
            if analogies:
                return analogies[:2]
        except Exception:
            pass
        return self._fallback(reframing)

    @staticmethod
    def _fallback(reframing: Reframing) -> list[Analogy]:
        return [
            Analogy(
                source_domain="adjacent product strategy",
                target_domain="grounded creative workflow",
                shared_structure=[
                    "Evidence should identify where value is missing.",
                    "A concept is only useful when linked to a real adoption path.",
                ],
                transfer_hypothesis="Start from the strongest evidence-backed user pressure and design one concept around it.",
                analogy_type="near",
                operational_mapping="Turn the best-supported need into a single concept statement before expanding expression.",
            ),
            Analogy(
                source_domain="editorial workflow",
                target_domain="grounded creative workflow",
                shared_structure=[
                    "Raw material is curated before publication.",
                    "Story quality depends on relationship building between fragments.",
                ],
                transfer_hypothesis="The engine should connect evidence fragments before presenting a polished idea.",
                analogy_type="adjacent",
                operational_mapping="Use relationship mapping to decide which signals belong in the final concept narrative.",
            ),
        ]

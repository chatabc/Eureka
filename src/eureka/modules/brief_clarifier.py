from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import ClarifiedBrief, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class BriefClarifier:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("brief_clarifier.txt")

    def run(self, task: Task) -> ClarifiedBrief:
        response = self.llm.complete(PromptInput(task=task, instruction=self.instruction, context={}))
        try:
            data = extract_json_object(response)
            return ClarifiedBrief(
                objective=ensure_str(data.get("objective"), task.prompt),
                target_user=ensure_str(data.get("target_user"), "general audience"),
                constraints=ensure_list_of_str(data.get("constraints")),
                deliverable=ensure_str(data.get("deliverable"), "actionable creative proposal"),
                exploration_mode=ensure_str(data.get("exploration_mode"), "balanced"),
                success_criteria=ensure_list_of_str(data.get("success_criteria"), ["useful", "clear", "distinctive"]),
                missing_information=ensure_list_of_str(data.get("missing_information")),
                assumptions_to_test=ensure_list_of_str(data.get("assumptions_to_test")),
            )
        except Exception:
            return self._fallback(task)

    @staticmethod
    def _fallback(task: Task) -> ClarifiedBrief:
        constraints = []
        if task.context:
            constraints.append("Use supplied context as a hard constraint whenever it conflicts with speculation.")
        return ClarifiedBrief(
            objective=task.prompt,
            target_user="the primary stakeholder implied by the task",
            constraints=constraints,
            deliverable="grounded creative concepts with evidence and validation notes",
            exploration_mode="balanced",
            success_criteria=[
                "Address the real task instead of drifting into abstract reframing.",
                "Show why the idea could work.",
                "Keep novelty subordinate to usefulness.",
            ],
            missing_information=[
                "Specific audience segments or personas",
                "Existing alternatives or competitors",
                "Operational constraints such as budget, timeline, or channel",
            ],
            assumptions_to_test=[
                "The user values practical originality more than conceptual experimentation.",
                "Available context is incomplete and should be supplemented by research.",
            ],
        )

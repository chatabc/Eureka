from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import FrameReport, Task, Trigger
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class AweTrigger:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("awe_trigger.txt")

    def run(self, task: Task, frame_report: FrameReport) -> list[Trigger]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"frame_report": frame_report},
            )
        )
        try:
            data = extract_json_object(response)
            triggers: list[Trigger] = []
            for item in data.get("triggers", []):
                if not isinstance(item, dict):
                    continue
                triggers.append(
                    Trigger(
                        trigger_type=ensure_str(item.get("trigger_type"), "hidden_system"),
                        prompt_fragment=ensure_str(item.get("prompt_fragment"), "Expand the current frame."),
                        rationale=ensure_str(item.get("rationale"), "Increase accommodation pressure."),
                    )
                )
            if triggers:
                return triggers[:3]
        except Exception:
            pass
        return self._fallback()

    @staticmethod
    def _fallback() -> list[Trigger]:
        return [
            Trigger(
                trigger_type="hidden_system",
                prompt_fragment="Reframe the task as infrastructure for measuring creative search quality, not just generating creative text.",
                rationale="Pushes the frame outward from artifact generation to system design.",
            ),
            Trigger(
                trigger_type="boundary_shift",
                prompt_fragment="View the problem through the eyes of a skeptical scientist who wants falsifiable evidence, not inspirational wording.",
                rationale="Weakens attachment to elegant but untested ideas.",
            ),
            Trigger(
                trigger_type="time_shift",
                prompt_fragment="Imagine contributors revisiting this repository two years from now; what architecture would still feel extensible and honest?",
                rationale="Forces long-horizon design and maintainability thinking.",
            ),
        ]

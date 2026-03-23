from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import FrameReport, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class FrameAnalyzer:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("frame_analyzer.txt")

    def run(self, task: Task) -> FrameReport:
        response = self.llm.complete(PromptInput(task=task, instruction=self.instruction, context={}))
        try:
            data = extract_json_object(response)
            return FrameReport(
                frame_summary=ensure_str(
                    data.get("frame_summary"),
                    "The task needs a sharper operational frame.",
                ),
                fixation_signals=ensure_list_of_str(
                    data.get("fixation_signals"),
                    ["The task is still broad and aspirational."],
                ),
                missing_perspectives=ensure_list_of_str(
                    data.get("missing_perspectives"),
                    ["evaluation", "memory design", "provider abstraction"],
                ),
                reframing_opportunities=ensure_list_of_str(
                    data.get("reframing_opportunities"),
                    ["Treat the project as research infrastructure, not only as prompting."],
                ),
            )
        except Exception:
            return self._fallback(task)

    @staticmethod
    def _fallback(task: Task) -> FrameReport:
        prompt_lower = task.prompt.lower()
        missing = ["benchmark design", "memory strategy", "provider abstraction"]
        if "agent" in prompt_lower:
            missing.append("multi-step orchestration")

        opportunities = [
            "Treat the project as a reproducible research framework, not only as a prompting trick.",
            "Design around creative operations instead of around model personality.",
            "Make evaluation a first-class feature from day one.",
        ]
        if "open source" in prompt_lower or "??" in task.prompt:
            opportunities.append("Optimize for contributor extensibility with modular interfaces.")

        return FrameReport(
            frame_summary="The task is currently framed as a high-potential research product idea that needs operational modules and evaluation structure.",
            fixation_signals=[
                "The initial prompt emphasizes aspiration more than implementation detail.",
                "Evaluation criteria are still underspecified.",
            ],
            missing_perspectives=missing,
            reframing_opportunities=opportunities,
        )

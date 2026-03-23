from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import ClarifiedBrief, FrameReport, ResearchPlan, ResearchQuestion, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class ResearchPlanner:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("research_planner.txt")

    def run(self, task: Task, brief: ClarifiedBrief, frame_report: FrameReport) -> ResearchPlan:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"brief": brief, "frame_report": frame_report},
            )
        )
        try:
            data = extract_json_object(response)
            questions = []
            for idx, item in enumerate(data.get("research_questions", []), start=1):
                if not isinstance(item, dict):
                    continue
                questions.append(
                    ResearchQuestion(
                        question=ensure_str(item.get("question"), f"Research question {idx}"),
                        rationale=ensure_str(item.get("rationale"), "Improve grounding for the task."),
                        source_type=ensure_str(item.get("source_type"), "web"),
                        priority=ensure_str(item.get("priority"), "medium"),
                    )
                )
            return ResearchPlan(
                focus_areas=ensure_list_of_str(data.get("focus_areas"), ["audience", "competition", "constraints"]),
                research_questions=questions or self._fallback(task, brief, frame_report).research_questions,
            )
        except Exception:
            return self._fallback(task, brief, frame_report)

    @staticmethod
    def _fallback(task: Task, brief: ClarifiedBrief, frame_report: FrameReport) -> ResearchPlan:
        focus_areas = ["audience", "current solutions", "constraints", "opportunity signals"]
        questions = [
            ResearchQuestion(
                question=f"What real user or stakeholder pressure sits behind: {task.prompt}?",
                rationale="Avoid solving the wrong problem.",
                source_type="user_context",
                priority="high",
            ),
            ResearchQuestion(
                question="What existing solutions, habits, or competitors already address this space?",
                rationale="Novelty should be evaluated relative to the status quo.",
                source_type="market_scan",
                priority="high",
            ),
            ResearchQuestion(
                question="Which hard constraints would make an idea fail even if it sounds exciting?",
                rationale="Ground ideas before expanding them.",
                source_type="constraint_scan",
                priority="high",
            ),
        ]
        for missing in brief.missing_information[:2] + frame_report.missing_perspectives[:1]:
            questions.append(
                ResearchQuestion(
                    question=f"What can we learn about: {missing}?",
                    rationale="Fill a known information gap.",
                    source_type="research",
                    priority="medium",
                )
            )
        return ResearchPlan(focus_areas=focus_areas, research_questions=questions)

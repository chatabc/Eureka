from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import Candidate, Critique, MemoryRecord, Task, Trigger
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class ReflectiveMemory:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("reflective_memory.txt")

    def run(
        self,
        task: Task,
        selected_candidate: Candidate,
        critique: Critique,
        triggers: list[Trigger],
    ) -> MemoryRecord:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={
                    "selected_candidate": selected_candidate,
                    "critique": critique,
                    "triggers": triggers,
                },
            )
        )
        try:
            data = extract_json_object(response)
            return MemoryRecord(
                task_type=ensure_str(data.get("task_type"), task.task_type),
                breakthrough_move=ensure_str(data.get("breakthrough_move"), selected_candidate.framing.changed_assumption),
                trigger_family=ensure_str(data.get("trigger_family"), triggers[0].trigger_type if triggers else "none"),
                observed_effect=ensure_str(
                    data.get("observed_effect"),
                    "Stored the strongest reframing move for future tasks.",
                ),
            )
        except Exception:
            primary_trigger = triggers[0].trigger_type if triggers else "none"
            return MemoryRecord(
                task_type=task.task_type,
                breakthrough_move=selected_candidate.framing.changed_assumption,
                trigger_family=primary_trigger,
                observed_effect="Shifted the project from an inspiring concept into a testable research framework with clearer baselines and implementation priorities.",
            )

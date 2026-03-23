from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import Analogy, CandidatePlan, ClarifiedBrief, EvidenceItem, Hypothesis, Reframing, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class CandidateSynthesizer:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("candidate_synthesizer.txt")

    def run(
        self,
        task: Task,
        brief: ClarifiedBrief,
        reframing: Reframing,
        evidence_items: list[EvidenceItem],
        hypotheses: list[Hypothesis],
        analogies: list[Analogy],
    ) -> CandidatePlan:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={
                    "brief": brief,
                    "reframing": reframing,
                    "evidence_items": evidence_items,
                    "hypotheses": hypotheses,
                    "analogies": analogies,
                },
            )
        )
        try:
            data = extract_json_object(response)
            return CandidatePlan(
                title=ensure_str(data.get("title"), reframing.name.replace("_", " ").title()),
                summary=ensure_str(data.get("summary"), reframing.description),
                target_user=ensure_str(data.get("target_user"), brief.target_user),
                problem_statement=ensure_str(data.get("problem_statement"), brief.objective),
                core_mechanism=ensure_str(data.get("core_mechanism"), reframing.changed_assumption),
                evidence_refs=ensure_list_of_str(data.get("evidence_refs")),
                assumptions=ensure_list_of_str(data.get("assumptions"), brief.assumptions_to_test),
                novel_relationship=ensure_str(data.get("novel_relationship"), hypotheses[0].statement if hypotheses else reframing.changed_assumption),
                execution_path=ensure_list_of_str(data.get("execution_path")),
                risks=ensure_list_of_str(data.get("risks")),
                validation_plan=ensure_list_of_str(data.get("validation_plan")),
            )
        except Exception:
            return self._fallback(brief, reframing, evidence_items, hypotheses, analogies)

    @staticmethod
    def _fallback(
        brief: ClarifiedBrief,
        reframing: Reframing,
        evidence_items: list[EvidenceItem],
        hypotheses: list[Hypothesis],
        analogies: list[Analogy],
    ) -> CandidatePlan:
        evidence_refs = [item.id for item in evidence_items[:3]]
        primary_hypothesis = hypotheses[0].statement if hypotheses else reframing.changed_assumption
        analogy_note = analogies[0].operational_mapping if analogies and analogies[0].operational_mapping else analogies[0].transfer_hypothesis if analogies else ""
        return CandidatePlan(
            title=reframing.name.replace("_", " ").title(),
            summary=f"{reframing.description} Ground the idea in collected evidence before expanding into differentiated creative expression.",
            target_user=brief.target_user,
            problem_statement=brief.objective,
            core_mechanism=f"Use the reframing '{reframing.changed_assumption}' to turn the strongest evidence tension into an actionable concept.",
            evidence_refs=evidence_refs,
            assumptions=brief.assumptions_to_test[:3],
            novel_relationship=primary_hypothesis,
            execution_path=[
                "Synthesize the highest-confidence evidence into one clear user need.",
                "Translate the reframing into a focused concept direction.",
                "Prototype the smallest deliverable that tests the value proposition.",
            ],
            risks=[
                "The evidence base may still be incomplete.",
                "A distant analogy could distract from the core user value." if analogies else "Concept may still drift if not tested quickly.",
            ],
            validation_plan=[
                "Check whether the concept solves the target user's priority problem.",
                "Test the concept against one existing alternative.",
                analogy_note or "Document which evidence actually influenced the final concept.",
            ],
        )

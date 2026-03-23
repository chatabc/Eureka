from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import EvidenceItem, Hypothesis, RelationshipEdge, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class HypothesisGenerator:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("hypothesis_generator.txt")

    def run(
        self,
        task: Task,
        evidence_items: list[EvidenceItem],
        relationship_edges: list[RelationshipEdge],
    ) -> list[Hypothesis]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"evidence_items": evidence_items, "relationship_edges": relationship_edges},
            )
        )
        try:
            data = extract_json_object(response)
            hypotheses = []
            for idx, item in enumerate(data.get("hypotheses", []), start=1):
                if not isinstance(item, dict):
                    continue
                hypotheses.append(
                    Hypothesis(
                        id=ensure_str(item.get("id"), f"hyp_{idx}"),
                        statement=ensure_str(item.get("statement"), f"Hypothesis {idx}"),
                        rationale=ensure_str(item.get("rationale"), "Derived from connected evidence."),
                        evidence_ids=ensure_list_of_str(item.get("evidence_ids")),
                        opportunity=ensure_str(item.get("opportunity"), "Potential opportunity space."),
                        validation_plan=ensure_str(item.get("validation_plan"), "Test with a lightweight prototype or user check."),
                    )
                )
            if hypotheses:
                return hypotheses[:5]
        except Exception:
            pass
        return self._fallback(evidence_items, relationship_edges)

    @staticmethod
    def _fallback(
        evidence_items: list[EvidenceItem],
        relationship_edges: list[RelationshipEdge],
    ) -> list[Hypothesis]:
        if not evidence_items:
            return [
                Hypothesis(
                    id="hyp_1",
                    statement="A more grounded brief would improve creative usefulness.",
                    rationale="Without evidence, novelty drifts away from user value.",
                    opportunity="Create an evidence-first ideation flow.",
                    validation_plan="Compare grounded and ungrounded outputs on usefulness.",
                )
            ]
        connected_ids = [edge.source_evidence_id for edge in relationship_edges[:2]] + [edge.target_evidence_id for edge in relationship_edges[:2]]
        return [
            Hypothesis(
                id="hyp_1",
                statement="If the solution directly addresses the strongest user pressure while respecting the main execution constraint, it will feel both more original and more usable.",
                rationale="Usefulness emerges from linking needs, constraints, and opportunity signals instead of optimizing novelty alone.",
                evidence_ids=connected_ids[:4],
                opportunity="Anchor ideation on the best-supported tension in the evidence set.",
                validation_plan="Prototype one tight concept and test whether stakeholders can explain why it is useful within 30 seconds.",
            )
        ]

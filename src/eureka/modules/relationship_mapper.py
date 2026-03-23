from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import EvidenceItem, RelationshipEdge, Task
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class RelationshipMapper:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("relationship_mapper.txt")

    def run(self, task: Task, evidence_items: list[EvidenceItem]) -> list[RelationshipEdge]:
        response = self.llm.complete(
            PromptInput(task=task, instruction=self.instruction, context={"evidence_items": evidence_items})
        )
        try:
            data = extract_json_object(response)
            edges = []
            for idx, item in enumerate(data.get("relationship_edges", []), start=1):
                if not isinstance(item, dict):
                    continue
                edges.append(
                    RelationshipEdge(
                        id=ensure_str(item.get("id"), f"rel_{idx}"),
                        source_evidence_id=ensure_str(item.get("source_evidence_id"), evidence_items[0].id if evidence_items else "ev_0"),
                        target_evidence_id=ensure_str(item.get("target_evidence_id"), evidence_items[min(1, len(evidence_items) - 1)].id if len(evidence_items) > 1 else (evidence_items[0].id if evidence_items else "ev_0")),
                        relationship_type=ensure_str(item.get("relationship_type"), "supports"),
                        explanation=ensure_str(item.get("explanation"), "These evidence items reinforce each other."),
                        strength=ensure_str(item.get("strength"), "medium"),
                    )
                )
            if edges:
                return edges[:8]
        except Exception:
            pass
        return self._fallback(evidence_items)

    @staticmethod
    def _fallback(evidence_items: list[EvidenceItem]) -> list[RelationshipEdge]:
        edges: list[RelationshipEdge] = []
        for idx in range(max(0, len(evidence_items) - 1)):
            source = evidence_items[idx]
            target = evidence_items[idx + 1]
            rel_type = "tension" if source.evidence_type != target.evidence_type else "supports"
            edges.append(
                RelationshipEdge(
                    id=f"rel_{idx + 1}",
                    source_evidence_id=source.id,
                    target_evidence_id=target.id,
                    relationship_type=rel_type,
                    explanation="Combining these signals highlights either a reinforcing pattern or a productive tension.",
                    strength="medium",
                )
            )
        return edges[:8]

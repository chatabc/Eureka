from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import EvidenceItem, SourceDocument, Task
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class EvidenceExtractor:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("evidence_extractor.txt")

    def run(self, task: Task, documents: list[SourceDocument]) -> list[EvidenceItem]:
        response = self.llm.complete(
            PromptInput(task=task, instruction=self.instruction, context={"documents": documents})
        )
        try:
            data = extract_json_object(response)
            items = []
            for idx, item in enumerate(data.get("evidence_items", []), start=1):
                if not isinstance(item, dict):
                    continue
                items.append(
                    EvidenceItem(
                        id=ensure_str(item.get("id"), f"ev_{idx}"),
                        summary=ensure_str(item.get("summary"), f"Evidence item {idx}"),
                        evidence_type=ensure_str(item.get("evidence_type"), "insight"),
                        source_document_id=ensure_str(item.get("source_document_id"), documents[0].id if documents else "doc_0"),
                        source_title=ensure_str(item.get("source_title"), documents[0].title if documents else "Unknown source"),
                        confidence=ensure_str(item.get("confidence"), "medium"),
                        why_it_matters=ensure_str(item.get("why_it_matters"), "Useful for grounded creativity."),
                    )
                )
            if items:
                return items[:8]
        except Exception:
            pass
        return self._fallback(documents)

    @staticmethod
    def _fallback(documents: list[SourceDocument]) -> list[EvidenceItem]:
        items = []
        for idx, doc in enumerate(documents[:6], start=1):
            evidence_type = "constraint" if "constraint" in doc.title.lower() else "signal"
            items.append(
                EvidenceItem(
                    id=f"ev_{idx}",
                    summary=doc.snippet,
                    evidence_type=evidence_type,
                    source_document_id=doc.id,
                    source_title=doc.title,
                    confidence="medium" if doc.reliability == "medium" else "high",
                    why_it_matters="Provides a grounding signal the ideation stage should respect.",
                )
            )
        return items

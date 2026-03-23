from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import ClarifiedBrief, ResearchPlan, SourceDocument, Task
from .common import load_prompt
from .json_tools import ensure_str, extract_json_object


class SourceCollector:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("source_collector.txt")

    def run(self, task: Task, brief: ClarifiedBrief, research_plan: ResearchPlan) -> list[SourceDocument]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"brief": brief, "research_plan": research_plan},
            )
        )
        try:
            data = extract_json_object(response)
            documents = []
            for idx, item in enumerate(data.get("documents", []), start=1):
                if not isinstance(item, dict):
                    continue
                documents.append(
                    SourceDocument(
                        id=ensure_str(item.get("id"), f"doc_{idx}"),
                        title=ensure_str(item.get("title"), f"Source {idx}"),
                        source_type=ensure_str(item.get("source_type"), "synthetic_research"),
                        snippet=ensure_str(item.get("snippet"), ""),
                        url=ensure_str(item.get("url"), ""),
                        reliability=ensure_str(item.get("reliability"), "medium"),
                        recency=ensure_str(item.get("recency"), "unknown"),
                    )
                )
            if documents:
                return documents[:6]
        except Exception:
            pass
        return self._fallback(task, brief, research_plan)

    @staticmethod
    def _fallback(task: Task, brief: ClarifiedBrief, research_plan: ResearchPlan) -> list[SourceDocument]:
        docs = [
            SourceDocument(
                id="doc_context",
                title="Task Brief",
                source_type="user_brief",
                snippet=task.context or task.prompt,
                reliability="high",
                recency="current",
            ),
            SourceDocument(
                id="doc_audience",
                title="Audience Needs Synthesis",
                source_type="synthesized_research",
                snippet=f"Primary value should help {brief.target_user} achieve the objective without unnecessary conceptual drift.",
                reliability="medium",
                recency="current",
            ),
            SourceDocument(
                id="doc_constraints",
                title="Constraint Sweep",
                source_type="synthesized_research",
                snippet="Operational constraints, adoption friction, and clarity of execution are likely stronger filters than raw novelty.",
                reliability="medium",
                recency="current",
            ),
        ]
        for idx, question in enumerate(research_plan.research_questions[:3], start=1):
            docs.append(
                SourceDocument(
                    id=f"doc_plan_{idx}",
                    title=f"Research Lens {idx}",
                    source_type=question.source_type,
                    snippet=f"Question: {question.question} Rationale: {question.rationale}",
                    reliability="medium",
                    recency="current",
                )
            )
        return docs[:6]

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Task:
    prompt: str
    context: str | None = None
    task_type: str = "general"
    ai_language: str = "zh-CN"


@dataclass(slots=True)
class FrameReport:
    frame_summary: str
    fixation_signals: list[str] = field(default_factory=list)
    missing_perspectives: list[str] = field(default_factory=list)
    reframing_opportunities: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ClarifiedBrief:
    objective: str
    target_user: str
    constraints: list[str] = field(default_factory=list)
    deliverable: str = "actionable creative proposal"
    exploration_mode: str = "balanced"
    success_criteria: list[str] = field(default_factory=list)
    missing_information: list[str] = field(default_factory=list)
    assumptions_to_test: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ResearchQuestion:
    question: str
    rationale: str
    source_type: str
    priority: str = "medium"


@dataclass(slots=True)
class ResearchPlan:
    focus_areas: list[str] = field(default_factory=list)
    research_questions: list[ResearchQuestion] = field(default_factory=list)


@dataclass(slots=True)
class SourceDocument:
    id: str
    title: str
    source_type: str
    snippet: str
    url: str = ""
    reliability: str = "medium"
    recency: str = "unknown"


@dataclass(slots=True)
class EvidenceItem:
    id: str
    summary: str
    evidence_type: str
    source_document_id: str
    source_title: str
    confidence: str = "medium"
    why_it_matters: str = ""


@dataclass(slots=True)
class RelationshipEdge:
    id: str
    source_evidence_id: str
    target_evidence_id: str
    relationship_type: str
    explanation: str
    strength: str = "medium"


@dataclass(slots=True)
class Hypothesis:
    id: str
    statement: str
    rationale: str
    evidence_ids: list[str] = field(default_factory=list)
    opportunity: str = ""
    validation_plan: str = ""


@dataclass(slots=True)
class AgentDesign:
    id: str
    name: str
    purpose: str
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    why_now: str = ""


@dataclass(slots=True)
class Trigger:
    trigger_type: str
    prompt_fragment: str
    rationale: str


@dataclass(slots=True)
class Reframing:
    name: str
    changed_assumption: str
    description: str


@dataclass(slots=True)
class Analogy:
    source_domain: str
    target_domain: str
    shared_structure: list[str] = field(default_factory=list)
    transfer_hypothesis: str = ""
    analogy_type: str = "adjacent"
    operational_mapping: str = ""


@dataclass(slots=True)
class CandidatePlan:
    title: str
    summary: str
    target_user: str
    problem_statement: str
    core_mechanism: str
    evidence_refs: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    novel_relationship: str = ""
    execution_path: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    validation_plan: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Candidate:
    id: str
    framing: Reframing
    analogies: list[Analogy] = field(default_factory=list)
    proposal: str = ""
    plan: CandidatePlan | None = None


@dataclass(slots=True)
class Critique:
    candidate_id: str
    novelty: int
    usefulness: int
    coherence: int
    surprise: int
    transfer_depth: int
    false_insight_risk: int
    verdict: str
    critique: str
    task_fit: int = 4
    evidence_alignment: int = 4
    feasibility: int = 4
    differentiation: int = 4
    clarity: int = 4
    testability: int = 4
    rejection_reasons: list[str] = field(default_factory=list)

    @property
    def total_score(self) -> int:
        return (
            self.usefulness
            + self.coherence
            + self.task_fit
            + self.evidence_alignment
            + self.feasibility
            + self.differentiation
            + self.clarity
            + self.testability
            + self.novelty
            + self.surprise
            + self.transfer_depth
            - (2 * self.false_insight_risk)
            - (2 * len(self.rejection_reasons))
        )


@dataclass(slots=True)
class MemoryRecord:
    task_type: str
    breakthrough_move: str
    trigger_family: str
    observed_effect: str


@dataclass(slots=True)
class WorkflowStep:
    step_type: str
    status: str
    summary: str
    input_summary: str = ""
    output_summary: str = ""
    artifact_ids: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RunResult:
    task: Task
    frame_report: FrameReport
    triggers: list[Trigger]
    reframings: list[Reframing]
    analogies: dict[str, list[Analogy]]
    candidates: list[Candidate]
    critiques: list[Critique]
    selected_candidate: Candidate
    memory_record: MemoryRecord
    clarified_brief: ClarifiedBrief | None = None
    research_plan: ResearchPlan | None = None
    source_documents: list[SourceDocument] = field(default_factory=list)
    evidence_items: list[EvidenceItem] = field(default_factory=list)
    relationship_edges: list[RelationshipEdge] = field(default_factory=list)
    hypotheses: list[Hypothesis] = field(default_factory=list)
    agent_designs: list[AgentDesign] = field(default_factory=list)
    workflow_steps: list[WorkflowStep] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

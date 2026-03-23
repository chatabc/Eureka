from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Callable

from .llm import LLMClient
from .memory.store import JsonMemoryStore
from .models import Candidate, MemoryRecord, RunResult, Task, WorkflowStep
from .modules import (
    AgentDesigner,
    AnalogyBridge,
    AweTrigger,
    BriefClarifier,
    CandidateSynthesizer,
    CreativeCritic,
    DivergenceLab,
    EvidenceExtractor,
    FrameAnalyzer,
    HypothesisGenerator,
    ReflectiveMemory,
    RelationshipMapper,
    ResearchPlanner,
    SourceCollector,
)

EventSink = Callable[[dict[str, Any]], None]


@dataclass(slots=True)
class EngineConfig:
    use_triggers: bool = True
    use_analogies: bool = True
    use_memory: bool = True


class EurekaEngine:
    def __init__(
        self,
        llm: LLMClient,
        memory_store: JsonMemoryStore | None = None,
        config: EngineConfig | None = None,
    ) -> None:
        self.frame_analyzer = FrameAnalyzer(llm)
        self.brief_clarifier = BriefClarifier(llm)
        self.research_planner = ResearchPlanner(llm)
        self.source_collector = SourceCollector(llm)
        self.evidence_extractor = EvidenceExtractor(llm)
        self.relationship_mapper = RelationshipMapper(llm)
        self.hypothesis_generator = HypothesisGenerator(llm)
        self.agent_designer = AgentDesigner(llm)
        self.awe_trigger = AweTrigger(llm)
        self.divergence_lab = DivergenceLab(llm)
        self.analogy_bridge = AnalogyBridge(llm)
        self.candidate_synthesizer = CandidateSynthesizer(llm)
        self.creative_critic = CreativeCritic(llm)
        self.reflective_memory = ReflectiveMemory(llm)
        self.memory_store = memory_store
        self.config = config or EngineConfig()

    def run(self, task: Task) -> RunResult:
        return self.run_with_events(task)

    def run_with_events(self, task: Task, emit: EventSink | None = None) -> RunResult:
        steps: list[WorkflowStep] = []
        zh = self._is_zh(task)

        def send(event_type: str, **payload: Any) -> None:
            if emit is not None:
                emit({"type": event_type, **payload})

        send("run.started", task=asdict(task))

        frame_report = self._run_stage(
            task,
            steps,
            send,
            step_type="frame_analysis",
            started_summary=self._t(zh, "开始分析任务框架", "Starting frame analysis"),
            completed_summary=self._t(zh, "分析任务框架并识别缺失视角。", "Analyzed the initial task framing and missing perspectives."),
            runner=lambda: self.frame_analyzer.run(task),
            output_summary_getter=lambda data: data.frame_summary,
            artifact_payload_getter=lambda data: {"frame_report": asdict(data)},
            artifact_ids_getter=lambda data: ["frame_report"],
            detail_getter=lambda data: {"missing_perspectives": data.missing_perspectives},
        )

        clarified_brief = self._run_stage(
            task, steps, send,
            step_type="brief_clarification",
            started_summary=self._t(zh, "开始整理结构化 brief", "Starting brief clarification"),
            completed_summary=self._t(zh, "将任务整理为结构化 brief。", "Converted the task into a structured brief."),
            runner=lambda: self.brief_clarifier.run(task),
            output_summary_getter=lambda data: data.objective,
            artifact_payload_getter=lambda data: {"clarified_brief": asdict(data)},
            artifact_ids_getter=lambda data: ["clarified_brief"],
            detail_getter=lambda data: {"target_user": data.target_user, "missing_information": data.missing_information, "assumptions_to_test": data.assumptions_to_test},
        )

        research_plan = self._run_stage(
            task, steps, send,
            step_type="research_planning",
            started_summary=self._t(zh, "开始规划研究问题", "Starting research planning"),
            completed_summary=self._t(zh, "规划在创意生成之前需要补齐的信息。", "Planned what information to collect before ideation."),
            runner=lambda: self.research_planner.run(task, clarified_brief, frame_report),
            output_summary_getter=lambda data: ", ".join(data.focus_areas),
            artifact_payload_getter=lambda data: {"research_plan": asdict(data)},
            artifact_ids_getter=lambda data: [question.question for question in data.research_questions[:4]],
        )

        source_documents = self._run_stage(
            task, steps, send,
            step_type="source_collection",
            started_summary=self._t(zh, "开始信息收集", "Starting source collection"),
            completed_summary=self._t(zh, "收集来源材料与研究工件。", "Collected source materials and research artifacts."),
            runner=lambda: self.source_collector.run(task, clarified_brief, research_plan),
            output_summary_getter=lambda data: self._t(zh, f"已收集 {len(data)} 份来源材料。", f"Collected {len(data)} source artifacts."),
            artifact_payload_getter=lambda data: {"source_documents": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.id for item in data],
        )

        evidence_items = self._run_stage(
            task, steps, send,
            step_type="evidence_extraction",
            started_summary=self._t(zh, "开始提取证据", "Starting evidence extraction"),
            completed_summary=self._t(zh, "从材料中提炼可复用证据。", "Extracted compact evidence items from the collected materials."),
            runner=lambda: self.evidence_extractor.run(task, source_documents),
            output_summary_getter=lambda data: self._t(zh, f"生成 {len(data)} 条证据。", f"Produced {len(data)} evidence items."),
            artifact_payload_getter=lambda data: {"evidence_items": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.id for item in data],
        )

        relationship_edges = self._run_stage(
            task, steps, send,
            step_type="relationship_mapping",
            started_summary=self._t(zh, "开始构建信息关联", "Starting relationship mapping"),
            completed_summary=self._t(zh, "映射证据之间的关系与张力。", "Mapped relationships and tensions between evidence items."),
            runner=lambda: self.relationship_mapper.run(task, evidence_items),
            output_summary_getter=lambda data: self._t(zh, f"映射出 {len(data)} 条关系边。", f"Mapped {len(data)} relationship edges."),
            artifact_payload_getter=lambda data: {"relationship_edges": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.id for item in data],
        )

        hypotheses = self._run_stage(
            task, steps, send,
            step_type="hypothesis_generation",
            started_summary=self._t(zh, "开始生成关系假设", "Starting hypothesis generation"),
            completed_summary=self._t(zh, "基于关系图生成机会假设。", "Generated opportunity hypotheses from the evidence graph."),
            runner=lambda: self.hypothesis_generator.run(task, evidence_items, relationship_edges),
            output_summary_getter=lambda data: self._t(zh, f"生成 {len(data)} 条关系假设。", f"Generated {len(data)} grounded hypotheses."),
            artifact_payload_getter=lambda data: {"hypotheses": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.id for item in data],
        )

        agent_designs = self._run_stage(
            task, steps, send,
            step_type="agent_design",
            started_summary=self._t(zh, "开始设计 workflow agents", "Starting agent design"),
            completed_summary=self._t(zh, "设计负责不同阶段的 agents。", "Designed agents for the grounded workflow."),
            runner=lambda: self.agent_designer.run(task, clarified_brief, evidence_items, hypotheses),
            output_summary_getter=lambda data: self._t(zh, f"设计了 {len(data)} 个 agents。", f"Designed {len(data)} agents."),
            artifact_payload_getter=lambda data: {"agent_designs": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.id for item in data],
        )

        triggers = self._run_stage(
            task, steps, send,
            step_type="creative_triggers",
            started_summary=self._t(zh, "开始准备创意触发器", "Starting trigger preparation"),
            completed_summary=self._t(zh, "在扎实理解后准备创意触发器。", "Prepared creative triggers after grounding the task."),
            runner=lambda: self.awe_trigger.run(task, frame_report) if self.config.use_triggers else [],
            output_summary_getter=lambda data: self._t(zh, f"准备了 {len(data)} 个触发器。", f"Prepared {len(data)} triggers."),
            artifact_payload_getter=lambda data: {"triggers": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.trigger_type for item in data],
        )

        reframings = self._run_stage(
            task, steps, send,
            step_type="reframing",
            started_summary=self._t(zh, "开始生成重构方向", "Starting reframing"),
            completed_summary=self._t(zh, "生成 grounded 重构方向。", "Generated grounded reframing directions."),
            runner=lambda: self.divergence_lab.run(task, triggers),
            output_summary_getter=lambda data: self._t(zh, f"生成 {len(data)} 个重构方向。", f"Generated {len(data)} reframings."),
            artifact_payload_getter=lambda data: {"reframings": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.name for item in data],
        )

        analogies: dict[str, list] = {}
        candidates: list[Candidate] = []
        send("step.started", step_type="creative_generation", summary=self._t(zh, "开始创意生成", "Starting creative generation"))
        for idx, reframing in enumerate(reframings, start=1):
            analogies_for_reframing = self.analogy_bridge.run(task, reframing, context={"evidence_items": evidence_items, "hypotheses": hypotheses}) if self.config.use_analogies else []
            analogies[reframing.name] = analogies_for_reframing
            plan = self.candidate_synthesizer.run(task, clarified_brief, reframing, evidence_items, hypotheses, analogies_for_reframing)
            candidate = Candidate(id=f"idea_{idx}", framing=reframing, analogies=analogies_for_reframing, proposal=self._render_candidate_proposal(plan, zh), plan=plan)
            candidates.append(candidate)
            send("artifact", step_type="creative_generation", artifact_kind="candidate", payload={"candidate": asdict(candidate)})
        self._record_step(
            steps,
            step_type="creative_generation",
            summary=self._t(zh, "基于假设与 agent 设计生成创意方案。", "Generated creative candidates from the hypotheses and agent design."),
            output_summary=self._t(zh, f"构建 {len(candidates)} 个候选方案。", f"Built {len(candidates)} candidates."),
            artifact_ids=[candidate.id for candidate in candidates],
        )
        send("step.completed", step_type="creative_generation", summary=steps[-1].summary, output_summary=steps[-1].output_summary, payload={"candidates": [asdict(item) for item in candidates]})

        critiques = self._run_stage(
            task, steps, send,
            step_type="grounded_critique",
            started_summary=self._t(zh, "开始评审候选方案", "Starting candidate critique"),
            completed_summary=self._t(zh, "从任务贴合、证据一致和可行性角度评审候选方案。", "Evaluated candidates for task fit, evidence alignment, and feasibility."),
            runner=lambda: self.creative_critic.run(task, candidates, clarified_brief, evidence_items, hypotheses),
            output_summary_getter=lambda data: self._t(zh, f"评审了 {len(data)} 个候选方案。", f"Evaluated {len(data)} candidates."),
            artifact_payload_getter=lambda data: {"critiques": [asdict(item) for item in data]},
            artifact_ids_getter=lambda data: [item.candidate_id for item in data],
        )

        selected_critique = max(critiques, key=lambda item: item.total_score)
        selected_candidate = next(candidate for candidate in candidates if candidate.id == selected_critique.candidate_id)
        self._record_step(
            steps,
            step_type="selection",
            summary=self._t(zh, "选择最扎实的候选方案。", "Selected the best grounded candidate."),
            output_summary=selected_candidate.plan.title if selected_candidate.plan else selected_candidate.id,
            artifact_ids=[selected_candidate.id],
            details={"verdict": selected_critique.verdict, "rejection_reasons": selected_critique.rejection_reasons},
        )
        send("step.completed", step_type="selection", summary=steps[-1].summary, output_summary=steps[-1].output_summary, payload={"selected_candidate": asdict(selected_candidate), "selected_critique": asdict(selected_critique)})

        if self.config.use_memory:
            memory_record = self.reflective_memory.run(task, selected_candidate, selected_critique, triggers)
            if self.memory_store is not None:
                self.memory_store.append(memory_record)
        else:
            memory_record = self._memory_fallback(task, selected_candidate, triggers)
        self._record_step(
            steps,
            step_type="reflective_memory",
            summary=self._t(zh, "记录本次跑出的突破模式。", "Stored the winning breakthrough pattern for future runs."),
            output_summary=memory_record.breakthrough_move,
            artifact_ids=[memory_record.trigger_family],
        )
        send("step.completed", step_type="reflective_memory", summary=steps[-1].summary, output_summary=steps[-1].output_summary, payload={"memory_record": asdict(memory_record)})

        result = RunResult(
            task=task,
            frame_report=frame_report,
            triggers=triggers,
            reframings=reframings,
            analogies=analogies,
            candidates=candidates,
            critiques=critiques,
            selected_candidate=selected_candidate,
            memory_record=memory_record,
            clarified_brief=clarified_brief,
            research_plan=research_plan,
            source_documents=source_documents,
            evidence_items=evidence_items,
            relationship_edges=relationship_edges,
            hypotheses=hypotheses,
            agent_designs=agent_designs,
            workflow_steps=steps,
        )
        send("run.completed", result=asdict(result))
        return result

    def run_dict(self, task: Task) -> dict[str, Any]:
        return asdict(self.run(task))

    def _run_stage(
        self,
        task: Task,
        steps: list[WorkflowStep],
        send: EventSink,
        *,
        step_type: str,
        started_summary: str,
        completed_summary: str,
        runner: Callable[[], Any],
        output_summary_getter: Callable[[Any], str],
        artifact_payload_getter: Callable[[Any], dict[str, Any]],
        artifact_ids_getter: Callable[[Any], list[str]],
        detail_getter: Callable[[Any], dict[str, Any]] | None = None,
    ) -> Any:
        send("step.started", step_type=step_type, summary=started_summary)
        data = runner()
        output_summary = output_summary_getter(data)
        artifact_payload = artifact_payload_getter(data)
        artifact_ids = artifact_ids_getter(data)
        details = detail_getter(data) if detail_getter is not None else {}
        self._record_step(steps, step_type=step_type, summary=completed_summary, output_summary=output_summary, artifact_ids=artifact_ids, details=details)
        send("artifact", step_type=step_type, payload=artifact_payload)
        send("step.completed", step_type=step_type, summary=completed_summary, output_summary=output_summary, artifact_ids=artifact_ids)
        return data

    @staticmethod
    def _record_step(steps: list[WorkflowStep], *, step_type: str, summary: str, input_summary: str = "", output_summary: str = "", artifact_ids: list[str] | None = None, details: dict[str, Any] | None = None) -> None:
        steps.append(WorkflowStep(step_type=step_type, status="completed", summary=summary, input_summary=input_summary, output_summary=output_summary, artifact_ids=artifact_ids or [], details=details or {}))

    @staticmethod
    def _is_zh(task: Task) -> bool:
        return (task.ai_language or "zh-CN").lower().startswith("zh")

    @staticmethod
    def _t(zh: bool, cn: str, en: str) -> str:
        return cn if zh else en

    def _render_candidate_proposal(self, plan, zh: bool) -> str:
        lines = [
            f"{plan.title}: {plan.summary}",
            f"{self._t(zh, '目标对象', 'Target user')}: {plan.target_user}",
            f"{self._t(zh, '问题', 'Problem')}: {plan.problem_statement}",
            f"{self._t(zh, '核心机制', 'Core mechanism')}: {plan.core_mechanism}",
        ]
        if plan.novel_relationship:
            lines.append(f"{self._t(zh, '新关系', 'Novel relationship')}: {plan.novel_relationship}")
        if plan.execution_path:
            lines.append(f"{self._t(zh, '执行路径', 'Execution path')}: " + " -> ".join(plan.execution_path))
        if plan.validation_plan:
            lines.append(f"{self._t(zh, '验证', 'Validation')}: " + " | ".join(plan.validation_plan))
        return " ".join(lines)

    def _memory_fallback(self, task: Task, selected_candidate: Candidate, triggers: list):
        zh = self._is_zh(task)
        return MemoryRecord(
            task_type=task.task_type,
            breakthrough_move=(selected_candidate.plan.novel_relationship if selected_candidate.plan and selected_candidate.plan.novel_relationship else selected_candidate.framing.changed_assumption),
            trigger_family=triggers[0].trigger_type if triggers else "none",
            observed_effect=self._t(zh, "记忆模块已禁用，本次没有执行反思沉淀。", "Memory module disabled for ablation; no reflective consolidation was applied."),
        )

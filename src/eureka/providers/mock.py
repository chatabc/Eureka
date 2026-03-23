from __future__ import annotations

import json

from ..llm import PromptInput


class MockLLMClient:
    """A deterministic offline client for local framework development."""

    def stream_complete(self, prompt: PromptInput):
        answer = self.complete(prompt)
        chunk_size = 24
        for index in range(0, len(answer), chunk_size):
            yield answer[index:index + chunk_size]

    def complete(self, prompt: PromptInput) -> str:
        lang = (prompt.task.ai_language or "zh-CN").lower()
        zh = lang.startswith("zh")
        instruction = prompt.instruction.lower()
        task_prompt = prompt.task.prompt.strip()

        def t(cn: str, en: str) -> str:
            return cn if zh else en

        if "helping the user reason about a grounded creativity workflow result" in instruction:
            selected = prompt.context.get("selected_candidate") or {}
            plan = selected.get("plan") or {}
            title = plan.get("title") or t("当前方案", "the current concept")
            mechanism = plan.get("core_mechanism") or t("基于证据关系形成创意方向", "build the idea from evidence relationships")
            validation = " | ".join(plan.get("validation_plan") or [])
            return t(
                f"围绕这次结果，你可以这样理解：当前入选方案是“{title}”。它的核心机制是：{mechanism}。如果你继续追问，我可以进一步解释为什么选它、它和其他候选的区别、怎么把它落成 PRD、怎么做验证实验。当前最直接的下一步是：{validation or '先做一个最小验证原型。'}",
                f"Here is the clearest follow-up framing: the selected concept is '{title}'. Its core mechanism is: {mechanism}. If you keep asking, I can explain why it won, how it differs from other candidates, how to turn it into a PRD, or how to validate it. The most direct next step is: {validation or 'build a lightweight validation prototype first.'}"
            )

        if '"objective"' in instruction and '"target_user"' in instruction:
            return json.dumps({
                "objective": task_prompt,
                "target_user": t("最直接受影响的核心使用者", "the most directly affected stakeholder"),
                "constraints": [t("保持以证据为基础。", "Stay grounded in evidence."), t("优先追求有用的新意，而不是抽象的新奇。", "Prefer useful originality over abstract novelty.")],
                "deliverable": t("带有依据的结构化创意方案", "structured creative concepts with rationale"),
                "exploration_mode": "balanced",
                "success_criteria": [t("价值清晰", "clear value"), t("角度有辨识度", "distinct angle"), t("有验证路径", "validation path")],
                "missing_information": [t("更具体的受众细分", "specific audience details"), t("当前替代方案", "current alternatives"), t("执行约束", "execution constraints")],
                "assumptions_to_test": [t("利益相关方更重视实用性", "stakeholders value practicality"), t("现有上下文仍然不完整", "available context is incomplete")],
            }, ensure_ascii=False)

        if 'frame_summary' in instruction:
            return json.dumps({
                "frame_summary": t(f"离线分析：{task_prompt}", f"Offline analysis for: {task_prompt}"),
                "fixation_signals": [t("任务仍然比较宽泛，偏愿景化。", "The task is still broad and aspirational."), t("成功标准还没有完全钉住。", "Success criteria are not fully pinned down.")],
                "missing_perspectives": [t("证据质量", "evidence quality"), t("执行约束", "execution constraints"), t("利益相关方采纳", "stakeholder adoption")],
                "reframing_opportunities": [t("先基于收集到的证据，再做创意扩展。", "Ground ideation in collected evidence before expanding."), t("把信息搜集和创意扩展分开。", "Separate information gathering from creative expansion."), t("把关系映射视为一等创意操作。", "Treat relationship mapping as a first-class creative operation.")],
            }, ensure_ascii=False)

        if '"research_questions"' in instruction:
            return json.dumps({
                "focus_areas": [t("受众", "audience"), t("替代方案", "alternatives"), t("约束", "constraints"), t("信号", "signals")],
                "research_questions": [
                    {"question": t("这个任务背后真正的用户压力或业务需求是什么？", "What concrete user pressure or business need drives this task?"), "rationale": t("把创意锚定在真实需求上。", "Anchor the idea in a real need."), "source_type": "user_context", "priority": "high"},
                    {"question": t("现有方案已经怎么做了，哪里没有做好？", "What existing approaches already serve this need, and where do they fail?"), "rationale": t("让新意和现实对齐。", "Measure novelty against reality."), "source_type": "market_scan", "priority": "high"},
                    {"question": t("哪些约束会让一个听起来不错的想法落不了地？", "Which constraints would block adoption even if the concept is interesting?"), "rationale": t("避免装饰性创意。", "Prevent decorative creativity."), "source_type": "constraint_scan", "priority": "high"}
                ]
            }, ensure_ascii=False)

        if '"documents"' in instruction:
            return json.dumps({"documents": [
                {"id": "doc_1", "title": t("任务简报", "Task Brief"), "source_type": "user_brief", "snippet": task_prompt, "url": "", "reliability": "high", "recency": t("当前", "current")},
                {"id": "doc_2", "title": t("受众需求归纳", "Audience Need Synthesis"), "source_type": "synthesized_research", "snippet": t("有用的方案应该降低用户摩擦，并且容易讲清楚。", "Useful concepts should reduce user friction and be easy to explain."), "url": "", "reliability": "medium", "recency": t("当前", "current")},
                {"id": "doc_3", "title": t("约束扫描", "Constraint Sweep"), "source_type": "synthesized_research", "snippet": t("执行复杂度和价值不清晰是常见失败点。", "Execution complexity and unclear value are common failure points."), "url": "", "reliability": "medium", "recency": t("当前", "current")}
            ]}, ensure_ascii=False)

        if '"evidence_items"' in instruction:
            return json.dumps({"evidence_items": [
                {"id": "ev_1", "summary": task_prompt, "evidence_type": "signal", "source_document_id": "doc_1", "source_title": t("任务简报", "Task Brief"), "confidence": "high", "why_it_matters": t("它定义了需要始终贴近的核心目标。", "Defines the core objective to stay close to.")},
                {"id": "ev_2", "summary": t("有用的方案应该降低用户摩擦，并且容易讲清楚。", "Useful concepts should reduce user friction and be easy to explain."), "evidence_type": "pain_point", "source_document_id": "doc_2", "source_title": t("受众需求归纳", "Audience Need Synthesis"), "confidence": "medium", "why_it_matters": t("这说明什么样的创意更容易被认为是实用的。", "Highlights what makes an idea feel practical.")},
                {"id": "ev_3", "summary": t("执行复杂度和价值不清晰是常见失败点。", "Execution complexity and unclear value are common failure points."), "evidence_type": "constraint", "source_document_id": "doc_3", "source_title": t("约束扫描", "Constraint Sweep"), "confidence": "medium", "why_it_matters": t("它会过滤掉花哨但不可用的想法。", "Filters out decorative but unusable ideas.")}
            ]}, ensure_ascii=False)

        if '"relationship_edges"' in instruction:
            return json.dumps({"relationship_edges": [
                {"id": "rel_1", "source_evidence_id": "ev_1", "target_evidence_id": "ev_2", "relationship_type": "supports", "explanation": t("任务目标需要被转译成用户能直接感知的收益。", "The task objective should be translated into a clearly felt user benefit."), "strength": "high"},
                {"id": "rel_2", "source_evidence_id": "ev_2", "target_evidence_id": "ev_3", "relationship_type": "tension", "explanation": t("方案需要足够简单，才能避免执行阻力。", "The concept should stay simple enough to avoid execution drag."), "strength": "high"}
            ]}, ensure_ascii=False)

        if '"hypotheses"' in instruction:
            return json.dumps({"hypotheses": [
                {"id": "hyp_1", "statement": t("如果方案直接缓解核心用户摩擦，同时简化执行方式，它会显得既更新鲜也更有用。", "If the concept directly resolves the main user friction while simplifying execution, it will feel both fresher and more useful."), "rationale": t("真正强的想法往往来自需求和约束的连接，而不是单纯最大化新奇。", "Strong ideas often come from linking need and constraint, not from maximizing novelty alone."), "evidence_ids": ["ev_1", "ev_2", "ev_3"], "opportunity": t("设计一个容易理解、容易验证的概念。", "Create a concept that is easy to grasp and easy to test."), "validation_plan": t("把这个概念和一个明显的基线方案做对比，并观察用户能否快速解释它的价值。", "Compare the concept against an obvious baseline and ask whether users can explain its value quickly.")}
            ]}, ensure_ascii=False)

        if '"agent_designs"' in instruction:
            return json.dumps({"agent_designs": [
                {"id": "agent_research", "name": t("信息收集 Agent", "Research Agent"), "purpose": t("围绕任务收集来源材料并整理关键信息。", "Collect source material and condense it into grounded evidence."), "inputs": [t("任务 brief", "task brief"), t("研究问题", "research questions")], "outputs": [t("来源材料", "source documents"), t("证据条目", "evidence items")], "why_now": t("没有这一步，后面的创意会失去现实锚点。", "Without this stage, later ideas drift away from reality.")},
                {"id": "agent_mapping", "name": t("关系映射 Agent", "Relationship Mapper"), "purpose": t("把证据之间的支持、冲突和机会关系显式化。", "Make support, tension, and opportunity relationships explicit across the evidence set."), "inputs": [t("证据条目", "evidence items")], "outputs": [t("关系边", "relationship edges"), t("关系假设", "hypotheses")], "why_now": t("这是从信息走向新关系假设的关键步骤。", "This is the step that turns information into new relational hypotheses.")},
                {"id": "agent_creative", "name": t("创意生成 Agent", "Creative Agent"), "purpose": t("基于关系假设与重构方向生成候选方案。", "Generate candidate concepts from the relationship hypotheses and reframings."), "inputs": [t("关系假设", "hypotheses"), t("重构方向", "reframings"), t("类比", "analogies")], "outputs": [t("候选方案", "candidate plans")], "why_now": t("创意阶段应该建立在前面的扎实信息之上。", "Creative generation should be downstream of grounded understanding.")}
            ]}, ensure_ascii=False)

        if '"triggers"' in instruction:
            return json.dumps({"triggers": [
                {"trigger_type": "hidden_system", "prompt_fragment": t("看看任务背后更大的工作流，而不只是表面产物。", "Look for the larger workflow around the task, not just the visible output."), "rationale": t("真正有用的创意常常存在于系统重设计，而不只是表层新意。", "Useful creativity often lives in system redesign, not just surface novelty.")},
                {"trigger_type": "boundary_shift", "prompt_fragment": t("从最终要采纳这个方案的人视角来看任务，而不是从欣赏者视角。", "View the task from the perspective of the stakeholder who has to adopt it, not just admire it."), "rationale": t("让输出保持实用。", "Keeps the output practical.")},
                {"trigger_type": "time_shift", "prompt_fragment": t("问一问：初看惊艳感过去之后，它是否仍然有用？", "Ask what would still feel useful after the first excitement wears off."), "rationale": t("过滤浅层创意。", "Filters shallow ideas.")}
            ]}, ensure_ascii=False)

        if '"reframings"' in instruction:
            return json.dumps({"reframings": [
                {"name": "friction_first", "changed_assumption": t("最好的想法先消除摩擦，再增加表达层面的新意。", "The best idea removes friction before it adds expressive novelty."), "description": t("从最大的实际阻塞点出发，把它变成概念锚点。", "Start from the biggest practical blockage and turn that into the concept anchor.")},
                {"name": "evidence_led", "changed_assumption": t("最强的创意跃迁应来自证据重组，而不是逃离证据。", "The strongest creative leap should come from recombining evidence, not escaping it."), "description": t("用关系图谱找出最有潜力的机会空间。", "Use the relationship graph to identify the most promising opportunity space.")},
                {"name": "testable_story", "changed_assumption": t("只有能被快速解释和快速测试的概念，才算好概念。", "A concept is only good if it can be explained and tested quickly."), "description": t("设计一个既有辨识度、又能用轻量原型验证的想法。", "Design an idea that feels distinctive but can still be validated with a lightweight prototype.")}
            ]}, ensure_ascii=False)

        if '"analogies"' in instruction:
            return json.dumps({"analogies": [
                {"source_domain": t("相邻产品策略", "adjacent product strategy"), "target_domain": t("扎实型创意工作流", "grounded creative workflow"), "shared_structure": [t("用户压力决定优先级。", "User pressure guides prioritization."), t("只有价值清晰时，差异化才有意义。", "Differentiation matters only when value is clear.")], "transfer_hypothesis": t("优先解决最强的压力信号。", "Prioritize the idea that best resolves the strongest pressure signal."), "analogy_type": "near", "operational_mapping": t("用最高优先级证据簇来定义一个清晰的概念承诺。", "Use the top evidence cluster to define one clear concept promise.")},
                {"source_domain": t("编辑工作流", "editorial workflow"), "target_domain": t("扎实型创意工作流", "grounded creative workflow"), "shared_structure": [t("碎片通过策展变得有意义。", "Fragments become meaningful through curation."), t("好的结构会体现在最终叙事中。", "Strong structure is visible in the final narrative.")], "transfer_hypothesis": t("关系映射应决定最终想法叙事中保留哪些内容。", "Relationship mapping should determine what belongs in the final idea story."), "analogy_type": "adjacent", "operational_mapping": t("先把证据和假设排成一个连贯理由链，再做表达打磨。", "Arrange evidence and hypotheses into one coherent concept rationale before polishing.")}
            ]}, ensure_ascii=False)

        if '"title"' in instruction and '"core_mechanism"' in instruction and '"execution_path"' in instruction:
            return json.dumps({
                "title": t("证据驱动概念", "Evidence-Led Concept"),
                "summary": t("一个从最强证据关系中综合出来、既务实又有辨识度的概念。", "A practical but distinctive concept synthesized from the strongest evidence relationship."),
                "target_user": t("最直接受影响的核心使用者", "the most directly affected stakeholder"),
                "problem_statement": task_prompt,
                "core_mechanism": t("把主要用户需求和最强执行约束连接起来，并用一个概念同时解决。", "Connect the primary user need to the strongest execution constraint and resolve both in one concept."),
                "evidence_refs": ["ev_1", "ev_2", "ev_3"],
                "assumptions": [t("用户更在意清晰而不是表面惊艳。", "Users value clarity over spectacle"), t("轻量原型足以快速验证价值。", "A lightweight prototype can test the value quickly")],
                "novel_relationship": t("把用户摩擦缓解和执行复杂度降低连接起来，会形成更可信的创意方向。", "Linking user friction relief with lower execution complexity creates a more credible creative direction."),
                "execution_path": [t("把核心证据张力转译成一句概念陈述。", "Translate the core evidence tension into one concept statement."), t("做出这个概念的最小化表达原型。", "Prototype the minimum expression of that concept."), t("测试利益相关方是否能快速理解并认可它的价值。", "Test whether stakeholders understand and value it quickly.")],
                "risks": [t("证据仍可能缺少市场细节。", "Evidence may still miss market nuance"), t("原型可能过度简化最终体验。", "Prototype could oversimplify the final experience")],
                "validation_plan": [t("把它和一个常规基线方案做快速对比。", "Run a quick comparison against a conventional baseline"), t("检查用户能否用一句话解释价值主张。", "Check whether users can explain the value proposition in one sentence")]
            }, ensure_ascii=False)

        if '"scores"' in instruction and 'task_fit' in instruction:
            candidate = prompt.context.get('candidate')
            candidate_id = getattr(candidate, 'id', 'candidate')
            return json.dumps({"candidate_id": candidate_id, "scores": {"novelty": 3, "usefulness": 5, "coherence": 4, "surprise": 3, "transfer_depth": 3, "false_insight_risk": 1, "task_fit": 5, "evidence_alignment": 5, "feasibility": 4, "differentiation": 4, "clarity": 4, "testability": 5}, "verdict": "keep", "critique": t("离线 grounded 评审更偏好贴近证据、并带有验证路径的方案。", "Offline grounded critique favors concepts that stay close to evidence and include a test path."), "rejection_reasons": []}, ensure_ascii=False)

        if '"breakthrough_move"' in instruction:
            return json.dumps({"task_type": prompt.task.task_type, "breakthrough_move": t("用证据关系来决定创意扩展应该发生在哪里。", "Use evidence relationships to decide where creative expansion should happen."), "trigger_family": "hidden_system", "observed_effect": t("它减少了抽象漂移，让最终方案更容易被解释和证明。", "Reduced abstract drift and made the final concept easier to justify.")}, ensure_ascii=False)

        return json.dumps({"message": t(f"未处理的任务: {task_prompt}", f"Unhandled mock instruction for task: {task_prompt}")}, ensure_ascii=False)

from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import AgentDesign, ClarifiedBrief, EvidenceItem, Hypothesis, Task
from .common import load_prompt
from .json_tools import ensure_list_of_str, ensure_str, extract_json_object


class AgentDesigner:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = load_prompt("agent_designer.txt")

    def run(
        self,
        task: Task,
        brief: ClarifiedBrief,
        evidence_items: list[EvidenceItem],
        hypotheses: list[Hypothesis],
    ) -> list[AgentDesign]:
        response = self.llm.complete(
            PromptInput(
                task=task,
                instruction=self.instruction,
                context={"brief": brief, "evidence_items": evidence_items, "hypotheses": hypotheses},
            )
        )
        try:
            data = extract_json_object(response)
            agents: list[AgentDesign] = []
            for idx, item in enumerate(data.get("agent_designs", []), start=1):
                if not isinstance(item, dict):
                    continue
                agents.append(
                    AgentDesign(
                        id=ensure_str(item.get("id"), f"agent_{idx}"),
                        name=ensure_str(item.get("name"), f"Agent {idx}"),
                        purpose=ensure_str(item.get("purpose"), "Support one stage of the workflow."),
                        inputs=ensure_list_of_str(item.get("inputs")),
                        outputs=ensure_list_of_str(item.get("outputs")),
                        why_now=ensure_str(item.get("why_now"), "Needed to make the workflow traceable and grounded."),
                    )
                )
            if agents:
                return agents[:4]
        except Exception:
            pass
        return self._fallback(task)

    @staticmethod
    def _fallback(task: Task) -> list[AgentDesign]:
        zh = (task.ai_language or "zh-CN").lower().startswith("zh")
        if zh:
            return [
                AgentDesign(
                    id="agent_research",
                    name="信息收集 Agent",
                    purpose="围绕任务收集来源材料并整理关键信息。",
                    inputs=["任务 brief", "研究问题"],
                    outputs=["来源材料", "证据条目"],
                    why_now="没有这一步，后面的创意会失去现实锚点。",
                ),
                AgentDesign(
                    id="agent_mapping",
                    name="关系映射 Agent",
                    purpose="把证据之间的支持、冲突和机会关系显式化。",
                    inputs=["证据条目"],
                    outputs=["关系边", "关系假设"],
                    why_now="这是从信息走向新关系假设的关键步骤。",
                ),
                AgentDesign(
                    id="agent_creative",
                    name="创意生成 Agent",
                    purpose="基于关系假设与重构方向生成候选方案。",
                    inputs=["关系假设", "重构方向", "类比"],
                    outputs=["候选方案"],
                    why_now="创意阶段应该建立在前面的扎实信息之上。",
                ),
            ]
        return [
            AgentDesign(
                id="agent_research",
                name="Research Agent",
                purpose="Collect source material and condense it into grounded evidence.",
                inputs=["task brief", "research questions"],
                outputs=["source documents", "evidence items"],
                why_now="Without this stage, the later ideas drift away from reality.",
            ),
            AgentDesign(
                id="agent_mapping",
                name="Relationship Mapper",
                purpose="Make support, tension, and opportunity relationships explicit across the evidence set.",
                inputs=["evidence items"],
                outputs=["relationship edges", "hypotheses"],
                why_now="This is the step that turns information into new relational hypotheses.",
            ),
            AgentDesign(
                id="agent_creative",
                name="Creative Agent",
                purpose="Generate candidate concepts from the relationship hypotheses and reframings.",
                inputs=["hypotheses", "reframings", "analogies"],
                outputs=["candidate plans"],
                why_now="Creative generation should be downstream of grounded understanding.",
            ),
        ]

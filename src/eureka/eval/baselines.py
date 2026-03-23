from __future__ import annotations

from ..llm import LLMClient, PromptInput
from ..models import Task
from ..modules.json_tools import ensure_list_of_str, ensure_str, extract_json_object


class DirectPromptBaseline:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.instruction = (
            'Return JSON only with this schema: '
            '{"answer": "string", "bullets": ["string"]}. '
            'Give one concise but useful answer to the task without using the Eureka loop.'
        )

    def run(self, task: Task) -> dict:
        response = self.llm.complete(
            PromptInput(task=task, instruction=self.instruction, context={"baseline": "direct_prompt"})
        )
        try:
            data = extract_json_object(response)
            answer = ensure_str(data.get("answer"), "")
            bullets = ensure_list_of_str(data.get("bullets"))
            text = answer
            if bullets:
                bullet_block = "- " + "\n- ".join(bullets)
                text = text + ("\n" + bullet_block if text else bullet_block)
            if text.strip():
                return {
                    "baseline": "direct_prompt",
                    "output_text": text.strip(),
                    "raw_response": response,
                }
        except Exception:
            pass
        return self._fallback(task, response)

    @staticmethod
    def _fallback(task: Task, response: str) -> dict:
        fallback_text = (
            f"Direct response for task: {task.prompt} "
            "Propose a clear, useful direction first, then refine it with evaluation and iteration."
        )
        text = response.strip()
        if text.startswith("{"):
            text = fallback_text
        return {
            "baseline": "direct_prompt",
            "output_text": text or fallback_text,
            "raw_response": response,
        }

from __future__ import annotations

from dataclasses import asdict

from ..engine import EngineConfig, EurekaEngine
from ..llm import LLMClient
from ..models import Task
from .baselines import DirectPromptBaseline
from .metrics import novelty_proxy, score_text
from .tasks import BENCHMARK_TASKS


class BenchmarkRunner:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.direct_baseline = DirectPromptBaseline(llm)
        self.variants = {
            "full_eureka": EngineConfig(use_triggers=True, use_analogies=True, use_memory=True),
            "no_trigger": EngineConfig(use_triggers=False, use_analogies=True, use_memory=True),
            "no_analogy": EngineConfig(use_triggers=True, use_analogies=False, use_memory=True),
            "no_memory": EngineConfig(use_triggers=True, use_analogies=True, use_memory=False),
        }

    def compare_task(self, task: Task) -> dict:
        variant_results = {
            name: self._run_eureka_variant(task, config)
            for name, config in self.variants.items()
        }
        baseline_result = self.direct_baseline.run(task)
        baseline_text = baseline_result["output_text"]

        return {
            "task": asdict(task),
            "variants": variant_results,
            "direct_prompt": {
                "output_text": baseline_text,
                "scores": score_text(baseline_text),
            },
        }

    def compare_suite(self, tasks: list[Task] | None = None) -> dict:
        suite = tasks or BENCHMARK_TASKS
        results = [self.compare_task(task) for task in suite]
        return {
            "task_count": len(results),
            "variant_names": list(self.variants.keys()),
            "task_types": sorted({task.task_type for task in suite}),
            "summary": self._build_summary(results),
            "results": results,
        }

    def _run_eureka_variant(self, task: Task, config: EngineConfig) -> dict:
        engine = EurekaEngine(llm=self.llm, memory_store=None, config=config)
        result = engine.run(task)
        selected = result.selected_candidate
        selected_text = selected.proposal
        return {
            "config": asdict(config),
            "frame_report": asdict(result.frame_report),
            "triggers": [asdict(item) for item in result.triggers],
            "reframings": [asdict(item) for item in result.reframings],
            "critiques": [asdict(item) for item in result.critiques],
            "selected_candidate": asdict(selected),
            "memory_record": asdict(result.memory_record),
            "scores": {
                **score_text(selected_text),
                "novelty_proxy": round(novelty_proxy(selected), 4),
            },
        }

    def _build_summary(self, results: list[dict]) -> dict:
        summary = {
            "direct_prompt": self._average_scores([item["direct_prompt"]["scores"] for item in results]),
            "variants": {},
        }
        for variant_name in self.variants:
            variant_scores = [item["variants"][variant_name]["scores"] for item in results]
            averages = self._average_scores(variant_scores)
            averages["usefulness_delta_vs_direct"] = round(
                averages.get("usefulness", 0.0) - summary["direct_prompt"].get("usefulness", 0.0),
                4,
            )
            summary["variants"][variant_name] = averages
        return summary

    @staticmethod
    def _average_scores(score_rows: list[dict]) -> dict:
        if not score_rows:
            return {}
        keys = sorted({key for row in score_rows for key in row.keys()})
        averages = {}
        for key in keys:
            values = [float(row[key]) for row in score_rows if key in row]
            if values:
                averages[key] = round(sum(values) / len(values), 4)
        return averages

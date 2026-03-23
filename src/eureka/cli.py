from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .app_server import serve_app
from .engine import EurekaEngine
from .eval.reporting import build_report_payload, write_html_viewer, write_json_report, write_markdown_report
from .eval.runner import BenchmarkRunner
from .memory.store import JsonMemoryStore
from .models import Task
from .providers.dashscope import DashScopeClient
from .providers.mock import MockLLMClient
from .report_server import serve_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Eureka creativity loop.")
    parser.add_argument("prompt", nargs="?", help="Task prompt to run through the framework.")
    parser.add_argument("--context", default=None, help="Optional context string.")
    parser.add_argument("--task-type", default="general", help="Task type label.")
    parser.add_argument("--ai-language", default="zh-CN", help="Preferred AI output language, for example zh-CN or en.")
    parser.add_argument(
        "--memory-path",
        default=".eureka-memory.json",
        help="Path to the JSON memory store.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print the JSON result.",
    )
    parser.add_argument(
        "--provider",
        choices=("mock", "dashscope"),
        default="mock",
        help="LLM backend to use.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model name for the selected provider.",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Optional provider base URL override.",
    )
    parser.add_argument(
        "--proxy",
        default=None,
        help="Optional proxy URL for provider requests, or use auto to probe common local proxies.",
    )
    parser.add_argument(
        "--diagnose-dashscope",
        action="store_true",
        help="Run DashScope connectivity diagnostics and exit.",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run the benchmark suite instead of a single task.",
    )
    parser.add_argument(
        "--report-dir",
        default=None,
        help="Optional directory to write benchmark JSON and Markdown reports.",
    )
    parser.add_argument(
        "--serve-report",
        action="store_true",
        help="Serve the report directory over a local HTTP port.",
    )
    parser.add_argument(
        "--serve-app",
        action="store_true",
        help="Launch the interactive workflow studio.",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host for the local report server or app server.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for the local report server or app server.",
    )
    return parser


def load_local_env(env_path: str | Path = ".env") -> None:
    path = Path(env_path)
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = value


def build_llm_client(args: argparse.Namespace):
    if args.provider == "mock":
        return MockLLMClient()

    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise SystemExit(
            "DASHSCOPE_API_KEY is not set. Set it in .env or export it before rerunning with --provider dashscope."
        )

    return DashScopeClient(
        api_key=api_key,
        model=args.model or "qwen3.5-flash",
        base_url=args.base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1",
        proxy=args.proxy,
    )


def main() -> None:
    load_local_env()
    parser = build_parser()
    args = parser.parse_args()
    if args.serve_report and not args.benchmark and not args.prompt:
        serve_reports(args.report_dir or "reports", host=args.host, port=args.port)
        return

    llm = build_llm_client(args)
    if args.serve_app:
        serve_app(llm=llm, memory_path=args.memory_path, host=args.host, port=args.port)
        return
    if args.diagnose_dashscope:
        if args.provider != "dashscope":
            parser.error("--diagnose-dashscope requires --provider dashscope")
        print(json.dumps(llm.diagnose(), ensure_ascii=False, indent=2))
        return
    provider_name = args.provider
    model_name = args.model or ("qwen3.5-flash" if args.provider == "dashscope" else "mock")
    if args.benchmark:
        runner = BenchmarkRunner(llm=llm)
        result = runner.compare_suite()
        if args.report_dir:
            payload = build_report_payload(result, provider=provider_name, model=model_name)
            report_dir = Path(args.report_dir)
            json_path = write_json_report(payload, report_dir / "benchmark_report.json")
            md_path = write_markdown_report(payload, report_dir / "benchmark_report.md")
            html_path = write_html_viewer(payload, report_dir / "benchmark_report.html")
            result = {
                **payload,
                "report_files": {
                    "json": str(json_path),
                    "markdown": str(md_path),
                    "html": str(html_path),
                },
            }
            if args.serve_report:
                if args.pretty:
                    print(json.dumps(result, ensure_ascii=False, indent=2))
                else:
                    print(json.dumps(result, ensure_ascii=False))
                serve_reports(report_dir, host=args.host, port=args.port)
                return
        else:
            result = build_report_payload(result, provider=provider_name, model=model_name)
    else:
        if not args.prompt:
            parser.error("a prompt is required unless --benchmark, --serve-report, or --serve-app is used")
        engine = EurekaEngine(
            llm=llm,
            memory_store=JsonMemoryStore(Path(args.memory_path)),
        )
        result = engine.run_dict(
            Task(
                prompt=args.prompt,
                context=args.context,
                task_type=args.task_type,
                ai_language=args.ai_language,
            )
        )
    if args.pretty:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

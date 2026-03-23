# Eureka

Eureka is an open-source creative workflow engine for grounded ideation.

Instead of jumping straight from prompt to final idea, Eureka makes the full chain visible:

- brief clarification
- research planning
- information collection
- evidence extraction
- relationship mapping
- hypothesis generation
- agent design
- creative generation
- grounded critique
- final selection
- reflective memory

It also ships with a local web app that streams the workflow like a conversation, visualizes each stage, and supports follow-up questions after the run completes.

## Why this project exists

A lot of AI ideation tools generate ideas that feel surprising but unusable. Eureka takes a different stance:

- creativity should still pursue usefulness
- external information collection matters
- evidence relationships should be explicit
- novel ideas should come from grounded recombination, not abstract drift
- the user should be able to see how the system reached a concept

## What you can do today

- Run the workflow from the CLI
- Launch a local web app with step-by-step streaming visualization
- Switch page language and AI output language independently
- Use a mock provider for offline development
- Use DashScope for live model calls
- Ask follow-up questions about the selected concept after a run

## Quick Start

### 1. Install

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -e .
```

### 2. Configure a provider

Copy `.env.example` to `.env` and fill in your real key if you want live model calls:

```bash
copy .env.example .env
```

Required for DashScope:

```env
DASHSCOPE_API_KEY=your_dashscope_api_key_here
```

### 3. Run from the CLI

Mock mode:

```bash
eureka "Design a transparent creativity workflow for product teams" --provider mock --ai-language en --pretty
```

Live mode:

```bash
eureka "Design a more transparent creative workflow for product teams" --provider dashscope --ai-language zh-CN --pretty
```

### 4. Launch the streaming web app

Mock mode:

```bash
python run_eureka.py --serve-app --provider mock --host 127.0.0.1 --port 8010
```

Live mode:

```bash
python run_eureka.py --serve-app --provider dashscope --host 127.0.0.1 --port 8010
```

Then open `http://127.0.0.1:8010`.

## Screenshots

### Main workspace

The app supports independent page-language and AI-output-language switching, while keeping the workflow transparent and step-based.

![Eureka workspace in Chinese](docs/images/1.png)

![Eureka workspace in English](docs/images/2.png)

### Follow-up chat

After the workflow completes, you can continue asking about the selected concept, for example why it won or how to turn it into a PRD.

![Eureka follow-up chat](docs/images/image.png)

## Workflow Architecture

The core engine lives in [src/eureka/engine.py](src/eureka/engine.py). The current workflow is organized into these modules:

1. `FrameAnalyzer`
2. `BriefClarifier`
3. `ResearchPlanner`
4. `SourceCollector`
5. `EvidenceExtractor`
6. `RelationshipMapper`
7. `HypothesisGenerator`
8. `AgentDesigner`
9. `AweTrigger`
10. `DivergenceLab`
11. `AnalogyBridge`
12. `CandidateSynthesizer`
13. `CreativeCritic`
14. `ReflectiveMemory`

## Repository Structure

```text
src/eureka/
  app_server.py        # local streaming web app server
  cli.py               # CLI entrypoint
  engine.py            # workflow orchestration
  models.py            # workflow data model
  modules/             # step modules
  prompts/             # prompt templates
  providers/           # LLM providers
  web/app.html         # browser UI

docs/
  framework-spec.md
  bibliography.md
  creative-pipeline-revision.zh-CN.md
  next-phase-plan.zh-CN.md
```

## Current Status

This is an actively evolving research-and-product prototype.

What is already in place:

- grounded ideation pipeline
- bilingual UI and AI output controls
- streaming workflow narration
- follow-up chat after generation
- benchmark and report utilities

What is still rough:

- live provider coverage is limited
- external source collection is still scaffolded and can be deepened further
- graph visualization can be richer
- prompt and scoring quality still need iteration

## Development

Compile-check the project:

```bash
python -m compileall src run_eureka.py
```

Run the benchmark suite:

```bash
python run_eureka.py --benchmark --provider mock --report-dir reports --pretty
```

## Open Source Notes

- `.env` is ignored
- generated reports are ignored
- local memory files are ignored
- temporary development artifacts are ignored

If you clone this repo and want live calls, create your own `.env` from `.env.example`.

## License

MIT. See [LICENSE](LICENSE).

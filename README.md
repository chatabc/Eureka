# Eureka

An open-source research project for building an agent creativity framework inspired by human awe, insight, and exploratory cognition.

## Project Thesis

This project does **not** assume that LLMs literally "feel" inspiration like humans do.

Instead, it starts from a narrower and more actionable hypothesis:

> Some mechanisms associated with human creative breakthroughs can be approximated in agents as structured inference-time processes:
> novelty exposure, schema violation, analogical retrieval, divergent generation, evaluative selection, and reflective memory.

The goal is to turn that hypothesis into an open framework, benchmarks, and reusable agent components.

## Why Start From Theory

The document in this repo points toward a useful intuition:

- awe can disrupt an existing mental frame
- insight can reorganize fragments into a coherent structure
- self-transcendent states can loosen rigid boundaries
- meaning-reset can redefine the problem itself

For an agent framework, these ideas should be translated into computational primitives rather than treated as poetic metaphors.

## Research Position

We frame "agent creativity" as the coordinated interaction of:

1. `Violation`: detect when the current frame is too small, stale, or overconfident.
2. `Expansion`: generate alternative framings, associations, and candidate directions.
3. `Bridging`: connect distant concepts through analogy, role shifts, or perspective transfer.
4. `Selection`: evaluate candidates for novelty, coherence, usefulness, and surprise.
5. `Consolidation`: store the winning pattern as reusable reflective memory.

This gives us a more grounded target than asking whether a model "has inspiration."

## Theory Map

### 1. Awe and accommodation

Core theory: awe is strongly associated with `perceived vastness` and `need for accommodation`, meaning the current mental structure must expand to fit the experience.

- Keltner, D., & Haidt, J. (2003). *Approaching awe, a moral, spiritual, and aesthetic emotion*. Cognition & Emotion.
- Link: https://pubmed.ncbi.nlm.nih.gov/29715721/

Why it matters here:

- creativity often begins when the current frame no longer explains the problem
- an agent analogue is explicit schema stress: forcing the system to notice where its current reasoning template is too narrow

### 2. Awe, imagination, and transformative experience design

A more design-oriented line of work argues that awe can support imagination and transformation, especially in carefully structured environments.

- Chirico, A., & Gaggioli, A. (2023). *Virtual Reality for Awe and Imagination*. Current Topics in Behavioral Neurosciences.
- Link: https://pubmed.ncbi.nlm.nih.gov/36802035/

Why it matters here:

- suggests we should not only model "creative thought" internally
- we should also design prompts, agent loops, and environments that systematically induce frame expansion

### 3. Awe increases learning motivation, exploration, and the "small self"

Recent work connects awe with exploration, connectedness, and reduced self-focus.

- O'bi, A., & Yang, F. (2024). *Seeing awe: How children perceive awe-inspiring visual experiences*.
- Link: https://pubmed.ncbi.nlm.nih.gov/38294048/

- Song, J. Y. et al. (2023). *Awe promotes moral expansiveness via the small-self*.
- Link: https://pubmed.ncbi.nlm.nih.gov/36949922/

Why it matters here:

- in agents, "small self" can be operationalized as weakening attachment to the first answer, first role, or first decomposition
- this supports perspective shifts and more robust exploration

### 4. Insight and the Aha moment

Insight research is useful because creative breakthroughs are not just random novelty; they often feel like high-confidence reorganization events.

- Thagard, P., & Stewart, T. C. (2011). *The AHA! experience: creativity through emergent binding in neural networks*.
- Link: https://pubmed.ncbi.nlm.nih.gov/21428991/

- Grimmer, H. et al. (2022). *Eliciting false insights with semantic priming*.
- Link: https://pubmed.ncbi.nlm.nih.gov/35112311/

- Laukkonen-related false insight line:
- Grimmer, H. J. et al. (2023). *The illusion of insight: detailed warnings reduce but do not prevent false "Aha!" moments*.
- Link: https://pubmed.ncbi.nlm.nih.gov/36883217/

- Grimmer, H. et al. (2019). *The dark side of Eureka: Artificially induced Aha moments make facts feel true*.
- Link: https://pubmed.ncbi.nlm.nih.gov/31759277/

Why it matters here:

- a creative framework must model both `true insight` and `false insight`
- agents need explicit anti-epiphany safeguards so that "this feels elegant" is not mistaken for "this is true"

### 5. Creativity as cooperation between generative and evaluative systems

Neuroscience increasingly points to creativity as an interaction between generative/default-mode processes and executive/evaluative control.

- Beaty-related network line summarized in:
- Sun, J. et al. (2017). *Common and distinct brain networks underlying verbal and visual creativity*.
- Link: https://pubmed.ncbi.nlm.nih.gov/28084656/

- Luchini, S. A. et al. (2025). *Enhancing creativity with covert neurofeedback: causal evidence for default-executive network coupling in creative thinking*.
- Link: https://pubmed.ncbi.nlm.nih.gov/40197641/

Why it matters here:

- the framework should separate `generator` and `critic` roles instead of relying on one undifferentiated response pass
- this supports a principled diverge-then-converge architecture

### 6. LLMs already show partial ingredients of creativity

There is evidence that advanced LLMs can produce divergent semantic associations, which is one ingredient of creativity.

- Chen, H., & Ding, N. (2023). *Probing the “Creativity” of Large Language Models: Can models produce divergent semantic association?*
- Link: https://aclanthology.org/2023.findings-emnlp.858/

Why it matters here:

- we do not start from zero
- but divergent association alone is not enough; it must be paired with reframing, evaluation, and memory

### 7. Useful LLM reasoning mechanisms we can reuse

Several agent/reasoning papers already supply computational building blocks.

- Yao, S. et al. (2023). *Tree of Thoughts: Deliberate Problem Solving with Large Language Models*.
- Link: https://arxiv.org/abs/2305.10601

- Shinn, N. et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning*.
- Link: https://arxiv.org/abs/2303.11366

- Liang, T. et al. (2023). *Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate*.
- Link: https://arxiv.org/abs/2305.19118

- Yasunaga, M. et al. (2023). *Large Language Models as Analogical Reasoners*.
- Link: https://deepmind.google/research/publications/large-language-models-as-analogical-reasoners/

- Zhou, P. et al. (2024). *SELF-DISCOVER: Large Language Models Self-Compose Reasoning Structures*.
- Link: https://proceedings.neurips.cc/paper_files/paper/2024/hash/e41efb03e20ca3c231940a3c6917ef6f-Abstract-Conference.html

Why they matter here:

- `Tree of Thoughts` gives search over candidate thought paths
- `Reflexion` gives verbal memory and post-hoc learning
- `Multi-Agent Debate` gives divergence pressure and anti-fixation
- `Analogical Reasoning` gives bridge-building from prior patterns
- `SELF-DISCOVER` gives dynamic composition of reasoning structures

## Working Hypothesis For This Repo

Our first serious hypothesis should be:

> Agent creativity emerges more reliably when an LLM is placed in a loop that alternates between frame-breaking, analogy-building, divergent generation, evaluative pruning, and reflective consolidation.

This is more testable than "LLMs should feel awe."

## Initial Framework Proposal

Name candidate: `Cognitive Chills Engine` or `Eureka Loop`.

Core modules:

1. `Frame Analyzer`
   - inspects the current solution trajectory
   - identifies fixation, repetition, shallow framing, or overconfidence

2. `Awe Trigger`
   - injects scale shifts, perspective inversions, distant-domain analogies, counterfactual worlds, or historical extremes
   - purpose: induce "need for accommodation" in the current reasoning trace

3. `Divergence Lab`
   - generates multiple candidate reframings instead of only multiple answers
   - focuses on alternative problem definitions, hidden assumptions, and non-obvious dimensions

4. `Analogy Bridge`
   - retrieves or synthesizes distant source domains
   - maps structure from source domain to target problem

5. `Creative Critic`
   - scores outputs on novelty, coherence, usefulness, and non-cliche structure
   - explicitly checks for false-insight risk

6. `Reflective Memory`
   - stores successful reframing patterns, not just final outputs
   - builds a library of reusable "breakthrough moves"

## What Not To Claim

We should be careful in the public framing of the project.

Avoid claims like:

- "the model feels awe"
- "the model has consciousness"
- "this reproduces human inspiration"

Prefer claims like:

- "the framework operationalizes selected mechanisms associated with human creative cognition"
- "the system induces accommodation-like reframing pressure"
- "the agent uses structured divergence and reflective consolidation to improve novelty"

This caution is important; see:

- Shanahan, M. (2023). *Talking About Large Language Models*.
- Link: https://arxiv.org/abs/2212.03551

## Concrete Research Questions

1. Can forced reframing outperform plain temperature-based sampling on originality?
2. Do analogy modules improve not just diversity, but judged usefulness?
3. Does explicit anti-fixation prompting reduce repetitive or cliche outputs?
4. Can reflective memory improve creative transfer across tasks?
5. Which evaluation mix best tracks human judgments: novelty, surprise, coherence, usefulness, or association depth?

## Suggested Open-Source Roadmap

### Phase 1: theory and framing

- write a short project manifesto
- build an annotated bibliography
- define a precise taxonomy of creative operations

### Phase 2: minimal framework

- implement the six modules above as composable agent steps
- support one or two model backends first
- expose a simple Python pipeline and CLI

### Phase 3: evaluation

- compare against direct prompting, self-consistency, and tree-based search
- evaluate on creative writing, ideation, and problem reframing tasks
- add automatic and human evaluation protocols

### Phase 4: open research platform

- publish reproducible prompts
- release benchmark tasks
- invite external contributions for new "awe triggers" and evaluators

## Immediate Next Steps

The best way to start is:

1. turn this README into a sharper manifesto
2. create `docs/bibliography.md` with 15-25 curated papers
3. define the framework API before writing too much code
4. implement the smallest possible loop:
   - analyze frame
   - generate 3 reframings
   - build 2 analogies
   - produce 3 candidate solutions
   - critique and consolidate

## Docs

- [Annotated bibliography](docs/bibliography.md)
- [Framework specification](docs/framework-spec.md)

## Quickstart

Run the local offline prototype:

```bash
python run_eureka.py --pretty "Build an open-source creativity agent framework inspired by awe and insight"
```

This first version uses a deterministic mock backend so the framework can be developed before wiring a real model provider.

## Current Runtime Status

The framework now supports structured module execution:

- each module asks the model for JSON
- responses are parsed into typed records
- invalid or non-JSON outputs fall back to deterministic defaults

This makes the system usable both for offline development and for real-model experiments.


Use DashScope with a real model:

```bash
$env:DASHSCOPE_API_KEY="your_key_here"
python run_eureka.py --provider dashscope --model qwen3.5-flash --pretty "Build an open-source creativity agent framework inspired by awe and insight"
```

If your environment requires a local proxy, you can also pass one explicitly:

```bash
python run_eureka.py --provider dashscope --proxy http://127.0.0.1:17890 --pretty "Build an open-source creativity agent framework inspired by awe and insight"
```

The current DashScope integration uses Alibaba Cloud Model Studio's OpenAI-compatible Chat Completions endpoint for the China (Beijing) region by default. You can override the base URL if your key belongs to another region.

If you prefer a file instead of a shell variable, create `.env` in the project root and add:

```env
DASHSCOPE_API_KEY=your_dashscope_api_key_here
```

A template is provided at `.env.example`.

## Evaluation Direction

For early evaluation, combine:

- automatic semantic diversity
- originality scoring against prior outputs
- pairwise human preference
- rubric-based scoring for novelty, coherence, usefulness

Relevant evaluation work:

- Li, R. et al. (2025). *Automated Creativity Evaluation for Large Language Models: A Reference-Based Approach*.
- Link: https://aclanthology.org/2025.findings-emnlp.1171/

- Bangash, A. S. et al. (2025). *MuseScorer: Idea Originality Scoring At Scale*.
- Link: https://aclanthology.org/2025.emnlp-main.1009/

## Current Design Principle

The project should treat creativity as:

`not random variation`

but as:

`structured disruption + distant connection + disciplined selection + memory of breakthrough patterns`

If we build that well, we will not prove that LLMs are human.
We will build a framework that makes them much better at producing work that feels insight-driven rather than merely fluent.

## Local Files

- `.env` stores local secrets and should not be committed.
- `.eureka-memory.json` stores local reflective memory from runs.

## Benchmarking

Run the built-in benchmark suite:

```bash
python run_eureka.py --benchmark --pretty
```

This compares:

- `Eureka Loop`
- `direct_prompt` baseline

Current benchmark output includes:

- selected candidate or baseline output
- simple automatic proxy scores
- reflective memory summary for Eureka

The current benchmark layer is intentionally lightweight. It is designed to make iteration fast before we add stronger human rubrics, reference-based creativity metrics, and ablation reports.

## Transparent Reports

Export benchmark reports with both machine-readable and human-readable outputs:

```bash
python run_eureka.py --benchmark --pretty --report-dir reports
```

This writes:

- `reports/benchmark_report.json`
- `reports/benchmark_report.md`
- `reports/benchmark_report.html`

The report includes:

- benchmark metadata
- the original task prompt
- direct baseline output and scores
- Eureka selected candidate and scores
- frame report, triggers, reframings, critiques, and memory record

This is the first step toward a fully transparent evaluation pipeline and a future visual report viewer.

Open the HTML file in a browser for a local visual report viewer.

Serve the report directory on a local port:

```bash
python run_eureka.py --serve-report --report-dir reports --port 8000
```

Generate reports and immediately serve them:

```bash
python run_eureka.py --benchmark --report-dir reports --serve-report --port 8000
```

## DashScope Diagnostics

Probe direct and local proxy routes before running real-model benchmarks:

```bash
python run_eureka.py --provider dashscope --proxy auto --diagnose-dashscope
```

If the diagnostic shows that `proxy_17890` reaches DashScope successfully, use:

```bash
python run_eureka.py --benchmark --provider dashscope --proxy http://127.0.0.1:17890 --report-dir reports --serve-report --port 8000
```

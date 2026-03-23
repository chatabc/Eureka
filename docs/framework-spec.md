# Framework Specification

This document turns the research direction into a buildable agent framework.

Working name: `Eureka Loop`

## Scope

`Eureka Loop` is an inference-time creativity framework for LLM agents.

It aims to improve:

- problem reframing
- ideation originality
- cross-domain transfer
- non-cliche solution discovery

It does **not** aim to prove consciousness or emotion in language models.

## Design Goal

Given a task, the framework should help an agent:

1. notice fixation or shallow framing
2. generate alternative ways to define the problem
3. connect distant domains through analogy
4. produce multiple candidate solutions
5. score them for novelty, usefulness, and coherence
6. preserve successful breakthrough patterns in memory

## Core Concepts

### Frame

The agent's current interpretation of:

- what the problem is
- what constraints matter
- what success looks like
- which solution families are considered plausible

### Breakthrough Move

A reusable transformation that improves creative search.

Examples:

- scale shift
- role inversion
- medium transfer
- historical reframing
- counterfactual constraint
- biological analogy
- physical-systems analogy

### False Insight Risk

The risk that a candidate feels elegant, compressed, or exciting while being:

- incorrect
- shallow
- derivative
- misaligned with the task

## System Architecture

The first version should contain six modules.

### 1. Frame Analyzer

Purpose:

- detect whether the agent is stuck in a narrow framing

Inputs:

- task
- current working notes
- prior candidate ideas

Outputs:

- frame summary
- fixation signals
- missing perspectives
- reframing opportunities

Example output:

```json
{
  "frame_summary": "Treating the problem as UI generation only.",
  "fixation_signals": [
    "Repeated emphasis on visual novelty",
    "No evaluation plan",
    "No systems-level framing"
  ],
  "missing_perspectives": [
    "behavioral science",
    "benchmark design",
    "developer ergonomics"
  ],
  "reframing_opportunities": [
    "Treat as a research platform instead of a product",
    "Treat as evaluation infrastructure instead of generation only"
  ]
}
```

### 2. Awe Trigger

Purpose:

- create accommodation pressure by perturbing the current frame

Trigger families:

- `scale_shift`: zoom from micro to macro or macro to micro
- `time_shift`: past, future, evolutionary, civilizational perspective
- `boundary_shift`: swap stakeholder, role, or domain
- `extreme_case`: strongest failure mode or strongest ideal case
- `hidden_system`: expose larger system the task sits inside

Outputs:

- a small set of structured perturbations

Example:

```json
{
  "trigger_type": "boundary_shift",
  "prompt_fragment": "Reframe the task as if the primary user were a scientist trying to falsify your idea, not a builder trying to ship it."
}
```

### 3. Divergence Lab

Purpose:

- generate multiple candidate framings and directions

Requirements:

- produce alternative problem definitions, not just alternative answers
- avoid trivial paraphrases
- explicitly mark assumptions being changed

Output schema:

```json
{
  "reframings": [
    {
      "name": "benchmark-first",
      "changed_assumption": "The key asset is evaluation, not prompting.",
      "description": "Position the project as infrastructure for measuring creative search."
    }
  ]
}
```

### 4. Analogy Bridge

Purpose:

- retrieve or synthesize distant source domains
- transfer structure from source to target

Source domain examples:

- evolution
- jazz improvisation
- scientific discovery
- architecture
- ant colonies
- film editing

Output schema:

```json
{
  "source_domain": "film editing",
  "target_domain": "agent creativity framework",
  "shared_structure": [
    "raw generation creates excess material",
    "selection defines quality",
    "sequence changes meaning"
  ],
  "transfer_hypothesis": "Creativity quality depends less on first-pass generation and more on selective arrangement and recombination."
}
```

### 5. Creative Critic

Purpose:

- score candidates on multiple axes
- reject polished but empty ideas

Scoring axes:

- novelty
- usefulness
- coherence
- surprise
- transfer depth
- false-insight risk

Output schema:

```json
{
  "candidate_id": "idea_3",
  "scores": {
    "novelty": 4,
    "usefulness": 5,
    "coherence": 4,
    "surprise": 4,
    "transfer_depth": 3,
    "false_insight_risk": 2
  },
  "verdict": "keep",
  "critique": "Useful and distinct, but analogy remains surface-level."
}
```

### 6. Reflective Memory

Purpose:

- store patterns that helped produce strong ideas

What to store:

- successful trigger types
- high-performing reframing templates
- analogy patterns that transfer well
- recurring failure modes

Example memory record:

```json
{
  "task_type": "research framing",
  "breakthrough_move": "treat the project as evaluation infrastructure first",
  "trigger_family": "hidden_system",
  "observed_effect": "increased originality and clarified roadmap"
}
```

## Minimal Loop

Version `v0` should run a simple sequential pipeline:

1. analyze the initial frame
2. generate 3 perturbation triggers
3. produce 3 reframings
4. generate 2 analogies for each reframing
5. produce 1 candidate plan per reframing
6. critique all candidates
7. keep the best one and save a memory summary

## API Draft

The first implementation should be simple Python, with clean dataclasses or pydantic models.

### Suggested package structure

```text
src/eureka/
  __init__.py
  models.py
  engine.py
  prompts/
    frame_analyzer.txt
    awe_trigger.txt
    divergence_lab.txt
    analogy_bridge.txt
    creative_critic.txt
    reflective_memory.txt
  modules/
    frame_analyzer.py
    awe_trigger.py
    divergence_lab.py
    analogy_bridge.py
    creative_critic.py
    reflective_memory.py
  eval/
    metrics.py
    rubric.py
    tasks.py
  memory/
    store.py
  cli.py
```

### Core models

```python
from dataclasses import dataclass, field

@dataclass
class Task:
    prompt: str
    context: str | None = None
    task_type: str = "general"

@dataclass
class Reframing:
    name: str
    changed_assumption: str
    description: str

@dataclass
class Analogy:
    source_domain: str
    shared_structure: list[str]
    transfer_hypothesis: str

@dataclass
class Candidate:
    id: str
    framing: Reframing
    analogies: list[Analogy] = field(default_factory=list)
    proposal: str = ""

@dataclass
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
```

### Engine interface

```python
class EurekaEngine:
    def run(self, task: Task) -> dict:
        ...
```

Expected return:

```json
{
  "frame_report": {},
  "triggers": [],
  "reframings": [],
  "analogies": [],
  "candidates": [],
  "critiques": [],
  "selected_candidate": {},
  "memory_record": {}
}
```

## Prompting Strategy

The framework should avoid one giant all-in-one prompt.

Use small prompts per module because that makes it easier to:

- swap models
- debug failure modes
- run ablations
- compare module variants

## Baselines

Every experiment should compare against:

1. direct single-shot prompting
2. high-temperature single-shot prompting
3. chain-of-thought or equivalent reasoning baseline
4. tree-search baseline if feasible

Otherwise we will not know whether the framework is actually adding value.

## Evaluation Plan

### Task families

Use at least three task families:

1. `Ideation`
   - product ideas
   - alternate uses
   - speculative concepts

2. `Reframing`
   - redefine the real problem
   - uncover hidden assumptions
   - propose non-obvious research directions

3. `Creative construction`
   - story premises
   - narrative arcs
   - concept notes

### Metrics

Use a mixed evaluation stack:

- semantic diversity
- pairwise human preference
- rubric scoring
- originality estimators such as MuseScorer-like logic where possible
- task-specific usefulness measures

### Human rubric

Each candidate can be scored 1-5 on:

- novelty
- usefulness
- coherence
- non-cliche quality
- quality of reframing

## Failure Modes To Expect

The first version will probably fail in predictable ways:

1. fake novelty
   - strange but not useful

2. surface analogy
   - naming a distant domain without transferring real structure

3. verbose reframing
   - many words, little conceptual movement

4. critic collapse
   - the critic rewards polished language over actual originality

5. memory pollution
   - the system stores shallow patterns and then amplifies them

## Safety And Honesty Rules

The framework should explicitly avoid:

- anthropomorphic claims about feeling awe
- overstating originality without comparison
- letting style substitute for substance
- treating self-reported "insight" text as evidence of correctness

## Build Order

This is the recommended implementation order.

### Milestone 1

- create package skeleton
- implement data models
- stub all six modules
- wire the sequential engine

### Milestone 2

- add prompt templates
- implement one provider backend
- add JSON parsing and validation

### Milestone 3

- add local file memory store
- add rubric scorer
- add baseline runners

### Milestone 4

- add benchmark tasks
- run first ablation:
  - no trigger
  - no analogy
  - no memory
- write first results note

## Definition Of Done For v0

We should call `v0` successful if:

1. the package can run end-to-end from CLI
2. module outputs are structured and inspectable
3. the system clearly outperforms direct prompting on at least one creative task family
4. failure cases are logged, not hidden

# Annotated Bibliography

This document is the reading map for `Eureka`.

It is intentionally practical: each paper is included because it can change how we design the framework, the experiments, or the evaluation.

## How To Use This List

Read in this order:

1. `Awe / accommodation` to define the project's conceptual anchor.
2. `Insight / false insight` to understand what a "breakthrough" is and where it can go wrong.
3. `Creativity mechanisms` to separate generation from evaluation.
4. `LLM creativity and reasoning` to identify reusable computational building blocks.
5. `Evaluation` to avoid shipping a framework that only feels creative.

## A. Awe, Accommodation, and Frame Expansion

### 1. Keltner, D., & Haidt, J. (2003)
*Approaching awe, a moral, spiritual, and aesthetic emotion.*

- Link: https://pubmed.ncbi.nlm.nih.gov/29715721/
- Why it matters: this is the conceptual starting point for the repo.
- Core takeaway: awe is strongly associated with `perceived vastness` and `need for accommodation`.
- Project implication: our agent should have explicit mechanisms for detecting when the current reasoning frame is too small and must expand.

### 2. Chirico, A., & Gaggioli, A. (2023)
*Virtual Reality for Awe and Imagination.*

- Link: https://pubmed.ncbi.nlm.nih.gov/36802035/
- Why it matters: connects awe to imagination and transformative experience design.
- Core takeaway: awe is not just a passive feeling; environments can be structured to induce transformation and possibility thinking.
- Project implication: prompt design, role design, and agent loop design should be treated as "creative-state induction" mechanisms.

### 3. Bai, Y. et al. (2017)
*Awe, the diminished self, and collective engagement: Universals and cultural variations in the small self.*

- Link: https://pubmed.ncbi.nlm.nih.gov/28481617/
- Why it matters: gives a more precise handle on the `small self`.
- Core takeaway: awe reduces egocentric focus and promotes collective orientation.
- Project implication: a creativity agent should weaken attachment to the first answer, the first role, and the first decomposition.

### 4. Song, J. Y. et al. (2023)
*Awe promotes moral expansiveness via the small-self.*

- Link: https://pubmed.ncbi.nlm.nih.gov/36949922/
- Why it matters: shows that awe expands the scope of what is considered relevant or worthy of concern.
- Core takeaway: awe shifts boundaries outward through the small-self pathway.
- Project implication: we can operationalize this as wider search scope, broader context windows, and explicit "what are we ignoring?" moves.

### 5. Edwards, M. E. et al. (2025)
*Small but Still Significant: Awe and the Self.*

- Link: https://pubmed.ncbi.nlm.nih.gov/40814281/
- Why it matters: useful corrective to simplistic "small self = insignificance" interpretations.
- Core takeaway: awe can shrink subjective self-size without inducing insignificance.
- Project implication: in agent design, boundary-softening should not mean loss of agency; we want less fixation, not less commitment.

## B. Insight, Aha, and False Breakthroughs

### 6. Thagard, P., & Stewart, T. C. (2011)
*The AHA! experience: creativity through emergent binding in neural networks.*

- Link: https://pubmed.ncbi.nlm.nih.gov/21428991/
- Why it matters: gives a computational account of creative reorganization rather than treating insight as mystical.
- Core takeaway: creative breakthroughs can arise from new combinations of representations that become both novel and useful.
- Project implication: our framework should support representational recombination, not just longer chain-of-thought.

### 7. Grimmer, H. et al. (2019)
*The dark side of Eureka: Artificially induced Aha moments make facts feel true.*

- Link: https://pubmed.ncbi.nlm.nih.gov/31759277/
- Why it matters: one of the most important cautionary papers for this repo.
- Core takeaway: the phenomenology of insight can increase the felt truth of incorrect content.
- Project implication: any "creative critic" module must explicitly check for false insight risk.

### 8. Grimmer, H. J. et al. (2023)
*The illusion of insight: detailed warnings reduce but do not prevent false "Aha!" moments.*

- Link: https://pubmed.ncbi.nlm.nih.gov/36883217/
- Why it matters: shows how robust false insight can be, even when participants are warned.
- Core takeaway: once conditions are ripe, the illusion of correctness is hard to suppress.
- Project implication: post-hoc warnings are not enough; anti-false-insight checks must be built into generation and selection, not appended at the end.

## C. Creativity As A System, Not A Single Trait

### 9. Sun, J. et al. (2017)
*Common and distinct brain networks underlying verbal and visual creativity.*

- Link: https://pubmed.ncbi.nlm.nih.gov/28084656/
- Why it matters: one useful neuroscience entry point into creativity network organization.
- Core takeaway: creativity is not one monolithic process.
- Project implication: the framework should separate multiple operations, especially generation, transformation, and evaluation.

### 10. Luchini, S. A. et al. (2025)
*Enhancing creativity with covert neurofeedback: causal evidence for default-executive network coupling in creative thinking.*

- Link: https://pubmed.ncbi.nlm.nih.gov/40197641/
- Why it matters: offers causal evidence for the importance of coupling generative and executive systems.
- Core takeaway: originality improves when generative and evaluative systems coordinate rather than operate in isolation.
- Project implication: our architecture should explicitly alternate between `generator` and `critic`, not rely on a single undifferentiated pass.

### 11. Awe and wise reasoning line

- Example entry: https://pubmed.ncbi.nlm.nih.gov/37101639/
- Why it matters: suggests awe-like states can support decentered reasoning.
- Core takeaway: "less self-anchored" cognition can improve judgment under conflict.
- Project implication: perspective shifting should be a first-class creative operation in the framework.

## D. LLM Creativity And Reusable Reasoning Primitives

### 12. Chen, H., & Ding, N. (2023)
*Probing the “Creativity” of Large Language Models: Can models produce divergent semantic association?*

- Link: https://aclanthology.org/2023.findings-emnlp.858/
- Why it matters: a clean starting point for what LLMs already do well.
- Core takeaway: advanced LLMs can already generate strong divergent semantic associations, though decoding strategy affects the creativity/stability tradeoff.
- Project implication: randomness alone is not enough, but divergence is a real ingredient we can harness.

### 13. Yao, S. et al. (2023)
*Tree of Thoughts: Deliberate Problem Solving with Large Language Models.*

- Link: https://arxiv.org/abs/2305.10601
- Why it matters: supplies a search-based way to handle multiple candidate reasoning paths.
- Core takeaway: creative performance improves when the model can branch, evaluate, and backtrack over thought units.
- Project implication: our framework should search over `reframings` and `bridges`, not just over final answers.

### 14. Shinn, N. et al. (2023)
*Reflexion: Language Agents with Verbal Reinforcement Learning.*

- Link: https://arxiv.org/abs/2303.11366
- Why it matters: gives a practical pattern for reflective memory.
- Core takeaway: agents can improve without weight updates by storing linguistic reflections from feedback.
- Project implication: store reusable "breakthrough moves" and anti-patterns in memory.

### 15. Liang, T. et al. (2023)
*Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate.*

- Link: https://arxiv.org/abs/2305.19118
- Why it matters: directly relevant to creativity-through-divergence.
- Core takeaway: structured disagreement can increase idea diversity.
- Project implication: multi-agent disagreement may be more useful than just raising temperature.

### 16. Yasunaga, M. et al. (2023/2024)
*Large Language Models as Analogical Reasoners.*

- Link: https://deepmind.google/research/publications/large-language-models-as-analogical-reasoners/
- Why it matters: analogy is one of the strongest computational candidates for "insight-like" transfer.
- Core takeaway: models can self-generate relevant exemplars and transfer structure from them.
- Project implication: analogy generation should be a core module, not an optional prompt trick.

### 17. Zhou, P. et al. (2024)
*SELF-DISCOVER: Large Language Models Self-Compose Reasoning Structures.*

- Link: https://proceedings.neurips.cc/paper_files/paper/2024/hash/e41efb03e20ca3c231940a3c6917ef6f-Abstract-Conference.html
- Why it matters: supports dynamic reasoning structure selection instead of one fixed prompting pattern.
- Core takeaway: LLMs can compose task-specific reasoning templates from smaller reasoning modules.
- Project implication: the creativity framework should let modules self-assemble depending on the problem.

### 18. Shanahan, M. (2023)
*Talking About Large Language Models.*

- Link: https://arxiv.org/abs/2212.03551
- Why it matters: helps us avoid overstating anthropomorphic claims.
- Core takeaway: capability descriptions should be precise and mechanistic.
- Project implication: publicly, we should say the framework operationalizes selected mechanisms associated with creative cognition, not that it gives the model human feelings.

## E. Evaluation And Measurement

### 19. Li, R. et al. (2025)
*Automated Creativity Evaluation for Large Language Models: A Reference-Based Approach.*

- Link: https://aclanthology.org/2025.findings-emnlp.1171/
- Why it matters: gives us a serious starting point for automated creative-text evaluation.
- Core takeaway: reference-based creativity scoring can align better with human assessments than naive automatic metrics.
- Project implication: evaluation should mix automatic scoring with human pairwise judgments.

### 20. Bangash, A. S. et al. (2025)
*MuseScorer: Idea Originality Scoring At Scale.*

- Link: https://aclanthology.org/2025.emnlp-main.1009/
- Why it matters: highly relevant for scalable originality scoring.
- Core takeaway: originality can be operationalized as statistical infrequency using automated semantic bucketing.
- Project implication: this is promising for benchmark tasks like ideation and alternative uses.

## Recommended First Reading Set

If we want the smallest reading pack that still lets us build the project responsibly, read these first:

1. Keltner & Haidt (2003)
2. Thagard & Stewart (2011)
3. Grimmer et al. (2019)
4. Chen & Ding (2023)
5. Tree of Thoughts (2023)
6. Reflexion (2023)
7. Large Language Models as Analogical Reasoners (2023/2024)
8. Li et al. (2025) or MuseScorer (2025)

## Reading Questions For The Repo

As we read, we should keep asking:

1. What is the exact mechanism here?
2. Can that mechanism be approximated at inference time?
3. What module would embody it?
4. How would it fail?
5. How would we test whether it improved novelty, usefulness, or reframing?

## Design Rules Derived From The Reading

Current rules for the framework:

1. Do not equate creativity with randomness.
2. Do not equate elegance with correctness.
3. Separate divergence from evaluation.
4. Treat analogy as a core operation.
5. Build anti-fixation and anti-false-insight checks into the loop.
6. Store reusable reframing patterns in memory.

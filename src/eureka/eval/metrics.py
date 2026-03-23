from __future__ import annotations

import re
from collections import Counter

from ..models import Candidate


WORD_RE = re.compile(r"[A-Za-z0-9_]+")


def novelty_proxy(candidate: Candidate) -> float:
    unique_domains = len({analogy.source_domain for analogy in candidate.analogies})
    evidence_bonus = len(candidate.plan.evidence_refs) if candidate.plan else 0
    return min(1.0, 0.15 * unique_domains + 0.08 * len(candidate.proposal.split(".")) + 0.05 * evidence_bonus)


def text_diversity_proxy(text: str) -> float:
    words = [word.lower() for word in WORD_RE.findall(text)]
    if not words:
        return 0.0
    return len(set(words)) / len(words)


def non_cliche_proxy(text: str) -> float:
    words = [word.lower() for word in WORD_RE.findall(text)]
    if not words:
        return 0.0
    repeated = max(Counter(words).values())
    return max(0.0, min(1.0, 1 - ((repeated - 1) / max(len(words), 1))))


def usefulness_proxy(text: str) -> float:
    signals = [
        'evidence', 'validate', 'prototype', 'workflow', 'constraint', 'user',
        'execution', 'risk', 'plan', 'test', 'relationship', 'hypothesis',
    ]
    lowered = text.lower()
    score = sum(1 for signal in signals if signal in lowered)
    return min(1.0, score / 6)


def score_text(text: str) -> dict[str, float]:
    return {
        'diversity': round(text_diversity_proxy(text), 4),
        'non_cliche': round(non_cliche_proxy(text), 4),
        'usefulness': round(usefulness_proxy(text), 4),
    }

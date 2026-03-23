from __future__ import annotations

from ..models import Task


BENCHMARK_TASKS = [
    Task(
        prompt="Design an open-source agent framework that improves creative problem reframing instead of just producing more text.",
        task_type="research_framing",
    ),
    Task(
        prompt="Generate three unconventional but useful product directions for a note-taking app.",
        task_type="ideation",
    ),
    Task(
        prompt="Reframe a campus navigation app as a system for reducing uncertainty and social friction, not just finding buildings.",
        task_type="problem_reframing",
    ),
    Task(
        prompt="Invent a non-cliche storytelling concept for teaching high-school students about evolution.",
        task_type="creative_construction",
    ),
]


EXAMPLE_TASKS = BENCHMARK_TASKS

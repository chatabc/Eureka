def rubric_template() -> dict[str, str]:
    return {
        "novelty": "Does the output introduce a non-obvious direction or framing?",
        "usefulness": "Would a builder or researcher actually benefit from this direction?",
        "coherence": "Does the proposal hold together as a system rather than a pile of ideas?",
        "non_cliche": "Does it avoid generic or fashionable but empty language?",
        "reframing_quality": "Does it redefine the problem in a productive way?",
    }


"""Jaccard similarity: how much two sets of interest tags overlap, from 0 (nothing) to 1 (identical)."""


def jaccard_similarity(first_tags: set[str], second_tags: set[str]) -> float:
    """Shared tags divided by all distinct tags. {music, AI} and {music, chess} give 1 / 3."""
    all_tags = first_tags | second_tags  # union: every tag either person has
    if not all_tags:  # both people have no tags; avoid dividing by zero
        return 0.0
    shared_tags = first_tags & second_tags  # intersection: tags both people have
    return len(shared_tags) / len(all_tags)

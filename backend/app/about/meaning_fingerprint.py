"""Turns text into its meaning: 384 numbers from a small language model that runs on this server, for free.
Texts that mean similar things get similar numbers even with no words in common ("I build robots" and
"electronics tinkerer"). The model loads on first use and stays loaded."""

import json  # numbers are stored as JSON text
import math  # square roots for cosine similarity
import threading  # requests run on several threads; the model must load once

from app.settings import LANGUAGE_MODEL_CACHE, LANGUAGE_MODEL_NAME  # which model, and where it is kept

loaded_model = None  # the model, once loaded
model_lock = threading.Lock()


def meaning_of(pieces: list[str]) -> list[float] | None:
    """The meaning numbers of someone's writing: the average of its pieces, so every answer counts, however long.
    None if the model cannot run here (matching then uses tags only)."""
    global loaded_model
    if not pieces:
        return None  # nothing written
    try:
        with model_lock:
            if loaded_model is None:
                from fastembed import TextEmbedding  # imported here so the server starts even without it
                loaded_model = TextEmbedding(LANGUAGE_MODEL_NAME, cache_dir=LANGUAGE_MODEL_CACHE, threads=1)
            piece_meanings = [list(piece_numbers) for piece_numbers in loaded_model.embed(pieces)]
        return [float(sum(numbers) / len(piece_meanings)) for numbers in zip(*piece_meanings, strict=True)]  # average per number
    except Exception as problem:  # no model, no download, out of memory: never break saving answers
        print(f"Language model unavailable, matching by tags only: {problem}")
        return None


def similarity(first_meaning: str | None, second_meaning: str | None) -> float:
    """Cosine similarity of two stored meanings (JSON text), from about 0 (unrelated) to 1 (the same)."""
    if not first_meaning or not second_meaning:
        return 0.0
    first, second = json.loads(first_meaning), json.loads(second_meaning)
    dot = sum(a * b for a, b in zip(first, second, strict=True))  # both always have 384 numbers
    size = math.sqrt(sum(a * a for a in first)) * math.sqrt(sum(b * b for b in second))
    return dot / size if size else 0.0

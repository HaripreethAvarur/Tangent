"""Reads the demo personalities from personas.json. Each one lives at an online demo event or at a campus building."""

import json  # the personalities are plain data
from pathlib import Path  # to find personas.json next to this file

PERSONAS: list[dict] = json.loads((Path(__file__).parent / "personas.json").read_text(encoding="utf-8"))
EVENT_PLACE = "event"  # personas with this place attend the online demo event instead of standing at a building
EVENT_PERSONAS_LATITUDE, EVENT_PERSONAS_LONGITUDE = 42.27690, -83.73820  # the Diag; never shown, and distance does not count online


def is_event_persona(persona: dict) -> bool:
    return persona["place"] == EVENT_PLACE


def persona_position(persona: dict, index: int) -> tuple[float, float]:
    """Where this persona stands: its building, or a spot near the Diag (a few metres apart) for event personas."""
    if is_event_persona(persona):
        return EVENT_PERSONAS_LATITUDE + index * 0.00003, EVENT_PERSONAS_LONGITUDE
    return persona["latitude"], persona["longitude"]

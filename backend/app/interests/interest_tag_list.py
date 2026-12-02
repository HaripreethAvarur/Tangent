"""The interest tags users pick from. Users can only choose tags from this list.
A community can use its own list by pointing INTEREST_TAGS_FILE at a text file with one tag per line."""

from pathlib import Path  # to read the tags file

from app.settings import INTEREST_TAGS_FILE  # unset means the built-in list

BUILT_IN_TAGS: list[str] = [
    "AI and machine learning",
    "startups",
    "music",
    "basketball",
    "soccer",
    "cricket",
    "hiking",
    "coffee",
    "photography",
    "gaming",
    "cooking",
    "reading",
    "film",
    "open source",
    "robotics",
    "chess",
    "running",
    "art",
    "travel",
    "volunteering",
]  # no tag may contain a comma, because tags are stored comma separated


def load_interest_tags(tags_file: str | None) -> list[str]:
    """The tags from the file (blank lines and lines starting with # ignored, commas refused), or the built-in list."""
    if not tags_file:
        return BUILT_IN_TAGS
    lines = [line.strip() for line in Path(tags_file).read_text().splitlines()]
    tags = [line for line in lines if line and not line.startswith("#")]
    if not tags or any("," in tag for tag in tags):
        raise ValueError(f"{tags_file} must list one tag per line, without commas")  # fail loudly at start-up
    return tags


INTEREST_TAGS: list[str] = load_interest_tags(INTEREST_TAGS_FILE)

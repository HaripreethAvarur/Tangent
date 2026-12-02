"""GET /source: where the source code of this server lives, and under which licence (the AGPL asks for this)."""

from fastapi import APIRouter  # route group

from app.settings import RUNNING_VERSION, SOURCE_CODE_URL  # forks set their own address; the exact commit running

about_router = APIRouter()  # holds the route


@about_router.get("/source")
def source_code() -> dict[str, str]:
    """Anyone using this server can find and download its source code."""
    return {"source_code_url": SOURCE_CODE_URL, "license": "AGPL-3.0-only", "version": RUNNING_VERSION}

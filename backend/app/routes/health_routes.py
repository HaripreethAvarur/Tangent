"""GET /health: a tiny endpoint the phone calls to check that the server is reachable."""

from fastapi import APIRouter  # a group of routes that server.py plugs into the app

health_router = APIRouter()  # holds the health route


@health_router.get("/health")
def check_health() -> dict[str, str]:
    """Answer with {"status": "ok"} so the caller knows the server is up."""
    return {"status": "ok"}  # FastAPI turns this dictionary into JSON

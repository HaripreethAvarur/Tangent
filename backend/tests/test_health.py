"""Checks that GET /health answers with status ok."""

from fastapi.testclient import TestClient  # calls the app directly, no real server needed

from app.server import app  # the FastAPI app under test

test_client = TestClient(app)  # a fake phone that talks to our app


def test_health_says_ok() -> None:
    """The health endpoint returns 200 and {"status": "ok"}."""
    response = test_client.get("/health")  # make the request
    assert response.status_code == 200  # 200 means success
    assert response.json() == {"status": "ok"}  # the body is exactly what the phone expects

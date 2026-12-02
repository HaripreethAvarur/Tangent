"""Checks the stable /v1 API (old paths still work) and the AGPL source code link."""

from signup_helper import sign_up_and_get_headers, test_client


def test_v1_paths_and_old_paths_both_work() -> None:
    assert test_client.get("/v1/health").json() == {"status": "ok"}
    headers = sign_up_and_get_headers("Vera")
    assert test_client.get("/v1/profile", headers=headers).json()["first_name"] == "Vera"
    assert test_client.get("/profile", headers=headers).status_code == 200  # apps released before /v1 keep working


def test_documented_api_lists_only_v1_paths() -> None:
    documented_paths = test_client.get("/openapi.json").json()["paths"]
    assert documented_paths and all(path.startswith("/v1/") for path in documented_paths)


def test_source_code_link_and_licence() -> None:
    about = test_client.get("/v1/source").json()
    assert about["license"] == "AGPL-3.0-only"
    assert about["source_code_url"].startswith("https://")

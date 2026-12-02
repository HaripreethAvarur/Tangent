"""Shared test setup: points the backend at a throwaway SQLite file before the app is imported."""

import os  # to set the DATABASE_URL environment variable
from pathlib import Path  # to find and delete the test database file

TEST_DATABASE_FILE = Path(__file__).resolve().parent / "test_tangent.db"  # lives next to the tests

TEST_DATABASE_FILE.unlink(missing_ok=True)  # start every test run with an empty database
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DATABASE_FILE}"  # settings.py reads this on import
os.environ["RATE_LIMITS_ENABLED"] = "false"  # hundreds of test signups come from one address; test_rate_limits turns it on

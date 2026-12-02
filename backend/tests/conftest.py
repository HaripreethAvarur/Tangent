"""Shared test setup: points the backend at a throwaway database before the app is imported.
Normally a SQLite file. When TEST_DATABASE_URL is set (CI does this), the real PostgreSQL is used instead,
emptied first, so every test also proves the code works on the production database."""

import os  # to set environment variables before the app reads them
from pathlib import Path  # to find and delete the test database file

TEST_DATABASE_FILE = Path(__file__).resolve().parent / "test_tangent.db"  # lives next to the tests
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")  # for example postgresql+psycopg://user:password@localhost/tangent_test

if TEST_DATABASE_URL:
    from sqlalchemy import MetaData, create_engine  # only needed to empty PostgreSQL

    cleanup_engine = create_engine(TEST_DATABASE_URL)
    leftover_tables = MetaData()
    leftover_tables.reflect(cleanup_engine)  # whatever an earlier run left behind
    leftover_tables.drop_all(cleanup_engine)  # start every run with an empty database
    cleanup_engine.dispose()
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL
else:
    TEST_DATABASE_FILE.unlink(missing_ok=True)  # start every test run with an empty database
    os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DATABASE_FILE}"  # settings.py reads this on import
os.environ["RATE_LIMITS_ENABLED"] = "false"  # hundreds of test signups come from one address; test_rate_limits turns it on

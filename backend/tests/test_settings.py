"""Checks that hosted PostgreSQL addresses are rewritten into the form SQLAlchemy needs."""

from app.settings import fix_postgres_address  # the function under test


def test_postgres_prefix_is_rewritten() -> None:
    """The short postgres:// form gets the psycopg driver name."""
    fixed_address = fix_postgres_address("postgres://user:secret@host:5432/tangent")  # what Render may give
    assert fixed_address == "postgresql+psycopg://user:secret@host:5432/tangent"  # what SQLAlchemy wants


def test_postgresql_prefix_is_rewritten() -> None:
    """The long postgresql:// form also gets the psycopg driver name."""
    fixed_address = fix_postgres_address("postgresql://user:secret@host/tangent")  # the other common form
    assert fixed_address == "postgresql+psycopg://user:secret@host/tangent"  # same driver either way


def test_sqlite_address_is_unchanged() -> None:
    """Local SQLite addresses pass through untouched."""
    assert fix_postgres_address("sqlite:///./tangent.db") == "sqlite:///./tangent.db"  # nothing to fix

"""Creates every table that does not exist yet. Runs once when the server starts."""

from app.database.connection import database_engine, table_list  # the engine and the list of tables

# Importing a table file is what registers its table in table_list.
from app.database.tables import chat_message_table  # noqa: F401  (imported for its side effect)
from app.database.tables import latest_location_table  # noqa: F401
from app.database.tables import login_token_table  # noqa: F401
from app.database.tables import match_table  # noqa: F401
from app.database.tables import user_table  # noqa: F401


def create_all_tables() -> None:
    """Create any missing tables; tables that already exist are left untouched."""
    table_list.create_all(database_engine)  # safe to run on every start

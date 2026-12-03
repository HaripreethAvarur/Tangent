"""Creates every table and index that does not exist yet. Runs once when the server starts."""

from app.database.connection import database_engine, table_list  # the engine and the list of tables

# Importing a table file is what registers its table in table_list.
from app.database.tables import about_answer_table  # noqa: F401  (imported for its side effect)
from app.database.tables import block_table  # noqa: F401
from app.database.tables import chat_message_table  # noqa: F401
from app.database.tables import chat_read_mark_table  # noqa: F401
from app.database.tables import demo_person_table  # noqa: F401
from app.database.tables import city_presence_table  # noqa: F401
from app.database.tables import event_membership_table  # noqa: F401
from app.database.tables import event_table  # noqa: F401
from app.database.tables import friendship_table  # noqa: F401
from app.database.tables import latest_location_table  # noqa: F401
from app.database.tables import login_token_table  # noqa: F401
from app.database.tables import match_reason_table  # noqa: F401
from app.database.tables import match_table  # noqa: F401
from app.database.tables import matching_preference_table  # noqa: F401
from app.database.tables import online_event_table  # noqa: F401
from app.database.tables import pair_judgement_table  # noqa: F401
from app.database.tables import report_table  # noqa: F401
from app.database.tables import travel_setting_table  # noqa: F401
from app.database.tables import user_table  # noqa: F401


def create_all_tables() -> None:
    """Create any missing tables, then any missing indexes; existing ones are left untouched."""
    table_list.create_all(database_engine)  # new tables come with their indexes
    for table in table_list.sorted_tables:  # tables that already existed get indexes added later on
        for index in table.indexes:
            index.create(database_engine, checkfirst=True)  # checkfirst skips indexes that are already there
    # v2: a migration tool (Alembic) once existing tables need new columns.

"""Deletes EVERY account and everything in the database: people, chats, matches, events, friends, reports.
Tables stay; the server keeps running. With demo people switched on, the server recreates them within seconds.
Asks you to type DELETE EVERYTHING first. Uses DATABASE_URL.
Example: DATABASE_URL=... python scripts/delete_all_accounts.py"""

import sys  # to let the script import the app package from the backend folder
from pathlib import Path  # to find the backend folder

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `import app` work from scripts/

from sqlalchemy import Connection, delete, func, select  # noqa: E402  (must come after the path line above)

from app.database.connection import database_engine, table_list  # noqa: E402  the database and its tables
from app.database.create_tables import create_all_tables  # noqa: E402  registers every table
from app.database.tables.user_table import users_table  # noqa: E402

CONFIRMATION = "DELETE EVERYTHING"


def delete_everything(connection: Connection) -> dict[str, int]:
    """Empty every table, children before parents. Returns how many rows each table lost."""
    return {table.name: connection.execute(delete(table)).rowcount for table in reversed(table_list.sorted_tables)}


def main() -> None:
    create_all_tables()  # also makes sure every table exists, so none is missed
    with database_engine.connect() as connection:
        account_count = connection.execute(select(func.count()).select_from(users_table)).scalar()
    print(f"This deletes all {account_count} accounts and everything else in {database_engine.url.host or database_engine.url.database}.")
    if input(f"Type {CONFIRMATION} to continue: ").strip() != CONFIRMATION:
        print("Nothing deleted.")
        return
    with database_engine.begin() as connection:  # one transaction: all or nothing
        deleted = delete_everything(connection)
    print("Deleted:", ", ".join(f"{name} {count}" for name, count in deleted.items() if count))


if __name__ == "__main__":
    main()

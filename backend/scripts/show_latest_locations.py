"""Prints every row in the latest_locations table, so you can watch your phone's position arrive.
Uses DATABASE_URL, so it works with the local SQLite file and with the hosted PostgreSQL database."""

import sys  # to let the script import the app package from the backend folder
from pathlib import Path  # to find the backend folder

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `import app` work from scripts/

from sqlalchemy import select  # noqa: E402  (must come after the path line above)

from app.database.connection import database_engine  # noqa: E402  the database to read
from app.database.tables.latest_location_table import latest_locations_table  # noqa: E402


def main() -> None:
    """Print one line per user with their latest position and when it arrived."""
    with database_engine.connect() as connection:  # read-only connection
        location_rows = list(connection.execute(select(latest_locations_table)))  # every row
    print(f"{len(location_rows)} row(s) in latest_locations")  # quick summary first
    for location_row in location_rows:  # then one line per user
        print(f"user {location_row.user_id}: {location_row.latitude:.5f}, "
              f"{location_row.longitude:.5f} at {location_row.updated_at}")


if __name__ == "__main__":
    main()  # only runs when started as a script

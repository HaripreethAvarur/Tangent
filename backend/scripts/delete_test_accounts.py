"""Deletes test accounts (emails ending in @example.com, used by the fake user and the live check)
and everything that belongs to them: chat messages, matches, login tokens and positions.
By default it only lists what it would delete; add --yes to really delete. Uses DATABASE_URL.
Example: DATABASE_URL=... python scripts/delete_test_accounts.py --yes"""

import argparse  # reads the command line options
import sys  # to let the script import the app package from the backend folder
from pathlib import Path  # to find the backend folder

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `import app` work from scripts/

from sqlalchemy import delete, or_, select  # noqa: E402  (must come after the path line above)

from app.database.connection import database_engine  # noqa: E402  the database to clean
from app.database.tables.chat_message_table import chat_messages_table  # noqa: E402
from app.database.tables.latest_location_table import latest_locations_table  # noqa: E402
from app.database.tables.login_token_table import login_tokens_table  # noqa: E402
from app.database.tables.match_table import matches_table  # noqa: E402
from app.database.tables.user_table import users_table  # noqa: E402

TEST_EMAIL_ENDING = "@example.com"  # a reserved domain no real person uses


def main() -> None:
    """List the test accounts, and delete them and their data when --yes is given."""
    parser = argparse.ArgumentParser(description="Delete Tangent test accounts.")
    parser.add_argument("--yes", action="store_true", help="really delete (otherwise only list)")
    really_delete = parser.parse_args().yes
    with database_engine.begin() as connection:  # one transaction: all or nothing
        test_users = connection.execute(select(users_table.c.id, users_table.c.email)
                                        .where(users_table.c.email.endswith(TEST_EMAIL_ENDING))).all()
        print(f"{len(test_users)} test account(s):")
        for test_user in test_users:
            print(f"  {test_user.id}: {test_user.email}")
        if not test_users or not really_delete:
            print("Nothing deleted." + (" Run again with --yes to delete them." if test_users else ""))
            return
        test_user_ids = [test_user.id for test_user in test_users]
        their_matches = or_(matches_table.c.first_user_id.in_(test_user_ids), matches_table.c.second_user_id.in_(test_user_ids))
        their_match_ids = select(matches_table.c.id).where(their_matches)
        connection.execute(delete(chat_messages_table).where(chat_messages_table.c.match_id.in_(their_match_ids)))
        connection.execute(delete(matches_table).where(their_matches))  # messages first, they point at matches
        connection.execute(delete(login_tokens_table).where(login_tokens_table.c.user_id.in_(test_user_ids)))
        connection.execute(delete(latest_locations_table).where(latest_locations_table.c.user_id.in_(test_user_ids)))
        connection.execute(delete(users_table).where(users_table.c.id.in_(test_user_ids)))  # users last
        print(f"Deleted {len(test_user_ids)} test account(s) and their data.")


if __name__ == "__main__":
    main()

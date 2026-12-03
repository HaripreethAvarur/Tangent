"""Deletes an account and everything that belongs to it, in one transaction: all or nothing."""

from sqlalchemy import delete, or_, select, update  # the SQL commands we need

from app.accounts.check_login import find_user_id_by_login  # the password must be right
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.about_answer_table import about_answers_table
from app.database.tables.block_table import blocks_table
from app.database.tables.chat_message_table import chat_messages_table
from app.database.tables.chat_read_mark_table import chat_read_marks_table
from app.database.tables.city_presence_table import city_presences_table
from app.database.tables.event_membership_table import event_memberships_table
from app.database.tables.event_table import events_table
from app.database.tables.friendship_table import friendships_table
from app.database.tables.latest_location_table import latest_locations_table
from app.database.tables.login_token_table import login_tokens_table
from app.database.tables.match_reason_table import match_reasons_table
from app.database.tables.match_table import matches_table
from app.database.tables.matching_preference_table import matching_preferences_table
from app.database.tables.online_event_table import online_events_table
from app.database.tables.pair_judgement_table import pair_judgements_table
from app.database.tables.report_table import reports_table
from app.database.tables.travel_setting_table import travel_settings_table
from app.database.tables.user_table import users_table


def delete_account(user_id: int, email: str, password: str) -> None:
    """Delete the account if email and password belong to it. Raises PermissionError otherwise."""
    if find_user_id_by_login(email, password) != user_id:
        raise PermissionError("Email or password is wrong")  # the password protects against a stolen phone
    my_matches = select(matches_table.c.id).where(or_(matches_table.c.first_user_id == user_id, matches_table.c.second_user_id == user_id))
    my_events = select(events_table.c.id).where(events_table.c.created_by_user_id == user_id)
    with database_engine.begin() as connection:  # children first, because they point at their parents
        read_marks = chat_read_marks_table.c
        connection.execute(delete(chat_read_marks_table).where(or_(read_marks.user_id == user_id, read_marks.match_id.in_(my_matches))))
        connection.execute(delete(chat_messages_table).where(chat_messages_table.c.match_id.in_(my_matches)))  # both sides of my chats
        connection.execute(delete(match_reasons_table).where(match_reasons_table.c.match_id.in_(my_matches)))
        connection.execute(delete(matches_table).where(matches_table.c.id.in_(my_matches)))
        judgement = pair_judgements_table.c
        connection.execute(delete(pair_judgements_table).where(or_(judgement.first_user_id == user_id, judgement.second_user_id == user_id)))
        friendship = friendships_table.c
        connection.execute(delete(friendships_table).where(or_(friendship.requester_user_id == user_id, friendship.receiver_user_id == user_id)))
        membership = event_memberships_table.c
        connection.execute(delete(event_memberships_table).where(or_(membership.user_id == user_id, membership.event_id.in_(my_events))))
        connection.execute(delete(online_events_table).where(online_events_table.c.event_id.in_(my_events)))
        connection.execute(delete(events_table).where(events_table.c.created_by_user_id == user_id))  # events I created end
        connection.execute(delete(blocks_table).where(or_(blocks_table.c.blocker_user_id == user_id, blocks_table.c.blocked_user_id == user_id)))
        connection.execute(update(reports_table).where(reports_table.c.reporter_user_id == user_id).values(reporter_user_id=None))  # reports stay
        connection.execute(update(reports_table).where(reports_table.c.reported_user_id == user_id).values(reported_user_id=None))  # for safety
        personal_tables = (login_tokens_table, latest_locations_table, travel_settings_table, city_presences_table,
                           matching_preferences_table, about_answers_table)
        for table in personal_tables:
            connection.execute(delete(table).where(table.c.user_id == user_id))
        connection.execute(delete(users_table).where(users_table.c.id == user_id))  # the account itself, last

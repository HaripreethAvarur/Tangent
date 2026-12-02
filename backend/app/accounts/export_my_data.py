"""Everything the server keeps about one person, as plain data they can download (right of access)."""

from sqlalchemy import select  # the SQL command we need

from app.about.save_answers import read_answers  # what I wrote
from app.consent.read_connected_matches import read_connected_matches  # my connections, as I already see them
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # my messages
from app.database.tables.city_presence_table import city_presences_table  # my travel city
from app.database.tables.latest_location_table import latest_locations_table  # my last position
from app.database.tables.login_token_table import login_tokens_table  # my logins
from app.database.tables.report_table import reports_table  # reports I made
from app.events.create_and_join_event import read_my_event  # my event
from app.friends.read_friends import read_friends  # my friends
from app.preferences.matching_preferences import read_preferences  # distance and quiet hours
from app.profile.read_profile import read_profile  # name, email, interests
from app.safety.blocks import read_my_blocks  # people I blocked
from app.travel.travel_settings import read_travel_settings  # my travel switches


def export_my_data(user_id: int) -> dict:
    """Profile, logins, last position, connections, my own messages, friends, event and travel data.
    Other people appear only by first name, exactly as the app already shows them."""
    with database_engine.connect() as connection:
        my_logins = select(login_tokens_table.c.created_at).where(login_tokens_table.c.user_id == user_id)
        login_times = [row.created_at.isoformat() for row in connection.execute(my_logins)]
        position = connection.execute(select(latest_locations_table).where(latest_locations_table.c.user_id == user_id)).first()
        my_reports = [{"reason": row.reason, "details": row.details, "made_at": row.created_at.isoformat()} for row in connection.execute(
            select(reports_table).where(reports_table.c.reporter_user_id == user_id))]
        city = connection.execute(select(city_presences_table.c.city_label).where(city_presences_table.c.user_id == user_id)).scalar()
        my_messages = [{"chat": row.match_id, "text": row.text, "sent_at": row.created_at.isoformat()} for row in connection.execute(
            select(chat_messages_table).where(chat_messages_table.c.sender_user_id == user_id).order_by(chat_messages_table.c.id))]
    event = read_my_event(user_id)
    return {
        "profile": read_profile(user_id),
        "logins_created_at": login_times,  # one per phone or login; tokens themselves are never exported
        "latest_position": {"latitude": position.latitude, "longitude": position.longitude} if position else None,  # gone after 2 minutes
        "connections": [{"chat": match["id"], "first_name": match["other_first_name"], "shared_tags": match["shared_tags"]}
                        for match in read_connected_matches(user_id)],
        "messages_i_sent": my_messages,
        "friends": [friend["first_name"] for friend in read_friends(user_id)],
        "event": {"name": event["name"], "join_code": event["join_code"]} if event else None,
        "travel": {**read_travel_settings(user_id), "reported_city": city},
        "matching_preferences": read_preferences(user_id),
        "about_me_answers": read_answers(user_id),  # the meaning numbers are left out: they are only derived from these
        "people_i_blocked": [blocked["first_name"] for blocked in read_my_blocks(user_id)],
        "reports_i_made": my_reports,  # never who reported me
    }

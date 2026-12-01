"""For a travelling user: which friends are in the same city right now (and chose to be visible)."""

from datetime import datetime, timedelta, timezone  # freshness of reported cities

from sqlalchemy import select  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.city_presence_table import city_presences_table  # stored cities
from app.database.tables.travel_setting_table import travel_settings_table  # the switches
from app.database.tables.user_table import users_table  # first names
from app.friends.latest_connection import latest_connection_ids  # the chat to open
from app.friends.read_friends import friend_user_ids  # {friend_user_id: friendship_id}
from app.settings import CITY_PRESENCE_FRESH_HOURS  # 12 hours


def friends_in_my_city(user_id: int) -> dict:
    """{city_label, friends: [{friendship_id, first_name}]}. Empty unless I am travelling and reported a city."""
    fresh_after = datetime.now(timezone.utc) - timedelta(hours=CITY_PRESENCE_FRESH_HOURS)
    with database_engine.connect() as connection:
        me = connection.execute(select(city_presences_table, travel_settings_table.c.travelling)
                                .join(travel_settings_table, travel_settings_table.c.user_id == city_presences_table.c.user_id)
                                .where(city_presences_table.c.user_id == user_id, city_presences_table.c.updated_at >= fresh_after)).first()
        if me is None or not me.travelling:
            return {"city_label": me.city_label if me else None, "friends": []}  # not travelling: tell nothing
        my_friends = friend_user_ids(connection, user_id)
        friends_here = connection.execute(
            select(users_table.c.id, users_table.c.first_name)
            .join(city_presences_table, city_presences_table.c.user_id == users_table.c.id)
            .join(travel_settings_table, travel_settings_table.c.user_id == users_table.c.id)
            .where(users_table.c.id.in_(my_friends), city_presences_table.c.city_key == me.city_key,
                   city_presences_table.c.updated_at >= fresh_after, travel_settings_table.c.visible_to_visiting_friends.is_(True)))
        friends_here = list(friends_here)
        chats = latest_connection_ids(connection, user_id, [row.id for row in friends_here])
        found = [{"friendship_id": my_friends[row.id], "connection_id": chats[row.id], "first_name": row.first_name} for row in friends_here]
    return {"city_label": me.city_label, "friends": sorted(found, key=lambda friend: friend["first_name"].lower())}

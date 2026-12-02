"""Blocking: hides a connection and its chat for both people, ends their friendship, and stops future matches."""

from datetime import UTC, datetime  # to stamp the block

from sqlalchemy import Connection, and_, delete, insert, or_, select  # query building blocks

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.block_table import blocks_table  # who blocked whom
from app.database.tables.friendship_table import friendships_table  # friendships end on a block
from app.database.tables.user_table import users_table  # first names for the blocked list
from app.friends.friendship_lookup import other_person_in_connection  # the other person of a connection


def blocked_user_ids(connection: Connection, user_id: int) -> set[int]:
    """Everyone I blocked and everyone who blocked me. Used by matching, chats, lists and updates."""
    rows = connection.execute(select(blocks_table).where(or_(blocks_table.c.blocker_user_id == user_id, blocks_table.c.blocked_user_id == user_id)))
    return {row.blocked_user_id if row.blocker_user_id == user_id else row.blocker_user_id for row in rows}


def block_person(connection: Connection, user_id: int, other_user_id: int) -> None:
    """Record the block (once) and remove any friendship or friend request between the two."""
    if other_user_id not in blocked_user_ids(connection, user_id):
        connection.execute(insert(blocks_table).values(blocker_user_id=user_id, blocked_user_id=other_user_id, created_at=datetime.now(UTC)))
    pair = or_(and_(friendships_table.c.requester_user_id == user_id, friendships_table.c.receiver_user_id == other_user_id),
               and_(friendships_table.c.requester_user_id == other_user_id, friendships_table.c.receiver_user_id == user_id))
    connection.execute(delete(friendships_table).where(pair))


def block_connection(user_id: int, connection_id: int) -> None:
    """Block the other person of one of my connections. Raises LookupError if it is not my connection."""
    with database_engine.begin() as connection:
        block_person(connection, user_id, other_person_in_connection(connection, user_id, connection_id))


def read_my_blocks(user_id: int) -> list[dict]:
    """[{block_id, first_name}] for the people I blocked (not the people who blocked me: that stays private)."""
    with database_engine.connect() as connection:
        rows = connection.execute(select(blocks_table.c.id, users_table.c.first_name)
                                  .join(users_table, users_table.c.id == blocks_table.c.blocked_user_id)
                                  .where(blocks_table.c.blocker_user_id == user_id).order_by(blocks_table.c.id.desc()))
        return [{"block_id": row.id, "first_name": row.first_name} for row in rows]


def unblock(user_id: int, block_id: int) -> None:
    """Remove one of my blocks; the old connection and chat come back. Raises LookupError if it is not mine."""
    with database_engine.begin() as connection:
        removed = connection.execute(delete(blocks_table).where(blocks_table.c.id == block_id, blocks_table.c.blocker_user_id == user_id))
    if removed.rowcount == 0:
        raise LookupError("No such block")

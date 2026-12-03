"""Demo people chat: an opening message when a connection is made, then one written reply in their own voice
each time the other person writes, and a goodbye when they run out of things to say."""

from sqlalchemy import or_, select  # query building blocks

from app.chat.send_message import send_message  # the same send as a phone uses
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # messages
from app.database.tables.match_table import matches_table  # connections
from app.demo.personas import PERSONAS  # what each persona says
from tangent_core.match_status import CONNECTED  # only connected people can chat


def next_line(persona: dict, demo_id: int, senders: list[int]) -> str | None:
    """What to say now, given who sent each message so far (oldest first), or None to stay quiet."""
    if senders and senders[-1] == demo_id:
        return None  # waiting for the other person
    lines = [persona["opener"], *persona["replies"], persona["closing"]]
    already_said = senders.count(demo_id)
    return lines[already_said] if already_said < len(lines) else None


def reply_in_chats(user_ids: dict[str, int]) -> None:
    """Look at every connection of every demo person and send the next line where one is due."""
    persona_of = {user_ids[persona["key"]]: persona for persona in PERSONAS}
    match = matches_table.c
    with database_engine.connect() as connection:
        connections = connection.execute(select(matches_table).where(match.status == CONNECTED, or_(
            match.first_user_id.in_(persona_of), match.second_user_id.in_(persona_of)))).all()
        senders_by_match = {}
        for connected in connections:
            senders_by_match[connected.id] = list(connection.execute(select(chat_messages_table.c.sender_user_id).where(
                chat_messages_table.c.match_id == connected.id).order_by(chat_messages_table.c.id)).scalars())
    for connected in connections:
        if connected.first_user_id in persona_of and connected.second_user_id in persona_of:
            continue  # two demo people never chat with each other
        demo_id = connected.first_user_id if connected.first_user_id in persona_of else connected.second_user_id
        line = next_line(persona_of[demo_id], demo_id, senders_by_match[connected.id])
        if line:
            try:
                send_message(demo_id, connected.id, line)
            except LookupError:
                pass  # blocked or deleted meanwhile

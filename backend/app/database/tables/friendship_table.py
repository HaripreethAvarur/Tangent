"""The friendships table: one row per friend request between two people who are already connected.
Connections and friends are separate: connecting never makes you friends by itself."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

friendships_table = Table(
    "friendships",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # the handle the phone uses
    Column("requester_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who asked
    Column("receiver_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who has to accept
    Column("status", String(10), nullable=False),  # requested, accepted or declined
    Column("created_at", DateTime(timezone=True), nullable=False),  # when the request was sent (UTC)
    Index("ix_friendships_requester", "requester_user_id"),  # fast "my requests and friends"
    Index("ix_friendships_receiver", "receiver_user_id"),  # fast "requests waiting for me"
)

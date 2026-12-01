"""Creates the one database engine the whole backend shares, from DATABASE_URL.
Works with a local SQLite file and with hosted PostgreSQL."""

from sqlalchemy import MetaData, create_engine  # engine talks to the database; MetaData lists our tables

from app.settings import DATABASE_URL  # where the database lives

is_sqlite_database: bool = DATABASE_URL.startswith("sqlite")  # SQLite needs different options below

if is_sqlite_database:
    # FastAPI answers requests on several threads; SQLite only allows that with check_same_thread off.
    database_engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    database_engine = create_engine(
        DATABASE_URL,
        pool_size=5,  # keep up to 5 connections open and reuse them instead of reconnecting per request
        max_overflow=10,  # allow 10 extra during a rush
        pool_pre_ping=True,  # test a connection before use, so a connection the host dropped is replaced
        pool_recycle=300,  # renew connections every 5 minutes; hosted databases close idle ones
    )

table_list = MetaData()  # every table file registers its table here, so create_tables can make them all

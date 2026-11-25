"""Creates the one database engine the whole backend shares, from DATABASE_URL.
Works with a local SQLite file and with hosted PostgreSQL."""

from sqlalchemy import MetaData, create_engine  # engine talks to the database; MetaData lists our tables

from app.settings import DATABASE_URL  # where the database lives

is_sqlite_database: bool = DATABASE_URL.startswith("sqlite")  # SQLite needs one extra option below

# FastAPI answers requests on several threads; SQLite only allows that with check_same_thread off.
sqlite_only_options: dict[str, bool] = {"check_same_thread": False} if is_sqlite_database else {}

database_engine = create_engine(DATABASE_URL, connect_args=sqlite_only_options)  # opens connections on demand

table_list = MetaData()  # every table file registers its table here, so create_tables can make them all

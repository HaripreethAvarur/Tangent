"""Reads every environment variable the backend uses, in one place.
Other files import these names instead of reading os.environ themselves."""

import os  # gives access to environment variables

SERVER_HOST: str = "0.0.0.0"  # listen on every network card so a phone on the same Wi-Fi can reach us
SERVER_PORT: int = int(os.environ.get("PORT", "8000"))  # hosts like Render set PORT; locally we use 8000

DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:///./tangent.db")  # SQLite file unless told otherwise
# v2: load backend/.env automatically (python-dotenv); for now export variables in the shell.

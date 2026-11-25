"""Builds the FastAPI app and plugs in every group of routes.
main.py and the tests both import `app` from here."""

from fastapi import FastAPI  # the web framework

from app.database.create_tables import create_all_tables  # makes missing tables
from app.routes.health_routes import health_router  # GET /health
from app.routes.location_routes import location_router  # POST /location

create_all_tables()  # make sure every table exists before the first request arrives

app = FastAPI(title="Tangent")  # the one app object the whole backend shares

app.include_router(health_router)  # makes GET /health available
app.include_router(location_router)  # makes POST /location available

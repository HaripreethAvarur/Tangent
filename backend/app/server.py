"""Builds the FastAPI app and plugs in every group of routes.
main.py and the tests both import `app` from here."""

from fastapi import FastAPI  # the web framework

from app.routes.health_routes import health_router  # GET /health

app = FastAPI(title="Tangent")  # the one app object the whole backend shares

app.include_router(health_router)  # makes GET /health available

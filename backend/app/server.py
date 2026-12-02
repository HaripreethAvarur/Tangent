"""Builds the FastAPI app and plugs in every group of routes, under /v1 and (for older apps) without a prefix.
main.py and the tests both import `app` from here."""

from fastapi import FastAPI  # the web framework

from app.cleanup.regular_cleanup import run_cleanup_in_background  # deletes old positions every 30 s
from app.database.create_tables import create_all_tables  # makes missing tables
from app.routes.about_routes import about_router  # GET /source
from app.routes.about_you_routes import about_you_router  # GET and PUT /about
from app.routes.account_routes import account_router  # delete my account, export my data
from app.routes.chat_routes import chat_router  # GET and POST /chat/{match_id}/messages
from app.routes.event_routes import event_router  # the /events endpoints (conference mode)
from app.routes.friend_routes import friend_router  # the /friends endpoints
from app.routes.health_routes import health_router  # GET /health
from app.routes.location_routes import location_router  # POST and DELETE /location
from app.routes.match_routes import match_router  # pending, answer and connected matches
from app.routes.preference_routes import preference_router  # distance and quiet hours
from app.routes.profile_routes import profile_router  # GET /interest-tags, GET and PUT /profile
from app.routes.safety_routes import safety_router  # block and report
from app.routes.signup_and_login_routes import signup_and_login_router  # signup, login, logout
from app.routes.travel_routes import travel_router  # the /travel endpoints (travel mode)
from app.routes.updates_routes import updates_router  # GET /updates, the one frequent check

create_all_tables()  # make sure every table exists before the first request arrives

app = FastAPI(
    title="Tangent",
    description="Open-source API that buzzes nearby people who share interests, with mutual consent. AGPL-3.0.",
    version="2.1.0",
    lifespan=run_cleanup_in_background,  # the 30 second tidy-up runs alongside the server
)

ALL_ROUTERS = [health_router, about_router, signup_and_login_router, account_router, profile_router, location_router,
               match_router, chat_router, friend_router, event_router, travel_router, updates_router, safety_router,
               preference_router, about_you_router]

for router in ALL_ROUTERS:
    app.include_router(router, prefix="/v1")  # the stable, documented API: /v1/health, /v1/login, ...
    app.include_router(router, include_in_schema=False)  # old paths keep working for apps released before /v1

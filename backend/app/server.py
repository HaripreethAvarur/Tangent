"""Builds the FastAPI app and plugs in every group of routes.
main.py and the tests both import `app` from here."""

from fastapi import FastAPI  # the web framework

from app.cleanup.regular_cleanup import run_cleanup_in_background  # deletes old positions every 30 s
from app.database.create_tables import create_all_tables  # makes missing tables
from app.routes.chat_routes import chat_router  # GET and POST /chat/{match_id}/messages
from app.routes.event_routes import event_router  # the /events endpoints (conference mode)
from app.routes.friend_routes import friend_router  # the /friends endpoints
from app.routes.health_routes import health_router  # GET /health
from app.routes.location_routes import location_router  # POST /location
from app.routes.match_routes import match_router  # pending, answer and connected matches
from app.routes.profile_routes import profile_router  # GET /interest-tags, GET and PUT /profile
from app.routes.signup_and_login_routes import signup_and_login_router  # POST /signup, POST /login
from app.routes.travel_routes import travel_router  # the /travel endpoints (travel mode)
from app.routes.updates_routes import updates_router  # GET /updates, the one frequent check

create_all_tables()  # make sure every table exists before the first request arrives

app = FastAPI(title="Tangent", lifespan=run_cleanup_in_background)  # the one app object; cleanup runs alongside

app.include_router(health_router)  # makes GET /health available
app.include_router(signup_and_login_router)  # makes signup and login available
app.include_router(profile_router)  # makes interest tags and profile available
app.include_router(location_router)  # makes POST /location available
app.include_router(match_router)  # makes the /matches endpoints available
app.include_router(chat_router)  # makes the chat endpoints available
app.include_router(friend_router)  # makes the friend endpoints available
app.include_router(event_router)  # makes the event endpoints available
app.include_router(travel_router)  # makes the travel endpoints available
app.include_router(updates_router)  # makes GET /updates available

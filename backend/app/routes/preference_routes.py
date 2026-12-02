"""GET and PUT /preferences: my discovery distance and quiet hours."""

from fastapi import APIRouter, Depends  # route group and dependencies

from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.preferences.matching_preferences import read_preferences, save_preferences  # the feature
from app.request_and_response_shapes.preference_shapes import MatchingPreferences  # the shape

preference_router = APIRouter()  # holds the routes


@preference_router.get("/preferences")
def get_preferences(user_id: int = Depends(current_user_id)) -> MatchingPreferences:
    return MatchingPreferences(**read_preferences(user_id))


@preference_router.put("/preferences")
def change_preferences(body: MatchingPreferences, user_id: int = Depends(current_user_id)) -> MatchingPreferences:
    """Save my choices; they apply from my next location update."""
    return MatchingPreferences(**save_preferences(user_id, body.model_dump()))

"""POST /location: the logged-in phone reports its current GPS position, which also runs matching."""

from fastapi import APIRouter, Depends  # route group and dependencies

from app.locations.delete_old_locations import delete_old_locations  # forget positions older than 2 minutes
from app.locations.save_latest_location import save_latest_location  # store this position
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.matching.create_matches import create_matches  # pair with nearby people who share interests
from app.request_and_response_shapes.location_shapes import (  # request and response shapes
    LocationRequest,
    LocationSavedResponse,
)

location_router = APIRouter()  # holds the location route


@location_router.post("/location")
def receive_location(
    location_request: LocationRequest, user_id: int = Depends(current_user_id)
) -> LocationSavedResponse:
    """Store the position, clean up old ones, then look for matches. Invalid bodies were already rejected."""
    save_latest_location(  # hand the checked values to the feature function
        user_id=user_id,  # from the token, so nobody can send a position for someone else
        latitude=location_request.latitude,
        longitude=location_request.longitude,
    )
    delete_old_locations()  # the server keeps GPS data for at most 2 minutes
    create_matches(user_id, location_request.latitude, location_request.longitude)  # may create matches
    return LocationSavedResponse(saved=True)  # tells the phone the send worked
    # v2: run matching in the background so the phone gets its answer sooner.

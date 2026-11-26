"""POST /location: the logged-in phone reports its current GPS position."""

from fastapi import APIRouter, Depends  # route group and dependencies

from app.locations.save_latest_location import save_latest_location  # the feature function
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.location_shapes import (  # request and response shapes
    LocationRequest,
    LocationSavedResponse,
)

location_router = APIRouter()  # holds the location route


@location_router.post("/location")
def receive_location(
    location_request: LocationRequest, user_id: int = Depends(current_user_id)
) -> LocationSavedResponse:
    """Store the position for the logged-in user. Invalid bodies were already rejected with a 422."""
    save_latest_location(  # hand the checked values to the feature function
        user_id=user_id,  # from the token, so nobody can send a position for someone else
        latitude=location_request.latitude,
        longitude=location_request.longitude,
    )
    return LocationSavedResponse(saved=True)  # tells the phone the send worked

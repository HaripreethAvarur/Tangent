"""POST /location: the phone reports its current GPS position."""

from fastapi import APIRouter  # a group of routes that server.py plugs into the app

from app.locations.save_latest_location import save_latest_location  # the feature function
from app.request_and_response_shapes.location_shapes import (  # request and response shapes
    LocationRequest,
    LocationSavedResponse,
)

location_router = APIRouter()  # holds the location route


@location_router.post("/location")
def receive_location(location_request: LocationRequest) -> LocationSavedResponse:
    """Store the position and confirm. FastAPI already rejected invalid bodies with a 422."""
    save_latest_location(  # hand the checked values to the feature function
        user_id=location_request.user_id,
        latitude=location_request.latitude,
        longitude=location_request.longitude,
    )
    return LocationSavedResponse(saved=True)  # tells the phone the send worked

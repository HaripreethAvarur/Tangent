"""POST /location reports the phone's GPS position and runs matching; DELETE /location pauses discovery."""

from fastapi import APIRouter, BackgroundTasks, Depends  # route group, work after the answer, dependencies

from app.locations.delete_old_locations import delete_old_locations  # forget positions older than 2 minutes
from app.locations.forget_my_location import forget_my_location  # forget my position right now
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
    location_request: LocationRequest, background_tasks: BackgroundTasks, user_id: int = Depends(current_user_id)
) -> LocationSavedResponse:
    """Store the position, clean up old ones, then look for matches. Invalid bodies were already rejected."""
    save_latest_location(  # hand the checked values to the feature function
        user_id=user_id,  # from the token, so nobody can send a position for someone else
        latitude=location_request.latitude,
        longitude=location_request.longitude,
    )
    delete_old_locations()  # the server keeps GPS data for at most 2 minutes
    background_tasks.add_task(create_matches, user_id, location_request.latitude, location_request.longitude)  # runs after the answer
    return LocationSavedResponse(saved=True)  # tells the phone the send worked


@location_router.delete("/location")
def stop_sharing_location(user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Pause discovery: my position is deleted at once, so nobody can be matched with me until I send again."""
    forget_my_location(user_id)
    return {"deleted": True}

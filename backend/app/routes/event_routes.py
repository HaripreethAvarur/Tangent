"""The /events endpoints: create, join with a code, see my event, leave."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.events.create_and_join_event import create_event, join_event, leave_event, read_my_event  # event features
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.event_shapes import CreateEventRequest, CurrentEventResponse, Event, JoinEventRequest

event_router = APIRouter()  # holds the event routes


@event_router.post("/events")
def make_event(body: CreateEventRequest, user_id: int = Depends(current_user_id)) -> Event:
    """Create an event; the creator is put in it and gets the join code to share."""
    return Event(**create_event(user_id, body.name, body.duration_days, body.is_online))


@event_router.post("/events/join")
def join_with_code(body: JoinEventRequest, user_id: int = Depends(current_user_id)) -> Event:
    """Join a running event. Leaves any other event first."""
    try:
        return Event(**join_event(user_id, body.join_code))
    except LookupError:
        raise HTTPException(status_code=404, detail="No running event with that code") from None  # hide internal error details


@event_router.get("/events/current")
def my_event(user_id: int = Depends(current_user_id)) -> CurrentEventResponse:
    """The event I am in, or null for campus mode."""
    event = read_my_event(user_id)
    return CurrentEventResponse(event=Event(**event) if event else None)


@event_router.post("/events/leave")
def leave(user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Back to campus mode."""
    leave_event(user_id)
    return {"left": True}

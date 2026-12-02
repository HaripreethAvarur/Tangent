"""The /travel endpoints: the two switches, reporting a city, and friends in my city."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.travel_shapes import CityReport, FriendInCity, FriendsHereResponse, TravelSettings
from app.travel.friends_in_my_city import friends_in_my_city  # who is here
from app.travel.report_city import report_city  # store my city
from app.travel.travel_settings import read_travel_settings, save_travel_settings  # the switches

travel_router = APIRouter()  # holds the travel routes


@travel_router.get("/travel/settings")
def get_settings(user_id: int = Depends(current_user_id)) -> TravelSettings:
    return TravelSettings(**read_travel_settings(user_id))


@travel_router.put("/travel/settings")
def change_settings(body: TravelSettings, user_id: int = Depends(current_user_id)) -> TravelSettings:
    """Turning both switches off deletes my stored city straight away."""
    return TravelSettings(**save_travel_settings(user_id, body.travelling, body.visible_to_visiting_friends))


@travel_router.post("/travel/city")
def tell_my_city(body: CityReport, user_id: int = Depends(current_user_id)) -> FriendsHereResponse:
    """Store my city (only with a switch on) and answer with friends here if I am travelling."""
    try:
        report_city(user_id, body.city, body.region, body.country)
    except PermissionError as reason:
        raise HTTPException(status_code=403, detail=str(reason)) from None  # hide internal error details
    return get_friends_here(user_id)


@travel_router.get("/travel/friends-here")
def get_friends_here(user_id: int = Depends(current_user_id)) -> FriendsHereResponse:
    found = friends_in_my_city(user_id)
    return FriendsHereResponse(city_label=found["city_label"], friends=[FriendInCity(**friend) for friend in found["friends"]])

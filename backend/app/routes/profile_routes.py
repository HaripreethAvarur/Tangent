"""GET /interest-tags, GET /profile and PUT /profile. All need a logged-in user."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.interests.interest_tag_list import INTEREST_TAGS  # the fixed tag list
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.profile.read_profile import read_profile  # reads name, email and tags
from app.profile.update_profile import find_unknown_tags, update_profile  # checks and saves changes
from app.request_and_response_shapes.profile_shapes import (  # request and response shapes
    InterestTagListResponse,
    ProfileResponse,
    ProfileUpdateRequest,
)

profile_router = APIRouter()  # holds the three routes


@profile_router.get("/interest-tags")
def list_interest_tags(user_id: int = Depends(current_user_id)) -> InterestTagListResponse:
    """Every tag the user may choose from."""
    return InterestTagListResponse(interest_tags=INTEREST_TAGS)


@profile_router.get("/profile")
def get_my_profile(user_id: int = Depends(current_user_id)) -> ProfileResponse:
    """The logged-in user's own profile."""
    return ProfileResponse(**read_profile(user_id))  # ** spreads the dictionary into the fields


@profile_router.put("/profile")
def change_my_profile(
    profile_update: ProfileUpdateRequest, user_id: int = Depends(current_user_id)
) -> ProfileResponse:
    """Save a new first name and tags, then answer with the updated profile."""
    unknown_tags = find_unknown_tags(profile_update.interest_tags)  # anything not in the fixed list?
    if unknown_tags:
        raise HTTPException(status_code=400, detail=f"Unknown interest tags: {', '.join(unknown_tags)}")
    update_profile(user_id, profile_update.first_name, profile_update.interest_tags)
    return ProfileResponse(**read_profile(user_id))

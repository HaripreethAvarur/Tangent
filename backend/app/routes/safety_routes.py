"""The /safety endpoints: block, report, see who I blocked, unblock."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.safety_shapes import BlockedPerson, BlockRequest, ReportRequest, SafetyOverviewResponse
from app.safety.blocks import block_connection, read_my_blocks, unblock  # blocking
from app.safety.reports import REPORT_REASONS, report_connection  # reporting

safety_router = APIRouter()  # holds the safety routes


@safety_router.get("/safety")
def safety_overview(user_id: int = Depends(current_user_id)) -> SafetyOverviewResponse:
    """People I blocked, and the reasons the app offers for a report."""
    return SafetyOverviewResponse(blocked=[BlockedPerson(**person) for person in read_my_blocks(user_id)], report_reasons=REPORT_REASONS)


@safety_router.post("/safety/block")
def block(body: BlockRequest, user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Block the other person of a connection: no more matches, chat or friendship, for either side."""
    try:
        block_connection(user_id, body.connection_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Connection not found") from None  # hide internal error details
    return {"blocked": True}


@safety_router.post("/safety/report")
def report(body: ReportRequest, user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Report the other person of a connection to the maintainers. They are blocked at the same time."""
    try:
        report_connection(user_id, body.connection_id, body.reason, body.details)
    except LookupError:
        raise HTTPException(status_code=404, detail="Connection not found") from None  # hide internal error details
    return {"reported": True, "blocked": True}


@safety_router.delete("/safety/blocks/{block_id}")
def remove_block(block_id: int, user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Unblock someone I blocked. The connection and chat come back."""
    try:
        unblock(user_id, block_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Block not found") from None  # hide internal error details
    return {"unblocked": True}

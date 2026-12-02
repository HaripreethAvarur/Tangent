"""POST /account/delete and GET /account/export: people control their own data."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.accounts.delete_account import delete_account  # removes everything
from app.accounts.export_my_data import export_my_data  # everything kept about me
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.account_shapes import DeleteAccountRequest  # email and password

account_router = APIRouter()  # holds the account routes


@account_router.post("/account/delete")
def delete_my_account(body: DeleteAccountRequest, user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Delete my account and all its data. Cannot be undone."""
    try:
        delete_account(user_id, body.email, body.password)
    except PermissionError as reason:
        raise HTTPException(status_code=403, detail=str(reason)) from None  # hide internal error details
    return {"deleted": True}


@account_router.get("/account/export")
def download_my_data(user_id: int = Depends(current_user_id)) -> dict:
    """Everything the server keeps about me, as JSON."""
    return export_my_data(user_id)

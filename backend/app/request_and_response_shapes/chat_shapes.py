"""Shapes of the data for the two chat endpoints."""

from datetime import datetime  # message timestamps

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks JSON against these shapes

from app.settings import MAX_CHAT_MESSAGE_CHARACTERS  # 500


class SendMessageRequest(BaseModel):
    """What the phone sends: the text only. Who sent it comes from the login token."""

    model_config = ConfigDict(str_strip_whitespace=True)  # "  hi  " becomes "hi"; only spaces becomes empty
    text: str = Field(min_length=1, max_length=MAX_CHAT_MESSAGE_CHARACTERS)  # no empty messages, at most 500 characters


class ChatMessage(BaseModel):
    """One message as the phone sees it."""

    id: int  # the phone sends the newest id back as after_id
    text: str
    sent_by_me: bool  # decides which side of the screen the bubble goes on
    created_at: datetime  # sent as text like "2026-11-30T18:04:05Z"


class ChatMessageListResponse(BaseModel):
    """Messages newer than after_id, oldest first."""

    messages: list[ChatMessage]

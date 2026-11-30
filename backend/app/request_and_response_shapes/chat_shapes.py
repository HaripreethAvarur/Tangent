"""Shapes of the data for the /chat endpoints."""

from datetime import datetime  # when a message was sent

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks JSON against these shapes

from app.settings import MAX_CHAT_MESSAGE_CHARACTERS  # 500


class SendMessageRequest(BaseModel):
    """What the phone sends to post one message."""

    model_config = ConfigDict(str_strip_whitespace=True)  # "  hi  " becomes "hi", and "   " becomes empty
    text: str = Field(min_length=1, max_length=MAX_CHAT_MESSAGE_CHARACTERS)  # empty or too long gives 422


class ChatMessage(BaseModel):
    """One message as a phone sees it. Says whether I sent it, never who the sender is by id."""

    id: int  # also the order; the phone asks for messages after the last id it has
    text: str
    sent_by_me: bool  # true for my own messages, false for the other person's
    created_at: datetime  # UTC


class ChatMessageListResponse(BaseModel):
    messages: list[ChatMessage]  # oldest first

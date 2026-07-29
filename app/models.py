from enum import StrEnum

from pydantic import BaseModel, Field


class SupportIntent(StrEnum):
    BILLING = "billing"
    TECHNICAL = "technical"
    GENERAL = "general"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(min_length=1, max_length=100)


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    intent: SupportIntent

    
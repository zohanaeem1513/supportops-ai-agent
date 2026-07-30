from enum import StrEnum
from typing import Literal
from pydantic import BaseModel, Field


class SupportIntent(StrEnum):
    BILLING = "billing"
    TECHNICAL = "technical"
    GENERAL = "general"
    TICKET = "ticket"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(min_length=1, max_length=100)


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    intent: SupportIntent

class ConversationMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ConversationHistoryResponse(BaseModel):
    session_id: str
    messages: list[ConversationMessage]  

class TicketPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


class TicketCreateRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    subject: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=5000)
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketResponse(BaseModel):
    ticket_id: str
    session_id: str
    subject: str
    description: str
    priority: TicketPriority
    status: TicketStatus
    created_at: str

    
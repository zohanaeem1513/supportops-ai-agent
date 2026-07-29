from typing import TypedDict

from app.models import SupportIntent


class AgentState(TypedDict):
    message: str
    session_id: str
    intent: SupportIntent | None
    reply: str
from typing import  NotRequired, TypedDict

from app.models import SupportIntent


class AgentState(TypedDict):
    message: str
    session_id: str
    intent: SupportIntent | None
    reply: str
    contextual_query: NotRequired[str]
    intent_confidence: NotRequired[float]
    is_out_of_domain: NotRequired[bool]
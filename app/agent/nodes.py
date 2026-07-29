from app.agent.state import AgentState
from app.intent_router import detect_intent
from app.models import SupportIntent


def classify_intent(
    state: AgentState,
) -> dict[str, SupportIntent]:
    message = state["message"]
    detected_intent = detect_intent(message)

    return {"intent": detected_intent}


def billing_response(
    _state: AgentState,
) -> dict[str, str]:
    return {
        "reply": (
            "I identified this as a billing request. "
            "I can help with payments, invoices, charges, or refunds."
        )
    }


def technical_response(
    _state: AgentState,
) -> dict[str, str]:
    return {
        "reply": (
            "I identified this as a technical request. "
            "I can help with errors, login problems, or application issues."
        )
    }


def general_response(
    _state: AgentState,
) -> dict[str, str]:
    return {
        "reply": (
            "I identified this as a general request. "
            "Please provide more details so I can assist you."
        )
    }

'''classify_intent updates intent.
billing_response updates reply.
technical_response updates reply.
general_response updates reply.'''
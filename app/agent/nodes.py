from app.agent.state import AgentState
from app.agent.intent_classifier import intent_classifier
from app.models import SupportIntent


def classify_intent(
    state: AgentState,
) -> dict[str, SupportIntent]:
    message = state["message"]
    predicted_intent = intent_classifier.predict(message)

    return {"intent": predicted_intent}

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
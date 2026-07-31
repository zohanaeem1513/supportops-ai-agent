from app.agent.intent_classifier import intent_classifier
from app.agent.knowledge_retriever import knowledge_retriever
from app.agent.state import AgentState
from app.models import SupportIntent, TicketCreateRequest
from app.agent.ticket_store import ticket_store
from app.agent.context import build_contextual_query
from app.agent.sqlite_memory import conversation_memory

def classify_intent(
    state: AgentState,
) -> dict[str, SupportIntent | str | float | bool]:
    history = conversation_memory.get_messages(
        state["session_id"]
    )

    contextual_query = build_contextual_query(
        current_message=state["message"],
        history=history,
    )

    prediction = intent_classifier.predict_with_confidence(
    contextual_query
)

    return {
    "intent": prediction.intent,
    "intent_confidence": prediction.confidence,
    "contextual_query": contextual_query,
    "is_out_of_domain": prediction.is_out_of_domain,
}


def _build_knowledge_response(
    state: AgentState,
    category: SupportIntent,
    fallback_reply: str,
) -> dict[str, str]:
    results = knowledge_retriever.search(
                query=state.get(
            "contextual_query",
            state["message"],
        ),
        category=category.value,
    )

    if not results:
        return {"reply": fallback_reply}

    article = results[0]

    return {
        "reply": (
            f"{article['content']}\n\n"
            f"Source: {article['source']}"
        )
    }


def billing_response(
    state: AgentState,
) -> dict[str, str]:
    return _build_knowledge_response(
        state=state,
        category=SupportIntent.BILLING,
        fallback_reply=(
            "I identified this as a billing request. "
            "I can help with payments, invoices, charges, or refunds."
        ),
    )


def technical_response(
    state: AgentState,
) -> dict[str, str]:
    return _build_knowledge_response(
        state=state,
        category=SupportIntent.TECHNICAL,
        fallback_reply=(
            "I identified this as a technical request. "
            "I can help with errors, login problems, or application issues."
        ),
    )


def general_response(
    state: AgentState,
) -> dict[str, str]:
    return _build_knowledge_response(
        state=state,
        category=SupportIntent.GENERAL,
        fallback_reply=(
            "I identified this as a general request. "
            "Please provide more details so I can assist you."
        ),
    )

def ticket_response(
    state: AgentState,
) -> dict[str, str]:
    request = TicketCreateRequest(
        session_id=state["session_id"],
        subject=state["message"][:200],
        description=state["message"],
    )

    ticket = ticket_store.create_ticket(request)

    return {
        "reply": (
            f"Support ticket {ticket.ticket_id} was created. "
            f"Priority: {ticket.priority.value}. "
            f"Status: {ticket.status.value}."
        )
    }


def escalation_response(
    state: AgentState,
) -> dict[str, str]:
    return {
        "reply": (
            "I’m not confident that I understood your request. "
            "Please rephrase it with more details or contact a support agent."
        )
    }

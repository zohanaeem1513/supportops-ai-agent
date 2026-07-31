from fastapi.testclient import TestClient
import re
from app.main import app
from uuid import UUID

client = TestClient(app)


@app.get("/test-unexpected-error")
def raise_unexpected_error() -> None:
    raise RuntimeError("private database password")


def test_unexpected_error_returns_safe_response() -> None:
    safe_client = TestClient(
        app,
        raise_server_exceptions=False,
    )

    # Send request first and store its response
    response = safe_client.get(
        "/test-unexpected-error"
    )

    # Now response can safely be used
    request_id = response.headers.get("X-Request-ID")

    assert response.status_code == 500
    assert response.json() == {
        "detail": (
            "An unexpected server error occurred. "
            "Please try again later."
        )
    }

    assert "private database password" not in response.text
    assert request_id is not None
    UUID(request_id)

def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_chat_general_intent() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "Hello SupportOps",
            "session_id": "zoha-001",
        },
    )

    assert response.status_code == 200
    response_data = response.json()

    assert response_data["session_id"] == "zoha-001"
    assert response_data["intent"] == "general"
    assert "SupportOps assists customers" in response_data["reply"]
    assert "Source: SupportOps Service Guide" in response_data["reply"]

def test_chat_billing_intent() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "I need a refund for my payment",
            "session_id": "zoha-002",
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "billing"


def test_chat_technical_intent() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "I cannot login because of an error",
            "session_id": "zoha-003",
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "technical"


def test_chat_rejects_empty_message() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "",
            "session_id": "zoha-004",
        },
    )

    assert response.status_code == 422



def test_chat_stores_conversation_history() -> None:
    session_id = "history-test-001"
    client.delete(f"/sessions/{session_id}/history")
    user_message = "My payment failed"

    chat_response = client.post(
        "/chat",
        json={
            "message": user_message,
            "session_id": session_id,
        },
    )

    assert chat_response.status_code == 200

    history_response = client.get(
        f"/sessions/{session_id}/history"
    )

    assert history_response.status_code == 200
    assert history_response.json() == {
        "session_id": session_id,
        "messages": [
            {
                "role": "user",
                "content": user_message,
            },
            {
                "role": "assistant",
                "content": chat_response.json()["reply"],
            },
        ],
    }


def test_unknown_session_has_empty_history() -> None:
    response = client.get(
        "/sessions/unknown-session/history"
    )

    assert response.status_code == 200
    assert response.json() == {
        "session_id": "unknown-session",
        "messages": [],
    }  
def test_clear_conversation_history() -> None:
    session_id = "clear-history-test"

    chat_response = client.post(
        "/chat",
        json={
            "message": "I need a refund",
            "session_id": session_id,
        },
    )

    assert chat_response.status_code == 200

    delete_response = client.delete(
        f"/sessions/{session_id}/history"
    )

    assert delete_response.status_code == 200
    assert delete_response.json() == {
        "message": "Conversation history cleared",
        "session_id": session_id,
    }

    history_response = client.get(
        f"/sessions/{session_id}/history"
    )

    assert history_response.status_code == 200
    assert history_response.json() == {
        "session_id": session_id,
        "messages": [],
    }      


def test_create_and_get_ticket() -> None:
    create_response = client.post(
        "/tickets",
        json={
            "session_id": "ticket-session-1",
            "subject": "Login problem",
            "description": "I cannot access my account",
            "priority": "high",
        },
    )

    assert create_response.status_code == 201

    created_ticket = create_response.json()

    assert created_ticket["ticket_id"].startswith("TKT-")
    assert created_ticket["status"] == "open"
    assert created_ticket["priority"] == "high"

    get_response = client.get(
        f"/tickets/{created_ticket['ticket_id']}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == created_ticket


def test_get_unknown_ticket_returns_404() -> None:
    response = client.get("/tickets/TKT-DOES-NOT-EXIST")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Ticket not found"
    }


def test_create_ticket_rejects_invalid_request() -> None:
    response = client.post(
        "/tickets",
        json={
            "session_id": "ticket-session-2",
            "subject": "Hi",
            "description": "Bad",
        },
    )

    assert response.status_code == 422    


def test_chat_creates_retrievable_ticket() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "Please create a support ticket",
            "session_id": "agent-ticket-session",
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["intent"] == "ticket"

    ticket_match = re.search(
        r"TKT-[A-F0-9]{8}",
        response_data["reply"],
    )

    assert ticket_match is not None

    ticket_id = ticket_match.group()

    ticket_response = client.get(f"/tickets/{ticket_id}")

    assert ticket_response.status_code == 200
    assert ticket_response.json()["ticket_id"] == ticket_id
    assert ticket_response.json()["status"] == "open"  



def test_chat_uses_previous_message_context() -> None:
    session_id = "context-aware-test"

    client.delete(f"/sessions/{session_id}/history")

    first_response = client.post(
        "/chat",
        json={
            "message": "My card was charged twice",
            "session_id": session_id,
        },
    )

    assert first_response.status_code == 200
    assert first_response.json()["intent"] == "billing"

    follow_up_response = client.post(
        "/chat",
        json={
            "message": "Can you help me resolve it?",
            "session_id": session_id,
        },
    )

    assert follow_up_response.status_code == 200

    response_data = follow_up_response.json()

    assert response_data["intent"] == "billing"
    assert "charged twice" in response_data["reply"].lower()
    assert "Source: SupportOps Billing Guide" in response_data["reply"]

    history_response = client.get(
        f"/sessions/{session_id}/history"
    )

    assert history_response.status_code == 200
    assert len(history_response.json()["messages"]) == 4      



def test_health_response_includes_valid_request_id() -> None:
    response = client.get("/health")

    request_id = response.headers.get("X-Request-ID")

    assert response.status_code == 200
    assert request_id is not None

    # Raises an error if request_id is not a valid UUID
    UUID(request_id)    


def test_each_request_gets_unique_request_id() -> None:
    first_response = client.get("/health")
    second_response = client.get("/health")

    first_id = first_response.headers["X-Request-ID"]
    second_id = second_response.headers["X-Request-ID"]

    assert first_id != second_id    
    
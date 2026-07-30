from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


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
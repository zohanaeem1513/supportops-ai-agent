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
    assert response.json() == {
    "reply": (
        "I identified this as a general request. "
        "Please provide more details so I can assist you."
    ),
    "session_id": "zoha-001",
    "intent": "general",
}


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
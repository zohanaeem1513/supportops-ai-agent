from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_chat_success() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "Hello SupportOps",
            "session_id": "zoha-001",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "reply": "You said: Hello SupportOps",
        "session_id": "zoha-001",
    }


def test_chat_rejects_empty_message() -> None:
    response = client.post(
        "/chat",
        json={
            "message": "",
            "session_id": "zoha-001",
        },
    )

    assert response.status_code == 422
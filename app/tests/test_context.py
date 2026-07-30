from app.agent.context import build_contextual_query
from app.agent.memory import ConversationMessage


def test_context_is_added_for_follow_up_message() -> None:
    history: list[ConversationMessage] = [
        {
            "role": "user",
            "content": "I have an invoice problem",
        },
        {
            "role": "assistant",
            "content": "How can I help?",
        },
    ]

    result = build_contextual_query(
        "Where can I download it?",
        history,
    )

    assert result == (
        "Previous customer message: I have an invoice problem\n"
        "Current follow-up message: Where can I download it?"
    )


def test_standalone_message_remains_unchanged() -> None:
    history: list[ConversationMessage] = [
        {
            "role": "user",
            "content": "I cannot log in",
        }
    ]

    result = build_contextual_query(
        "I need a refund",
        history,
    )

    assert result == "I need a refund"


def test_context_uses_latest_user_message() -> None:
    history: list[ConversationMessage] = [
        {
            "role": "user",
            "content": "My payment failed",
        },
        {
            "role": "assistant",
            "content": "Please provide more information",
        },
        {
            "role": "user",
            "content": "I was charged twice",
        },
    ]

    result = build_contextual_query(
        "Can you check it again?",
        history,
    )

    assert "I was charged twice" in result
    assert "My payment failed" not in result
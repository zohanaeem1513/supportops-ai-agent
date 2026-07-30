import re

from app.agent.memory import ConversationMessage


REFERENCE_WORDS = {
    "it",
    "this",
    "that",
    "these",
    "those",
    "them",
    "there",
    "same",
    "again",
}

FOLLOW_UP_PHRASES = (
    "what about",
    "how about",
    "and what",
)


def _is_follow_up(message: str) -> bool:
    words = set(
        re.findall(
            r"[a-z]+",
            message.lower(),
        )
    )

    if words.intersection(REFERENCE_WORDS):
        return True

    normalized_message = message.lower().strip()

    return normalized_message.startswith(FOLLOW_UP_PHRASES)


def build_contextual_query(
    current_message: str,
    history: list[ConversationMessage],
) -> str:
    if not history or not _is_follow_up(current_message):
        return current_message

    previous_user_messages = [
        message["content"]
        for message in history
        if message["role"] == "user"
    ]

    if not previous_user_messages:
        return current_message

    previous_message = previous_user_messages[-1]

    return (
        f"Previous customer message: {previous_message}\n"
        f"Current follow-up message: {current_message}"
    )
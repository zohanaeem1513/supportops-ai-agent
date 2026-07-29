from threading import Lock
from typing import Literal, TypedDict


class ConversationMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class ConversationMemory:
    def __init__(self) -> None:
        self._conversations: dict[str, list[ConversationMessage]] = {}
        self._lock = Lock()

    def add_message(
        self,
        session_id: str,
        role: Literal["user", "assistant"],
        content: str,
    ) -> None:
        message: ConversationMessage = {
            "role": role,
            "content": content,
        }

        with self._lock:
            history = self._conversations.setdefault(session_id, [])
            history.append(message)

    def get_messages(
        self,
        session_id: str,
    ) -> list[ConversationMessage]:
        with self._lock:
            return list(self._conversations.get(session_id, []))

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._conversations.pop(session_id, None)


conversation_memory = ConversationMemory()
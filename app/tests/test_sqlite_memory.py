from pathlib import Path

from app.agent.sqlite_memory import SQLiteConversationMemory


def test_sqlite_memory_persists_messages(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "conversations.db"

    first_memory = SQLiteConversationMemory(database_path)
    first_memory.add_message("session-1", "user", "Hello")
    first_memory.add_message(
        "session-1",
        "assistant",
        "How can I help?",
    )

    second_memory = SQLiteConversationMemory(database_path)

    assert second_memory.get_messages("session-1") == [
        {
            "role": "user",
            "content": "Hello",
        },
        {
            "role": "assistant",
            "content": "How can I help?",
        },
    ]


def test_sqlite_memory_clears_only_selected_session(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "conversations.db"
    memory = SQLiteConversationMemory(database_path)

    memory.add_message("session-1", "user", "First session")
    memory.add_message("session-2", "user", "Second session")

    memory.clear("session-1")

    assert memory.get_messages("session-1") == []
    assert memory.get_messages("session-2") == [
        {
            "role": "user",
            "content": "Second session",
        }
    ]
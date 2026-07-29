from app.agent.memory import ConversationMemory


def test_memory_stores_messages() -> None:
    memory = ConversationMemory()

    memory.add_message("session-1", "user", "Hello")
    memory.add_message("session-1", "assistant", "How can I help?")

    assert memory.get_messages("session-1") == [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "How can I help?"},
    ]


def test_memory_separates_sessions() -> None:
    memory = ConversationMemory()

    memory.add_message("session-1", "user", "Billing question")
    memory.add_message("session-2", "user", "Technical question")

    assert memory.get_messages("session-1") == [
        {"role": "user", "content": "Billing question"}
    ]
    assert memory.get_messages("session-2") == [
        {"role": "user", "content": "Technical question"}
    ]


def test_memory_clears_session() -> None:
    memory = ConversationMemory()

    memory.add_message("session-1", "user", "Hello")
    memory.clear("session-1")

    assert memory.get_messages("session-1") == []
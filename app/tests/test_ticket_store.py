from pathlib import Path

from app.agent.ticket_store import SQLiteTicketStore
from app.models import (
    TicketCreateRequest,
    TicketPriority,
    TicketStatus,
)


def test_ticket_store_creates_ticket(
    tmp_path: Path,
) -> None:
    store = SQLiteTicketStore(tmp_path / "tickets.db")

    request = TicketCreateRequest(
        session_id="session-1",
        subject="Login problem",
        description="I cannot access my account",
    )

    ticket = store.create_ticket(request)

    assert ticket.ticket_id.startswith("TKT-")
    assert ticket.session_id == "session-1"
    assert ticket.subject == "Login problem"
    assert ticket.priority == TicketPriority.MEDIUM
    assert ticket.status == TicketStatus.OPEN
    assert ticket.created_at


def test_ticket_store_persists_ticket(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "tickets.db"

    first_store = SQLiteTicketStore(database_path)
    created_ticket = first_store.create_ticket(
        TicketCreateRequest(
            session_id="session-2",
            subject="Payment issue",
            description="My payment was charged twice",
            priority=TicketPriority.HIGH,
        )
    )

    second_store = SQLiteTicketStore(database_path)
    retrieved_ticket = second_store.get_ticket(
        created_ticket.ticket_id
    )

    assert retrieved_ticket == created_ticket


def test_ticket_store_returns_none_for_unknown_ticket(
    tmp_path: Path,
) -> None:
    store = SQLiteTicketStore(tmp_path / "tickets.db")

    assert store.get_ticket("TKT-UNKNOWN") is None
    
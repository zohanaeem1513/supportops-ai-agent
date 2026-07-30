import os
import sqlite3
from pathlib import Path
from threading import Lock
from uuid import uuid4

from app.models import (
    TicketCreateRequest,
    TicketResponse,
    TicketStatus,
)


class SQLiteTicketStore:
    def __init__(
        self,
        database_path: str | Path,
    ) -> None:
        self._database_path = str(database_path)
        self._lock = Lock()
        self._create_table()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_table(self) -> None:
        with self._lock:
            with self._connect() as connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS support_tickets (
                        ticket_id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL,
                        subject TEXT NOT NULL,
                        description TEXT NOT NULL,
                        priority TEXT NOT NULL,
                        status TEXT NOT NULL,
                        created_at TEXT NOT NULL
                            DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )

    def create_ticket(
        self,
        request: TicketCreateRequest,
    ) -> TicketResponse:
        ticket_id = f"TKT-{uuid4().hex[:8].upper()}"
        status = TicketStatus.OPEN

        with self._lock:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO support_tickets (
                        ticket_id,
                        session_id,
                        subject,
                        description,
                        priority,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ticket_id,
                        request.session_id,
                        request.subject,
                        request.description,
                        request.priority.value,
                        status.value,
                    ),
                )

                row = connection.execute(
                    """
                    SELECT *
                    FROM support_tickets
                    WHERE ticket_id = ?
                    """,
                    (ticket_id,),
                ).fetchone()

        if row is None:
            raise RuntimeError("Ticket was not created")

        return TicketResponse(**dict(row))

    def get_ticket(
        self,
        ticket_id: str,
    ) -> TicketResponse | None:
        with self._lock:
            with self._connect() as connection:
                row = connection.execute(
                    """
                    SELECT *
                    FROM support_tickets
                    WHERE ticket_id = ?
                    """,
                    (ticket_id,),
                ).fetchone()

        if row is None:
            return None

        return TicketResponse(**dict(row))


ticket_store = SQLiteTicketStore(
    os.getenv(
        "SUPPORTOPS_DATABASE_PATH",
        "supportops.db",
    )
)
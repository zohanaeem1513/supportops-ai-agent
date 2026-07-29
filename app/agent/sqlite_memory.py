import sqlite3
import os
from pathlib import Path
from threading import Lock
from typing import Literal

from app.agent.memory import ConversationMessage


class SQLiteConversationMemory:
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
                    CREATE TABLE IF NOT EXISTS conversation_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        role TEXT NOT NULL
                            CHECK (role IN ('user', 'assistant')),
                        content TEXT NOT NULL
                    )
                    """
                )

    def add_message(
        self,
        session_id: str,
        role: Literal["user", "assistant"],
        content: str,
    ) -> None:
        with self._lock:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO conversation_messages (
                        session_id,
                        role,
                        content
                    )
                    VALUES (?, ?, ?)
                    """,
                    (session_id, role, content),
                )

    def get_messages(
        self,
        session_id: str,
    ) -> list[ConversationMessage]:
        with self._lock:
            with self._connect() as connection:
                rows = connection.execute(
                    """
                    SELECT role, content
                    FROM conversation_messages
                    WHERE session_id = ?
                    ORDER BY id
                    """,
                    (session_id,),
                ).fetchall()

        return [
            {
                "role": row["role"],
                "content": row["content"],
            }
            for row in rows
        ]

    def clear(self, session_id: str) -> None:
        with self._lock:
            with self._connect() as connection:
                connection.execute(
                    """
                    DELETE FROM conversation_messages
                    WHERE session_id = ?
                    """,
                    (session_id,),
                )
conversation_memory = SQLiteConversationMemory(
    os.getenv(
        "SUPPORTOPS_DATABASE_PATH",
        "supportops.db",
    )
)                
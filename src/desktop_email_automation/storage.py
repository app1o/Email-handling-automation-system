import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional


@dataclass
class MessageRecord:
    id: int
    message_id: str
    sender: str
    recipient: str
    subject: str
    snippet: str
    body: str
    received_at: str
    processed_at: Optional[str]
    reply_text: Optional[str]
    reply_sent_at: Optional[str]
    status: str


class Storage:
    def __init__(self, database_path: str):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_database()

    def _connect(self):
        return sqlite3.connect(str(self.database_path), check_same_thread=False)

    def _ensure_database(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id TEXT UNIQUE,
                    thread_id TEXT,
                    sender TEXT,
                    recipient TEXT,
                    subject TEXT,
                    snippet TEXT,
                    body TEXT,
                    received_at TEXT,
                    processed_at TEXT,
                    reply_text TEXT,
                    reply_sent_at TEXT,
                    status TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS service_status (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TEXT
                )
                """
            )
            conn.commit()

    def save_message_record(self, message: dict, reply_text: str, status: str) -> None:
        with self._connect() as conn:
            now = datetime.utcnow().isoformat() + "Z"
            conn.execute(
                """
                INSERT OR IGNORE INTO messages (
                    message_id,
                    thread_id,
                    sender,
                    recipient,
                    subject,
                    snippet,
                    body,
                    received_at,
                    processed_at,
                    reply_text,
                    reply_sent_at,
                    status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    message.get("id"),
                    message.get("threadId"),
                    message.get("sender"),
                    message.get("recipient"),
                    message.get("subject"),
                    message.get("snippet"),
                    message.get("body"),
                    message.get("received_at"),
                    now,
                    reply_text,
                    now,
                    status,
                ),
            )
            conn.commit()

    def is_message_processed(self, message_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM messages WHERE message_id = ? LIMIT 1",
                (message_id,),
            )
            return cursor.fetchone() is not None

    def get_records(self) -> List[MessageRecord]:
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT id, message_id, sender, recipient, subject, snippet, body, received_at, processed_at, reply_text, reply_sent_at, status FROM messages ORDER BY received_at DESC"
            )
            rows = cursor.fetchall()
        return [
            MessageRecord(
                id=row[0],
                message_id=row[1],
                sender=row[2],
                recipient=row[3],
                subject=row[4],
                snippet=row[5],
                body=row[6],
                received_at=row[7],
                processed_at=row[8],
                reply_text=row[9],
                reply_sent_at=row[10],
                status=row[11],
            )
            for row in rows
        ]

    def save_service_status(self, key: str, value: str) -> None:
        with self._connect() as conn:
            now = datetime.utcnow().isoformat() + "Z"
            conn.execute(
                "INSERT INTO service_status (key, value, updated_at) VALUES (?, ?, ?)"
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
                (key, value, now),
            )
            conn.commit()

    def get_service_status(self, key: str) -> Optional[str]:
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT value FROM service_status WHERE key = ? LIMIT 1",
                (key,),
            )
            result = cursor.fetchone()
            return result[0] if result else None

"""SQLite-backed transcription history."""

import sqlite3
import time
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class HistoryEntry:
    id: int
    text: str
    timestamp: float
    duration_s: float
    model: str
    language: str

    @property
    def time_str(self) -> str:
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.timestamp))


class HistoryDB:
    def __init__(self, db_path: Path):
        self.conn = sqlite3.connect(str(db_path))
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                timestamp REAL NOT NULL,
                duration_s REAL NOT NULL DEFAULT 0,
                model TEXT NOT NULL DEFAULT '',
                language TEXT NOT NULL DEFAULT 'en'
            )
        """)
        self.conn.commit()

    def add(self, text: str, duration_s: float = 0, model: str = "", language: str = "en") -> int:
        cur = self.conn.execute(
            "INSERT INTO history (text, timestamp, duration_s, model, language) VALUES (?, ?, ?, ?, ?)",
            (text, time.time(), duration_s, model, language),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_recent(self, limit: int = 50) -> List[HistoryEntry]:
        rows = self.conn.execute(
            "SELECT id, text, timestamp, duration_s, model, language FROM history ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [HistoryEntry(*r) for r in rows]

    def search(self, query: str, limit: int = 50) -> List[HistoryEntry]:
        rows = self.conn.execute(
            "SELECT id, text, timestamp, duration_s, model, language FROM history WHERE text LIKE ? ORDER BY timestamp DESC LIMIT ?",
            (f"%{query}%", limit),
        ).fetchall()
        return [HistoryEntry(*r) for r in rows]

    def delete(self, entry_id: int):
        self.conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))
        self.conn.commit()

    def update_text(self, entry_id: int, new_text: str):
        self.conn.execute("UPDATE history SET text = ? WHERE id = ?", (new_text, entry_id))
        self.conn.commit()

    def count(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]

    def prune(self, keep: int = 500):
        count = self.count()
        if count > keep:
            self.conn.execute(
                "DELETE FROM history WHERE id IN (SELECT id FROM history ORDER BY timestamp ASC LIMIT ?)",
                (count - keep,),
            )
            self.conn.commit()

    def close(self):
        self.conn.close()

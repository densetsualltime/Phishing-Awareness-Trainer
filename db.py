"""
db.py
Small SQLite helper for the Phishing Awareness Trainer.
No external services, no API keys - just a local file database.
"""

import sqlite3
from datetime import datetime

DB_PATH = "trainer.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            session_id TEXT NOT NULL,
            round_number INTEGER NOT NULL,
            email_id INTEGER NOT NULL,
            actual_label TEXT NOT NULL,
            user_label TEXT NOT NULL,
            correct INTEGER NOT NULL,
            selected_flags TEXT,
            actual_flags TEXT,
            timestamp TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def log_attempt(username, session_id, round_number, email_id, actual_label,
                 user_label, correct, selected_flags, actual_flags):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO attempts
        (username, session_id, round_number, email_id, actual_label,
         user_label, correct, selected_flags, actual_flags, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            username,
            session_id,
            round_number,
            email_id,
            actual_label,
            user_label,
            int(correct),
            ",".join(selected_flags) if selected_flags else "",
            ",".join(actual_flags) if actual_flags else "",
            datetime.now().isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()


def get_all_attempts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM attempts ORDER BY timestamp ASC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_session_summary(session_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM attempts WHERE session_id = ? ORDER BY round_number ASC",
        (session_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

"""SQLite database helpers for follower tracking."""

import logging
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "followers.db"


def _get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Initialize database schema if missing."""
    try:
        with _get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS followers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    first_seen DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()
        logging.info("Database initialized at %s", DB_PATH)
    except sqlite3.Error:
        logging.exception("Failed to initialize database")
        raise


def insert_follower(username: str) -> bool:
    """Insert a follower if not already present."""
    try:
        with _get_connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO followers (username) VALUES (?)", (username,)
            )
            conn.commit()
            return True
    except sqlite3.Error:
        logging.exception("Failed to insert follower: %s", username)
        return False


def follower_exists(username: str) -> bool:
    """Return True when follower already exists in database."""
    try:
        with _get_connection() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM followers WHERE username = ? LIMIT 1", (username,)
            )
            return cursor.fetchone() is not None
    except sqlite3.Error:
        logging.exception("Failed to check follower existence: %s", username)
        return False


def get_total_followers() -> int:
    """Return total number of stored followers."""
    try:
        with _get_connection() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM followers")
            row = cursor.fetchone()
            return int(row[0]) if row else 0
    except sqlite3.Error:
        logging.exception("Failed to count followers")
        return 0

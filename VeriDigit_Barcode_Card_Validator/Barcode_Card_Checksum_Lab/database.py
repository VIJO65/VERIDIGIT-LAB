import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DATABASE_PATH", str(BASE_DIR / "instance" / "lab_results.db")))


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS simulations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                original_number TEXT NOT NULL,
                modified_number TEXT NOT NULL,
                error_type TEXT NOT NULL,
                detected INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_simulation(module, original_number, modified_number, error_type, detected):
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO simulations
            (module, original_number, modified_number, error_type, detected)
            VALUES (?, ?, ?, ?, ?)
            """,
            (module, original_number, modified_number, error_type, int(detected)),
        )


def get_statistics(module):
    with connect() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(detected), 0) AS detected,
                COALESCE(SUM(CASE WHEN detected = 0 THEN 1 ELSE 0 END), 0) AS undetected
            FROM simulations
            WHERE module = ?
            """,
            (module,),
        ).fetchone()

        by_type = connection.execute(
            """
            SELECT error_type, COUNT(*) AS total,
                   COALESCE(SUM(detected), 0) AS detected,
                   COALESCE(SUM(CASE WHEN detected = 0 THEN 1 ELSE 0 END), 0) AS undetected
            FROM simulations
            WHERE module = ?
            GROUP BY error_type
            ORDER BY error_type
            """,
            (module,),
        ).fetchall()

    return {
        "total": row["total"],
        "detected": row["detected"],
        "undetected": row["undetected"],
        "by_type": [dict(item) for item in by_type],
    }

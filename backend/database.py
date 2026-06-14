import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "rooms.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            length REAL NOT NULL,
            width REAL NOT NULL,
            height REAL NOT NULL,
            source_x REAL NOT NULL,
            source_y REAL NOT NULL,
            source_z REAL NOT NULL,
            receiver_x REAL NOT NULL,
            receiver_y REAL NOT NULL,
            receiver_z REAL NOT NULL,
            materials_json TEXT NOT NULL,
            ism_order INTEGER DEFAULT 2,
            room_usage TEXT DEFAULT 'recording',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["materials"] = json.loads(d.pop("materials_json"))
    d["source"] = {"x": d.pop("source_x"), "y": d.pop("source_y"), "z": d.pop("source_z")}
    d["receiver"] = {"x": d.pop("receiver_x"), "y": d.pop("receiver_y"), "z": d.pop("receiver_z")}
    return d

"""SQLite database layer for Solar Panel Cleaning Scheduler."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "solar_cleaning.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    address TEXT NOT NULL,
    email TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS solar_panels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    capacity_kw REAL NOT NULL CHECK(capacity_kw > 0),
    panel_quantity INTEGER NOT NULL CHECK(panel_quantity > 0),
    location TEXT NOT NULL,
    installation_date TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS cleaning_schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    panel_id INTEGER,
    cleaning_date TEXT NOT NULL,
    cleaning_time TEXT NOT NULL,
    service_name TEXT NOT NULL,
    frequency TEXT NOT NULL DEFAULT 'Monthly',
    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK(status IN ('Pending', 'Completed', 'Cancelled')),
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY(panel_id) REFERENCES solar_panels(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS service_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    panel_id INTEGER,
    schedule_id INTEGER,
    service_date TEXT NOT NULL,
    service_details TEXT NOT NULL,
    technician TEXT NOT NULL,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY(panel_id) REFERENCES solar_panels(id) ON DELETE SET NULL,
    FOREIGN KEY(schedule_id) REFERENCES cleaning_schedules(id) ON DELETE SET NULL
);
"""

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_database():
    with get_connection() as conn:
        conn.executescript(SCHEMA)

def fetch_all(query, params=()):
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()

def execute(query, params=()):
    with get_connection() as conn:
        cur = conn.execute(query, params)
        return cur.lastrowid

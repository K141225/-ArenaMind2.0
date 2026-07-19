"""
database.py
------------
SQLite persistence layer for ArenaMind.

Every table required by the spec is created here: users, reports, alerts,
crowd_data, parking, volunteers, sustainability. Access is via a thread-safe
connection factory + small repository-style helper functions so the rest of
the app never writes raw SQL inline.
"""

import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime

from config import settings
from utils.logger import get_logger

logger = get_logger("database")

_local = threading.local()


def get_connection() -> sqlite3.Connection:
    """Return a connection unique to the current thread (SQLite requirement)."""
    if not hasattr(_local, "conn"):
        _local.conn = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA foreign_keys = ON;")
    return _local.conn


@contextmanager
def get_cursor(commit: bool = False):
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        logger.exception("Database operation failed, rolled back.")
        raise
    finally:
        cur.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin','organizer','volunteer','fan')),
    full_name TEXT,
    language TEXT DEFAULT 'English',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reporter_id INTEGER,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT,
    status TEXT DEFAULT 'open' CHECK(status IN ('open','in_progress','resolved')),
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    FOREIGN KEY(reporter_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    alert_type TEXT NOT NULL CHECK(alert_type IN ('security','medical','weather','crowd','general')),
    severity TEXT NOT NULL CHECK(severity IN ('low','medium','high','critical')),
    message TEXT NOT NULL,
    zone TEXT,
    created_at TEXT NOT NULL,
    acknowledged INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS crowd_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone TEXT NOT NULL,
    people_count INTEGER NOT NULL,
    density REAL NOT NULL,
    risk_level TEXT NOT NULL,
    source TEXT DEFAULT 'upload',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS parking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_name TEXT NOT NULL,
    total_slots INTEGER NOT NULL,
    occupied_slots INTEGER NOT NULL,
    lat REAL,
    lon REAL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS volunteers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    task TEXT NOT NULL,
    assigned_location TEXT,
    status TEXT DEFAULT 'assigned' CHECK(status IN ('assigned','in_progress','completed')),
    created_at TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS sustainability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_type TEXT NOT NULL CHECK(metric_type IN ('waste','water','energy','carbon')),
    zone TEXT,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    recorded_at TEXT NOT NULL
);
"""


def init_db():
    """Create all tables if they do not already exist, then seed sample data."""
    with get_cursor(commit=True) as cur:
        cur.executescript(SCHEMA)
    logger.info("Database schema ready at %s", settings.DB_PATH)
    _seed_if_empty()


def _seed_if_empty():
    from auth import hash_password

    with get_cursor() as cur:
        cur.execute("SELECT COUNT(*) as c FROM users")
        user_count = cur.fetchone()["c"]

    if user_count == 0:
        now = datetime.utcnow().isoformat()
        seed_users = [
            ("admin", "Admin@123", "admin", "System Admin"),
            ("organizer1", "Organizer@123", "organizer", "Maria Gomez"),
            ("volunteer1", "Volunteer@123", "volunteer", "Ahmed Khan"),
            ("fan1", "Fan@123", "fan", "Sam Lee"),
        ]
        with get_cursor(commit=True) as cur:
            for username, pw, role, full_name in seed_users:
                salt, pw_hash = hash_password(pw)
                cur.execute(
                    "INSERT INTO users (username, password_hash, salt, role, full_name, language, created_at) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (username, pw_hash, salt, role, full_name, "English", now),
                )
        logger.info("Seeded default demo users (admin/organizer1/volunteer1/fan1).")

        # Seed parking lots
        with get_cursor(commit=True) as cur:
            for name, total, occ, lat, lon in [
                ("North Lot A", 500, 210, 25.276987, 55.296249),
                ("South Lot B", 350, 300, 25.272000, 55.300000),
                ("East VIP Lot", 120, 40, 25.279000, 55.293000),
            ]:
                cur.execute(
                    "INSERT INTO parking (lot_name, total_slots, occupied_slots, lat, lon, updated_at) "
                    "VALUES (?,?,?,?,?,?)",
                    (name, total, occ, lat, lon, now),
                )

        # Seed sustainability baseline
        with get_cursor(commit=True) as cur:
            for metric_type, zone, value, unit in [
                ("waste", "Zone A", 320.5, "kg"),
                ("water", "Zone A", 1500.0, "liters"),
                ("energy", "Stadium-wide", 4200.0, "kWh"),
                ("carbon", "Stadium-wide", 2100.0, "kg CO2e"),
            ]:
                cur.execute(
                    "INSERT INTO sustainability (metric_type, zone, value, unit, recorded_at) VALUES (?,?,?,?,?)",
                    (metric_type, zone, value, unit, now),
                )
        logger.info("Seeded sample parking and sustainability data.")


# ---------------------------------------------------------------------------
# Generic helpers used across dashboards
# ---------------------------------------------------------------------------

def insert_alert(alert_type: str, severity: str, message: str, zone: str = ""):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO alerts (alert_type, severity, message, zone, created_at) VALUES (?,?,?,?,?)",
            (alert_type, severity, message, zone, datetime.utcnow().isoformat()),
        )


def fetch_all(table: str, order_by: str = "id DESC", limit: int = 200):
    with get_cursor() as cur:
        cur.execute(f"SELECT * FROM {table} ORDER BY {order_by} LIMIT ?", (limit,))
        return [dict(r) for r in cur.fetchall()]


def insert_report(reporter_id, category, description, location=""):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO reports (reporter_id, category, description, location, created_at) VALUES (?,?,?,?,?)",
            (reporter_id, category, description, location, datetime.utcnow().isoformat()),
        )


def insert_crowd_reading(zone, people_count, density, risk_level, source="upload"):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO crowd_data (zone, people_count, density, risk_level, source, created_at) "
            "VALUES (?,?,?,?,?,?)",
            (zone, people_count, density, risk_level, source, datetime.utcnow().isoformat()),
        )


def insert_sustainability(metric_type, zone, value, unit):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO sustainability (metric_type, zone, value, unit, recorded_at) VALUES (?,?,?,?,?)",
            (metric_type, zone, value, unit, datetime.utcnow().isoformat()),
        )


def assign_volunteer_task(user_id, task, assigned_location=""):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO volunteers (user_id, task, assigned_location, created_at) VALUES (?,?,?,?)",
            (user_id, task, assigned_location, datetime.utcnow().isoformat()),
        )


def update_volunteer_status(volunteer_row_id: int, status: str):
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE volunteers SET status=? WHERE id=?", (status, volunteer_row_id))


def update_report_status(report_id: int, status: str):
    resolved_at = datetime.utcnow().isoformat() if status == "resolved" else None
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE reports SET status=?, resolved_at=? WHERE id=?", (status, resolved_at, report_id))


def acknowledge_alert(alert_id: int):
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE alerts SET acknowledged=1 WHERE id=?", (alert_id,))

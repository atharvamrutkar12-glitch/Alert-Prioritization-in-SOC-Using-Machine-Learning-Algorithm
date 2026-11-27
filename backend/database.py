import sqlite3
from pathlib import Path

DB_PATH = Path("backend/alerts.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_id TEXT,
            timestamp TEXT,
            source_ip TEXT,
            destination_ip TEXT,
            source_port INTEGER,
            destination_port INTEGER,
            protocol TEXT,
            alert_type TEXT,
            severity INTEGER,
            event_count INTEGER,
            sensor TEXT,
            confidence REAL,
            predicted_priority TEXT,
            risk_score REAL
            analyst_verdict TEXT,
            analyst_comment TEXT,
            verdict_time TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alert_groups (
            group_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_ip TEXT,
            alert_type TEXT,
            predicted_priority TEXT,
            total_alerts INTEGER,
            avg_risk REAL,
            max_risk REAL,
            first_seen TEXT,
            last_seen TEXT
        )
    """)


    conn.commit()
    conn.close()

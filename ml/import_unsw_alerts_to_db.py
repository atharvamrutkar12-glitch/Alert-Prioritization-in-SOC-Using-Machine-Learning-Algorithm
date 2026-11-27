import json
from pathlib import Path
from backend.database import get_connection, init_db

INPUT_JSON = Path("data/processed/unsw_alerts.json")


def main():
    if not INPUT_JSON.exists():
        print("❌ unsw_alerts.json not found. Run: py -m ml.unsw_to_alerts")
        return

    init_db()

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        alerts = json.load(f)

    conn = get_connection()
    cursor = conn.cursor()

    inserted = 0

    for a in alerts:
        cursor.execute("""
            INSERT INTO alerts (
                alert_id, timestamp, source_ip, destination_ip,
                source_port, destination_port, protocol,
                alert_type, severity, event_count, sensor, confidence,
                predicted_priority, risk_score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            a.get("alert_id"),
            a.get("timestamp"),
            a.get("source_ip"),
            a.get("destination_ip"),
            a.get("source_port"),
            a.get("destination_port"),
            a.get("protocol"),
            a.get("alert_type"),
            a.get("severity"),
            a.get("event_count"),
            a.get("sensor"),
            a.get("confidence"),
            None,
            None
        ))
        inserted += 1

    conn.commit()
    conn.close()

    print(f"✅ Imported {inserted} alerts into SQLite successfully.")


if __name__ == "__main__":
    main()

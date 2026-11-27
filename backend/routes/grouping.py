from flask import Blueprint, jsonify, request
from backend.database import get_connection
from datetime import datetime, timedelta

grouping_bp = Blueprint("grouping", __name__)


@grouping_bp.route("/group-alerts", methods=["POST"])
def group_alerts():
    """
    Groups alerts by:
    source_ip + alert_type + predicted_priority
    within a time window (default 15 minutes)
    """
    body = request.get_json(silent=True) or {}
    window_minutes = int(body.get("window_minutes", 15))

    conn = get_connection()
    cursor = conn.cursor()

    # Clear existing groups each time we regroup
    cursor.execute("DELETE FROM alert_groups")
    conn.commit()

    cursor.execute("""
        SELECT id, source_ip, alert_type, predicted_priority, risk_score, timestamp
        FROM alerts
        WHERE source_ip IS NOT NULL AND source_ip != ''
          AND alert_type IS NOT NULL AND alert_type != ''
          AND predicted_priority IS NOT NULL AND predicted_priority != ''
          AND timestamp IS NOT NULL AND timestamp != ''
        ORDER BY timestamp ASC
    """)
    rows = cursor.fetchall()
    alerts = [dict(r) for r in rows]

    if not alerts:
        conn.close()
        return jsonify({"message": "No alerts found to group"}), 200

    groups = []

    for alert in alerts:
        # Safe timestamp parse
        try:
            ts = datetime.fromisoformat(str(alert["timestamp"]).replace("Z", ""))
        except Exception:
            continue

        matched = False

        for g in groups:
            # Match grouping fields
            if (
                g["source_ip"] == alert["source_ip"]
                and g["alert_type"] == alert["alert_type"]
                and g["predicted_priority"] == alert["predicted_priority"]
            ):
                # Time window check
                if (ts - g["last_seen_dt"]) <= timedelta(minutes=window_minutes):
                    g["total_alerts"] += 1

                    risk = float(alert.get("risk_score") or 0)
                    g["risk_sum"] += risk
                    g["max_risk"] = max(g["max_risk"], risk)

                    g["last_seen_dt"] = ts
                    matched = True
                    break

        if not matched:
            risk = float(alert.get("risk_score") or 0)
            groups.append({
                "source_ip": alert["source_ip"],
                "alert_type": alert["alert_type"],
                "predicted_priority": alert["predicted_priority"],
                "total_alerts": 1,
                "risk_sum": risk,
                "max_risk": risk,
                "first_seen_dt": ts,
                "last_seen_dt": ts,
            })

    # Insert groups into DB
    inserted = 0
    for g in groups:
        avg_risk = g["risk_sum"] / g["total_alerts"] if g["total_alerts"] else 0

        cursor.execute("""
            INSERT INTO alert_groups (
                source_ip, alert_type, predicted_priority,
                total_alerts, avg_risk, max_risk,
                first_seen, last_seen
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            g["source_ip"],
            g["alert_type"],
            g["predicted_priority"],
            g["total_alerts"],
            round(avg_risk, 4),
            round(g["max_risk"], 4),
            g["first_seen_dt"].isoformat(),
            g["last_seen_dt"].isoformat(),
        ))
        inserted += 1

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Alert grouping completed successfully",
        "groups_created": inserted,
        "window_minutes": window_minutes
    }), 200


@grouping_bp.route("/alert-groups", methods=["GET"])
def get_alert_groups():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM alert_groups
        ORDER BY max_risk DESC, total_alerts DESC
        LIMIT 50
    """)
    rows = cursor.fetchall()
    conn.close()

    return jsonify({
        "count": len(rows),
        "groups": [dict(r) for r in rows]
    })

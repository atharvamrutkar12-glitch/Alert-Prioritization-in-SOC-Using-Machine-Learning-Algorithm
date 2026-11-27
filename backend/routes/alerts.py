from flask import Blueprint, jsonify
from backend.database import get_connection
from ml.explain import explain_alert

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("/alerts", methods=["GET"])
def get_alerts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 200")
    rows = cursor.fetchall()
    conn.close()

    alerts = [dict(row) for row in rows]

    for a in alerts:
    # Only explain if prediction exists
        if a.get("predicted_priority") and a.get("risk_score") is not None:
         a["explanation"] = explain_alert(a, a["predicted_priority"], a["risk_score"])
    else:
        a["explanation"] = None


    return jsonify({
        "count": len(alerts),
        "alerts": alerts
    })

from flask import Blueprint, request, jsonify
from backend.database import get_connection
from ml.predict import load_model, predict_alert

ingest_bp = Blueprint("ingest", __name__)
MODEL = load_model()


@ingest_bp.route("/ingest-alert", methods=["POST"])
def ingest_alert():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON data received"}), 400

    required_fields = ["alert_id", "timestamp", "source_ip", "destination_ip", "alert_type", "severity"]
    missing = [f for f in required_fields if f not in data]

    if missing:
        return jsonify({
            "error": "Missing required fields",
            "missing_fields": missing
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    # 1) Insert alert into DB
    cursor.execute("""
        INSERT INTO alerts (
            alert_id, timestamp, source_ip, destination_ip,
            source_port, destination_port, protocol,
            alert_type, severity, event_count, sensor, confidence,
            predicted_priority, risk_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("alert_id"),
        data.get("timestamp"),
        data.get("source_ip"),
        data.get("destination_ip"),
        data.get("source_port"),
        data.get("destination_port"),
        data.get("protocol"),
        data.get("alert_type"),
        data.get("severity"),
        data.get("event_count"),
        data.get("sensor"),
        data.get("confidence"),
        None,
        None
    ))

    inserted_id = cursor.lastrowid
    conn.commit()

    # 2) Predict immediately
    priority, risk_score = predict_alert(MODEL, data)

    # 3) Update same alert row with prediction + risk score
    cursor.execute("""
        UPDATE alerts
        SET predicted_priority = ?, risk_score = ?
        WHERE id = ?
    """, (priority, risk_score, inserted_id))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Alert ingested and prioritized successfully",
        "db_id": inserted_id,
        "alert_id": data.get("alert_id"),
        "predicted_priority": priority,
        "risk_score": risk_score
    }), 201

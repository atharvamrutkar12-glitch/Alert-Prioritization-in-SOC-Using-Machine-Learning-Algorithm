from flask import Blueprint, request, jsonify
from backend.database import get_connection

from ml.predict import load_model, predict_alert

predict_bp = Blueprint("predict", __name__)

# Load model once when server starts
MODEL = load_model()


@predict_bp.route("/predict", methods=["POST"])
def predict_single():
    alert = request.get_json()

    if not alert:
        return jsonify({"error": "No JSON provided"}), 400

    try:
        priority, risk_score = predict_alert(MODEL, alert)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({
        "predicted_priority": priority,
        "risk_score": risk_score
    })


@predict_bp.route("/predict-all", methods=["POST"])
def predict_all():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()

    alerts = [dict(row) for row in rows]

    if not alerts:
        conn.close()
        return jsonify({"message": "No alerts found in DB"}), 200

    updated = 0

    for a in alerts:
        priority, risk_score = predict_alert(MODEL, a)

        cursor.execute("""
            UPDATE alerts
            SET predicted_priority = ?, risk_score = ?
            WHERE id = ?
        """, (priority, risk_score, a["id"]))

        updated += 1

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Predictions updated successfully",
        "updated_alerts": updated
    })

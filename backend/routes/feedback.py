from flask import Blueprint, request, jsonify
from datetime import datetime
from backend.database import get_connection

feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.route("/feedback/<int:alert_id>", methods=["POST"])
def save_feedback(alert_id):
    data = request.get_json(silent=True) or {}

    verdict = data.get("verdict")  # "TP" or "FP"
    comment = data.get("comment", "")

    if verdict not in ["TP", "FP"]:
        return jsonify({"error": "Invalid verdict. Use 'TP' or 'FP'."}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE alerts
        SET analyst_verdict = ?, analyst_comment = ?, verdict_time = ?
        WHERE id = ?
    """, (verdict, comment, datetime.now().isoformat(), alert_id))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Feedback saved successfully",
        "id": alert_id,
        "verdict": verdict,
        "comment": comment
    }), 200

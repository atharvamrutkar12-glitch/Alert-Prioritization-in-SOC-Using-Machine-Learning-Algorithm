from flask import Blueprint, jsonify
from backend.database import get_connection

feedback_stats_bp = Blueprint("feedback_stats", __name__)


@feedback_stats_bp.route("/feedback-stats", methods=["GET"])
def feedback_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM alerts")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as tp FROM alerts WHERE analyst_verdict = 'TP'")
    tp = cursor.fetchone()["tp"]

    cursor.execute("SELECT COUNT(*) as fp FROM alerts WHERE analyst_verdict = 'FP'")
    fp = cursor.fetchone()["fp"]

    cursor.execute("SELECT COUNT(*) as unreviewed FROM alerts WHERE analyst_verdict IS NULL")
    unreviewed = cursor.fetchone()["unreviewed"]

    conn.close()

    return jsonify({
        "total_alerts": total,
        "tp_confirmed": tp,
        "fp_marked": fp,
        "unreviewed": unreviewed
    })

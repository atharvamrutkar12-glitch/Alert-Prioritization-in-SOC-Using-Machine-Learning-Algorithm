from flask import Blueprint, jsonify
from backend.database import get_connection

feedback_metrics_bp = Blueprint("feedback_metrics", __name__)


@feedback_metrics_bp.route("/feedback-metrics", methods=["GET"])
def feedback_metrics():
    conn = get_connection()
    cursor = conn.cursor()

    # Total reviewed alerts
    cursor.execute("SELECT COUNT(*) as reviewed FROM alerts WHERE analyst_verdict IN ('TP','FP')")
    reviewed = cursor.fetchone()["reviewed"]

    cursor.execute("SELECT COUNT(*) as tp FROM alerts WHERE analyst_verdict='TP'")
    tp = cursor.fetchone()["tp"]

    cursor.execute("SELECT COUNT(*) as fp FROM alerts WHERE analyst_verdict='FP'")
    fp = cursor.fetchone()["fp"]

    # False positive rate among reviewed
    fpr = (fp / reviewed) * 100 if reviewed > 0 else 0

    # FP inside High priority (important SOC KPI)
    cursor.execute("""
        SELECT COUNT(*) as fp_high
        FROM alerts
        WHERE predicted_priority='High' AND analyst_verdict='FP'
    """)
    fp_high = cursor.fetchone()["fp_high"]

    cursor.execute("""
        SELECT COUNT(*) as reviewed_high
        FROM alerts
        WHERE predicted_priority='High' AND analyst_verdict IN ('TP','FP')
    """)
    reviewed_high = cursor.fetchone()["reviewed_high"]

    high_fp_rate = (fp_high / reviewed_high) * 100 if reviewed_high > 0 else 0

    conn.close()

    return jsonify({
        "reviewed_total": reviewed,
        "tp_total": tp,
        "fp_total": fp,
        "false_positive_rate_percent": round(fpr, 2),
        "high_priority_fp_rate_percent": round(high_fp_rate, 2),
        "reviewed_high_total": reviewed_high,
        "fp_high_total": fp_high
    })

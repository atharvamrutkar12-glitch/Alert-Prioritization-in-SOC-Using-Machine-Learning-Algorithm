from flask import Blueprint, jsonify
from backend.database import get_connection

top_sources_bp = Blueprint("top_sources", __name__)


@top_sources_bp.route("/top-risky-sources", methods=["GET"])
def top_risky_sources():
    conn = get_connection()
    cursor = conn.cursor()

    # We calculate:
    # - total alerts by source_ip
    # - avg risk score
    # - max risk score
    # - high count
    cursor.execute("""
        SELECT
            source_ip,
            COUNT(*) as total_alerts,
            AVG(COALESCE(risk_score, 0)) as avg_risk,
            MAX(COALESCE(risk_score, 0)) as max_risk,
            SUM(CASE WHEN predicted_priority = 'High' THEN 1 ELSE 0 END) as high_alerts
        FROM alerts
        WHERE source_ip IS NOT NULL AND source_ip != ''
        GROUP BY source_ip
        ORDER BY max_risk DESC, high_alerts DESC, total_alerts DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    conn.close()

    sources = [dict(r) for r in rows]

    return jsonify({
        "count": len(sources),
        "sources": sources
    })

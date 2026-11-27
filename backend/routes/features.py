from flask import Blueprint, jsonify
from backend.database import get_connection
from ml.feature_engineering import build_features_from_alerts

features_bp = Blueprint("features", __name__)

@features_bp.route("/features", methods=["GET"])
def get_features():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()

    alerts = [dict(row) for row in rows]

    if not alerts:
        return jsonify({
            "count": 0,
            "features": [],
            "message": "No alerts found. Ingest some alerts first."
        })

    feature_df = build_features_from_alerts(alerts)

    return jsonify({
        "count": len(alerts),
        "features": feature_df.to_dict(orient="records")
    })

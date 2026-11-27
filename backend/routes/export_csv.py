import csv
import io
from flask import Blueprint, Response
from backend.database import get_connection

export_bp = Blueprint("export", __name__)


def rows_to_csv_response(rows, filename):
    output = io.StringIO()

    if not rows:
        # Empty CSV
        writer = csv.writer(output)
        writer.writerow(["no_data"])
    else:
        fieldnames = list(rows[0].keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    csv_data = output.getvalue()
    output.close()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )


@export_bp.route("/export/alerts.csv", methods=["GET"])
def export_alerts_csv():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id, alert_id, timestamp, source_ip, destination_ip,
            alert_type, severity, event_count, protocol, sensor, confidence,
            predicted_priority, risk_score,
            analyst_verdict, analyst_comment, verdict_time
        FROM alerts
        ORDER BY id DESC
        LIMIT 200
    """)
    rows = cursor.fetchall()
    conn.close()

    data = [dict(r) for r in rows]
    return rows_to_csv_response(data, "intellitriage_alerts.csv")


@export_bp.route("/export/groups.csv", methods=["GET"])
def export_groups_csv():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM alert_groups
        ORDER BY max_risk DESC, total_alerts DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    data = [dict(r) for r in rows]
    return rows_to_csv_response(data, "intellitriage_alert_groups.csv")

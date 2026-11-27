import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

from backend.database import get_connection
from ml.labeling import generate_priority_label


def fetch_alerts_from_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def build_ground_truth(alerts):
    df = pd.DataFrame(alerts)

    df["true_label"] = df.apply(
        lambda row: generate_priority_label(
            row.get("severity"),
            row.get("event_count"),
            row.get("confidence"),
        ),
        axis=1,
    )

    # Ensure predicted_priority exists
    df["predicted_priority"] = df["predicted_priority"].fillna("Unknown")

    return df


def compute_fatigue_reduction(df):
    total = len(df)
    if total == 0:
        return 0.0

    high = (df["predicted_priority"] == "High").sum()
    medium = (df["predicted_priority"] == "Medium").sum()
    low = (df["predicted_priority"] == "Low").sum()

    # Analyst focuses on High+Medium (triage workload)
    reviewed = high + medium

    reduction = 1 - (reviewed / total)

    return {
        "total_alerts": total,
        "high": int(high),
        "medium": int(medium),
        "low": int(low),
        "reviewed_after_triage": int(reviewed),
        "reviewed_before_triage": int(total),
        "fatigue_reduction_percent": round(reduction * 100, 2),
    }


def evaluate():
    alerts = fetch_alerts_from_db()

    if not alerts:
        return {"error": "No alerts found in DB"}

    df = build_ground_truth(alerts)

    y_true = df["true_label"]
    y_pred = df["predicted_priority"]

    # Remove Unknown predictions from scoring (optional)
    valid_mask = y_pred != "Unknown"
    y_true_valid = y_true[valid_mask]
    y_pred_valid = y_pred[valid_mask]

    if len(y_true_valid) == 0:
        return {"error": "No valid predictions found. Run /api/predict-all first."}

    acc = accuracy_score(y_true_valid, y_pred_valid)
    cm = confusion_matrix(y_true_valid, y_pred_valid, labels=["High", "Medium", "Low"])
    report = classification_report(y_true_valid, y_pred_valid, output_dict=True)

    fatigue = compute_fatigue_reduction(df)

    return {
        "accuracy": round(acc, 4),
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
        "fatigue_reduction": fatigue,
    }


if __name__ == "__main__":
    results = evaluate()
    print(results)

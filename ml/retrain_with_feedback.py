import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from backend.database import get_connection
from ml.feature_engineering import build_features_from_alerts


def fetch_reviewed_alerts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM alerts
        WHERE analyst_verdict IN ('TP', 'FP')
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def map_feedback_label(alert):
    """
    Feedback-based training labels:
    TP (confirmed threat) -> High
    FP (false positive)   -> Low
    """
    if alert.get("analyst_verdict") == "TP":
        return "High"
    return "Low"


def main():
    alerts = fetch_reviewed_alerts()

    if len(alerts) < 30:
        print("❌ Not enough reviewed alerts to retrain.")
        print("✅ Mark at least 30 alerts as TP/FP from dashboard first.")
        return

    X = build_features_from_alerts(alerts)
    y = [map_feedback_label(a) for a in alerts]

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # Train RF
    rf = RandomForestClassifier(
        n_estimators=250,
        random_state=42,
        class_weight="balanced"
    )
    rf.fit(X_train, y_train)

    preds = rf.predict(X_test)

    print("\n✅ Feedback Retraining Results")
    print("Confusion Matrix (High, Low):")
    print(confusion_matrix(y_test, preds, labels=["High", "Low"]))
    print("\nClassification Report:")
    print(classification_report(y_test, preds))

    # Save as NEW model (safe)
    joblib.dump(rf, "ml/models/random_forest_feedback.pkl")

    print("\n✅ Saved new model:")
    print("   ml/models/random_forest_feedback.pkl")


if __name__ == "__main__":
    main()

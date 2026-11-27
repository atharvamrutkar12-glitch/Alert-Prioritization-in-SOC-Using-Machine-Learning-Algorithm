import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from backend.database import get_connection
from ml.feature_engineering import build_features_from_alerts


def fetch_unsw_alerts_from_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Only take UNSW sensor alerts for training
    cursor.execute("""
        SELECT * FROM alerts
        WHERE sensor = 'UNSW-NB15'
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def map_ground_truth_priority(alert):
    """
    Use UNSW true_label from alert_type and severity strategy:
    - Benign Activity -> Low
    - Attack types -> Medium/High based on severity
    """
    alert_type = str(alert.get("alert_type", "")).lower()
    severity = int(alert.get("severity", 1))

    # Benign
    if "benign" in alert_type:
        return "Low"

    # Attack
    if severity >= 5:
        return "High"
    if severity >= 3:
        return "Medium"
    return "Medium"


def main():
    alerts = fetch_unsw_alerts_from_db()

    if len(alerts) < 100:
        print("❌ Not enough UNSW alerts found in DB.")
        return

    # Labels
    y = [map_ground_truth_priority(a) for a in alerts]

    # Features
    X = build_features_from_alerts(alerts)

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # Baseline Model
    lr = LogisticRegression(max_iter=1000)
    lr.fit(X_train, y_train)

    # Main Model
    rf = RandomForestClassifier(
        n_estimators=250,
        random_state=42,
        class_weight="balanced"
    )
    rf.fit(X_train, y_train)

    # Evaluate LR
    preds_lr = lr.predict(X_test)
    print("\n========== Logistic Regression (Baseline) ==========")
    print(confusion_matrix(y_test, preds_lr, labels=["High", "Medium", "Low"]))
    print(classification_report(y_test, preds_lr))

    # Evaluate RF
    preds_rf = rf.predict(X_test)
    print("\n========== Random Forest (Main) ==========")
    print(confusion_matrix(y_test, preds_rf, labels=["High", "Medium", "Low"]))
    print(classification_report(y_test, preds_rf))

    # Save models (overwrite old ones)
    joblib.dump(rf, "ml/models/random_forest.pkl")
    joblib.dump(lr, "ml/models/logistic_regression.pkl")

    print("\n✅ UNSW-based models trained & saved successfully!")
    print("✅ Updated models stored in ml/models/")
    print("   - random_forest.pkl")
    print("   - logistic_regression.pkl")


if __name__ == "__main__":
    main()

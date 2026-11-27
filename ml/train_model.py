import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from backend.database import get_connection
from ml.feature_engineering import build_features_from_alerts
from ml.labeling import generate_priority_label


def fetch_alerts_from_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def build_training_data(alerts):
    df = pd.DataFrame(alerts)

    # Generate labels using rule-based function
    df["label"] = df.apply(
        lambda row: generate_priority_label(row.get("severity"), row.get("event_count"), row.get("confidence")),
        axis=1
    )

    # Build ML features
    feature_df = build_features_from_alerts(alerts)

    X = feature_df
    y = df["label"]

    return X, y


def train_models(X_train, y_train):
    # Baseline model
    lr = LogisticRegression(max_iter=1000)
    lr.fit(X_train, y_train)

    # Main model
    rf = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )
    rf.fit(X_train, y_train)

    return lr, rf


def evaluate_model(name, model, X_test, y_test):
    preds = model.predict(X_test)

    print(f"\n========== {name} Evaluation ==========")
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, preds))

    print("\nClassification Report:")
    print(classification_report(y_test, preds))


def main():
    alerts = fetch_alerts_from_db()

    if len(alerts) < 10:
        print("❌ Not enough alerts in DB to train.")
        print("✅ Ingest at least 10–30 alerts first, then run training again.")
        return

    X, y = build_training_data(alerts)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    lr_model, rf_model = train_models(X_train, y_train)

    evaluate_model("Logistic Regression (Baseline)", lr_model, X_test, y_test)
    evaluate_model("Random Forest (Main)", rf_model, X_test, y_test)

    # Save the best model (RF for this project)
    joblib.dump(rf_model, "ml/models/random_forest.pkl")
    joblib.dump(lr_model, "ml/models/logistic_regression.pkl")

    print("\n✅ Models saved successfully in: ml/models/")
    print("   - random_forest.pkl")
    print("   - logistic_regression.pkl")


if __name__ == "__main__":
    main()

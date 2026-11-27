import joblib
import pandas as pd
from pathlib import Path

from ml.feature_engineering import build_features_from_alerts
from ml.risk_scoring import compute_risk_score

MODEL_PATH = Path("ml/models/random_forest.pkl")


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Train the model first (Stage 4).")
    return joblib.load(MODEL_PATH)


def predict_alert(model, alert: dict):
    """
    Predict priority + risk score for a single alert dict.
    """
    features_df = build_features_from_alerts([alert])  # single row dataframe
    prediction = model.predict(features_df)[0]

    risk_score = compute_risk_score(
        predicted_priority=prediction,
        severity=alert.get("severity"),
        event_count=alert.get("event_count"),
        confidence=alert.get("confidence")
    )

    return prediction, risk_score

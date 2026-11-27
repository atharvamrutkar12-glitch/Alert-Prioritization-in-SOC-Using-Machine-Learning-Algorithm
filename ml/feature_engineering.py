import pandas as pd
from sklearn.preprocessing import LabelEncoder


def protocol_to_number(proto: str) -> int:
    if not proto:
        return 0
    proto = proto.upper()

    mapping = {
        "TCP": 1,
        "UDP": 2,
        "ICMP": 3
    }
    return mapping.get(proto, 0)


def build_features_from_alerts(alerts: list) -> pd.DataFrame:
    """
    Input: list of alert dictionaries (from API/DB)
    Output: DataFrame with ML-ready numeric features
    """
    df = pd.DataFrame(alerts)

    # Safe timestamp conversion
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    df["hour"] = df["timestamp"].dt.hour.fillna(0).astype(int)
    df["day_of_week"] = df["timestamp"].dt.dayofweek.fillna(0).astype(int)

    # Protocol numeric
    df["protocol_num"] = df["protocol"].apply(protocol_to_number)

    # Fill missing numeric values
    df["event_count"] = df["event_count"].fillna(0).astype(int)
    df["confidence"] = df["confidence"].fillna(0.0).astype(float)
    df["severity"] = df["severity"].fillna(0).astype(int)

    # Alert type encoding
    df["alert_type"] = df["alert_type"].fillna("unknown")
    le = LabelEncoder()
    df["alert_type_encoded"] = le.fit_transform(df["alert_type"])

    # Final feature set (this is what ML learns from)
    feature_df = df[[
        "severity",
        "event_count",
        "confidence",
        "hour",
        "day_of_week",
        "protocol_num",
        "alert_type_encoded"
    ]].copy()

    return feature_df

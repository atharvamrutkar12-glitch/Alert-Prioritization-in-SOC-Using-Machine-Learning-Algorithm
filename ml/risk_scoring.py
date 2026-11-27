def compute_risk_score(predicted_priority: str, severity: int, event_count: int, confidence: float) -> float:
    """
    Risk score is explainable and separate from ML.
    Output: 0.0 to 1.0
    """

    severity = int(severity) if severity is not None else 0
    event_count = int(event_count) if event_count is not None else 0
    confidence = float(confidence) if confidence is not None else 0.0

    # Priority base (from ML output)
    priority_weight = {"Low": 0.2, "Medium": 0.5, "High": 0.85}
    base = priority_weight.get(predicted_priority, 0.3)

    # Normalize severity (1–5 -> 0–1)
    severity_norm = min(max(severity / 5.0, 0.0), 1.0)

    # Normalize event_count (cap at 50)
    event_norm = min(event_count / 50.0, 1.0)

    # Confidence already 0–1 (cap it)
    conf_norm = min(max(confidence, 0.0), 1.0)

    # Final weighted risk score
    risk = (base * 0.5) + (severity_norm * 0.3) + (event_norm * 0.15) + (conf_norm * 0.05)

    return round(min(max(risk, 0.0), 1.0), 4)

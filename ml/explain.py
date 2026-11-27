def explain_alert(alert, predicted_priority, risk_score):
    """
    Simple, human-readable explanation for SOC analysts.
    Based on the same factors used in feature engineering / risk scoring.
    """

    severity = int(alert.get("severity") or 1)
    event_count = int(alert.get("event_count") or 1)
    confidence = float(alert.get("confidence") or 0.0)

    reasons = []

    # Severity reasoning
    if severity >= 5:
        reasons.append("Severity is critical (5)")
    elif severity >= 4:
        reasons.append("Severity is high (4)")
    elif severity >= 3:
        reasons.append("Severity is medium (3)")
    else:
        reasons.append("Severity is low (1-2)")

    # Frequency reasoning
    if event_count >= 40:
        reasons.append("High alert frequency/event count detected")
    elif event_count >= 15:
        reasons.append("Moderate alert frequency/event count detected")
    else:
        reasons.append("Low alert frequency/event count")

    # Confidence reasoning
    if confidence >= 0.85:
        reasons.append("High detection confidence")
    elif confidence >= 0.60:
        reasons.append("Medium detection confidence")
    else:
        reasons.append("Low detection confidence")

    # Priority summary
    summary = f"Predicted Priority: {predicted_priority}, Risk Score: {round(risk_score, 2)}"

    return {
        "summary": summary,
        "reasons": reasons,
        "factors": {
            "severity": severity,
            "event_count": event_count,
            "confidence": confidence,
        }
    }

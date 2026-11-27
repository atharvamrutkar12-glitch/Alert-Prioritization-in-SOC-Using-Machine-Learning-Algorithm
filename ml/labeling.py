def generate_priority_label(severity, event_count, confidence):
    """
    Rule-based labeling (only for training dataset bootstrapping).
    This helps us train supervised ML models in a student project setting.
    """

    # Safe defaults
    severity = int(severity) if severity is not None else 0
    event_count = int(event_count) if event_count is not None else 0
    confidence = float(confidence) if confidence is not None else 0.0

    score = (severity * 0.5) + (event_count * 0.03) + (confidence * 2)

    if score >= 4.0:
        return "High"
    elif score >= 2.0:
        return "Medium"
    else:
        return "Low"

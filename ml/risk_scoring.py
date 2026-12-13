def calculate_risk(event: dict, prediction: dict) -> dict:
    # Transparent heuristic score: component weights total 100.
    label = str(prediction.get("predicted_class", "BENIGN")).upper()
    confidence = max(0.0, min(1.0, float(prediction.get("confidence", 0))))
    anomaly = max(0.0, min(1.0, float(prediction.get("anomaly_score", 0))))
    signals = {
        "classifier_signal": (0 if label == "BENIGN" else 30 * confidence, 30),
        "anomaly_signal": (20 * anomaly, 20),
        "failed_login_signal": (min(float(event.get("failed_logins", 0) or 0) / 10, 1) * 15, 15),
        "new_device_signal": (10 if bool(event.get("new_device", False)) else 0, 10),
        "location_signal": (10 if bool(event.get("unusual_location", False)) else 0, 10),
        "request_rate_signal": (min(float(event.get("request_rate", 0) or 0) / 200, 1) * 5, 5),
        "outbound_volume_signal": (min(float(event.get("bytes_sent", 0) or 0) / 200000, 1) * 10, 10),
    }
    score = round(sum(value for value, _ in signals.values()), 2)
    severity = "CRITICAL" if score >= 80 else "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"
    factors = [{"factor": k, "contribution": round(v, 2), "maximum": maximum}
               for k, (v, maximum) in signals.items() if v > 0]
    return {"risk_score": min(100.0, max(0.0, score)), "severity": severity, "factors": factors}

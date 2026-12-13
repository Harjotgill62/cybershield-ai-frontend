from ml.risk_scoring import calculate_risk

def test_risk_bounded():
    result = calculate_risk(
        {"failed_logins": 999, "new_device": True, "unusual_location": True,
         "request_rate": 10000, "bytes_sent": 999999},
        {"predicted_class": "BRUTE_FORCE", "confidence": 1, "anomaly_score": 1}
    )
    assert 0 <= result["risk_score"] <= 100
    assert result["severity"] == "CRITICAL"

def test_benign_low_event():
    result = calculate_risk({}, {"predicted_class": "BENIGN", "confidence": .9, "anomaly_score": 0})
    assert result["risk_score"] == 0
    assert result["severity"] == "LOW"

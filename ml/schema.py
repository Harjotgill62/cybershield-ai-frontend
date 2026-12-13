FEATURES = [
    "source_port", "destination_port", "protocol_code", "connection_duration",
    "packets", "bytes_sent", "bytes_received", "failed_logins", "login_hour",
    "new_device", "unusual_location", "request_rate", "data_transfer_rate",
    "connection_frequency", "user_activity_score",
]
LABEL = "label"

def event_to_features(event: dict) -> dict:
    protocol = str(event.get("protocol", "TCP")).upper()
    protocol_code = {"TCP": 1, "UDP": 2, "ICMP": 3}.get(protocol, 0)
    def number(key, default=0):
        value = event.get(key, default)
        try:
            return float(value) if value is not None else float(default)
        except (TypeError, ValueError):
            return float(default)
    return {
        "source_port": number("source_port"),
        "destination_port": number("destination_port"),
        "protocol_code": protocol_code,
        "connection_duration": number("connection_duration"),
        "packets": number("packets"),
        "bytes_sent": number("bytes_sent"),
        "bytes_received": number("bytes_received"),
        "failed_logins": number("failed_logins"),
        "login_hour": number("login_hour", 12),
        "new_device": number("new_device"),
        "unusual_location": number("unusual_location"),
        "request_rate": number("request_rate"),
        "data_transfer_rate": number("data_transfer_rate"),
        "connection_frequency": number("connection_frequency"),
        "user_activity_score": number("user_activity_score", 50),
    }

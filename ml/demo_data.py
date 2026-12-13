import numpy as np
import pandas as pd

FEATURES = [
    "source_port", "destination_port", "protocol_code", "connection_duration",
    "packets", "bytes_sent", "bytes_received", "failed_logins", "login_hour",
    "new_device", "unusual_location", "request_rate", "data_transfer_rate",
    "connection_frequency", "user_activity_score",
]

def generate_training_frame(n_per_class=700, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    profiles = {
        "BENIGN": dict(failed=(0, 2), req=(1, 25), sent=(100, 20000), freq=(1, 15), new=(0, .08), loc=(0, .05)),
        "BRUTE_FORCE": dict(failed=(5, 35), req=(10, 100), sent=(100, 8000), freq=(10, 60), new=(0, .3), loc=(0, .2)),
                "SUSPICIOUS_LOGIN": dict(
            failed=(2, 8),
            req=(5, 45),
            sent=(100, 10000),
            freq=(5, 30),
            new=(0, .95),
            loc=(0, .95)
        ),
        "PORT_SCAN": dict(failed=(0, 3), req=(40, 250), sent=(100, 3000), freq=(20, 120), new=(0, .2), loc=(0, .1)),
        "DOS": dict(failed=(0, 2), req=(150, 900), sent=(1000, 50000), freq=(100, 800), new=(0, .1), loc=(0, .1)),
        "DATA_EXFILTRATION": dict(failed=(0, 4), req=(5, 80), sent=(30000, 300000), freq=(5, 80), new=(0, .5), loc=(0, .4)),
    }
    for label, p in profiles.items():
        for _ in range(n_per_class):
            rows.append({
                "source_port": int(rng.integers(1024, 65535)),
                "destination_port": int(rng.choice([22, 53, 80, 443, 445, 3389, 8080])),
                "protocol_code": int(rng.choice([1, 2, 3], p=[.75, .2, .05])),
                "connection_duration": float(rng.exponential(4)),
                "packets": int(rng.integers(2, 500)),
                "bytes_sent": float(rng.uniform(*p["sent"])),
                "bytes_received": float(rng.uniform(100, 50000)),
                "failed_logins": int(rng.integers(*p["failed"])),
                "login_hour": int(rng.integers(0, 24)),
                "new_device": int(rng.random() < p["new"][1]),
                "unusual_location": int(rng.random() < p["loc"][1]),
                "request_rate": float(rng.uniform(*p["req"])),
                "data_transfer_rate": float(rng.uniform(10, 5000)),
                "connection_frequency": float(rng.uniform(*p["freq"])),
                "user_activity_score": float(rng.uniform(0, 100)),
                "label": label,
            })
    return pd.DataFrame(rows)

import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from ml.schema import FEATURES, event_to_features

ROOT = Path(__file__).resolve().parents[1]
CLASSIFIER_PATH = ROOT / "models/classifier/classifier.joblib"
ANOMALY_PATH = ROOT / "models/anomaly/isolation_forest.joblib"

class ModelUnavailableError(RuntimeError):
    pass

def _load(path):
    if not path.exists():
        raise ModelUnavailableError(f"Model file not found: {path}. Run: python scripts/train_models.py")
    return joblib.load(path)

def predict_event(event: dict) -> dict:
    classifier = _load(CLASSIFIER_PATH)
    anomaly_model = _load(ANOMALY_PATH)
    row = pd.DataFrame([event_to_features(event)], columns=FEATURES)
    probabilities = classifier.predict_proba(row)[0]
    classes = classifier.classes_
    index = int(np.argmax(probabilities))
    label = str(classes[index])
    confidence = float(probabilities[index])
    raw_anomaly = float(anomaly_model.decision_function(row)[0])
    # Decision function is transformed to a bounded, monotonic 0..1 anomaly indicator.
    anomaly_score = float(np.clip(0.5 - raw_anomaly, 0, 1))
    is_anomaly = int(anomaly_model.predict(row)[0]) == -1
    return {
        "predicted_class": label,
        "confidence": round(confidence, 4),
        "anomaly_score": round(anomaly_score, 4),
        "is_anomaly": bool(is_anomaly),
        "model_version": "1.0.0",
    }

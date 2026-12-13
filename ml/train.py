import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.metrics import classification_report
from ml.demo_data import generate_training_frame
from ml.schema import FEATURES

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"
CLF_DIR = MODEL_DIR / "classifier"
ANOM_DIR = MODEL_DIR / "anomaly"

def train_models(frame=None, dataset_name="synthetic-demonstration-data"):
    CLF_DIR.mkdir(parents=True, exist_ok=True)
    ANOM_DIR.mkdir(parents=True, exist_ok=True)
    df = frame if frame is not None else generate_training_frame()
    if "label" not in df.columns:
        raise ValueError("Training data must contain a label column.")
    missing = [f for f in FEATURES if f not in df.columns]
    if missing:
        raise ValueError(f"Training data missing required feature columns: {missing}")
    X = df[FEATURES].replace([np.inf, -np.inf], np.nan)
    y = df["label"].astype(str)
    if y.nunique() < 2:
        raise ValueError("At least two classes are required for classification.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    preprocessor = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    models = {
        "LogisticRegression": Pipeline([
            ("preprocessor", preprocessor),
            ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced")),
        ]),
        "RandomForest": Pipeline([
            ("preprocessor", Pipeline([("imputer", SimpleImputer(strategy="median"))])),
            ("classifier", RandomForestClassifier(
                n_estimators=180, min_samples_leaf=2, class_weight="balanced",
                random_state=42, n_jobs=-1
            )),
        ]),
    }
    results = {}
    best_name, best_model, best_f1 = None, None, -1
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, pred, average="macro", zero_division=0
        )
        metrics = {
            "accuracy": round(float(accuracy_score(y_test, pred)), 4),
            "macro_precision": round(float(precision), 4),
            "macro_recall": round(float(recall), 4),
            "macro_f1": round(float(f1), 4),
            "classification_report": classification_report(y_test, pred, output_dict=True, zero_division=0),
            "confusion_matrix": confusion_matrix(y_test, pred, labels=sorted(y.unique())).tolist(),
            "class_labels": sorted(y.unique()),
        }
        results[name] = metrics
        if f1 > best_f1:
            best_name, best_model, best_f1 = name, model, f1

    joblib.dump(best_model, CLF_DIR / "classifier.joblib")
    benign = X_train[y_train.str.upper().eq("BENIGN")]
    if benign.empty:
        raise ValueError("Anomaly detector requires BENIGN rows in training data.")
    anomaly_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("detector", IsolationForest(n_estimators=180, contamination=0.05, random_state=42)),
    ])
    anomaly_pipeline.fit(benign)
    joblib.dump(anomaly_pipeline, ANOM_DIR / "isolation_forest.joblib")
    metadata = {
        "model_version": "1.0.0",
        "selected_model": best_name,
        "dataset_name": dataset_name,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "features": FEATURES,
        "results": results,
        "dataset_notice": "Synthetic demonstration dataset" if dataset_name.startswith("synthetic") else "User-supplied dataset",
        "anomaly_training_rows": int(len(benign)),
    }
    (MODEL_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata

if __name__ == "__main__":
    result = train_models()
    print(json.dumps({
        "selected_model": result["selected_model"],
        "dataset_name": result["dataset_name"],
        "metrics": {k: {m: v[m] for m in ["accuracy", "macro_precision", "macro_recall", "macro_f1"]} for k,v in result["results"].items()}
    }, indent=2))

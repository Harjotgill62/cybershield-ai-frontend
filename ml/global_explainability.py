import numpy as np
import pandas as pd
import shap

from functools import lru_cache

from ml.schema import FEATURES, event_to_features
from ml.explainability import _load_model

@lru_cache(maxsize=1)
def _load_explainer():
    _, _, classifier = _load_model()
    return shap.TreeExplainer(classifier)

def _select_batch_values(raw_values, class_indices, n_samples, n_features, n_classes):
    """Select each event's own predicted-class SHAP values."""

    selected = np.zeros((n_samples, n_features), dtype=float)

    # Older SHAP versions may return one matrix per class.
    if isinstance(raw_values, list):
        if len(raw_values) != n_classes:
            raise ValueError("Unexpected number of SHAP class outputs.")

        for i, class_index in enumerate(class_indices):
            class_values = np.asarray(raw_values[class_index], dtype=float)
            if class_values.shape != (n_samples, n_features):
                raise ValueError(
                    f"Unexpected SHAP class matrix shape: {class_values.shape}"
                )
            selected[i] = class_values[i]

        return selected

    values = np.asarray(raw_values, dtype=float)

    if values.ndim == 2:
        if values.shape != (n_samples, n_features):
            raise ValueError(f"Unexpected SHAP output shape: {values.shape}")
        return values

    if values.ndim != 3:
        raise ValueError(f"Unsupported SHAP output dimensions: {values.ndim}")

    # Current SHAP format: samples x features x classes.
    if values.shape == (n_samples, n_features, n_classes):
        for i, class_index in enumerate(class_indices):
            selected[i] = values[i, :, class_index]
        return selected

    # Alternative format: samples x classes x features.
    if values.shape == (n_samples, n_classes, n_features):
        for i, class_index in enumerate(class_indices):
            selected[i] = values[i, class_index, :]
        return selected

    # Older alternative: classes x samples x features.
    if values.shape == (n_classes, n_samples, n_features):
        for i, class_index in enumerate(class_indices):
            selected[i] = values[class_index, i, :]
        return selected

    raise ValueError(f"Unexpected multiclass SHAP output shape: {values.shape}")

def calculate_global_shap_importance(events: list[dict]) -> dict:
    """
    Calculate global feature importance from actual stored security events.

    Importance is the mean absolute SHAP value for each event's
    predicted class. This explains model behavior, not causality.
    """

    if not events:
        return {
            "method": "shap.TreeExplainer",
            "status": "no_data",
            "events_analyzed": 0,
            "features": [],
            "notice": "No valid stored events were available for analysis."
        }

    _, preprocessor, classifier = _load_model()

    feature_rows = [
        event_to_features(event)
        for event in events
    ]

    frame = pd.DataFrame(feature_rows, columns=FEATURES)
    transformed = preprocessor.transform(frame)

    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    transformed = np.asarray(transformed, dtype=float)

    try:
        feature_names = list(preprocessor.get_feature_names_out(FEATURES))
    except (AttributeError, ValueError):
        feature_names = FEATURES.copy()

    n_samples, n_features = transformed.shape

    if len(feature_names) != n_features:
        raise ValueError("Transformed feature names do not match feature count.")

    classes = [str(label) for label in classifier.classes_]
    n_classes = len(classes)

    predicted_classes = classifier.predict(transformed)
    class_indices = [
        classes.index(str(label))
        for label in predicted_classes
    ]

    explainer = _load_explainer()
    raw_values = explainer.shap_values(transformed)

    selected_values = _select_batch_values(
        raw_values,
        class_indices,
        n_samples,
        n_features,
        n_classes
    )

    mean_absolute = np.mean(np.abs(selected_values), axis=0)
    mean_signed = np.mean(selected_values, axis=0)

    total_importance = float(np.sum(mean_absolute))

    results = []

    for index, name in enumerate(feature_names):
        importance = float(mean_absolute[index])
        percentage = (
            (importance / total_importance) * 100
            if total_importance > 0 else 0.0
        )

        results.append({
            "feature": str(name),
            "mean_absolute_shap": round(importance, 8),
            "mean_signed_shap": round(float(mean_signed[index]), 8),
            "importance_percent": round(percentage, 4)
        })

    results.sort(
        key=lambda item: item["mean_absolute_shap"],
        reverse=True
    )

    return {
        "method": "shap.TreeExplainer",
        "status": "success",
        "events_analyzed": n_samples,
        "classes_present": sorted(set(str(x) for x in predicted_classes)),
        "features": results,
        "notice": (
            "Global importance is the mean absolute SHAP value across "
            "the analyzed events, using each event's predicted class. "
            "It describes model behavior, not causal impact. "
            "Signed values show the average direction of contribution."
        )
    }

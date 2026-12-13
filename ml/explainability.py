
import joblib
import numpy as np
import pandas as pd
import shap

from functools import lru_cache
from pathlib import Path

from ml.schema import FEATURES, event_to_features


ROOT = Path(__file__).resolve().parents[1]
CLASSIFIER_PATH = ROOT / "models" / "classifier" / "classifier.joblib"


@lru_cache(maxsize=1)
def _load_model():
    """Load the existing preprocessing pipeline and Random Forest."""

    if not CLASSIFIER_PATH.exists():
        raise FileNotFoundError(
            f"Classifier not found: {CLASSIFIER_PATH}"
        )

    pipeline = joblib.load(CLASSIFIER_PATH)

    preprocessor = pipeline.named_steps["preprocessor"]
    classifier = pipeline.named_steps["classifier"]

    return pipeline, preprocessor, classifier


def _select_shap_values(values, class_index, n_classes, n_features):
    """Handle different SHAP multiclass output formats."""

    values = np.asarray(values)

    if values.ndim == 1:
        result = values

    elif values.ndim == 2:
        if values.shape == (1, n_features):
            result = values[0]
        elif values.shape == (n_features, n_classes):
            result = values[:, class_index]
        else:
            raise ValueError(
                f"Unexpected SHAP output shape: {values.shape}"
            )

    elif values.ndim == 3:
        if values.shape == (1, n_features, n_classes):
            result = values[0, :, class_index]

        elif values.shape == (1, n_classes, n_features):
            result = values[0, class_index, :]

        else:
            raise ValueError(
                f"Unexpected multiclass SHAP shape: {values.shape}"
            )

    else:
        raise ValueError(
            f"Unsupported SHAP dimensions: {values.ndim}"
        )

    if len(result) != n_features:
        raise ValueError("SHAP feature count does not match model input.")

    return np.asarray(result, dtype=float)


def _select_base_value(expected_value, class_index, n_classes):
    """Extract the expected value for the selected class."""

    values = np.asarray(expected_value, dtype=float).reshape(-1)

    if len(values) == n_classes:
        return float(values[class_index])

    if len(values) == 1:
        return float(values[0])

    raise ValueError(
        f"Unexpected SHAP base-value shape: {values.shape}"
    )


def explain_event(event: dict, prediction: dict, risk: dict) -> dict:
    """
    Explain the existing Random Forest prediction using
    actual SHAP TreeExplainer values.

    The existing function signature is preserved for API compatibility.
    """

    try:
        pipeline, preprocessor, classifier = _load_model()

        # Convert the event using the exact same feature mapping
        # used by ml.predict.predict_event().
        feature_dict = event_to_features(event)

        row = pd.DataFrame(
            [feature_dict],
            columns=FEATURES
        )

        # Apply the trained pipeline's preprocessing.
        transformed = preprocessor.transform(row)

        if hasattr(transformed, "toarray"):
            transformed = transformed.toarray()

        transformed = np.asarray(transformed, dtype=float)

        # Get transformed feature names.
        try:
            feature_names = list(
                preprocessor.get_feature_names_out(FEATURES)
            )
        except (AttributeError, ValueError):
            feature_names = FEATURES.copy()

        n_features = transformed.shape[1]

        if len(feature_names) != n_features:
            raise ValueError(
                "Transformed feature names and feature count differ."
            )

        # Obtain the probabilities directly from the existing
        # Random Forest classifier.
        probabilities = classifier.predict_proba(transformed)[0]

        classes = [str(label) for label in classifier.classes_]
        n_classes = len(classes)

        predicted_class = prediction.get("predicted_class")

        if predicted_class not in classes:
            predicted_class = classes[int(np.argmax(probabilities))]

        class_index = classes.index(predicted_class)
        class_probability = float(probabilities[class_index])

        # Initialize the actual TreeExplainer.
        explainer = shap.TreeExplainer(classifier)

        # Calculate genuine SHAP values.
        raw_shap_values = explainer.shap_values(transformed)

        # Select values for the predicted class.
        shap_values = _select_shap_values(
            raw_shap_values,
            class_index,
            n_classes,
            n_features
        )

        base_value = _select_base_value(
            explainer.expected_value,
            class_index,
            n_classes
        )

        # Prepare individual feature explanations.
        feature_explanations = []

        for index, feature_name in enumerate(feature_names):

            contribution = float(shap_values[index])

            feature_explanations.append({
                "feature": str(feature_name),
                "value": float(transformed[0, index]),
                "shap_value": round(contribution, 8),
                "contribution": round(contribution, 8),
                "direction": (
                    "increases_model_output"
                    if contribution > 0
                    else "decreases_model_output"
                    if contribution < 0
                    else "neutral"
                )
            })

        # Rank features by absolute SHAP contribution.
        ranked_features = sorted(
            feature_explanations,
            key=lambda item: abs(item["shap_value"]),
            reverse=True
        )

        positive_features = sorted(
            [
                item for item in feature_explanations
                if item["shap_value"] > 0
            ],
            key=lambda item: item["shap_value"],
            reverse=True
        )

        negative_features = sorted(
            [
                item for item in feature_explanations
                if item["shap_value"] < 0
            ],
            key=lambda item: item["shap_value"]
        )

        # Check whether base value + SHAP values reconstructs
        # the predicted class probability.
        reconstructed_output = float(
            base_value + np.sum(shap_values)
        )

        absolute_error = abs(
            reconstructed_output - class_probability
        )

        additivity_verified = absolute_error <= 1e-3

        return {
            "method": "shap.TreeExplainer",
            "status": "success",
            "notice": (
                "Actual SHAP feature contributions from the trained "
                "Random Forest. Positive values increase the selected "
                "class model output; negative values decrease it. "
                "These are model explanations, not causal conclusions."
            ),

            "prediction": predicted_class,
            "confidence": round(class_probability, 6),
            "class_index": class_index,

            "base_value": round(base_value, 8),
            "shap_sum": round(float(np.sum(shap_values)), 8),
            "reconstructed_output": round(
                reconstructed_output, 8
            ),

            "class_probability": round(class_probability, 8),

            "additivity_check": {
                "verified_against_probability": additivity_verified,
                "absolute_error": round(absolute_error, 8),
                "tolerance": 0.001
            },

            "top_factors": ranked_features[:5],
            "positive_factors": positive_features,
            "negative_factors": negative_features,

            "all_features": feature_explanations,

            "risk_score": risk.get("risk_score"),
            "severity": risk.get("severity")
        }

    except Exception as exc:

        # Keep the API operational if SHAP cannot produce
        # an explanation. Never label fallback values as SHAP.
        risk_factors = sorted(
            risk.get("factors", []),
            key=lambda item: item.get("contribution", 0),
            reverse=True
        )

        return {
            "method": "risk_factor_fallback",
            "status": "fallback",
            "notice": (
                "SHAP explanation could not be generated. "
                "The following values are transparent risk-formula "
                "contributions, NOT SHAP values."
            ),
            "error": str(exc),
            "top_factors": risk_factors[:5],
            "prediction": prediction.get("predicted_class"),
            "confidence": prediction.get("confidence")
        }


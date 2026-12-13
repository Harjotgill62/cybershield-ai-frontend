from ml.train import train_models
import json

if __name__ == "__main__":
    result = train_models()
    summary = {
        "selected_model": result["selected_model"],
        "dataset_name": result["dataset_name"],
        "trained_at": result["trained_at"],
        "metrics": {
            name: {key: metrics[key] for key in ("accuracy", "macro_precision", "macro_recall", "macro_f1")}
            for name, metrics in result["results"].items()
        },
    }
    print(json.dumps(summary, indent=2))

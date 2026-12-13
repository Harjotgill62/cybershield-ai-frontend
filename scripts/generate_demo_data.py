import json
from pathlib import Path
from ml.demo_data import generate_training_frame

if __name__ == "__main__":
    path = Path("data/demo/synthetic_training_data.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = generate_training_frame()
    frame.to_csv(path, index=False)
    print(f"Generated {len(frame)} clearly labelled synthetic training rows at {path}")

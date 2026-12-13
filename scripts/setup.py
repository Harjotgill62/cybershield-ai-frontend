from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = [
    "data/raw", "data/processed", "data/demo",
    "models/classifier", "models/anomaly",
]

def main():
    for relative in DIRECTORIES:
        (ROOT / relative).mkdir(parents=True, exist_ok=True)
    print("CyberShield AI workspace directories are ready.")

if __name__ == "__main__":
    main()

import json
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ml_model" / "data"
TEST_IMAGES = DATA_DIR / "images" / "test"
TEST_LABELS = DATA_DIR / "labels" / "test"
MODEL_PATH = ROOT / "ml_model" / "artifacts" / "best.pt"
ARTIFACTS_DIR = ROOT / "ml_model" / "artifacts"


# Binary confusion setup:
# 1 = image contains pothole, 0 = no pothole in image
# We mark a prediction as 1 if model finds at least one box above threshold.
def evaluate_binary(conf_threshold: float = 0.30) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Train the model first.")

    model = YOLO(str(MODEL_PATH))

    y_true: list[int] = []
    y_pred: list[int] = []

    image_files = sorted([p for p in TEST_IMAGES.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}])

    for image_path in image_files:
        label_path = TEST_LABELS / f"{image_path.stem}.txt"

        gt_positive = label_path.exists() and label_path.read_text(encoding="utf-8").strip() != ""
        y_true.append(1 if gt_positive else 0)

        prediction = model.predict(source=str(image_path), conf=conf_threshold, verbose=False)[0]
        has_detection = prediction.boxes is not None and len(prediction.boxes) > 0
        y_pred.append(1 if has_detection else 0)

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)

    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=["No Pothole", "Pothole"], yticklabels=["No Pothole", "Pothole"])
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title("Pothole Detection Confusion Matrix")
    cm_path = ARTIFACTS_DIR / "confusion_matrix.png"
    plt.tight_layout()
    plt.savefig(cm_path, dpi=200)
    plt.close()

    metrics = {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "samples": len(y_true),
        "confusion_matrix": cm.tolist(),
    }

    metrics_path = ARTIFACTS_DIR / "evaluation_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("Evaluation complete")
    print(f"Confusion matrix image: {cm_path}")
    print(f"Metrics JSON: {metrics_path}")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    evaluate_binary()

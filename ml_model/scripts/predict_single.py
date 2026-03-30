from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "ml_model" / "artifacts" / "best.pt"


def predict(image_path: str, conf: float = 0.30) -> None:
    model = YOLO(str(MODEL_PATH))
    result = model.predict(source=image_path, conf=conf, save=True, project=str(ROOT / "ml_model" / "runs"), name="single_inference", exist_ok=True)[0]

    if result.boxes is None or len(result.boxes) == 0:
        print("No pothole detected")
        return

    top_conf = float(max(result.boxes, key=lambda b: float(b.conf[0])).conf[0])
    print(f"Pothole detected with confidence: {top_conf:.4f}")


if __name__ == "__main__":
    # Example usage: python scripts/predict_single.py
    sample = ROOT / "dataset" / "images"
    first_image = next(iter(sample.glob("*")), None)
    if first_image is None:
        print("No image found in dataset/images")
    else:
        predict(str(first_image))

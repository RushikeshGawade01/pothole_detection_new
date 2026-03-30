from pathlib import Path

import cv2
from ultralytics import YOLO

from app.core.config import settings


_model = None


def _get_model() -> YOLO:
    global _model
    if _model is None:
        _model = YOLO(settings.model_path)
    return _model


def run_pothole_detection(image_path: Path, conf_threshold: float | None = None) -> dict:
    threshold = conf_threshold or settings.default_confidence_threshold
    model = _get_model()
    results = model.predict(source=str(image_path), conf=threshold, verbose=False)
    result = results[0]

    if result.boxes is None or len(result.boxes) == 0:
        return {
            "is_pothole": False,
            "confidence": 0.0,
            "area_ratio": 0.0,
            "output_path": None,
        }

    best_box = max(result.boxes, key=lambda b: float(b.conf[0]))
    x1, y1, x2, y2 = [float(v) for v in best_box.xyxy[0].tolist()]
    confidence = float(best_box.conf[0])

    img = cv2.imread(str(image_path))
    height, width = img.shape[:2]
    box_area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    total_area = float(width * height)
    area_ratio = box_area / total_area if total_area else 0.0

    rendered = result.plot()
    output_name = f"det_{image_path.name}"
    output_path = settings.resolved_output_dir / output_name
    cv2.imwrite(str(output_path), rendered)

    return {
        "is_pothole": True,
        "confidence": confidence,
        "area_ratio": area_ratio,
        "output_path": str(output_path),
    }

import shutil
from pathlib import Path

import torch
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[2]
DATA_YAML = ROOT / "ml_model" / "data" / "pothole.yaml"
RUNS_DIR = ROOT / "ml_model" / "runs"
ARTIFACTS_DIR = ROOT / "ml_model" / "artifacts"


# def train_model(epochs: int = 50, imgsz: int = 640, batch: int = 16) -> None:
#     ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

#     model = YOLO("yolov8n.pt")
#     results = model.train(
#         data=str(DATA_YAML),
#         epochs=epochs,
#         imgsz=imgsz,
#         batch=batch,
#         project=str(RUNS_DIR),
#         name="pothole_detector",
#         exist_ok=True,
#     )

#     best_weights = Path(results.save_dir) / "weights" / "best.pt"
#     if best_weights.exists():
#         shutil.copy2(best_weights, ARTIFACTS_DIR / "best.pt")

#     results_csv = Path(results.save_dir) / "results.csv"
#     if results_csv.exists():
#         shutil.copy2(results_csv, ARTIFACTS_DIR / "training_logs.csv")

#     print("Training complete")
#     print(f"Best model saved to: {ARTIFACTS_DIR / 'best.pt'}")
#     print(f"Training logs saved to: {ARTIFACTS_DIR / 'training_logs.csv'}")

def _resolve_device(preferred_device: str = "0") -> str:
    if preferred_device.lower() == "cpu":
        return "cpu"

    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        print(f"Using GPU: {gpu_name}")
        return preferred_device

    raise RuntimeError(
        "CUDA GPU is not available in your current PyTorch setup. "
        "Install CUDA-enabled PyTorch and NVIDIA drivers, or run with preferred_device='cpu'."
    )


def train_model(
    epochs: int = 5,
    imgsz: int = 640,
    batch: int = 16,
    preferred_device: str = "0",
    workers: int = 2,
) -> None:
    print("Starting training")
    print(f"DATA_YAML path: {DATA_YAML}")
    print(f"RUNS_DIR: {RUNS_DIR}")
    print(f"ARTIFACTS_DIR: {ARTIFACTS_DIR}")

    device = _resolve_device(preferred_device)
    print(f"Training device: {device}")

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading YOLO model")
    model = YOLO("yolov8n.pt")

    print("Training started")
    results = model.train(
        data=str(DATA_YAML),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device=device,
        workers=workers,
        cache="disk",
        amp=True,
        project=str(RUNS_DIR),
        name="pothole_detector",
        exist_ok=True,
        verbose=True,
    )

    best_weights = Path(results.save_dir) / "weights" / "best.pt"
    if best_weights.exists():
        shutil.copy2(best_weights, ARTIFACTS_DIR / "best.pt")

    results_csv = Path(results.save_dir) / "results.csv"
    if results_csv.exists():
        shutil.copy2(results_csv, ARTIFACTS_DIR / "training_logs.csv")

    print("Training finished")
    print(f"Best model saved to: {ARTIFACTS_DIR / 'best.pt'}")
    print(f"Training logs saved to: {ARTIFACTS_DIR / 'training_logs.csv'}")


if __name__ == "__main__":
    train_model()

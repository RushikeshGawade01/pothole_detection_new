import shutil
import time
from datetime import datetime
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

def _format_duration(seconds: float) -> str:
    total_seconds = int(round(seconds))
    hours, rem = divmod(total_seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def _resolve_device(preferred_device: str = "auto") -> str:
    preferred = preferred_device.strip().lower()
    cuda_available = torch.cuda.is_available()

    print(f"Preferred device: {preferred_device}")
    print(f"CUDA available: {cuda_available}")

    if cuda_available:
        device_count = torch.cuda.device_count()
        print(f"CUDA device count: {device_count}")
        for idx in range(device_count):
            props = torch.cuda.get_device_properties(idx)
            total_memory_gb = props.total_memory / (1024**3)
            print(
                f"[GPU {idx}] {props.name} | VRAM: {total_memory_gb:.2f} GB | "
                f"Compute capability: {props.major}.{props.minor}"
            )

    if preferred == "cpu":
        print("Forced CPU mode requested.")
        return "cpu"

    if not cuda_available:
        print("CUDA GPU not available. Falling back to CPU training.")
        return "cpu"

    if preferred in {"auto", "gpu", "cuda"}:
        print("Using GPU 0.")
        return "0"

    if preferred.startswith("cuda:"):
        preferred = preferred.split(":", 1)[1]

    if preferred.isdigit():
        gpu_index = int(preferred)
        if 0 <= gpu_index < torch.cuda.device_count():
            print(f"Using requested GPU index: {gpu_index}")
            return str(gpu_index)
        print(f"Requested GPU index {gpu_index} is invalid. Falling back to CPU.")
        return "cpu"

    print(f"Unknown device option '{preferred_device}'. Using GPU 0.")
    return "0"


def _attach_training_callbacks(model: YOLO) -> None:
    state = {"train_start": 0.0, "epoch_start": 0.0}

    def on_train_start(trainer):
        state["train_start"] = time.perf_counter()
        batch_size = getattr(trainer, "batch_size", getattr(trainer.args, "batch", "unknown"))
        imgsz = getattr(trainer.args, "imgsz", "unknown")
        print(
            f"[TRAIN] Started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} "
            f"| epochs={trainer.epochs} | batch={batch_size} | imgsz={imgsz}"
        )

    def on_train_epoch_start(trainer):
        state["epoch_start"] = time.perf_counter()
        print(f"[EPOCH {trainer.epoch + 1}/{trainer.epochs}] started")

    def on_train_epoch_end(trainer):
        epoch_elapsed = time.perf_counter() - state["epoch_start"]
        lr = None
        if getattr(trainer, "optimizer", None) and trainer.optimizer.param_groups:
            lr = trainer.optimizer.param_groups[0].get("lr")

        lr_text = f" | lr={lr:.6f}" if isinstance(lr, float) else ""
        print(
            f"[EPOCH {trainer.epoch + 1}/{trainer.epochs}] "
            f"completed in {_format_duration(epoch_elapsed)}{lr_text}"
        )

    def on_train_end(trainer):
        total_elapsed = time.perf_counter() - state["train_start"]
        print(
            f"[TRAIN] Finished at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} "
            f"| total duration={_format_duration(total_elapsed)}"
        )

    model.add_callback("on_train_start", on_train_start)
    model.add_callback("on_train_epoch_start", on_train_epoch_start)
    model.add_callback("on_train_epoch_end", on_train_epoch_end)
    model.add_callback("on_train_end", on_train_end)


def train_model(
    epochs: int = 5,
    imgsz: int = 640,
    batch: int = 16,
    preferred_device: str = "auto",
    workers: int = 2,
) -> None:
    print("Starting training")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"DATA_YAML path: {DATA_YAML}")
    print(f"RUNS_DIR: {RUNS_DIR}")
    print(f"ARTIFACTS_DIR: {ARTIFACTS_DIR}")

    device = _resolve_device(preferred_device)
    print(f"Training device: {device}")

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading YOLO model")
    model = YOLO("yolov8n.pt")
    _attach_training_callbacks(model)

    print(
        f"Config: epochs={epochs}, imgsz={imgsz}, batch={batch}, workers={workers}, "
        f"device={device}, amp={(device != 'cpu')}"
    )

    print("Training started")
    train_start = time.perf_counter()
    results = model.train(
        data=str(DATA_YAML),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device=device,
        workers=workers,
        cache="disk",
        amp=((device != "cpu") and torch.cuda.is_available()),
        project=str(RUNS_DIR),
        name="pothole_detector",
        exist_ok=True,
        verbose=True,
    )
    training_elapsed = time.perf_counter() - train_start

    best_weights = Path(results.save_dir) / "weights" / "best.pt"
    if best_weights.exists():
        shutil.copy2(best_weights, ARTIFACTS_DIR / "best.pt")

    results_csv = Path(results.save_dir) / "results.csv"
    if results_csv.exists():
        shutil.copy2(results_csv, ARTIFACTS_DIR / "training_logs.csv")

    print(f"Training finished in {_format_duration(training_elapsed)}")
    print(f"Best model saved to: {ARTIFACTS_DIR / 'best.pt'}")
    print(f"Training logs saved to: {ARTIFACTS_DIR / 'training_logs.csv'}")


if __name__ == "__main__":
    train_model()

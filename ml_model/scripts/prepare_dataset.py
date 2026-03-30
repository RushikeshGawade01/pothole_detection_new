import random
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
RAW_IMAGES = ROOT / "dataset" / "images"
RAW_ANNOTATIONS = ROOT / "dataset" / "annotations"
YOLO_DATA = ROOT / "ml_model" / "data"

SPLIT_RATIOS = {"train": 0.7, "val": 0.2, "test": 0.1}
CLASS_NAMES = ["pothole"]


def find_image_for_stem(stem: str) -> Path | None:
    for ext in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]:
        candidate = RAW_IMAGES / f"{stem}{ext}"
        if candidate.exists():
            return candidate
    return None


def parse_voc_to_yolo(xml_path: Path) -> list[str]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    size = root.find("size")
    width = float(size.find("width").text)
    height = float(size.find("height").text)

    yolo_lines: list[str] = []
    for obj in root.findall("object"):
        class_name = (obj.find("name").text or "").strip().lower()
        if class_name != "pothole":
            continue

        bbox = obj.find("bndbox")
        xmin = float(bbox.find("xmin").text)
        ymin = float(bbox.find("ymin").text)
        xmax = float(bbox.find("xmax").text)
        ymax = float(bbox.find("ymax").text)

        x_center = ((xmin + xmax) / 2.0) / width
        y_center = ((ymin + ymax) / 2.0) / height
        box_width = (xmax - xmin) / width
        box_height = (ymax - ymin) / height

        yolo_lines.append(f"0 {x_center:.6f} {y_center:.6f} {box_width:.6f} {box_height:.6f}")

    return yolo_lines


def clean_output_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def build_dataset() -> None:
    random.seed(42)
    clean_output_dir(YOLO_DATA)

    for split in SPLIT_RATIOS:
        (YOLO_DATA / "images" / split).mkdir(parents=True, exist_ok=True)
        (YOLO_DATA / "labels" / split).mkdir(parents=True, exist_ok=True)

    xml_files = sorted(RAW_ANNOTATIONS.glob("*.xml"))
    samples: list[tuple[Path, list[str], str]] = []

    for xml_file in xml_files:
        stem = xml_file.stem
        image_file = find_image_for_stem(stem)
        if image_file is None:
            continue

        labels = parse_voc_to_yolo(xml_file)
        samples.append((image_file, labels, stem))

    random.shuffle(samples)
    total = len(samples)
    train_end = int(total * SPLIT_RATIOS["train"])
    val_end = train_end + int(total * SPLIT_RATIOS["val"])

    splits = {
        "train": samples[:train_end],
        "val": samples[train_end:val_end],
        "test": samples[val_end:],
    }

    for split, split_samples in splits.items():
        for image_file, labels, stem in split_samples:
            dst_image = YOLO_DATA / "images" / split / image_file.name
            dst_label = YOLO_DATA / "labels" / split / f"{stem}.txt"

            shutil.copy2(image_file, dst_image)
            dst_label.write_text("\n".join(labels), encoding="utf-8")

    dataset_yaml = {
        "path": str(YOLO_DATA),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": CLASS_NAMES,
    }

    yaml_path = YOLO_DATA / "pothole.yaml"
    yaml_path.write_text(yaml.safe_dump(dataset_yaml, sort_keys=False), encoding="utf-8")

    print(f"Prepared {total} samples")
    for split, split_samples in splits.items():
        print(f"{split}: {len(split_samples)}")
    print(f"Dataset YAML: {yaml_path}")


if __name__ == "__main__":
    build_dataset()

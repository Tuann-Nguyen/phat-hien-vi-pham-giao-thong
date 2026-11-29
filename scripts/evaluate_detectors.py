"""Compare two local fine-tuned car/motorcycle detectors on one audited split.

Example (validation first; reserve test for the final frozen experiment):
  python scripts/evaluate_detectors.py --weights models/n-best.pt \
    --weights models/s-best.pt --data data/dataset/data.yaml \
    --manifest data/dataset/sources.csv --output runtime/detector-evaluations

Only model.val measurements are reported. Detector timing is NOT video-pipeline
FPS and detector AP is NOT traffic-violation Precision/Recall/F1.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
import os
import re
from pathlib import Path
import platform
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_dataset import validate
from scripts.validate_training_labels import (
    SUPPORTED_CLASS_SCHEMAS,
    TARGET_CLASSES,
    _normalize_names,
    audit_training_labels,
)

CLASSES = list(TARGET_CLASSES)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def environment(device):
    """Read actual hardware/library metadata; do not infer GPU availability."""
    import torch
    packages = {}
    for name in ["ultralytics", "torch", "torchvision", "numpy", "Pillow"]:
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    cuda_available = bool(torch.cuda.is_available())
    if device == "0" and not cuda_available:
        raise ValueError("Đã chọn GPU 0 nhưng CUDA không khả dụng; dùng --device cpu hoặc môi trường GPU.")
    return {
        "python": platform.python_version(), "platform": platform.platform(),
        "cpu": platform.processor() or platform.machine(), "logical_cpu_count": os.cpu_count(),
        "packages": packages, "requested_device": device,
        "cuda_available": cuda_available, "torch_cuda": torch.version.cuda,
        "gpu": torch.cuda.get_device_name(0) if cuda_available else None,
    }


def _write_record(path, record):
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def _finite(value, label):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"Ultralytics trả về {label} không hữu hạn; không ghi thành kết quả đạt.")
    return value


def _dataset_snapshot(data, manifest, run_dir, split):
    """Bind Ultralytics to exact audited paths, with no YAML download hook."""
    import yaml
    from PIL import Image

    raw_spec = yaml.safe_load(Path(data).read_text(encoding="utf-8"))
    spec_names = _normalize_names(raw_spec.get("names") if isinstance(raw_spec, dict) else None)
    snapshot_names = spec_names if spec_names in SUPPORTED_CLASS_SCHEMAS else list(CLASSES)

    with manifest.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    grouped = {name: [] for name in ["train", "val", "test"]}
    selected = []
    counts = {name: 0 for name in CLASSES}
    negatives = 0
    group_images = {}
    group_counts = {}
    # Hash every image AND label: changing annotations must change the dataset ID.
    fingerprint = hashlib.sha256()
    for row in sorted(rows, key=lambda row: (row["split"], row["image_path"])):
        relative = Path(row["image_path"])
        image = (manifest.parent / relative).resolve()
        label = manifest.parent / Path("labels", *relative.parts[1:]).with_suffix(".txt")
        image_hash, label_hash = sha256_file(image), sha256_file(label)
        fingerprint.update(json.dumps([row["split"], row["image_path"], image_hash, label_hash],
                                      ensure_ascii=False).encode("utf-8"))
        grouped[row["split"]].append(str(image))
        if row["split"] == split:
            try:
                with Image.open(image) as decoded:
                    decoded.verify()
            except Exception as exc:
                raise ValueError(f"Ảnh {split} không đọc được: {image.name}") from exc
            group_key = (row.get("source_group") or row["source_video"]).strip()
            group_images.setdefault(group_key, []).append(str(image))
            g_counter = group_counts.setdefault(group_key, {name: 0 for name in CLASSES})
            lines = [line for line in label.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
            has_target = False
            for line in lines:
                cls_idx = int(float(line.split()[0]))
                if cls_idx < len(CLASSES):
                    counts[CLASSES[cls_idx]] += 1
                    g_counter[CLASSES[cls_idx]] += 1
                    has_target = True
            negatives += not has_target
            selected.append(str(image))
    if not selected or any(counts[name] == 0 for name in CLASSES):
        raise ValueError(f"Tập {split} phải có ảnh và nhãn của cả car/motorcycle; số khung bao: {counts}")
    snapshot = {"path": str(manifest.parent), "names": snapshot_names, "nc": len(snapshot_names)}
    for name, images in grouped.items():
        listing = run_dir / f"{name}.txt"
        listing.write_text("\n".join(images) + "\n", encoding="utf-8")
        snapshot[name] = str(listing)
    snapshot_path = run_dir / "audited-data.yaml"
    snapshot_path.write_text(yaml.safe_dump(snapshot, sort_keys=False), encoding="utf-8")
    group_specs = {}
    groups_dir = run_dir / "groups"
    for group_key, images in sorted(group_images.items()):
        groups_dir.mkdir(exist_ok=True)
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", group_key).strip("_") or "group"
        g_list = groups_dir / f"{safe}-{split}.txt"
        g_list.write_text("\n".join(images) + "\n", encoding="utf-8")
        g_yaml = groups_dir / f"{safe}-data.yaml"
        g_snapshot = dict(snapshot)
        g_snapshot[split] = str(g_list)
        g_yaml.write_text(yaml.safe_dump(g_snapshot, sort_keys=False), encoding="utf-8")
        group_specs[group_key] = {
            "data": str(g_yaml),
            "images": len(images),
            "ground_truth_boxes": group_counts[group_key],
        }
    return snapshot_path, {
        "all_images_and_labels_sha256": fingerprint.hexdigest(),
        "evaluated_images": len(selected), "ground_truth_boxes": counts,
        "negative_images": int(negatives),
        "resolved_data_sha256": sha256_file(snapshot_path),
        "binding": "absolute manifest image lists; original YAML download directives not copied",
        "_group_specs": group_specs,
    }


def _metrics(result, expected_counts, *, require_all_classes=True):
    """Use observed AP class indices, never Metric.maps' absent-class fallback."""
    box = result.box
    aggregate = {"precision": _finite(box.mp, "precision"), "recall": _finite(box.mr, "recall"),
                 "map50": _finite(box.map50, "mAP50"), "map50_95": _finite(box.map, "mAP50-95")}
    per_class = {}
    indices = [int(value) for value in result.ap_class_index]
    target_counts = result.nt_per_class
    for class_id, name in enumerate(CLASSES):
        observed = int(target_counts[class_id]) if target_counts is not None and len(target_counts) > class_id else None
        if observed != expected_counts[name]:
            raise ValueError(f"Số nhãn {name} Ultralytics đã đánh giá ({observed}) khác tiền kiểm ({expected_counts[name]}).")
        if expected_counts[name] == 0 and not require_all_classes:
            continue
        if class_id not in indices:
            raise ValueError(f"Không có chỉ số AP thực tế cho lớp {name}.")
        values = result.class_result(indices.index(class_id))
        per_class[name] = dict(zip(["precision", "recall", "map50", "map50_95"],
                                  [_finite(value, name) for value in values]))
        per_class[name]["ground_truth_boxes"] = observed
    speed = {str(key): _finite(value, f"speed/{key}") for key, value in result.speed.items()}
    if any(value < 0 for value in speed.values()):
        raise ValueError("Thời gian detector không được âm.")
    return {"aggregate": aggregate, "per_class": per_class,
            "speed_ms_per_image": speed,
            "timing_scope": "Ultralytics detector validation stages only; excludes tracking, signal rules, evidence, web and storage",
            "precision_recall_scope": "Ultralytics detector validation operating point; not event-level metrics or necessarily fixed-conf P/R"}


def run_comparison(weights, data, manifest, output, *, split="val", device="cpu", batch=8,
                   conf=0.001, iou=0.7, per_group=False, model_factory=None, env_provider=None):
    """Return a persistent report; errors are recorded instead of fabricated metrics.

    model_factory/env_provider support software tests. Callers must not present
    mock reports as actual model evidence; tests write only to temporary folders.
    """
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    run_dir = Path(output).resolve() / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    record_path = run_dir / "comparison.json"
    record = {
        "schema_version": 1, "run_id": run_id, "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "preflight", "report_path": str(record_path),
        "evidence_mode": "mock_validation" if model_factory is not None else "actual_model_validation",
        "scope": "car/motorcycle detector validation, not event/pipeline evaluation",
        "split": split, "models": [], "metrics": None,
        "limitations": ["Software tests and synthetic data do not establish real model quality.",
                        "No video-pipeline FPS is derived from detector timing.",
                        "Use val for choices; test is for the final frozen comparison.",
                        "Source/hash and label syntax audits cannot prove visual annotation correctness."],
    }
    _write_record(record_path, record)
    try:
        if split not in {"val", "test"}:
            raise ValueError("--split chỉ nhận val hoặc test")
        if device not in {"cpu", "0"}:
            raise ValueError("--device chỉ nhận cpu hoặc 0")
        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
            raise ValueError("--batch phải là số nguyên dương")
        if (not isinstance(conf, (int, float)) or not math.isfinite(conf) or not 0 <= conf <= 1
                or not isinstance(iou, (int, float)) or not math.isfinite(iou) or not 0 < iou <= 1):
            raise ValueError("--conf phải trong [0,1], --iou trong (0,1]")
        if not isinstance(weights, (list, tuple)) or len(weights) != 2:
            raise ValueError("Cần đúng hai --weights, mỗi cờ chỉ một tệp .pt cục bộ")
        paths = [Path(path).expanduser().resolve() for path in weights]
        if len(set(paths)) != 2:
            raise ValueError("Hai --weights phải trỏ đến hai tệp khác nhau")
        for path in paths:
            if path.suffix.lower() != ".pt" or not path.is_file():
                raise ValueError(f"Không có trọng số .pt cục bộ: {path}")
            record["models"].append({"path": str(path), "sha256": sha256_file(path),
                                      "bytes": path.stat().st_size, "status": "pending", "metrics": None})
        if record["models"][0]["sha256"] == record["models"][1]["sha256"]:
            raise ValueError("Hai tệp trọng số giống hệt nhau; đây không phải so sánh hai mô hình khác nhau")
        data, manifest = Path(data).expanduser().resolve(), Path(manifest).expanduser().resolve()
        if not data.is_file() or not manifest.is_file():
            raise ValueError("Cần data.yaml và manifest tồn tại cục bộ")
        record["inputs"] = {"data": str(data), "data_sha256": sha256_file(data),
                              "manifest": str(manifest), "manifest_sha256": sha256_file(manifest)}
        record["source_audit"] = validate(manifest, data)
        if not record["source_audit"]["valid"]:
            raise ValueError("Tiền kiểm nguồn/chia tập không đạt; xem source_audit.errors")
        record["label_audit"] = audit_training_labels(manifest, data)
        if not record["label_audit"]["valid"]:
            raise ValueError("Tiền kiểm nhãn không đạt; xem label_audit.errors")
        snapshot, dataset = _dataset_snapshot(data, manifest, run_dir, split)
        group_specs = dataset.pop("_group_specs", {})
        record["dataset"] = dataset
        record["environment"] = (env_provider or environment)(device)
        shared = {"data": str(snapshot), "split": split, "imgsz": 640, "batch": batch,
                  "conf": float(conf), "iou": float(iou), "device": device,
                  "workers": 0, "plots": False, "save_json": False, "save_txt": False,
                  "half": False, "augment": False, "rect": True, "max_det": 300,
                  "single_cls": False, "agnostic_nms": False, "seed": 42,
                  "deterministic": True, "verbose": False}
        record["shared_validation_arguments"] = shared
        if model_factory is None:
            from ultralytics import YOLO
            model_factory = YOLO
        record["status"] = "running"
        _write_record(record_path, record)
        for index, entry in enumerate(record["models"], 1):
            start = time.perf_counter()
            try:
                if sha256_file(entry["path"]) != entry["sha256"]:
                    raise ValueError("Trọng số thay đổi sau tiền kiểm")
                # Re-audit before each model; a changing dataset invalidates fairness.
                source_check = validate(manifest, data)
                label_check = audit_training_labels(manifest, data)
                if not source_check["valid"] or not label_check["valid"]:
                    raise ValueError("Dữ liệu/nhãn thay đổi hoặc không còn đạt tiền kiểm")
                if sha256_file(data) != record["inputs"]["data_sha256"] or sha256_file(manifest) != record["inputs"]["manifest_sha256"]:
                    raise ValueError("data.yaml hoặc manifest thay đổi giữa thí nghiệm")
                _, now = _dataset_snapshot(data, manifest, run_dir, split)
                if now["all_images_and_labels_sha256"] != dataset["all_images_and_labels_sha256"]:
                    raise ValueError("Ảnh/nhãn thay đổi giữa thí nghiệm")
                model = model_factory(entry["path"], task="detect")
                names = _normalize_names(model.names)
                if model.task != "detect" or names not in SUPPORTED_CLASS_SCHEMAS:
                    raise ValueError(
                        "Trọng số phải là detector đã tinh chỉnh với đúng thứ tự lớp "
                        "car, motorcycle (hoặc kèm person, other_vehicle); không dùng nguyên checkpoint COCO 80 lớp."
                    )
                val_kwargs = dict(shared, project=str(run_dir / "ultralytics"), name=f"model-{index}", exist_ok=False)
                if len(names) > len(CLASSES):
                    val_kwargs["classes"] = [0, 1]
                result = model.val(**val_kwargs)
                if (sha256_file(entry["path"]) != entry["sha256"]
                        or sha256_file(data) != record["inputs"]["data_sha256"]
                        or sha256_file(manifest) != record["inputs"]["manifest_sha256"]):
                    raise ValueError("Trọng số/data/manifest thay đổi trong khi đánh giá")
                _, after = _dataset_snapshot(data, manifest, run_dir, split)
                after.pop("_group_specs", None)
                if after["all_images_and_labels_sha256"] != dataset["all_images_and_labels_sha256"]:
                    raise ValueError("Ảnh/nhãn thay đổi trong khi đánh giá")
                metrics_payload = _metrics(result, dataset["ground_truth_boxes"])
                if per_group and group_specs:
                    per_group_metrics = {}
                    for group_key, g_spec in group_specs.items():
                        g_kwargs = dict(val_kwargs)
                        g_kwargs["data"] = g_spec["data"]
                        g_kwargs["name"] = f"model-{index}-{Path(g_spec['data']).stem}"
                        g_res = model.val(**g_kwargs)
                        g_metrics = _metrics(g_res, g_spec["ground_truth_boxes"], require_all_classes=False)
                        g_metrics["evaluated_images"] = g_spec["images"]
                        per_group_metrics[group_key] = g_metrics
                    metrics_payload["per_source_group"] = per_group_metrics
                entry["metrics"] = metrics_payload
                entry["status"] = "completed"
            except Exception as exc:
                entry["status"] = "failed"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                entry["metrics"] = None
            entry["wall_seconds_including_load_and_checks"] = round(time.perf_counter() - start, 6)
            _write_record(record_path, record)
        record["status"] = "completed" if all(e["status"] == "completed" for e in record["models"]) else "failed"
    except Exception as exc:
        record["status"] = "blocked"
        record["error"] = f"{type(exc).__name__}: {exc}"
        for entry in record["models"]:
            if entry["status"] == "pending":
                entry["status"] = "not_run"
    record["finished_at"] = datetime.now(timezone.utc).isoformat()
    _write_record(record_path, record)
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--weights", action="append", required=True, help="Repeat twice; trusted LOCAL fine-tuned .pt files only")
    parser.add_argument("--data", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True, help="Directory for a new non-overwriting experiment subdirectory")
    parser.add_argument("--split", choices=["val", "test"], default="val")
    parser.add_argument("--device", choices=["cpu", "0"], default="cpu")
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--conf", type=float, default=0.001)
    parser.add_argument("--iou", type=float, default=0.7)
    parser.add_argument("--per-group", action="store_true", help="Also break down validation metrics per source_group")
    args = parser.parse_args(argv)
    record = run_comparison(**vars(args))
    print(json.dumps({"status": record["status"], "report_path": record["report_path"],
                      "error": record.get("error")}, ensure_ascii=False, indent=2))
    return 0 if record["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())

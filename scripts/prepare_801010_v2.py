"""Build Phase-2 training dataset `trafficcam-801010-v2` without touching `val=242` or `test=232`.

Enhancements strictly confined to `train`:
1. Promote TrafficCAM `train` author annotations to 4 classes (`0: car`, `1: motorcycle`,
   `2: person` [Pedestrian/Pesestrian], `3: other_vehicle` [Auto/Bus/Truck/LCV/e-Rickshaw/Tractor])
   while asserting every `car`/`motorcycle` box in `train` and every image/label byte in
   `val` and `test` remains identical to `trafficcam-801010-v1`.
2. Add visually audited crisp daylight `AAU RainSnow` (`CC-BY-4.0`) frames (`Hasserisvej-1/2/3`,
   `Hjorringvej-2`, `Ostre-1/3`; excluding `Hadsundvej` unboxed parking lots), contributing 3 new
   intersection geometries, pure empty daylight background frames, and non-target road users.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.import_public_coco import coco_box
from scripts.import_trafficcam import polygon_box
from scripts.validate_dataset import validate
from scripts.validate_training_labels import AUXILIARY_CLASSES, audit_training_labels

DEFAULT_V1 = ROOT / "data" / "staging" / "trafficcam-801010-v1"
DEFAULT_AAU_ANN = ROOT / "data" / "raw" / "aau-rainsnow-review" / "aauRainSnow-rgb.json"
DEFAULT_AAU_ACQ = ROOT / "data" / "raw" / "aau-rainsnow-daylight-v2" / "acquisition.json"
DEFAULT_AAU_ROOT = ROOT / "data" / "raw" / "aau-rainsnow-daylight-v2" / "images"
DEFAULT_TARGET = ROOT / "data" / "staging" / "trafficcam-801010-v2"

NAMES = list(AUXILIARY_CLASSES)
TRAFFICCAM_TRAIN_MAP = {
    "LMV": 0,
    "MotorBike": 1,
    "Pedestrian": 2,
    "Pesestrian": 2,
    "Auto": 3,
    "Bus": 3,
    "Truck": 3,
    "LCV": 3,
    "e-Rickshaw": 3,
    "Tractor": 3,
}
AAU_TRAIN_MAP = {
    "car": 0,
    "motorbike": 1,
    "motorcycle": 1,
    "person": 2,
    "bus": 3,
    "truck": 3,
    "bicycle": 3,
}
APPROVED_AAU_SEQUENCES = {
    "Hasserisvej/Hasserisvej-1": "aau_hasserisvej",
    "Hasserisvej/Hasserisvej-2": "aau_hasserisvej",
    "Hasserisvej/Hasserisvej-3": "aau_hasserisvej",
    "Hjorringvej/Hjorringvej-2": "aau_hjorringvej",
    "Ostre/Ostre-1": "aau_ostre",
    "Ostre/Ostre-3": "aau_ostre",
}
AAU_SOURCE_URL = "https://www.kaggle.com/datasets/aalborguniversity/aau-rainsnow"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _link_or_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {dst}")
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def _convert_trafficcam_train_label(ann_path: Path, expected_v1_label: Path) -> tuple[str, Counter[str], Counter[str]]:
    """Promote 4 classes on TrafficCAM train while proving exact 0/1 parity with v1."""
    data = json.loads(ann_path.read_text(encoding="utf-8"))
    width, height = data["imageWidth"], data["imageHeight"]
    lines = []
    seen_shapes: set[str] = set()
    class_counts: Counter[str] = Counter()
    excluded: Counter[str] = Counter()
    v1_target_lines = [line.strip() for line in expected_v1_label.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rebuilt_target_lines = []

    for shape in data.get("shapes", []):
        key = json.dumps(shape, sort_keys=True, ensure_ascii=False)
        if key in seen_shapes:
            continue
        seen_shapes.add(key)
        label = shape["label"]
        box = polygon_box(shape, width, height, bbox_extent_only=True)
        if label not in TRAFFICCAM_TRAIN_MAP:
            excluded[label] += 1
            continue
        cls_id = TRAFFICCAM_TRAIN_MAP[label]
        formatted = f"{cls_id} " + " ".join(f"{v:.12g}" for v in box)
        lines.append(formatted)
        class_counts[NAMES[cls_id]] += 1
        if cls_id in (0, 1):
            rebuilt_target_lines.append(formatted)

    if rebuilt_target_lines != v1_target_lines:
        raise ValueError(f"Class 0/1 parity mismatch on {ann_path.name} vs {expected_v1_label.name}")
    return ("\n".join(lines) + ("\n" if lines else "")), class_counts, excluded


def build_v2_dataset(
    v1_dir: Path = DEFAULT_V1,
    target_dir: Path = DEFAULT_TARGET,
    aau_ann_path: Path = DEFAULT_AAU_ANN,
    aau_acq_path: Path = DEFAULT_AAU_ACQ,
    aau_images_root: Path = DEFAULT_AAU_ROOT,
) -> dict:
    v1_dir, target_dir = Path(v1_dir).resolve(), Path(target_dir).resolve()
    if target_dir.exists():
        raise FileExistsError(f"Refusing existing target directory: {target_dir}")

    with (v1_dir / "sources.csv").open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        v1_rows = list(reader)
    if "mapping_policy" not in fields:
        fields.append("mapping_policy")

    aau_data = json.loads(Path(aau_ann_path).read_text(encoding="utf-8"))
    aau_acq = json.loads(Path(aau_acq_path).read_text(encoding="utf-8"))
    cat_names = {c["id"]: c["name"] for c in aau_data["categories"]}
    aau_by_name = {im["file_name"]: im for im in aau_data["images"]}
    aau_anns: dict[int, list[dict]] = {}
    for ann in aau_data["annotations"]:
        aau_anns.setdefault(ann["image_id"], []).append(ann)

    new_rows = []
    seen_hashes: dict[str, str] = {}
    split_counts: Counter[str] = Counter()
    group_counts = {s: Counter() for s in ("train", "val", "test")}
    class_boxes = {s: Counter() for s in ("train", "val", "test")}
    excluded_total: Counter[str] = Counter()
    sentinel_ignored = 0

    staging = Path(tempfile.mkdtemp(prefix=".trafficcam-v2-", dir=target_dir.parent))
    try:
        for split in ("train", "val", "test"):
            (staging / "images" / split).mkdir(parents=True)
            (staging / "labels" / split).mkdir(parents=True)

        for row in v1_rows:
            split = row["split"].strip()
            rel_img = PurePosixPath(row["image_path"])
            rel_lbl = PurePosixPath("labels", *rel_img.parts[1:]).with_suffix(".txt")
            src_img = v1_dir.joinpath(*rel_img.parts)
            src_lbl = v1_dir.joinpath(*rel_lbl.parts)
            dst_img = staging.joinpath(*rel_img.parts)
            dst_lbl = staging.joinpath(*rel_lbl.parts)
            _link_or_copy(src_img, dst_img)

            img_digest = row["sha256"].lower()
            seen_hashes[img_digest] = split

            pres_rel = row.get("preserved_annotation_path", "").strip()
            if pres_rel:
                src_ann = v1_dir.joinpath(*PurePosixPath(pres_rel).parts)
                dst_ann = staging.joinpath(*PurePosixPath(pres_rel).parts)
                _link_or_copy(src_ann, dst_ann)

            updated = dict(row)
            if split == "train":
                if not pres_rel:
                    raise ValueError(f"Missing preserved_annotation_path for train row {rel_img}")
                lbl_text, cls_cnt, exc_cnt = _convert_trafficcam_train_label(src_ann, src_lbl)
                dst_lbl.write_text(lbl_text, encoding="utf-8")
                class_boxes["train"].update(cls_cnt)
                excluded_total.update(exc_cnt)
                updated["negative_image"] = str(not lbl_text).lower()
                updated["excluded_classes"] = json.dumps(dict(exc_cnt))
                updated["mapping_policy"] = "trafficcam_4class_v2"
            else:
                updated["mapping_policy"] = updated.get("mapping_policy") or "trafficcam_2class_v1"
                _link_or_copy(src_lbl, dst_lbl)
                if _sha256_bytes(dst_lbl.read_bytes()) != _sha256_bytes(src_lbl.read_bytes()):
                    raise ValueError(f"Label integrity drift on locked {split}: {rel_lbl}")
                for line in dst_lbl.read_text(encoding="utf-8-sig").splitlines():
                    if line.strip():
                        cid = int(line.split()[0])
                        if cid not in (0, 1):
                            raise ValueError(f"Unexpected non-target class {cid} in {split}: {rel_lbl}")
                        class_boxes[split][NAMES[cid]] += 1

            group_counts[split][row["source_group"].strip()] += 1
            split_counts[split] += 1
            new_rows.append(updated)

        # Add visually audited crisp daylight AAU RainSnow subset (CC-BY-4.0) to train ONLY.
        aau_added = 0
        aau_boxes: Counter[str] = Counter()
        aau_empty = 0
        aau_no_target = 0
        for rec in sorted(aau_acq["records"], key=lambda r: r["file_name"]):
            seq = rec["sequence"]
            if seq not in APPROVED_AAU_SEQUENCES:
                continue
            fname = rec["file_name"]
            src_img = Path(aau_images_root) / Path(*PurePosixPath(fname).parts)
            img_bytes = src_img.read_bytes()
            img_digest = _sha256_bytes(img_bytes)
            if img_digest != rec["sha256"].lower():
                raise ValueError(f"AAU image digest mismatch: {fname}")
            if img_digest in seen_hashes:
                raise ValueError(f"AAU image hash overlaps existing split: {fname}")
            with Image.open(src_img) as opened:
                w_img, h_img = opened.size
                opened.verify()

            im_meta = aau_by_name[fname]
            if (w_img, h_img) != (im_meta["width"], im_meta["height"]):
                raise ValueError(f"AAU size mismatch: {fname}")

            lines = []
            im_counts: Counter[str] = Counter()
            for ann in aau_anns.get(im_meta["id"], []):
                box = coco_box(ann, w_img, h_img, ignore_empty=True)
                if box is None:
                    sentinel_ignored += 1
                    continue
                cname = cat_names[ann["category_id"]]
                if cname not in AAU_TRAIN_MAP:
                    raise ValueError(f"Unmapped AAU category {cname} in {fname}")
                cid = AAU_TRAIN_MAP[cname]
                lines.append(f"{cid} " + " ".join(f"{v:.10g}" for v in box))
                im_counts[NAMES[cid]] += 1

            target_name = f"aau_daylight_v2_{im_meta['id']:04d}.png"
            rel_img = PurePosixPath("images", "train", target_name)
            rel_lbl = PurePosixPath("labels", "train", Path(target_name).stem + ".txt")
            dst_img = staging.joinpath(*rel_img.parts)
            dst_lbl = staging.joinpath(*rel_lbl.parts)
            _link_or_copy(src_img, dst_img)
            lbl_text = "\n".join(lines) + ("\n" if lines else "")
            dst_lbl.write_text(lbl_text, encoding="utf-8")

            src_group = APPROVED_AAU_SEQUENCES[seq]
            seen_hashes[img_digest] = "train"
            split_counts["train"] += 1
            aau_added += 1
            aau_empty += int(not lines)
            aau_no_target += int(im_counts["car"] == 0 and im_counts["motorcycle"] == 0)
            class_boxes["train"].update(im_counts)
            aau_boxes.update(im_counts)
            group_counts["train"][src_group] += 1

            aau_row = {col: "" for col in fields}
            aau_extra = {
                "image_path": rel_img.as_posix(),
                "source_video": seq,
                "source_group": src_group,
                "split": "train",
                "sha256": img_digest,
                "source_url": AAU_SOURCE_URL,
                "license": "CC-BY-4.0",
                "original_image_path": f"aaurainsnow/{fname}",
                "image_policy": "aau_daylight_author_verified_train_only",
                "geometry_policy": "coco_bbox_v1",
                "annotation_origin": "author_provided_converted_not_student_manual",
                "daylight_verified": "true",
                "labels_reviewed": "true",
                "review_notes": "Audited crisp daylight AAU intersection frame (excluding unboxed parking-lot sequences); train-only auxiliary + negative supplement.",
                "negative_image": str(not lines).lower(),
                "excluded_classes": "{}",
                "mapping_policy": "aau_4class_v2",
            }
            for col in aau_extra:
                if col not in fields:
                    fields.append(col)
            aau_row.update(aau_extra)
            new_rows.append(aau_row)

        src_trans = v1_dir / "transformations.json"
        if src_trans.is_file():
            _link_or_copy(src_trans, staging / "transformations.json")

        with (staging / "sources.csv").open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(new_rows)

        data_yaml = staging / "data.yaml"
        data_yaml.write_text(
            yaml.safe_dump({"train": "images/train", "val": "images/val", "test": "images/test", "names": NAMES}, sort_keys=False),
            encoding="utf-8",
        )

        total = len(new_rows)
        pct = {s: round(100.0 * split_counts[s] / total, 2) for s in ("train", "val", "test")}
        report = {
            "dataset_id": "trafficcam-801010-v2",
            "base_dataset": str(v1_dir.relative_to(ROOT).as_posix()) if v1_dir.is_relative_to(ROOT) else v1_dir.name,
            "images": total,
            "split_counts": dict(split_counts),
            "split_percentages": pct,
            "class_names": NAMES,
            "class_boxes": {s: dict(class_boxes[s]) for s in ("train", "val", "test")},
            "train_excluded_remaining": dict(excluded_total),
            "aau_daylight_supplement": {
                "images": aau_added,
                "pure_empty_images": aau_empty,
                "zero_car_zero_motorcycle_images": aau_no_target,
                "boxes": dict(aau_boxes),
                "ignored_empty_sentinels": sentinel_ignored,
                "approved_sequences": sorted(APPROVED_AAU_SEQUENCES),
            },
            "group_counts": {s: dict(group_counts[s]) for s in ("train", "val", "test")},
            "val_test_locked_unchanged": True,
            "group_leakage": False,
        }
        (staging / "import-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (staging / "REVIEW_SCOPE.md").write_text(
            f"# TrafficCAM + AAU Daylight Split (~80/10/10) — Phase 2 (v2)\n\n"
            f"- Total unique images: {total} (train={split_counts['train']}, val={split_counts['val']}, test={split_counts['test']})\n"
            f"- Train classes (nc=4): {', '.join(NAMES)} — auxiliary person/other_vehicle promoted from author annotations.\n"
            f"- Val (242) and Test (232 Viaduct) kept byte-identical to v1 (`car`, `motorcycle` only).\n"
            f"- AAU RainSnow (CC-BY-4.0) train supplement: {aau_added} visually audited daylight frames ({aau_empty} pure empty, {aau_no_target} zero car/motorcycle).\n",
            encoding="utf-8",
        )

        audit = validate(staging / "sources.csv", data_yaml)
        labels = audit_training_labels(staging / "sources.csv", data_yaml)
        if not audit["valid"] or not labels["valid"]:
            raise ValueError(json.dumps({"audit": audit, "labels": labels}, ensure_ascii=False))
        staging.rename(target_dir)
    finally:
        if staging.exists():
            shutil.rmtree(staging)

    return {"report": report, "audit": audit, "label_audit": labels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v1", type=Path, default=DEFAULT_V1)
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    parser.add_argument("--aau-ann", type=Path, default=DEFAULT_AAU_ANN)
    parser.add_argument("--aau-acq", type=Path, default=DEFAULT_AAU_ACQ)
    parser.add_argument("--aau-images", type=Path, default=DEFAULT_AAU_ROOT)
    args = parser.parse_args()
    result = build_v2_dataset(args.v1, args.target, args.aau_ann, args.aau_acq, args.aau_images)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

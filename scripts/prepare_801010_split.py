"""Build a deterministic ~80/10/10 (79.00/10.72/10.28) group-disjoint split from trafficcam-combined-review-v1."""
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

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_dataset import validate
from scripts.validate_training_labels import audit_training_labels

DEFAULT_SOURCE = ROOT / "data" / "staging" / "trafficcam-combined-review-v1"
DEFAULT_TARGET = ROOT / "data" / "staging" / "trafficcam-801010-v1"

GROUP_TO_SPLIT = {
    "trafficcam_blr_same_road_camera_review_20261119": "train",
    "trafficcam_mumbai_urse_highway": "train",
    "trafficcam_noidasw_zebra_junction": "val",
    "trafficcam_nt2_nt4o3_planted_median": "val",
    "trafficcam_ucf_rural_junction": "val",
    "trafficcam_nd_o2_under_viaduct": "test",
}


def link_or_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        raise FileExistsError(f"Refusing to overwrite existing destination file: {dst}")
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def build_split_dataset(source_dir: Path, target_dir: Path) -> dict:
    source_dir = source_dir.resolve()
    target_dir = target_dir.resolve()
    if target_dir.exists():
        raise FileExistsError(f"Refusing existing target directory: {target_dir}")

    src_manifest = source_dir / "sources.csv"
    with src_manifest.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        rows = list(reader)

    target_dir.mkdir(parents=True)
    new_rows = []
    split_counts: Counter[str] = Counter()
    group_counts = {s: Counter() for s in ("train", "val", "test")}
    class_boxes = {s: Counter() for s in ("train", "val", "test")}
    seen_videos: dict[str, str] = {}

    for row in rows:
        grp = row["source_group"].strip()
        if grp not in GROUP_TO_SPLIT:
            raise ValueError(f"Unmapped source_group: {grp}")
        new_split = GROUP_TO_SPLIT[grp]
        vid = row["source_video"].strip()
        if vid in seen_videos and seen_videos[vid] != new_split:
            raise ValueError(f"source_video {vid} mapped to multiple splits")
        seen_videos[vid] = new_split

        old_rel = PurePosixPath(row["image_path"])
        filename = old_rel.name
        new_rel = PurePosixPath("images", new_split, filename)
        old_lbl = PurePosixPath("labels", *old_rel.parts[1:]).with_suffix(".txt")
        new_lbl = PurePosixPath("labels", new_split, filename).with_suffix(".txt")

        src_img = source_dir.joinpath(*old_rel.parts)
        dst_img = target_dir.joinpath(*new_rel.parts)
        link_or_copy(src_img, dst_img)

        src_lbl = source_dir.joinpath(*old_lbl.parts)
        dst_lbl = target_dir.joinpath(*new_lbl.parts)
        link_or_copy(src_lbl, dst_lbl)

        for line in dst_lbl.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                cls_idx = int(line.split()[0])
                if cls_idx not in (0, 1):
                    raise ValueError(f"Unexpected class index {cls_idx} in {dst_lbl}")
                class_boxes[new_split]["car" if cls_idx == 0 else "motorcycle"] += 1
        group_counts[new_split][grp] += 1

        pres_rel = row.get("preserved_annotation_path", "").strip()
        if pres_rel:
            src_ann = source_dir.joinpath(*PurePosixPath(pres_rel).parts)
            dst_ann = target_dir.joinpath(*PurePosixPath(pres_rel).parts)
            link_or_copy(src_ann, dst_ann)

        updated = dict(row)
        updated["split"] = new_split
        updated["image_path"] = new_rel.as_posix()
        new_rows.append(updated)
        split_counts[new_split] += 1

    # Link transformations.json (exact SHA-256 preserved without duplicating disk bytes)
    src_trans = source_dir / "transformations.json"
    if src_trans.is_file():
        link_or_copy(src_trans, target_dir / "transformations.json")

    with (target_dir / "sources.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(new_rows)

    data_yaml_path = target_dir / "data.yaml"
    data_yaml_path.write_text(
        "train: images/train\nval: images/val\ntest: images/test\nnames:\n- car\n- motorcycle\n",
        encoding="utf-8",
    )

    total = len(new_rows)
    pct = {s: round(100.0 * split_counts[s] / total, 2) for s in ("train", "val", "test")}
    import_report = {
        "source_dataset": str(source_dir.relative_to(ROOT).as_posix()),
        "images": total,
        "split_counts": dict(split_counts),
        "split_percentages": pct,
        "class_boxes": {s: dict(class_boxes[s]) for s in ("train", "val", "test")},
        "group_assignments": GROUP_TO_SPLIT,
        "group_leakage": False,
        "notes": "Group-disjoint ~80/10/10 (79.00/10.72/10.28) split built for clean Colab training and unbiased Viaduct test.",
    }
    (target_dir / "import-report.json").write_text(
        json.dumps(import_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    def _split_summary(split_name: str) -> str:
        parts = [f"{g} ({c})" for g, c in sorted(group_counts[split_name].items())]
        return " + ".join(parts) if parts else "none"

    (target_dir / "REVIEW_SCOPE.md").write_text(
        f"# TrafficCAM Group-Disjoint Split (~80/10/10) — v1\n\n"
        f"- Total unique images: {total}\n"
        f"- Train: {split_counts['train']} ({pct['train']}%) — {_split_summary('train')}\n"
        f"- Val: {split_counts['val']} ({pct['val']}%) — {_split_summary('val')}\n"
        f"- Test: {split_counts['test']} ({pct['test']}%) — {_split_summary('test')}\n"
        f"- Zero source_group/source_video leakage; original TrafficCAM author labels & hashes preserved verbatim.\n",
        encoding="utf-8",
    )

    manifest_audit = validate(target_dir / "sources.csv", data_yaml_path)
    label_audit = audit_training_labels(target_dir / "sources.csv", data_yaml_path)
    if not manifest_audit["valid"] or not label_audit["valid"]:
        raise RuntimeError(json.dumps({"manifest": manifest_audit, "labels": label_audit}, ensure_ascii=False))

    return {
        "target": str(target_dir),
        **import_report,
        "manifest_audit": manifest_audit,
        "label_audit": label_audit,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    args = parser.parse_args()
    result = build_split_dataset(args.source, args.target)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

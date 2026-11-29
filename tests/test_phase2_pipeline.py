"""Unit and regression tests for Phase-2 (v2) training, evaluation, packaging, and data prep."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zipfile

from PIL import Image
import yaml

from scripts import evaluate_events, package_training, prepare_801010_v2, train_colab, validate_training_labels
from scripts.evaluate_detectors import run_comparison


def _write_rgb(path: Path, color: tuple[int, int, int], size: tuple[int, int] = (64, 48)) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_4class_dataset(root: Path, *, two_val_groups: bool = False) -> tuple[Path, Path]:
    rows = []
    entries = [
        ("train", "t0.png", "vid_t0", "grp_train_a", (40, 80, 120), "0 0.5 0.5 0.2 0.2\n2 0.2 0.2 0.1 0.2\n"),
        ("train", "t1.png", "vid_t1", "grp_train_b", (60, 90, 130), "1 0.5 0.5 0.2 0.2\n3 0.7 0.7 0.2 0.2\n"),
        ("train", "t2_neg.png", "vid_t2", "grp_aau_neg", (90, 90, 90), ""),
        ("val", "v0.png", "vid_v0", "grp_val_1", (110, 40, 40), "0 0.4 0.4 0.2 0.2\n1 0.6 0.6 0.2 0.2\n"),
        ("test", "s0.png", "vid_s0", "grp_test_1", (20, 120, 60), "0 0.5 0.5 0.3 0.3\n1 0.2 0.3 0.2 0.2\n"),
    ]
    if two_val_groups:
        entries.append(("val", "v1.png", "vid_v1", "grp_val_2", (150, 70, 30), "0 0.3 0.5 0.2 0.2\n1 0.7 0.5 0.2 0.2\n"))

    for split, fname, vid, grp, color, lbl_txt in entries:
        img_rel = f"images/{split}/{fname}"
        lbl_rel = f"labels/{split}/{Path(fname).stem}.txt"
        digest = _write_rgb(root / img_rel, color)
        (root / lbl_rel).parent.mkdir(parents=True, exist_ok=True)
        (root / lbl_rel).write_text(lbl_txt, encoding="utf-8")
        rows.append({
            "image_path": img_rel,
            "source_video": vid,
            "source_group": grp,
            "split": split,
            "sha256": digest,
            "license": "CC-BY-4.0",
            "source_url": "https://example.invalid/v2",
        })

    manifest = root / "sources.csv"
    with manifest.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    data_yaml = root / "data.yaml"
    data_yaml.write_text(
        yaml.safe_dump({
            "train": "images/train",
            "val": "images/val",
            "test": "images/test",
            "names": ["car", "motorcycle", "person", "other_vehicle"],
        }, sort_keys=False),
        encoding="utf-8",
    )
    (root / "import-report.json").write_text('{"ok": true}\n', encoding="utf-8")
    (root / "REVIEW_SCOPE.md").write_text("# test\n", encoding="utf-8")
    return data_yaml, manifest


class Phase2PipelineTests(unittest.TestCase):
    def test_validate_training_labels_4class_and_negative_support(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_yaml, manifest = _make_4class_dataset(root)
            res = validate_training_labels.audit_training_labels(manifest, data_yaml)
            self.assertTrue(res["valid"], res)
            self.assertEqual(res["boxes"], 8)
            self.assertEqual(res["target_boxes"], 6)

            # Reject arbitrary non-supported class schemas
            bad_yaml = root / "bad.yaml"
            bad_yaml.write_text(yaml.safe_dump({"names": ["car", "motorcycle", "bus"]}), encoding="utf-8")
            self.assertFalse(validate_training_labels.audit_training_labels(manifest, bad_yaml)["valid"])

            # Reject non-contiguous dict mapping
            bad_dict_yaml = root / "bad_dict.yaml"
            bad_dict_yaml.write_text(yaml.safe_dump({"names": {1: "car", 2: "motorcycle"}}), encoding="utf-8")
            self.assertFalse(validate_training_labels.audit_training_labels(manifest, bad_dict_yaml)["valid"])

    def test_train_colab_v2_rfs_repeat_hyperparams_aug_preset_and_resume(self):
        class _FakeTransform:
            def __init__(self, kind, **kwargs):
                self.kind = kind
                self.kwargs = kwargs

        class _FakeAlbumentations:
            class ImageCompression(_FakeTransform):
                def __init__(self, quality_range=(35, 85), p=0.25):
                    super().__init__("ImageCompression", quality_range=list(quality_range), p=p)

            class GaussianBlur(_FakeTransform):
                def __init__(self, blur_limit=(3, 5), p=0.15):
                    super().__init__("GaussianBlur", blur_limit=list(blur_limit), p=p)

            class MotionBlur(_FakeTransform):
                def __init__(self, blur_limit=(3, 5), p=0.10):
                    super().__init__("MotionBlur", blur_limit=list(blur_limit), p=p)

            class RandomBrightnessContrast(_FakeTransform):
                def __init__(self, brightness_limit=0.2, contrast_limit=0.2, p=0.25):
                    super().__init__("RandomBrightnessContrast", brightness_limit=brightness_limit, p=p)

            class RandomGamma(_FakeTransform):
                def __init__(self, gamma_limit=(80, 120), p=0.15):
                    super().__init__("RandomGamma", gamma_limit=list(gamma_limit), p=p)

            class CLAHE(_FakeTransform):
                def __init__(self, clip_limit=2.0, p=0.10):
                    super().__init__("CLAHE", clip_limit=clip_limit, p=p)

            class ToGray(_FakeTransform):
                def __init__(self, p=0.05):
                    super().__init__("ToGray", p=p)

            @staticmethod
            def to_dict(t):
                return {"__class_fullname__": t.kind, **t.kwargs}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_yaml, manifest = _make_4class_dataset(root / "ds")
            out_dir = root / "exp"
            calls = []

            class FakeModel:
                def __init__(self, weights):
                    self.weights = weights
                    self.callbacks = {}
                    self.ckpt = json.loads(Path(weights).read_text()) if Path(weights).is_file() else None

                def add_callback(self, name, fn):
                    self.callbacks[name] = fn

                def train(self, **kwargs):
                    calls.append(kwargs)
                    save_dir = Path(kwargs["project"]) / kwargs["name"]
                    (save_dir / "weights").mkdir(parents=True, exist_ok=True)
                    ckpt_path = save_dir / "weights" / "last.pt"
                    args = dict(kwargs, model=self.weights, save_dir=str(save_dir))
                    ckpt_path.write_text(json.dumps({"train_args": args, "epoch": 1, "optimizer": {"ok": True}}), encoding="utf-8")
                    self.callbacks["on_model_save"](SimpleNamespace(args=SimpleNamespace(**args)))
                    if kwargs["name"] == "yolov8s":
                        raise RuntimeError("stop s for resume test")
                    ckpt_path.write_text(json.dumps({"train_args": args, "epoch": -1, "optimizer": None}), encoding="utf-8")

            with patch.dict(sys.modules, {"albumentations": _FakeAlbumentations}):
                with self.assertRaisesRegex(RuntimeError, "stop s"):
                    train_colab.run_training(
                        data_yaml, manifest, out_dir,
                        epochs=10, batch=2, device="cpu", imgsz=640,
                        patience=4, workers=0, close_mosaic=2, cos_lr=True,
                        optimizer="AdamW", lr0=0.0004, weight_decay=0.005, warmup_epochs=2.0,
                        mixup=0.10, degrees=5.0, scale=0.6,
                        aug_preset="traffic-domain-v2",
                        rfs_repeat=["grp_train_b:motorcycle:3"],
                        model_factory=FakeModel, env_provider=lambda d: {"device": d},
                    )

            self.assertEqual(len(calls), 2)
            s = calls[0]
            self.assertNotIn("rfs_repeat", s)
            self.assertNotIn("aug_preset", s)
            self.assertEqual(s["optimizer"], "AdamW")
            self.assertEqual(s["lr0"], 0.0004)
            self.assertEqual(s["weight_decay"], 0.005)
            self.assertEqual(s["mixup"], 0.10)
            self.assertEqual(len(s["augmentations"]), 7)
            snap = yaml.safe_load(Path(s["data"]).read_text(encoding="utf-8"))
            self.assertEqual(snap["names"], ["car", "motorcycle", "person", "other_vehicle"])
            self.assertEqual(snap["nc"], 4)
            train_lines = Path(snap["train"]).read_text(encoding="utf-8").splitlines()
            self.assertEqual(sum("t1.png" in line for line in train_lines), 3)
            self.assertEqual(sum("t0.png" in line for line in train_lines), 1)
            self.assertEqual(sum("t2_neg.png" in line for line in train_lines), 1)
            self.assertEqual(len(Path(snap["val"]).read_text(encoding="utf-8").splitlines()), 1)
            self.assertEqual(len(Path(snap["test"]).read_text(encoding="utf-8").splitlines()), 1)

            # Resume rejects modified lr0 and recovers yolov8s cleanly without re-supplying flags
            ckpt_s = out_dir / "yolov8s" / "weights" / "last.pt"
            with self.assertRaisesRegex(ValueError, "cannot change recorded lr0"):
                train_colab.run_training(data_yaml, manifest, out_dir, lr0=0.001, resume=ckpt_s,
                                         model_factory=FakeModel, env_provider=lambda d: {"device": d})

            # Complete yolov8s without interruption
            class ResumingModel(FakeModel):
                def train(self, **kwargs):
                    calls.append(kwargs)
                    save_dir = Path(kwargs["project"]) / kwargs["name"]
                    ckpt_path = save_dir / "weights" / "last.pt"
                    args = dict(kwargs, save_dir=str(save_dir))
                    self.callbacks["on_model_save"](SimpleNamespace(args=SimpleNamespace(**args)))
                    ckpt_path.write_text(json.dumps({"train_args": args, "epoch": -1, "optimizer": None}), encoding="utf-8")

            calls.clear()
            rec_path = train_colab.run_training(data_yaml, manifest, out_dir, resume=ckpt_s,
                                              model_factory=ResumingModel, env_provider=lambda d: {"device": d})
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            self.assertEqual(rec["status"], "completed")
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0]["lr0"], 0.0004)
            self.assertEqual(len(calls[0]["augmentations"]), 7)

    def test_evaluate_detectors_4class_and_per_group_breakdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_yaml, manifest = _make_4class_dataset(root / "ds", two_val_groups=True)
            w_n = root / "n.pt"
            w_s = root / "s.pt"
            w_n.write_bytes(b"weights-n-v2")
            w_s.write_bytes(b"weights-s-v2")

            val_calls = []

            def factory(path, task):
                def _val(**kwargs):
                    val_calls.append(kwargs)
                    is_group = "groups" in Path(kwargs["data"]).parts
                    nt = [1, 1, 0, 0] if is_group else [2, 2, 0, 0]
                    return SimpleNamespace(
                        box=SimpleNamespace(mp=0.9, mr=0.8, map50=0.85, map=0.65),
                        ap_class_index=[0, 1],
                        nt_per_class=nt,
                        class_result=lambda i: [(0.92, 0.85, 0.90, 0.70), (0.88, 0.75, 0.80, 0.60)][i],
                        speed={"preprocess": 0.5, "inference": 4.0, "postprocess": 1.0},
                    )
                return SimpleNamespace(task="detect", names={0: "car", 1: "motorcycle", 2: "person", 3: "other_vehicle"}, val=_val)

            report = run_comparison(
                [w_n, w_s], data_yaml, manifest, root / "eval_out",
                per_group=True, model_factory=factory, env_provider=lambda d: {"device": d},
            )
            self.assertEqual(report["status"], "completed", report.get("error"))
            self.assertTrue(all(c.get("classes") == [0, 1] for c in val_calls))
            m0 = report["models"][0]["metrics"]
            self.assertEqual(m0["per_class"]["car"]["ground_truth_boxes"], 2)
            self.assertEqual(set(m0["per_source_group"]), {"grp_val_1", "grp_val_2"})
            self.assertEqual(m0["per_source_group"]["grp_val_1"]["evaluated_images"], 1)

    def test_package_4class_and_synced_colab_notebooks_locked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ds = root / "ds"
            _make_4class_dataset(ds)
            out_dir = root / "pkg"
            receipt = package_training.package_training(ds, out_dir)
            self.assertTrue(receipt["crc_valid"])
            zip_path = out_dir / package_training.ZIP_NAME
            self.assertTrue(package_training.verify_zip(zip_path)["manifest_readback_valid"])
            with zipfile.ZipFile(zip_path) as zf:
                spec = yaml.safe_load(zf.read("dataset/data.yaml"))
                self.assertEqual(spec["names"], ["car", "motorcycle", "person", "other_vehicle"])

        nb_repo = Path("notebooks/train_colab.ipynb").read_text(encoding="utf-8")
        nb_out = Path("output/H02_Colab_801010_v2.ipynb").read_text(encoding="utf-8")
        self.assertEqual(nb_repo, nb_out)
        self.assertIn("RUN_LOCKED_TEST_EVAL = False", nb_repo)
        parsed = json.loads(nb_repo)
        self.assertFalse(any(c.get("outputs") or c.get("execution_count") is not None for c in parsed["cells"] if c["cell_type"] == "code"))

    def test_prepare_801010_v2_preserves_val_test_and_skips_unapproved_aau(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            v1 = root / "v1"
            for split, fname, color, lbl_txt, ann_shapes in [
                ("train", "tr_0.jpg", (50, 60, 70), "0 0.5 0.5 0.25 0.25\n1 0.25 0.25 0.125 0.125\n", [
                    {"label": "LMV", "shape_type": "polygon", "points": [[24, 18], [40, 18], [40, 30], [24, 30]]},
                    {"label": "Pedestrian", "shape_type": "polygon", "points": [[4, 4], [12, 4], [12, 20], [4, 20]]},
                    {"label": "MotorBike", "shape_type": "polygon", "points": [[12, 9], [20, 9], [20, 15], [12, 15]]},
                    {"label": "Auto", "shape_type": "polygon", "points": [[45, 24], [55, 24], [55, 36], [45, 36]]},
                ]),
                ("val", "va_0.jpg", (100, 110, 120), "0 0.5 0.5 0.25 0.25\n1 0.2 0.2 0.1 0.1\n", None),
                ("test", "te_0.jpg", (140, 150, 160), "0 0.5 0.5 0.25 0.25\n1 0.2 0.2 0.1 0.1\n", None),
            ]:
                img_rel = f"images/{split}/{fname}"
                digest = _write_rgb(v1 / img_rel, color)
                (v1 / f"labels/{split}/{Path(fname).stem}.txt").parent.mkdir(parents=True, exist_ok=True)
                (v1 / f"labels/{split}/{Path(fname).stem}.txt").write_text(lbl_txt, encoding="utf-8")
                if ann_shapes is not None:
                    ann_rel = f"originals/annotations/{Path(fname).stem}.json"
                    (v1 / ann_rel).parent.mkdir(parents=True, exist_ok=True)
                    (v1 / ann_rel).write_text(json.dumps({
                        "imageWidth": 64, "imageHeight": 48, "imagePath": fname, "shapes": ann_shapes,
                    }), encoding="utf-8")

            # Build v1 sources.csv
            with (v1 / "labels/train/tr_0.txt").open("r+", encoding="utf-8") as _:
                pass
            v1_rows = [
                {
                    "image_path": "images/train/tr_0.jpg", "source_video": "v_tr", "source_group": "grp_blr",
                    "split": "train", "sha256": hashlib.sha256((v1 / "images/train/tr_0.jpg").read_bytes()).hexdigest(),
                    "source_url": "https://example.invalid/tc", "license": "unknown",
                    "preserved_annotation_path": "originals/annotations/tr_0.json",
                    "annotation_sha256": hashlib.sha256((v1 / "originals/annotations/tr_0.json").read_bytes()).hexdigest(),
                    "negative_image": "false", "excluded_classes": "{}",
                },
                {
                    "image_path": "images/val/va_0.jpg", "source_video": "v_va", "source_group": "grp_va",
                    "split": "val", "sha256": hashlib.sha256((v1 / "images/val/va_0.jpg").read_bytes()).hexdigest(),
                    "source_url": "https://example.invalid/tc", "license": "unknown",
                    "preserved_annotation_path": "", "annotation_sha256": "", "negative_image": "false", "excluded_classes": "{}",
                },
                {
                    "image_path": "images/test/te_0.jpg", "source_video": "v_te", "source_group": "grp_te",
                    "split": "test", "sha256": hashlib.sha256((v1 / "images/test/te_0.jpg").read_bytes()).hexdigest(),
                    "source_url": "https://example.invalid/tc", "license": "unknown",
                    "preserved_annotation_path": "", "annotation_sha256": "", "negative_image": "false", "excluded_classes": "{}",
                },
            ]
            with (v1 / "sources.csv").open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(v1_rows[0]))
                w.writeheader()
                w.writerows(v1_rows)

            # Build mini AAU source (1 approved empty, 1 approved sentinel+car, 1 rejected Hadsundvej)
            aau_imgs = root / "aau_imgs"
            h1 = _write_rgb(aau_imgs / "Hasserisvej/Hasserisvej-1/empty.png", (10, 20, 30))
            h2 = _write_rgb(aau_imgs / "Ostre/Ostre-1/pos.png", (30, 40, 50))
            h3 = _write_rgb(aau_imgs / "Hadsundvej/Hadsundvej-1/skip.png", (70, 80, 90))
            aau_ann = root / "aau.json"
            aau_ann.write_text(json.dumps({
                "categories": [{"id": 1, "name": "car"}, {"id": 2, "name": "bicycle"}],
                "images": [
                    {"id": 10, "file_name": "Hasserisvej/Hasserisvej-1/empty.png", "width": 64, "height": 48},
                    {"id": 11, "file_name": "Ostre/Ostre-1/pos.png", "width": 64, "height": 48},
                    {"id": 12, "file_name": "Hadsundvej/Hadsundvej-1/skip.png", "width": 64, "height": 48},
                ],
                "annotations": [
                    {"id": 100, "image_id": 11, "category_id": 1, "bbox": [1000, 1000, -1000, -1000], "area": 0, "segmentation": []},
                    {"id": 101, "image_id": 11, "category_id": 2, "bbox": [10, 10, 12, 12], "area": 144, "segmentation": [], "iscrowd": 0},
                    {"id": 102, "image_id": 12, "category_id": 1, "bbox": [5, 5, 10, 10], "area": 100, "segmentation": [], "iscrowd": 0},
                ],
            }), encoding="utf-8")
            aau_acq = root / "aau_acq.json"
            aau_acq.write_text(json.dumps({"records": [
                {"file_name": "Hasserisvej/Hasserisvej-1/empty.png", "sequence": "Hasserisvej/Hasserisvej-1", "sha256": h1},
                {"file_name": "Ostre/Ostre-1/pos.png", "sequence": "Ostre/Ostre-1", "sha256": h2},
                {"file_name": "Hadsundvej/Hadsundvej-1/skip.png", "sequence": "Hadsundvej/Hadsundvej-1", "sha256": h3},
            ]}), encoding="utf-8")

            v2 = root / "v2"
            res = prepare_801010_v2.build_v2_dataset(v1, v2, aau_ann, aau_acq, aau_imgs)
            rep = res["report"]
            self.assertEqual(rep["aau_daylight_supplement"]["images"], 2)
            self.assertEqual(rep["aau_daylight_supplement"]["pure_empty_images"], 1)
            self.assertEqual(rep["aau_daylight_supplement"]["ignored_empty_sentinels"], 1)
            self.assertEqual(rep["split_counts"], {"train": 3, "val": 1, "test": 1})
            self.assertEqual((v2 / "labels/val/va_0.txt").read_bytes(), (v1 / "labels/val/va_0.txt").read_bytes())
            self.assertEqual((v2 / "labels/test/te_0.txt").read_bytes(), (v1 / "labels/test/te_0.txt").read_bytes())
            tr_lines = (v2 / "labels/train/tr_0.txt").read_text(encoding="utf-8").splitlines()
            self.assertEqual([int(l.split()[0]) for l in tr_lines], [0, 2, 1, 3])
            self.assertEqual((v2 / "labels/train/aau_daylight_v2_0010.txt").read_text(encoding="utf-8"), "")


if __name__ == "__main__":
    unittest.main()

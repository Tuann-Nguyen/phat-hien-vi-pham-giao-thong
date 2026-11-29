"""Detector comparison preflight and evidence tests; NO real model is executed."""
import csv
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock

from PIL import Image
import yaml

from scripts.evaluate_detectors import main, run_comparison, sha256_file


def metrics():
    return SimpleNamespace(
        box=SimpleNamespace(mp=.7, mr=.6, map50=.65, map=.45),
        ap_class_index=[0, 1], nt_per_class=[1, 1],
        class_result=lambda i: [(.8, .7, .75, .55), (.6, .5, .55, .35)][i],
        speed={"preprocess": 1.0, "inference": 12.0, "postprocess": 2.0},
    )


class DetectorEvaluationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = self.root / "data.yaml"
        self.manifest = self.root / "sources.csv"
        self.weights = [self.root / "n-best.pt", self.root / "s-best.pt"]
        self.weights[0].write_bytes(b"software test checkpoint A; never load in YOLO")
        self.weights[1].write_bytes(b"software test checkpoint B; never load in YOLO")
        self.rows = []
        self.spec = {"names": ["car", "motorcycle"]}
        for i, split in enumerate(["train", "val", "test"]):
            image_dir, label_dir = self.root / "images" / split, self.root / "labels" / split
            image_dir.mkdir(parents=True)
            label_dir.mkdir(parents=True)
            image = image_dir / "fixture.png"
            Image.new("RGB", (16, 16), (i * 70, 20, 40)).save(image)
            (label_dir / "fixture.txt").write_text("0 .25 .25 .2 .2\n1 .75 .75 .2 .2\n", encoding="utf-8")
            self.rows.append({"image_path": image.relative_to(self.root).as_posix(),
                              "source_video": f"fixture-source-{i}", "split": split,
                              "sha256": sha256_file(image), "license": "synthetic test fixture",
                              "source_url": "https://example.invalid/test-only"})
            self.spec[split] = f"images/{split}"
        self.write_manifest()
        self.write_data()
        self.calls = []
        self.models = []

        def factory(path, task):
            self.calls.append((path, task))
            model = SimpleNamespace(task="detect", names={0: "car", 1: "motorcycle"},
                                    val=Mock(return_value=metrics()))
            self.models.append(model)
            return model

        self.factory = Mock(side_effect=factory)
        self.env = Mock(return_value={"python": "test-only", "requested_device": "cpu", "gpu": None})

    def write_manifest(self):
        with self.manifest.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)

    def write_data(self):
        self.data.write_text(yaml.safe_dump(self.spec), encoding="utf-8")

    def run_evaluation(self, **overrides):
        args = dict(weights=self.weights, data=self.data, manifest=self.manifest,
                    output=self.root / "evaluations", model_factory=self.factory, env_provider=self.env)
        args.update(overrides)
        result = run_comparison(**args)
        self.assertTrue(Path(result["report_path"]).is_file())
        self.assertEqual(json.loads(Path(result["report_path"]).read_text(encoding="utf-8")), result)
        return result

    def test_fair_same_split_arguments_and_actual_returned_metrics(self):
        report = self.run_evaluation()
        self.assertEqual(report["status"], "completed", report.get("error"))
        self.assertEqual(report["evidence_mode"], "mock_validation")
        a, b = [model.val.call_args.kwargs.copy() for model in self.models]
        self.assertNotEqual(a.pop("name"), b.pop("name"))
        self.assertEqual(a, b)
        for key, value in {"imgsz": 640, "batch": 8, "conf": .001, "iou": .7,
                           "split": "val", "device": "cpu", "augment": False}.items():
            self.assertEqual(a[key], value)
        self.assertEqual(report["models"][0]["metrics"]["aggregate"]["map50"], .65)
        self.assertEqual(report["models"][0]["metrics"]["per_class"]["motorcycle"]["map50"], .55)
        self.assertEqual(report["models"][0]["metrics"]["speed_ms_per_image"]["inference"], 12)
        self.assertNotIn("pipeline_fps", report["models"][0]["metrics"])
        self.assertIn("excludes tracking", report["models"][0]["metrics"]["timing_scope"])

    def test_explicit_test_split_and_parameters_are_shared(self):
        report = self.run_evaluation(split="test", batch=2, conf=.2, iou=.6)
        self.assertEqual(report["status"], "completed")
        for model in self.models:
            kwargs = model.val.call_args.kwargs
            self.assertEqual((kwargs["split"], kwargs["batch"], kwargs["conf"], kwargs["iou"]), ("test", 2, .2, .6))

    def test_hashes_cover_weights_yaml_manifest_and_label_changes(self):
        before = self.run_evaluation()
        self.assertEqual(before["models"][0]["sha256"], hashlib.sha256(self.weights[0].read_bytes()).hexdigest())
        self.assertEqual(before["inputs"]["data_sha256"], sha256_file(self.data))
        self.assertEqual(before["inputs"]["manifest_sha256"], sha256_file(self.manifest))
        label = self.root / "labels" / "val" / "fixture.txt"
        label.write_text("0 .3 .3 .2 .2\n1 .7 .7 .2 .2\n", encoding="utf-8")
        after = self.run_evaluation()
        self.assertNotEqual(before["dataset"]["all_images_and_labels_sha256"], after["dataset"]["all_images_and_labels_sha256"])
        self.assertNotEqual(before["report_path"], after["report_path"])
        self.assertTrue(Path(before["report_path"]).exists())

    def test_snapshot_strips_download_hook_and_uses_absolute_lists(self):
        self.spec["download"] = "THIS MUST NEVER RUN"
        self.write_data()
        report = self.run_evaluation()
        self.assertEqual(report["status"], "completed")
        snapshot = yaml.safe_load(Path(report["shared_validation_arguments"]["data"]).read_text(encoding="utf-8"))
        self.assertNotIn("download", snapshot)
        for split in ["train", "val", "test"]:
            self.assertTrue(Path(snapshot[split]).is_absolute())
            self.assertTrue(Path(Path(snapshot[split]).read_text().strip()).is_absolute())

    def test_source_leakage_blocks_before_model_import_or_hardware_check(self):
        self.rows[2]["source_video"] = self.rows[0]["source_video"]
        self.write_manifest()
        report = self.run_evaluation()
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["source_audit"]["valid"])
        self.factory.assert_not_called()
        self.env.assert_not_called()

    def test_missing_label_blocks_without_model(self):
        (self.root / "labels" / "val" / "fixture.txt").unlink()
        report = self.run_evaluation()
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["label_audit"]["valid"])
        self.factory.assert_not_called()

    def test_missing_selected_class_blocks_without_model(self):
        (self.root / "labels" / "val" / "fixture.txt").write_text("0 .25 .25 .2 .2\n", encoding="utf-8")
        report = self.run_evaluation()
        self.assertEqual(report["status"], "blocked")
        self.assertIn("car/motorcycle", report["error"])
        self.factory.assert_not_called()

    def test_corrupt_image_with_current_manifest_hash_still_blocks(self):
        image = self.root / self.rows[1]["image_path"]
        image.write_bytes(b"not a PNG")
        self.rows[1]["sha256"] = sha256_file(image)
        self.write_manifest()
        report = self.run_evaluation()
        self.assertEqual(report["status"], "blocked")
        self.assertIn("không đọc được", report["error"])
        self.factory.assert_not_called()

    def test_missing_weights_and_identical_checkpoints_do_not_download(self):
        for weights in [[self.weights[0], self.root / "yolov8s.pt"], [self.weights[0], self.weights[0]]]:
            with self.subTest(weights=weights):
                report = self.run_evaluation(weights=weights)
                self.assertEqual(report["status"], "blocked")
                self.factory.assert_not_called()
        self.weights[1].write_bytes(self.weights[0].read_bytes())
        report = self.run_evaluation()
        self.assertEqual(report["status"], "blocked")
        self.assertIn("giống hệt", report["error"])
        self.factory.assert_not_called()

    def test_requires_two_models_and_valid_arguments(self):
        for override in [{"weights": self.weights[:1]}, {"batch": 0}, {"conf": float("nan")},
                         {"iou": 0}, {"device": "cuda"}, {"split": "train"}]:
            with self.subTest(override=override):
                report = self.run_evaluation(**override)
                self.assertEqual(report["status"], "blocked")
                self.factory.assert_not_called()

    def test_validation_failure_record_has_no_fabricated_metrics_and_second_runs(self):
        def factory(path, task):
            model = SimpleNamespace(task="detect", names={0: "car", 1: "motorcycle"}, val=Mock(return_value=metrics()))
            if path == str(self.weights[0]):
                model.val.side_effect = RuntimeError("test-only model failure")
            self.models.append(model)
            return model
        self.factory.side_effect = factory
        report = self.run_evaluation()
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["models"][0]["status"], "failed")
        self.assertIsNone(report["models"][0]["metrics"])
        self.assertIn("test-only", report["models"][0]["error"])
        self.assertEqual(report["models"][1]["status"], "completed")

    def test_coco_class_order_is_not_mistaken_for_two_class_finetuning(self):
        wrong = SimpleNamespace(task="detect", names={0: "person", 1: "bicycle", 2: "car"}, val=Mock())
        self.factory.side_effect = None
        self.factory.return_value = wrong
        report = self.run_evaluation()
        self.assertEqual(report["status"], "failed")
        wrong.val.assert_not_called()
        self.assertTrue(all(entry["metrics"] is None for entry in report["models"]))

    def test_noncontiguous_class_ids_rejected_before_val(self):
        wrong = SimpleNamespace(task="detect", names={1: "car", 2: "motorcycle"}, val=Mock())
        self.factory.side_effect = None
        self.factory.return_value = wrong
        self.assertEqual(self.run_evaluation()["status"], "failed")
        wrong.val.assert_not_called()

    def test_dataset_mutation_between_models_invalidates_second_result(self):
        def factory(path, task):
            model = SimpleNamespace(task="detect", names={0: "car", 1: "motorcycle"})
            def val(**kwargs):
                (self.root / "labels" / "val" / "fixture.txt").write_text("0 .3 .3 .2 .2\n1 .7 .7 .2 .2\n", encoding="utf-8")
                return metrics()
            model.val = Mock(side_effect=val)
            return model
        self.factory.side_effect = factory
        report = self.run_evaluation()
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["models"][0]["status"], "failed")
        self.assertIsNone(report["models"][0]["metrics"])
        self.assertEqual(report["models"][1]["status"], "failed")
        self.assertIn("thay đổi", report["models"][1]["error"])
        self.assertEqual(self.factory.call_count, 1)

    def test_skipped_targets_or_nan_metrics_fail_honestly(self):
        for field in ["targets", "nan"]:
            with self.subTest(field=field):
                result = metrics()
                if field == "targets": result.nt_per_class = [1, 0]
                else: result.box.map50 = float("nan")
                model = SimpleNamespace(task="detect", names={0: "car", 1: "motorcycle"}, val=Mock(return_value=result))
                self.factory.side_effect = None
                self.factory.return_value = model
                report = self.run_evaluation()
                self.assertEqual(report["status"], "failed")
                self.assertTrue(all(entry["metrics"] is None for entry in report["models"]))

    def test_gpu_environment_failure_is_recorded_before_model(self):
        self.env.side_effect = ValueError("GPU unavailable test fixture")
        report = self.run_evaluation(device="0")
        self.assertEqual(report["status"], "blocked")
        self.factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()

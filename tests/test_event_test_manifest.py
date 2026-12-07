import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from scripts.validate_event_test_manifest import validate


def _write_test_mp4(path: Path, *, frames: int = 20, fps: float = 10.0, shade: int = 40) -> str:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
    assert writer.isOpened()
    try:
        for i in range(frames):
            frame = np.full((48, 64, 3), (shade, (shade + i * 5) % 255, 80), dtype=np.uint8)
            writer.write(frame)
    finally:
        writer.release()
    return hashlib.sha256(path.read_bytes()).hexdigest()


class EventTestManifestTests(unittest.TestCase):
    def test_real_locked_event_test_manifest_is_valid(self):
        project = Path(__file__).resolve().parents[1]
        if not (project / "data/raw/zenodo-14041920-followup/video6.mp4").exists():
            self.skipTest("Local holdout media not present in source-only package")
        result = validate(project / "data/event-test/manifest.json")
        self.assertTrue(result["valid"])
        self.assertTrue(result["locked"])
        self.assertFalse(result["adjudicated_clean"])
        self.assertEqual(result["effective_event_ground_truth"], {"red_light": 1, "wrong_way": 0})
        self.assertTrue(any(d["video_id"] == "ota-monon-wrong-way" for d in result["disputed_videos"]))
        self.assertGreaterEqual(result["accepted_count"], 4)
        self.assertGreaterEqual(result["event_ground_truth"]["red_light"], 1)
        self.assertGreaterEqual(result["event_ground_truth"]["wrong_way"], 1)
        self.assertGreaterEqual(result["normal_video_count"], 2)
        self.assertGreaterEqual(len(result["source_groups"]), 3)
        strict_result = validate(project / "data/event-test/manifest.json", strict_adjudication=True)
        self.assertFalse(strict_result["valid"])
        self.assertTrue(any("Strict adjudication" in e for e in strict_result["errors"]))

    def test_real_locked_event_test_v2_manifest_passes_strict_adjudication(self):
        project = Path(__file__).resolve().parents[1]
        if not (project / "data/event-review-v2-20261201/boynton-red.mp4").exists():
            self.skipTest("Local review v2 media not present in source-only package")
        result = validate(project / "data/event-test-v2/manifest.json", strict_adjudication=True)
        self.assertTrue(result["valid"], result["errors"])
        self.assertTrue(result["locked"])
        self.assertTrue(result["adjudicated_clean"])
        self.assertEqual(result["accepted_count"], 3)
        self.assertEqual(result["effective_event_ground_truth"], {"red_light": 1, "wrong_way": 1})
        self.assertGreaterEqual(result["normal_video_count"], 1)
        self.assertGreaterEqual(len(result["source_groups"]), 3)

    def make_manifest(self, directory, locked=False, accepted=True):
        root = Path(directory)
        digests = {
            "a": _write_test_mp4(root / "candidate-a.mp4", frames=20, fps=10.0, shade=20),
            "b": _write_test_mp4(root / "candidate-b.mp4", frames=20, fps=10.0, shade=90),
            "c": _write_test_mp4(root / "candidate-c.mp4", frames=20, fps=10.0, shade=160),
        }
        gt = root / "review.json"
        gt.write_text(json.dumps({
            "video_id": "candidate-a",
            "source": {"video_id": "candidate-a", "prepared_sha256": digests["a"]},
            "reviewed_full_video": True,
            "position_convention": "normalized_bottom_center",
            "duration_seconds": 2.0,
            "annotator": "independent-reviewer",
            "events": [{
                "video_id": "candidate-a",
                "kind": "red_light",
                "timestamp": 1.0,
                "position": [0.5, 0.5],
                "certainty": "verified",
                "note": "verified test fixture",
            }],
        }), encoding="utf-8")
        manifest = {
            "locked": locked,
            "videos": [{
                "video_id": "candidate-a",
                "file_path": "candidate-a.mp4",
                "source_url": "https://example.org/video-a",
                "license": "fixture",
                "source_group": "source-a",
                "camera_group": "camera-a",
                "sha256": digests["a"],
                "fps": 10,
                "reported_frames": 20,
                "daylight": "accepted",
                "fixed_camera": "accepted",
                "continuous_motion": "accepted",
                "red_light_suitability": "accepted",
                "wrong_way_suitability": "accepted",
                "normal_suitability": "accepted",
                "review_status": "accepted" if accepted else "candidate",
                "ground_truth_path": "review.json",
            }, {
                "video_id": "candidate-b",
                "file_path": "candidate-b.mp4",
                "source_url": "https://example.org/video-b",
                "license": "fixture",
                "source_group": "source-b",
                "camera_group": "camera-b",
                "sha256": digests["b"],
                "fps": 10,
                "reported_frames": 20,
                "daylight": "accepted",
                "fixed_camera": "accepted",
                "continuous_motion": "accepted",
                "red_light_suitability": "accepted",
                "wrong_way_suitability": "accepted",
                "normal_suitability": "accepted",
                "review_status": "accepted",
                "ground_truth_path": "review-b.json",
            }],
        }
        gt_b = root / "review-b.json"
        gt_b.write_text(json.dumps({
            "video_id": "candidate-b",
            "source": {"video_id": "candidate-b", "prepared_sha256": digests["b"]},
            "reviewed_full_video": True,
            "position_convention": "normalized_bottom_center",
            "duration_seconds": 2.0,
            "annotator": "independent-reviewer",
            "events": [{
                "video_id": "candidate-b",
                "kind": "wrong_way",
                "timestamp": 1.0,
                "position": [0.5, 0.5],
                "certainty": "verified",
                "note": "verified test fixture",
            }],
        }), encoding="utf-8")
        gt_c = root / "review-c.json"
        gt_c.write_text(json.dumps({
            "video_id": "candidate-c",
            "source": {"video_id": "candidate-c", "prepared_sha256": digests["c"]},
            "reviewed_full_video": True,
            "position_convention": "normalized_bottom_center",
            "duration_seconds": 2.0,
            "annotator": "independent-reviewer",
            "events": [],
        }), encoding="utf-8")
        normal = {
            "video_id": "candidate-c",
            "file_path": "candidate-c.mp4",
            "source_url": "https://example.org/video-c",
            "license": "fixture",
            "source_group": "source-c",
            "camera_group": "camera-c",
            "sha256": digests["c"],
            "fps": 10,
            "reported_frames": 20,
            "daylight": "accepted",
            "fixed_camera": "accepted",
            "continuous_motion": "accepted",
            "red_light_suitability": "rejected",
            "wrong_way_suitability": "rejected",
            "normal_suitability": "accepted",
            "review_status": "accepted",
            "ground_truth_path": "review-c.json",
        }
        manifest["videos"].append(normal)
        path = root / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return path

    def test_locked_manifest_requires_complete_coverage(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=True)
            result = validate(path, strict_adjudication=True)
            self.assertTrue(result["valid"])
            self.assertTrue(result["locked"])
            self.assertTrue(result["adjudicated_clean"])

    def test_disputed_sidecar_and_pending_adjudication_gated_under_strict_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=True)
            sidecar = Path(directory) / "candidate-b-adjudication.json"
            sidecar.write_text(json.dumps({
                "video_id": "candidate-b",
                "status": "disputed_reverse_ambiguity",
                "affected_claims": "wrong_way F1 withdrawn",
            }), encoding="utf-8")
            non_strict = validate(path)
            self.assertTrue(non_strict["valid"])
            self.assertFalse(non_strict["adjudicated_clean"])
            self.assertEqual(non_strict["effective_event_ground_truth"], {"red_light": 1, "wrong_way": 0})
            self.assertEqual(len(non_strict["warnings"]), 1)
            strict = validate(path, strict_adjudication=True)
            self.assertFalse(strict["valid"])
            self.assertTrue(any("disputed" in e for e in strict["errors"]))

    def test_locked_manifest_rejects_missing_normal_review(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=True)
            data = json.loads(path.read_text(encoding="utf-8"))
            data["videos"][0]["normal_suitability"] = "rejected"
            data["videos"][1]["normal_suitability"] = "rejected"
            data["videos"][2]["normal_suitability"] = "rejected"
            path.write_text(json.dumps(data), encoding="utf-8")
            result = validate(path)
            self.assertFalse(result["valid"])
            self.assertIn("thiếu ít nhất một video bình thường", " ".join(result["errors"]))

    def test_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=False)
            data = json.loads(path.read_text(encoding="utf-8"))
            data["videos"][0]["sha256"] = "0" * 64
            path.write_text(json.dumps(data), encoding="utf-8")
            result = validate(path)
            self.assertFalse(result["valid"])
            self.assertTrue(any("SHA-256" in error for error in result["errors"]))

    def test_duplicate_file_or_sha256_across_ids_and_duration_mismatch_rejected(self):
        # R2 regression: same file renamed to distinct video_id and source_group must fail.
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=True)
            data = json.loads(path.read_text(encoding="utf-8"))
            shared_digest = data["videos"][0]["sha256"]
            data["videos"][1]["file_path"] = data["videos"][0]["file_path"]
            data["videos"][1]["sha256"] = shared_digest
            data["videos"][2]["source_group"] = " Source-A "  # case/whitespace alias collapse
            path.write_text(json.dumps(data), encoding="utf-8")
            result = validate(path)
            self.assertFalse(result["valid"])
            joined = " | ".join(result["errors"])
            self.assertIn("trùng SHA-256", joined)
            self.assertIn("trùng đường dẫn", joined)

        # R3 regression: inflated review duration_seconds (1000s, event at 500s) on a 2.0s video must fail.
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_manifest(directory, locked=True)
            gt_path = Path(directory) / "review.json"
            gt = json.loads(gt_path.read_text(encoding="utf-8"))
            gt["duration_seconds"] = 1000.0
            gt["events"][0]["timestamp"] = 500.0
            gt_path.write_text(json.dumps(gt), encoding="utf-8")
            result = validate(path)
            self.assertFalse(result["valid"])
            joined = " | ".join(result["errors"])
            self.assertIn("duration_seconds", joined)
            self.assertIn("timestamp", joined)


if __name__ == "__main__":
    unittest.main()

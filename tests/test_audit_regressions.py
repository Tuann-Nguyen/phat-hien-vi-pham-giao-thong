"""Regression tests for bugs and bottlenecks addressed in Option 1 (2026-11-26)."""
from __future__ import annotations

import csv
import hashlib
import inspect
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import cv2
from fastapi.testclient import TestClient
import numpy as np
import yaml

from scripts import evaluate_events, package_training, prepare_801010_split, train_colab, validate_dataset, validate_event_test_manifest
from traffic_violation import app as app_module
from traffic_violation.pipeline import _job_tracker, process_video
from traffic_violation.store import Store


def _write_mp4(path: Path, frames: list[np.ndarray], fps: float = 10.0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w = frames[0].shape[:2]
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    assert writer.isOpened()
    try:
        for frame in frames:
            writer.write(frame)
    finally:
        writer.release()


def _signal_frame(red: bool, w: int = 320, h: int = 240) -> np.ndarray:
    frame = np.full((h, w, 3), (35, 40, 45), dtype=np.uint8)
    bgr = (0, 0, 255) if red else (0, 255, 0)
    # Signal ROI at [0.80, 0.05, 0.95, 0.25]
    cv2.rectangle(frame, (int(0.80 * w), int(0.05 * h)), (int(0.95 * w), int(0.25 * h)), bgr, -1)
    return frame


def _create_tiny_yolo_dataset(root: Path, *, uppercase_sha: bool = False, include_transformations: bool = False) -> tuple[Path, Path]:
    root.mkdir(parents=True, exist_ok=True)
    rows = []
    for idx, split in enumerate(('train', 'val', 'test')):
        img_dir = root / 'images' / split
        lbl_dir = root / 'labels' / split
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)
        img_path = img_dir / f'{split}_{idx}.png'
        img = np.full((64, 64, 3), 80 + idx * 20, dtype=np.uint8)
        cv2.imwrite(str(img_path), img)
        (lbl_dir / f'{split}_{idx}.txt').write_text('0 0.5 0.5 0.25 0.25\n', encoding='utf-8')
        digest = hashlib.sha256(img_path.read_bytes()).hexdigest()
        rows.append({
            'image_path': f'images/{split}/{img_path.name}',
            'source_video': f'vid_{split}',
            'source_group': f'grp_{split}',
            'split': split,
            'sha256': digest.upper() if uppercase_sha else digest,
            'license': 'CC-BY-4.0',
            'source_url': 'https://example.invalid/dataset',
        })
    manifest = root / 'sources.csv'
    with manifest.open('w', encoding='utf-8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    data_yaml = root / 'data.yaml'
    data_yaml.write_text('train: images/train\nval: images/val\ntest: images/test\nnames: [car, motorcycle]\n', encoding='utf-8')
    (root / 'import-report.json').write_text(json.dumps({'ok': True}), encoding='utf-8')
    (root / 'REVIEW_SCOPE.md').write_text('# scope\n', encoding='utf-8')
    if include_transformations:
        (root / 'transformations.json').write_text(json.dumps({'ok': True}), encoding='utf-8')
    return data_yaml, manifest


class AuditRegressionTests(unittest.TestCase):
    def test_red_light_hysteresis_ignores_vehicle_that_crossed_before_red(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / 'cross.mp4'
            # 12 frames at 10 fps: frames 0..5 green, frames 6..11 red.
            frames = [_signal_frame(red=(i >= 6)) for i in range(12)]
            _write_mp4(video, frames, fps=10.0)

            # Track 1 crosses y=0.50 during green (frame 3: 0.515 within margin=0.04) and clears margin on red.
            # Track 2 stays before y=0.50 until red (frame 7: 0.52 -> frame 9: 0.56).
            replay_frames = {}
            t1_y = [0.40, 0.45, 0.48, 0.515, 0.525, 0.530, 0.535, 0.550, 0.565, 0.580, 0.595, 0.610]
            t2_y = [0.35, 0.37, 0.39, 0.410, 0.440, 0.470, 0.490, 0.520, 0.545, 0.565, 0.585, 0.605]
            for i in range(12):
                replay_frames[str(i)] = [
                    {'track_id': 1, 'bbox': [0.25, t1_y[i] - 0.08, 0.33, t1_y[i]], 'class_name': 'car', 'confidence': 0.95},
                    {'track_id': 2, 'bbox': [0.55, t2_y[i] - 0.08, 0.63, t2_y[i]], 'class_name': 'car', 'confidence': 0.95},
                ]
            replay = root / 'replay.json'
            replay.write_text(json.dumps({'evidence_mode': 'synthetic', 'frames': replay_frames}), encoding='utf-8')

            config = {
                'name': 'Red light margin test',
                'vehicle_classes': ['car', 'motorcycle'],
                'signals': [{'id': 'sig1', 'roi': [0.80, 0.05, 0.95, 0.25]}],
                'zones': [{
                    'id': 'z1',
                    'polygon': [[0.10, 0.20], [0.75, 0.20], [0.75, 0.85], [0.10, 0.85]],
                    'allowed_direction': [0, 1],
                    'signal_id': 'sig1',
                    'stop_line': [[0.10, 0.50], [0.75, 0.50]],
                    'crossing_direction': [0, 1],
                }],
                'wrong_way': {'min_duration': 0.6, 'min_displacement': 0.03, 'cosine_threshold': -0.5},
                'red_light': {'min_red_duration': 0.05, 'max_unknown_gap': 0.0, 'line_margin': 0.04},
                'max_track_gap': 1.0,
            }

            store = Store(root / 'store.sqlite3')
            job_dir = root / 'job'
            store.save_job({
                'id': 'job1', 'video_id': 'v1', 'name': 'cross.mp4', 'mode': 'synthetic',
                'status': 'queued', 'progress': 0.0, 'config': config,
                'created_at': '2026-11-26T00:00:00Z', 'model': None, 'notice': 'test',
            })
            process_video('job1', video, job_dir, config, 'synthetic', None, store, replay)
            events = store.events('job1')
            red_tracks = [e['track_id'] for e in events if e['kind'] == 'red_light']
            self.assertEqual(red_tracks, [2])

    def test_job_tracker_and_detection_only_without_zones_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tracker_cfg = Path(_job_tracker(root, 30.0, 2.0))
            parsed = yaml.safe_load(tracker_cfg.read_text(encoding='utf-8'))
            self.assertEqual(parsed['tracker_type'], 'bytetrack')
            self.assertEqual(parsed['track_buffer'], 58)

            min_tracker = Path(_job_tracker(root / 'min', 10.0, 0.01))
            self.assertEqual(yaml.safe_load(min_tracker.read_text(encoding='utf-8'))['track_buffer'], 0)

            ntsc_tracker = Path(_job_tracker(root / 'ntsc', 29.97, 1.0))
            self.assertEqual(yaml.safe_load(ntsc_tracker.read_text(encoding='utf-8'))['track_buffer'], 27)

            oc_tracker = Path(_job_tracker(root / 'oc', 15.0, 1.0, 'ocsort'))
            oc_parsed = yaml.safe_load(oc_tracker.read_text(encoding='utf-8'))
            self.assertEqual(oc_parsed['tracker_type'], 'ocsort')
            self.assertEqual(oc_parsed['track_buffer'], 13)
            with self.assertRaises(ValueError):
                _job_tracker(root / 'bad_tracker', 15.0, 1.0, 'unknown-tracker')

    def test_h1_tracker_buffer_expires_with_engine_on_bytetrack_and_ocsort(self):
        from ultralytics.trackers.byte_tracker import BYTETracker
        from ultralytics.trackers.oc_sort import OCSORT

        class Det:
            def __init__(self, xywh, conf, cls):
                self.xywh = np.asarray(xywh, dtype=np.float32)
                self.conf = np.asarray(conf, dtype=np.float32)
                self.cls = np.asarray(cls, dtype=np.float32)

            def __len__(self):
                return len(self.conf)

            def __getitem__(self, mask):
                return Det(self.xywh[mask], self.conf[mask], self.cls[mask])

        empty = Det(np.zeros((0, 4)), np.zeros((0,)), np.zeros((0,)))
        box = [[100, 100, 40, 40]]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for ttype, cls_t in (('bytetrack', BYTETracker), ('ocsort', OCSORT)):
                cfg_path = Path(_job_tracker(root / ttype, 10.0, 1.0, ttype))
                args = SimpleNamespace(**yaml.safe_load(cfg_path.read_text(encoding='utf-8')))
                tracker = cls_t(args=args)
                init_out = tracker.update(Det(box, [0.9], [0]), None)
                self.assertEqual(int(init_out[0, 4]), 1)
                for _ in range(10):  # dt = 1.1s > max_track_gap = 1.0s
                    tracker.update(empty, None)
                after_gap = tracker.update(Det(box, [0.9], [0]), None)
                self.assertEqual(len(after_gap), 0)
                confirm = tracker.update(Det(box, [0.9], [0]), None)
                self.assertEqual(int(confirm[0, 4]), 2)

    def test_h2_yolo_pipeline_passes_vehicle_class_ids_before_tracker_and_strips_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / 'clip.mp4'
            _write_mp4(video, [_signal_frame(False) for _ in range(3)], fps=10.0)
            weights = root / 'dummy4c.pt'
            weights.write_bytes(b'weights')
            recorded_calls = []

            class FakeArray:
                def __init__(self, values):
                    self._values = values

                def tolist(self):
                    return list(self._values)

            class FakeYOLO:
                names = {0: 'car', 1: 'motorcycle', 2: 'person', 3: 'other_vehicle'}

                def __init__(self, path):
                    self.path = path

                def track(self, frame, **kwargs):
                    recorded_calls.append(kwargs)
                    boxes = SimpleNamespace(
                        xyxyn=FakeArray([[0.2, 0.2, 0.4, 0.4]]),
                        id=FakeArray([1]),
                        cls=FakeArray([0]),
                        conf=FakeArray([0.92]),
                    )
                    return [SimpleNamespace(boxes=boxes, names=self.names)]

            cfg = {
                'name': 'H2 class filter test',
                'vehicle_classes': [' car ', 'motorcycle'],
                'detection_only': True,
                'signals': [],
                'zones': [],
            }
            store = Store(root / 'store.sqlite3')
            store.save_job({'id': 'h2ok', 'video_id': 'v1', 'name': 'clip.mp4', 'mode': 'yolo', 'status': 'queued'})
            with patch('ultralytics.YOLO', FakeYOLO):
                process_video('h2ok', video, root / 'out_ok', cfg, 'yolo', weights, store)
            job = store.job('h2ok')
            self.assertEqual(job['status'], 'completed', job)
            self.assertEqual(job['track_observations'], 3)
            self.assertTrue(all(call.get('classes') == [0, 1] for call in recorded_calls))

            bad_cfg = {**cfg, 'vehicle_classes': ['bicycle']}
            store.save_job({'id': 'h2bad', 'video_id': 'v1', 'name': 'clip.mp4', 'mode': 'yolo', 'status': 'queued'})
            with patch('ultralytics.YOLO', FakeYOLO):
                process_video('h2bad', video, root / 'out_bad', bad_cfg, 'yolo', weights, store)
            self.assertEqual(store.job('h2bad')['status'], 'failed')
            self.assertIn('khớp cấu hình', store.job('h2bad')['error'])

            video_det = root / 'det.mp4'
            _write_mp4(video_det, [_signal_frame(False) for _ in range(4)], fps=10.0)
            replay = root / 'replay.json'
            replay.write_text(json.dumps({
                'evidence_mode': 'synthetic',
                'frames': {'0': [{'track_id': 1, 'bbox': [0.2, 0.3, 0.4, 0.5], 'class_name': 'car', 'confidence': 0.9}]},
            }), encoding='utf-8')
            raw_det_only = {'name': 'Det only', 'detection_only': True}
            store = Store(root / 'store_det.sqlite3')
            store.save_job({
                'id': 'jobdet', 'video_id': 'vdet', 'name': 'det.mp4', 'mode': 'synthetic',
                'status': 'queued', 'progress': 0.0, 'config': raw_det_only,
                'created_at': '2026-11-26T00:00:00Z', 'model': None, 'notice': 'test',
            })
            process_video('jobdet', video_det, root / 'jobdet', raw_det_only, 'synthetic', None, store, replay)
            job = store.job('jobdet')
            self.assertEqual(job['status'], 'completed')

    def test_cfr_constant_offset_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / 'offset.mp4'
            frames = [_signal_frame(False) for _ in range(5)]
            _write_mp4(video, frames, fps=10.0)
            replay = root / 'replay.json'
            replay.write_text(json.dumps({'evidence_mode': 'synthetic', 'frames': {}}), encoding='utf-8')
            raw = {'name': 'Offset test', 'detection_only': True}
            store = Store(root / 'store.sqlite3')
            store.save_job({
                'id': 'joboff', 'video_id': 'voff', 'name': 'offset.mp4', 'mode': 'synthetic',
                'status': 'queued', 'progress': 0.0, 'config': raw,
                'created_at': '2026-11-26T00:00:00Z', 'model': None, 'notice': 'test',
            })
            orig_cap = cv2.VideoCapture

            class OffsetCapture:
                def __init__(self, path):
                    self._inner = orig_cap(path)
                    self._idx = 0

                def isOpened(self):
                    return self._inner.isOpened()

                def get(self, prop):
                    if prop == cv2.CAP_PROP_POS_MSEC:
                        # CAP_PROP_POS_MSEC after read(): base offset 5000 ms + 100 ms/frame.
                        return 5000.0 + max(0, self._idx - 1) * 100.0
                    return self._inner.get(prop)

                def read(self):
                    ok, img = self._inner.read()
                    if ok:
                        self._idx += 1
                    return ok, img

                def release(self):
                    self._inner.release()

            with patch('traffic_violation.pipeline.cv2.VideoCapture', OffsetCapture):
                process_video('joboff', video, root / 'joboff', raw, 'synthetic', None, store, replay)
            self.assertEqual(store.job('joboff')['status'], 'completed')

    def test_store_uses_wal_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'wal.sqlite3'
            Store(db_path)
            conn = sqlite3.connect(db_path)
            try:
                mode = conn.execute('PRAGMA journal_mode').fetchone()[0]
            finally:
                conn.close()
            self.assertEqual(mode.lower(), 'wal')

    def test_app_pilots_skips_404_upload_cleans_folder_and_start_pilot_uses_models_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_root = root / 'repo'
            pilots_dir = fake_root / 'data' / 'real-pilots'
            pilots_dir.mkdir(parents=True)
            vid = pilots_dir / 'ok.mp4'
            _write_mp4(vid, [_signal_frame(False) for _ in range(3)], fps=10.0)
            cfg = pilots_dir / 'ok.json'
            cfg.write_text(json.dumps({'name': 'OK', 'detection_only': True, 'signals': [], 'zones': []}), encoding='utf-8')
            digest = hashlib.sha256(vid.read_bytes()).hexdigest()
            manifest = [
                {
                    'id': 'missing-pilot', 'title': 'Missing', 'video': 'missing.mp4', 'config': 'missing.json',
                    'notice': 'missing', 'source_video_id': 'm1', 'source_clip': 'm1.mp4',
                    'prepared_sha256': '0' * 64, 'split': 'val',
                },
                {
                    'id': 'ok-pilot', 'title': 'OK', 'video': 'ok.mp4', 'config': 'ok.json',
                    'notice': 'ok', 'source_video_id': 'o1', 'source_clip': 'ok.mp4',
                    'prepared_sha256': digest, 'split': 'val',
                },
            ]
            (pilots_dir / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            models_dir = root / 'custom_models'
            models_dir.mkdir()
            (models_dir / 'custom_pilot.pt').write_bytes(b'weights')

            runtime_dir = root / 'runtime'
            with patch.object(app_module, 'ROOT', fake_root), \
                 patch.dict(os.environ, {
                     'TRAFFIC_MODELS_DIR': str(models_dir),
                     'TRAFFIC_CONFIG_PATH': str(Path(__file__).resolve().parents[1] / 'configs' / 'camera.example.json'),
                 }), \
                 patch.object(app_module, 'process_video', lambda *a, **kw: None):
                with TestClient(app_module.create_app(runtime_dir)) as client:
                    res = client.get('/api/pilots')
                    self.assertEqual(res.status_code, 200)
                    self.assertEqual([item['id'] for item in res.json()], ['ok-pilot'])

                    bad = client.post('/api/videos', files={'file': ('bad.mp4', b'not-a-video', 'video/mp4')})
                    self.assertEqual(bad.status_code, 400)
                    self.assertEqual(list((runtime_dir / 'uploads').iterdir()), [])

                    started = client.post('/api/pilots/ok-pilot/start?model=custom_pilot.pt')
                    self.assertEqual(started.status_code, 200)
                    self.assertEqual(started.json()['model'], 'custom_pilot.pt')

    def test_train_colab_flags_resume_and_label_hash_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_yaml, manifest = _create_tiny_yolo_dataset(root / 'ds')
            out_dir = root / 'out'
            recorded_settings = []

            class FakeModel:
                def __init__(self, weights):
                    self.weights = weights
                    self.callbacks = {}
                    self.ckpt = None

                def add_callback(self, name, fn):
                    self.callbacks[name] = fn

                def train(self, **kwargs):
                    recorded_settings.append(kwargs)
                    save_dir = Path(kwargs['project']) / kwargs['name']
                    (save_dir / 'weights').mkdir(parents=True, exist_ok=True)
                    for name in ('last.pt', 'best.pt'):
                        (save_dir / 'weights' / name).write_bytes(b'pt-bytes-' + name.encode())
                    trainer = SimpleNamespace(args=SimpleNamespace(**{**kwargs, 'save_dir': str(save_dir)}))
                    self.callbacks['on_model_save'](trainer)

            with self.assertRaises(ValueError):
                train_colab.run_training(data_yaml, manifest, root / 'bad1', workers=-1, model_factory=FakeModel, env_provider=lambda d: {})
            with self.assertRaises(ValueError):
                train_colab.run_training(data_yaml, manifest, root / 'bad2', close_mosaic=-1, model_factory=FakeModel, env_provider=lambda d: {})
            with self.assertRaises(ValueError):
                train_colab.run_training(data_yaml, manifest, root / 'bad3', cos_lr='true', model_factory=FakeModel, env_provider=lambda d: {})

            train_colab.run_training(
                data_yaml, manifest, out_dir,
                epochs=5, batch=2, device='cpu', patience=2, workers=2, close_mosaic=3, cos_lr=True,
                model_factory=FakeModel, env_provider=lambda d: {'device': d},
            )
            self.assertEqual(len(recorded_settings), 2)
            self.assertEqual(recorded_settings[0]['workers'], 2)
            self.assertEqual(recorded_settings[0]['close_mosaic'], 3)
            self.assertTrue(recorded_settings[0]['cos_lr'])

            last_n = out_dir / 'yolov8n' / 'weights' / 'last.pt'
            with self.assertRaises(ValueError):
                train_colab.run_training(data_yaml, manifest, out_dir, workers=4, resume=last_n, model_factory=FakeModel, env_provider=lambda d: {})

            # Same-length label mutation must fail in _save_links via _verify_dataset_hashes.
            mutated_ds = root / 'ds_mut'
            dy2, mf2 = _create_tiny_yolo_dataset(mutated_ds)
            out_mut = root / 'out_mut'

            class MutatingModel(FakeModel):
                def train(self, **kwargs):
                    save_dir = Path(kwargs['project']) / kwargs['name']
                    (save_dir / 'weights').mkdir(parents=True, exist_ok=True)
                    (save_dir / 'weights' / 'last.pt').write_bytes(b'pt')
                    lbl = mutated_ds / 'labels' / 'train' / 'train_0.txt'
                    lbl.write_text('1 0.5 0.5 0.25 0.25\n', encoding='utf-8')
                    trainer = SimpleNamespace(args=SimpleNamespace(**{**kwargs, 'save_dir': str(save_dir)}))
                    self.callbacks['on_model_save'](trainer)

            with self.assertRaises(ValueError):
                train_colab.run_training(dy2, mf2, out_mut, epochs=5, batch=2, device='cpu', model_factory=MutatingModel, env_provider=lambda d: {})

    def test_validate_dataset_source_group_leakage_and_duplicate_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_yaml, manifest = _create_tiny_yolo_dataset(root / 'ds')
            with manifest.open(encoding='utf-8') as fh:
                rows = list(csv.DictReader(fh))
            rows[1]['source_group'] = rows[0]['source_group']  # Different source_video, SAME source_group across train/val
            with manifest.open('w', encoding='utf-8', newline='') as fh:
                writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
            res = validate_dataset.validate(manifest, data_yaml)
            self.assertFalse(res['valid'])
            self.assertTrue(any('source_group' in err for err in res['errors']))

            # Duplicate image row check
            rows[1]['source_group'] = 'grp_val'
            rows.append(dict(rows[0]))
            with manifest.open('w', encoding='utf-8', newline='') as fh:
                writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
            res_dup = validate_dataset.validate(manifest, data_yaml)
            self.assertFalse(res_dup['valid'])
            self.assertTrue(any('lặp' in err for err in res_dup['errors']))

    def test_validate_event_test_manifest_checks_duplicates_fps_and_event_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vid = root / 'clip.mp4'
            _write_mp4(vid, [_signal_frame(False) for _ in range(5)], fps=10.0)
            digest = hashlib.sha256(vid.read_bytes()).hexdigest()
            gt = root / 'clip_gt.json'
            gt.write_text(json.dumps({
                'video_id': 'v1', 'annotator': 'student', 'reviewed_full_video': True,
                'position_convention': 'normalized_bottom_center', 'duration_seconds': 5.0,
                'events': [{'video_id': 'v1', 'kind': 'red_light', 'timestamp': 99.0, 'position': [0.5, 0.5], 'certainty': 'verified', 'note': 'bad ts'}],
            }), encoding='utf-8')
            base_vid = {
                'video_id': 'v1', 'file_path': 'clip.mp4', 'source_url': 'https://example.invalid',
                'license': 'CC-BY-4.0', 'source_group': 'g1', 'camera_group': 'c1',
                'sha256': digest, 'fps': True, 'reported_frames': True,
                'daylight': 'uncertain', 'fixed_camera': 'accepted', 'continuous_motion': 'accepted',
                'red_light_suitability': 'accepted', 'wrong_way_suitability': 'accepted', 'normal_suitability': 'rejected',
                'review_status': 'accepted', 'ground_truth_path': 'clip_gt.json',
            }
            mf = root / 'manifest.json'
            mf.write_text(json.dumps({'locked': True, 'videos': [base_vid, dict(base_vid)]}), encoding='utf-8')
            audit = validate_event_test_manifest.validate(mf)
            self.assertFalse(audit['valid'])
            joined = ' | '.join(audit['errors'])
            self.assertIn('trùng video_id', joined)
            self.assertIn('fps không hợp lệ', joined)
            self.assertIn('reported_frames không hợp lệ', joined)
            self.assertIn('daylight', joined)
            self.assertIn('timestamp không hợp lệ', joined)

    def test_evaluate_events_package_and_prepare_801010_fixes(self):
        with self.assertRaises(ValueError):
            evaluate_events._validate([{'video_id': 'v1', 'kind': 'red_light', 'timestamp': True, 'position': [0.5, 0.5]}])
        with self.assertRaises(ValueError):
            evaluate_events.evaluate([], [], time_tolerance=True)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ds = root / 'ds'
            _create_tiny_yolo_dataset(ds, uppercase_sha=True, include_transformations=False)
            proj = root / 'proj'
            (proj / 'scripts').mkdir(parents=True)
            (proj / 'traffic_violation').mkdir(parents=True)
            (proj / 'notebooks').mkdir(parents=True)
            (proj / 'docs' / 'history').mkdir(parents=True)
            (proj / 'scripts' / 'train_colab.py').write_text('# script\n', encoding='utf-8')
            (proj / 'traffic_violation' / '__init__.py').write_text('', encoding='utf-8')
            (proj / 'pyproject.toml').write_text('[project]\nname="x"\n', encoding='utf-8')
            (proj / 'docs' / 'history' / 'COLAB_PILOT_20261119.md').write_text('# doc\n', encoding='utf-8')
            (proj / 'notebooks' / 'train_colab.ipynb').write_text(
                json.dumps({'cells': [{'cell_type': 'code', 'outputs': [], 'execution_count': None, 'source': []}]}),
                encoding='utf-8',
            )
            pkg_out = root / 'pkg_out'
            receipt = package_training.package_training(ds, pkg_out, project=proj)
            self.assertTrue(receipt['crc_valid'])
            self.assertTrue((pkg_out / package_training.ZIP_NAME).is_file())

            # Unknown class index in prepare_801010_split raises ValueError
            bad_src = root / 'bad_src'
            _create_tiny_yolo_dataset(bad_src)
            with (bad_src / 'sources.csv').open(encoding='utf-8') as fh:
                rows = list(csv.DictReader(fh))
            rows[0]['source_group'] = 'trafficcam_blr_same_road_camera_review_20261119'
            rows[1]['source_group'] = 'trafficcam_noidasw_zebra_junction'
            rows[2]['source_group'] = 'trafficcam_nd_o2_under_viaduct'
            with (bad_src / 'sources.csv').open('w', encoding='utf-8', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
            (bad_src / 'labels' / 'train' / 'train_0.txt').write_text('2 0.5 0.5 0.2 0.2\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                prepare_801010_split.build_split_dataset(bad_src, root / 'bad_dst')


if __name__ == '__main__':
    unittest.main()

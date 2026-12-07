"""Local API workflow tests; generated MP4s never count as real model evidence."""
from pathlib import Path
import csv
import io
import tempfile
import time
import unittest
from unittest.mock import patch

import cv2
import numpy as np
from fastapi.testclient import TestClient

from traffic_violation.app import create_app
from test_engine import camera


class APITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.app=create_app(self.root/"runtime")
        self.client=TestClient(self.app)
        self.client.__enter__();self.addCleanup(self.client.__exit__,None,None,None)

    def upload_valid(self, client=None):
        path=self.root/"input.mp4"
        writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"mp4v"),10,(96,64))
        self.assertTrue(writer.isOpened())
        for _ in range(5): writer.write(np.zeros((64,96,3),dtype=np.uint8))
        writer.release()
        response=(client or self.client).post("/api/videos",files={"file":("input.mp4",path.read_bytes(),"video/mp4")})
        self.assertEqual(response.status_code,200,response.text)
        return response.json()

    def test_health(self):
        response=self.client.get("/api/health")
        self.assertEqual(response.status_code,200)
        payload=response.json()
        self.assertEqual(payload["status"],"ok")
        if payload["models"]:
            from traffic_violation.app import PREFERRED_MODELS
            expected = next((m for m in PREFERRED_MODELS if m in payload["models"]), sorted(payload["models"])[0])
            self.assertEqual(payload["default_model"], expected)
            self.assertEqual(payload["models"][0], expected)
            self.assertNotIn("yolov8n_trafficcam_diag_1epoch.pt",payload["models"])

    def test_initial_jobs_and_events_empty(self):
        self.assertEqual(self.client.get("/api/jobs").json(),[])
        self.assertEqual(self.client.get("/api/events").json(),[])

    def test_valid_config_roundtrip(self):
        cfg=camera();cfg["name"]="Kiểm thử cấu hình"
        response=self.client.put("/api/config",json=cfg)
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(self.client.get("/api/config").json(),cfg)

    def test_invalid_config_returns_400(self):
        cfg=camera();cfg["zones"][0]["signal_id"]="missing"
        self.assertEqual(self.client.put("/api/config",json=cfg).status_code,400)

    def test_invalid_config_does_not_replace_saved_config(self):
        cfg=camera();self.client.put("/api/config",json=cfg)
        self.client.put("/api/config",json={"zones":[]})
        self.assertEqual(self.client.get("/api/config").json(),cfg)

    def test_unsupported_upload_extension(self):
        response=self.client.post("/api/videos",files={"file":("notes.txt",b"not video","text/plain")})
        self.assertEqual(response.status_code,400)

    def test_corrupt_video_rejected(self):
        response=self.client.post("/api/videos",files={"file":("broken.mp4",b"not video","video/mp4")})
        self.assertEqual(response.status_code,400)

    def test_empty_video_rejected(self):
        response=self.client.post("/api/videos",files={"file":("empty.mp4",b"","video/mp4")})
        self.assertEqual(response.status_code,400)

    def test_upload_metadata_and_preview(self):
        meta=self.upload_valid()
        self.assertEqual((meta["width"],meta["height"],meta["frames"]),(96,64,5))
        response=self.client.get(meta["preview_url"])
        self.assertEqual(response.status_code,200)
        self.assertTrue(response.headers["content-type"].startswith("image/jpeg"))
        stream=self.client.get(meta["video_url"])
        self.assertEqual(stream.status_code,200)
        self.assertTrue(stream.headers["content-type"].startswith("video/mp4"))
        self.assertGreater(len(stream.content),100)
        self.assertEqual(self.client.get("/api/videos/"+"0"*32+"/video").status_code,404)
        self.assertEqual(self.client.get("/api/videos/not-hex/video").status_code,404)

    def test_upload_preserves_extension_and_original_job_name(self):
        avi_path = self.root / "kiem_thu_giao_lo.avi"
        writer = cv2.VideoWriter(str(avi_path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (96, 64))
        self.assertTrue(writer.isOpened())
        for _ in range(4):
            writer.write(np.zeros((64, 96, 3), dtype=np.uint8))
        writer.release()

        up = self.client.post("/api/videos", files={"file": ("kiem_thu_giao_lo.avi", avi_path.read_bytes(), "video/x-msvideo")})
        self.assertEqual(up.status_code, 200, up.text)
        meta = up.json()
        self.assertEqual(meta["name"], "kiem_thu_giao_lo.avi")
        self.assertEqual(meta["filename"], "source.avi")
        upload_dir = self.root / "runtime" / "uploads" / meta["id"]
        self.assertTrue((upload_dir / "source.avi").is_file())
        self.assertFalse((upload_dir / "source.mp4").exists())

        models_dir = self.root / "models"
        models_dir.mkdir()
        (models_dir / "dummy.pt").write_bytes(b"weights")
        with patch.dict("os.environ", {"TRAFFIC_MODELS_DIR": str(models_dir)}), \
             patch("traffic_violation.app.process_video", lambda *a, **kw: None):
            with TestClient(create_app(self.root / "runtime")) as client2:
                started = client2.post("/api/jobs", json={"video_id": meta["id"], "config": camera(), "model": "dummy.pt"})
                self.assertEqual(started.status_code, 200, started.text)
                job_payload = started.json()
                self.assertEqual(job_payload["name"], "kiem_thu_giao_lo.avi")
                self.assertEqual(job_payload["source_video_url"], f"/api/jobs/{job_payload['id']}/source-video")
                avi_stream = client2.get(job_payload["source_video_url"])
                self.assertEqual(avi_stream.status_code, 200)
                self.assertTrue(avi_stream.headers["content-type"].startswith("video/mp4"))
                self.assertGreater(len(avi_stream.content), 100)
                self.assertFalse((upload_dir / "source.mp4").exists())

    def test_unknown_job(self):
        self.assertEqual(self.client.get("/api/jobs/"+"0"*32).status_code,404)

    def test_unknown_video(self):
        response=self.client.post("/api/jobs",json={"video_id":"0"*32,"config":camera()})
        self.assertEqual(response.status_code,404)

    def test_missing_model_rejected_before_queue(self):
        meta=self.upload_valid()
        response=self.client.post("/api/jobs",json={"video_id":meta["id"],"config":camera(),"model":"qa-nonexistent-model.pt"})
        self.assertEqual(response.status_code,400,response.text)
        self.assertEqual(self.client.get("/api/jobs").json(),[])

    def test_model_path_cannot_escape_models_directory(self):
        meta=self.upload_valid()
        response=self.client.post("/api/jobs",json={"video_id":meta["id"],"config":camera(),"model":"../secret.pt"})
        self.assertEqual(response.status_code,400)

    def test_uploaded_video_cannot_request_synthetic_predictions(self):
        meta=self.upload_valid()
        response=self.client.post("/api/jobs",json={"video_id":meta["id"],"config":camera(),"mode":"synthetic"})
        self.assertEqual(response.status_code,422)

    def test_invalid_review_status(self):
        self.assertEqual(self.client.patch("/api/events/missing",json={"status":"guilty"}).status_code,422)

    def test_unknown_event_review(self):
        self.assertEqual(self.client.patch("/api/events/missing",json={"status":"confirmed"}).status_code,404)

    def test_unknown_event_filter(self):
        self.assertEqual(self.client.get("/api/events",params={"job_id":"0"*32}).status_code,404)

    def test_empty_csv_has_header(self):
        response=self.client.get("/api/export.csv")
        self.assertEqual(response.status_code,200)
        rows=list(csv.DictReader(io.StringIO(response.text.lstrip("\ufeff"))))
        self.assertEqual(rows,[])
        self.assertIn("evidence_mode",response.text)

    def test_predictions_export_requires_complete_job_and_preserves_empty_result(self):
        job_id='e'*32
        self.assertEqual(self.client.get('/api/export.json',params={'job_id':job_id}).status_code,404)
        self.app.state.store.save_job({'id':job_id,'status':'running','video_id':'fixture'})
        self.assertEqual(self.client.get('/api/export.json',params={'job_id':job_id}).status_code,409)
        self.app.state.store.update(job_id,status='completed')
        self.assertEqual(self.client.get('/api/export.json',params={'job_id':job_id}).json(),[])

    def test_partial_job_csv_has_authoritative_status_and_json_cannot_be_scored(self):
        failed, complete = 'f'*32, 'c'*32
        store = self.app.state.store
        store.save_job({'id': failed, 'status': 'failed', 'processed_frames': 39,
                        'decode_audit': {'reported_frames': 40, 'decoded_frames': 39,
                                         'count_status': 'mismatch'}})
        store.save_job({'id': complete, 'status': 'completed', 'processed_frames': 40,
                        'decode_audit': {'reported_frames': 40, 'decoded_frames': 40,
                                         'count_status': 'matched'}})
        for job_id in (failed, complete):
            store.add_event(job_id, {'id': 'partial-test', 'kind': 'wrong_way',
                                    'job_status': 'completed', 'decode_count_status': 'matched'})
        # Context must come from the job, even if stale event fields claim success.
        for params in ({'job_id': failed}, {}):
            response = self.client.get('/api/export.csv', params=params)
            self.assertEqual(response.status_code, 200)
            rows = list(csv.DictReader(io.StringIO(response.text.lstrip('\ufeff'))))
            row = next(row for row in rows if row['job_id'] == failed)
            self.assertEqual(row['job_status'], 'failed')
            self.assertEqual(row['decode_count_status'], 'mismatch')
            self.assertEqual((row['reported_frames'], row['processed_frames']), ('40', '39'))
        self.assertEqual(self.client.get('/api/export.json', params={'job_id': failed}).status_code, 409)
        rows = list(csv.DictReader(io.StringIO(self.client.get('/api/export.csv').text.lstrip('\ufeff'))))
        row = next(row for row in rows if row['job_id'] == complete)
        self.assertEqual((row['job_status'], row['decode_count_status']), ('completed', 'matched'))

    def test_unknown_preview(self):
        self.assertEqual(self.client.get("/api/videos/"+"0"*32+"/preview").status_code,404)

    def test_busy_demo_does_not_rewrite_active_fixture(self):
        self.app.state.store.save_job({"id":"a"*32,"status":"running"})
        with patch("traffic_violation.app.create_demo", return_value=(self.root/"active.mp4",self.root/"active.json")) as generator:
            response=self.client.post("/api/demo")
        self.assertEqual(response.status_code,409,response.text)
        generator.assert_not_called()

    def test_synthetic_end_to_end_evidence_review_and_csv(self):
        response=self.client.post("/api/demo")
        self.assertEqual(response.status_code,200,response.text)
        job=response.json();deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            job=self.client.get("/api/jobs/"+job["id"]).json()
            if job["status"] in ["completed","failed"]: break
            time.sleep(0.05)
        self.assertEqual(job["status"],"completed",job)
        self.assertEqual(job["mode"],"synthetic")
        self.assertEqual(job["processed_frames"],80)
        self.assertIn(job["codec"],["avc1","h264-transcoded"])
        self.assertEqual(job["source_video_url"], f"/api/jobs/{job['id']}/source-video")
        source_stream = self.client.get(job["source_video_url"])
        self.assertEqual(source_stream.status_code, 200)
        self.assertTrue(source_stream.headers["content-type"].startswith("video/mp4"))
        self.assertGreater(len(source_stream.content), 100)
        self.assertEqual(self.client.get("/api/jobs/"+"0"*32+"/source-video").status_code, 404)
        events=self.client.get("/api/events",params={"job_id":job["id"]}).json()
        self.assertEqual({e["kind"] for e in events},{"red_light","wrong_way"})
        self.assertEqual(len(events),2)
        for event in events:
            self.assertEqual(event["evidence_mode"],"synthetic")
            self.assertEqual(event["video_id"],job["video_id"])
            self.assertEqual(event["confidence_meaning"],"detector_score_not_event_probability")
            for artifact in [event["image"],event["clip"]]:
                media=self.client.get(f'/api/media/{job["id"]}/{artifact}')
                self.assertEqual(media.status_code,200)
                self.assertGreater(len(media.content),100)
        first=events[0]
        response=self.client.patch("/api/events/"+first["id"],json={"status":"rejected","note":"=SUM(1,1)"})
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json()["review"],"rejected")
        csv_response=self.client.get("/api/export.csv",params={"job_id":job["id"]})
        records=list(csv.DictReader(io.StringIO(csv_response.text.lstrip("\ufeff"))))
        self.assertEqual(len(records),2)
        record=next(r for r in records if r["id"]==first["id"])
        self.assertEqual(record["review_note"],"'=SUM(1,1)")
        self.assertEqual(record["review"],"rejected")
        self.assertEqual(record["video_id"],job["video_id"])
        self.assertEqual(record['job_status'], 'completed')
        self.assertEqual(record['decode_count_status'], 'matched')
        predictions=self.client.get('/api/export.json',params={'job_id':job['id']}).json()
        self.assertEqual(len(predictions),2,'Rejected predictions must remain as potential false positives')
        self.assertEqual({e['evidence_mode'] for e in predictions},{'synthetic'})
        self.assertTrue(all(len(e['position'])==2 for e in predictions))

    def test_unicode_runtime_preview_and_event_snapshots(self):
        unicode_runtime=self.root/"Đồ án Nguyễn Đắc Tuấn"/"dữ liệu kiểm thử"
        with TestClient(create_app(unicode_runtime)) as client:
            meta=self.upload_valid(client)
            response=client.get(meta["preview_url"])
            self.assertEqual(response.status_code,200,response.text)
            preview=cv2.imdecode(np.frombuffer(response.content,dtype=np.uint8),cv2.IMREAD_COLOR)
            self.assertIsNotNone(preview,"Preview JPEG must decode from bytes on a Unicode Windows path")
            self.assertEqual(preview.shape[:2],(64,96))
            response=client.post("/api/demo")
            self.assertEqual(response.status_code,200,response.text)
            job=response.json();deadline=time.monotonic()+30
            while time.monotonic()<deadline:
                job=client.get("/api/jobs/"+job["id"]).json()
                if job["status"] in ["completed","failed"]: break
                time.sleep(0.05)
            self.assertEqual(job["status"],"completed",job)
            events=client.get("/api/events",params={"job_id":job["id"]}).json()
            self.assertEqual({e["kind"] for e in events},{"red_light","wrong_way"})
            for event in events:
                self.assertEqual(event["video_id"],job["video_id"])
                snapshot=client.get(f'/api/media/{job["id"]}/{event["image"]}')
                self.assertEqual(snapshot.status_code,200)
                image=cv2.imdecode(np.frombuffer(snapshot.content,dtype=np.uint8),cv2.IMREAD_COLOR)
                self.assertIsNotNone(image,"Event snapshot JPEG must decode from bytes")
                self.assertEqual(image.shape[:2],(360,640))

    def test_frontend_dual_video_ids_match_html(self):
        import re
        html=self.client.get("/")
        self.assertEqual(html.status_code,200)
        css=self.client.get("/styles.css")
        self.assertEqual(css.status_code,200)
        js=self.client.get("/app.js")
        self.assertEqual(js.status_code,200)
        for video_id in ("ws-src-video","ws-out-video"):
            self.assertIn(f'id="{video_id}"',html.text)
        dom_ids=set(re.findall(r'id=["\']([^"\']+)["\']',html.text))
        dynamic_ids=set(re.findall(r'id=["\']([^"\']+)["\']',js.text))
        static_lookups=set(re.findall(r'\$\(\s*[\'"]([A-Za-z0-9_-]+)[\'"]\s*\)',js.text))
        self.assertEqual(static_lookups-(dom_ids|dynamic_ids),set(),f"Missing IDs referenced in app.js: {static_lookups-(dom_ids|dynamic_ids)}")

    def test_detect_signals_endpoint_validates_id_and_handles_coco_weights(self):
        from types import SimpleNamespace
        self.assertEqual(self.client.post("/api/videos/not-hex/detect-signals").status_code, 404)
        self.assertEqual(self.client.post("/api/videos/" + "0"*32 + "/detect-signals").status_code, 404)

        red_path = self.root / "red_preview.mp4"
        writer = cv2.VideoWriter(str(red_path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (120, 80))
        self.assertTrue(writer.isOpened())
        frame = np.zeros((80, 120, 3), dtype=np.uint8)
        cv2.rectangle(frame, (84, 8), (108, 32), (0, 0, 255), -1)  # BGR pure red at [0.70, 0.10, 0.90, 0.40]
        for _ in range(4):
            writer.write(frame)
        writer.release()

        empty_models = self.root / "empty_models"
        empty_models.mkdir()
        with patch.dict("os.environ", {"TRAFFIC_MODELS_DIR": str(empty_models)}):
            meta = self.client.post("/api/videos", files={"file": ("red.mp4", red_path.read_bytes(), "video/mp4")}).json()
            missing_coco = self.client.post(f"/api/videos/{meta['id']}/detect-signals")
            self.assertEqual(missing_coco.status_code, 200)
            self.assertEqual(missing_coco.json()["candidates"], [])
            self.assertIsNone(missing_coco.json()["model"])

        coco_models = self.root / "coco_models"
        coco_models.mkdir()
        (coco_models / "yolov8s.pt").write_bytes(b"coco")

        class FakeTensor:
            def __init__(self, vals):
                self._vals = vals
            def tolist(self):
                return self._vals

        class FakeBoxes:
            def __init__(self, xyxyn, conf):
                self.xyxyn = xyxyn
                self.conf = conf
            def __len__(self):
                return len(self.conf.tolist())

        class FakeCOCO:
            def __init__(self, path):
                self.path = path
            def predict(self, img, **kwargs):
                boxes = FakeBoxes(
                    FakeTensor([[0.05, 0.05, 0.15, 0.15], [0.70, 0.10, 0.90, 0.40]]),
                    FakeTensor([0.60, 0.25]),
                )
                return [SimpleNamespace(boxes=boxes)]

        with patch.dict("os.environ", {"TRAFFIC_MODELS_DIR": str(coco_models)}), \
             patch("ultralytics.YOLO", FakeCOCO):
            res = self.client.post(f"/api/videos/{meta['id']}/detect-signals")
        self.assertEqual(res.status_code, 200, res.text)
        payload = res.json()
        self.assertEqual(payload["model"], "yolov8s.pt")
        self.assertEqual(len(payload["candidates"]), 2)
        # Red signal must be prioritized ahead of higher-conf unknown background box.
        self.assertEqual(payload["candidates"][0]["state"], "red")
        self.assertEqual(payload["candidates"][0]["roi"], [0.7, 0.1, 0.9, 0.4])

        # Verify Unicode runtime path (e.g. D:\ĐATN-K22) decodes preview image via imdecode.
        unicode_app = create_app(self.root / "Đồ án H02" / "runtime")
        with TestClient(unicode_app) as unicode_client, \
             patch.dict("os.environ", {"TRAFFIC_MODELS_DIR": str(coco_models)}), \
             patch("ultralytics.YOLO", FakeCOCO):
            u_meta = unicode_client.post("/api/videos", files={"file": ("red.mp4", red_path.read_bytes(), "video/mp4")}).json()
            u_res = unicode_client.post(f"/api/videos/{u_meta['id']}/detect-signals")
            self.assertEqual(u_res.status_code, 200, u_res.text)
            self.assertEqual(u_res.json()["candidates"][0]["state"], "red")


if __name__=="__main__": unittest.main()

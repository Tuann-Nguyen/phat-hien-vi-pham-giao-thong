"""Integration checks of HSV, persistence and failure reporting with artificial inputs."""
from pathlib import Path
from copy import deepcopy
import json
import tempfile
import unittest
from unittest.mock import patch

import cv2
import numpy as np

from traffic_violation.pipeline import process_video, video_info, write_jpeg
from traffic_violation.demo import create_demo
from traffic_violation.signals import SignalSmoother, signal_states
from traffic_violation.store import Store
from test_engine import camera


class SignalTests(unittest.TestCase):
    roi = [{"id": "light", "roi": [0.1, 0.1, 0.9, 0.9]}]

    def color(self, bgr):
        return signal_states(np.full((100,100,3), bgr, dtype=np.uint8), self.roi)["light"]

    def test_red(self): self.assertEqual(self.color((0,0,255)), "red")
    def test_yellow(self): self.assertEqual(self.color((0,255,255)), "yellow")
    def test_green(self): self.assertEqual(self.color((0,255,0)), "green")
    def test_black_unknown(self): self.assertEqual(self.color((0,0,0)), "unknown")
    def test_white_unknown(self): self.assertEqual(self.color((255,255,255)), "unknown")

    def test_conflicting_colors_unknown(self):
        frame=np.zeros((100,100,3),dtype=np.uint8)
        frame[:50]=(0,0,255);frame[50:]=(0,255,0)
        self.assertEqual(signal_states(frame,self.roi)["light"],"unknown")

    def test_rois_independent(self):
        frame=np.zeros((100,100,3),dtype=np.uint8)
        frame[:,:50]=(0,0,255);frame[:,50:]=(0,255,0)
        signals=[{"id":"a","roi":[0,0,0.49,1]}, {"id":"b","roi":[0.51,0,1,1]}]
        self.assertEqual(signal_states(frame,signals),{"a":"red","b":"green"})

    def test_signal_smoother_is_fail_closed_on_unknown_and_phase_change(self):
        red = np.full((100, 100, 3), (0, 0, 255), dtype=np.uint8)
        green = np.full((100, 100, 3), (0, 255, 0), dtype=np.uint8)
        yellow = np.full((100, 100, 3), (0, 255, 255), dtype=np.uint8)
        dark = np.zeros((100, 100, 3), dtype=np.uint8)
        smoother = SignalSmoother(window=5)
        states = [smoother.update(f, self.roi)["light"] for f in (red, red, red, dark, red)]
        self.assertEqual(states, ["unknown", "unknown", "red", "unknown", "red"])
        # Prolonged unknown resets back to unknown.
        tail = [smoother.update(dark, self.roi)["light"] for _ in range(4)]
        self.assertEqual(tail[-1], "unknown")

        # R1 regression: confirmed phase change (green/yellow) or unknown at crossing never keeps prior red.
        for final_frame, expected_raw in ((dark, "unknown"), (green, "green"), (yellow, "yellow")):
            sm = SignalSmoother(window=5)
            for _ in range(5):
                self.assertIn(sm.update(red, self.roi)["light"], ("unknown", "red"))
            raw, smoothed = sm.update_detailed(final_frame, self.roi)
            self.assertEqual(raw["light"], expected_raw)
            self.assertEqual(smoothed["light"], expected_raw)
            if expected_raw in ("green", "yellow"):
                # Prior red history is cleared so one noisy red frame after green/yellow stays suppressed.
                self.assertEqual(sm.update(red, self.roi)["light"], "unknown")

    def test_smoother_and_engine_suppress_r1_crossings_on_unknown_green_yellow(self):
        from traffic_violation.engine import CameraConfig, TrackObservation, ViolationEngine

        red = np.full((100, 100, 3), (0, 0, 255), dtype=np.uint8)
        green = np.full((100, 100, 3), (0, 255, 0), dtype=np.uint8)
        yellow = np.full((100, 100, 3), (0, 255, 255), dtype=np.uint8)
        dark = np.zeros((100, 100, 3), dtype=np.uint8)
        cfg = camera()
        cfg["signal_smoothing_window"] = 5
        cfg["red_light"]["min_red_duration"] = 0.2
        cfg["red_light"]["max_unknown_gap"] = 0.15

        for final_frame in (dark, green, yellow):
            sm = SignalSmoother(window=5)
            eng = ViolationEngine(CameraConfig.from_dict(cfg))
            for i in range(5):
                raw_s, sm_s = sm.update_detailed(red, self.roi)
                obs = [TrackObservation(1, (0.45, 0.35, 0.55, 0.45), "car", 0.9)]
                self.assertEqual(eng.update(obs, i * 0.1, {"signal": sm_s["light"]}, raw_signal_states={"signal": raw_s["light"]}), [])
            raw_s, sm_s = sm.update_detailed(final_frame, self.roi)
            cross_obs = [TrackObservation(1, (0.45, 0.50, 0.55, 0.60), "car", 0.9)]
            events = eng.update(cross_obs, 0.5, {"signal": sm_s["light"]}, raw_signal_states={"signal": raw_s["light"]})
            self.assertEqual(events, [])

        # Brief unknown before the line followed by confirmed red at crossing still catches genuine violation.
        sm = SignalSmoother(window=5)
        eng = ViolationEngine(CameraConfig.from_dict(cfg))
        for i, frame in enumerate((red, red, red, red, dark)):
            raw_s, sm_s = sm.update_detailed(frame, self.roi)
            obs = [TrackObservation(1, (0.45, 0.35, 0.55, 0.45), "car", 0.9)]
            self.assertEqual(eng.update(obs, i * 0.1, {"signal": sm_s["light"]}, raw_signal_states={"signal": raw_s["light"]}), [])
        raw_s, sm_s = sm.update_detailed(red, self.roi)
        cross_obs = [TrackObservation(1, (0.45, 0.50, 0.55, 0.60), "car", 0.9)]
        events = eng.update(cross_obs, 0.5, {"signal": sm_s["light"]}, raw_signal_states={"signal": raw_s["light"]})
        self.assertEqual([e.kind for e in events], ["red_light"])

    def test_unicode_jpeg_path_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"Ảnh minh chứng Nguyễn Đắc Tuấn.jpg"
            write_jpeg(path,np.full((24,32,3),(0,0,255),dtype=np.uint8))
            image=cv2.imdecode(np.frombuffer(path.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
            self.assertIsNotNone(image)
            self.assertEqual(image.shape,(24,32,3))

    def test_jpeg_encoding_failure_is_reported(self):
        with patch("traffic_violation.pipeline.cv2.imencode",return_value=(False,None)):
            with self.assertRaises(ValueError):
                write_jpeg("unused.jpg",np.zeros((5,5,3),dtype=np.uint8))


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.store=Store(Path(self.tmp.name)/"db.sqlite")

    def test_jobs_survive_new_store_instance(self):
        self.store.save_job({"id":"a","status":"queued"})
        self.store.update("a",status="completed",progress=1)
        other=Store(self.store.path)
        self.assertEqual(other.job("a")["status"],"completed")
        self.assertEqual(other.job("a")["progress"],1)

    def test_event_ids_namespaced_across_jobs(self):
        for job in ["a","b"]: self.store.add_event(job,{"id":"event-1","kind":"red_light"})
        self.assertEqual(len(self.store.events()),2)
        self.assertEqual(len({e["id"] for e in self.store.events()}),2)

    def test_review_survives_reload(self):
        event=self.store.add_event("a",{"id":"event-1","kind":"wrong_way"})
        self.store.review(event["id"],"rejected","Đèn không rõ")
        actual=Store(self.store.path).events("a")[0]
        self.assertEqual((actual["review"],actual["review_note"]),("rejected","Đèn không rõ"))
        self.assertIn("reviewed_at",actual)

    def test_unknown_event_review_raises(self):
        with self.assertRaises(KeyError): self.store.review("missing","confirmed","")


class PipelineFailureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.store=Store(self.root/"db.sqlite")
        self.store.save_job({"id":"a","status":"queued"})

    def make_video(self, frames=5):
        path=self.root/"source.mp4"
        writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"mp4v"),10,(96,64))
        self.assertTrue(writer.isOpened())
        for _ in range(frames): writer.write(np.zeros((64,96,3),dtype=np.uint8))
        writer.release();return path

    def test_invalid_video_rejected(self):
        path=self.root/"broken.mp4";path.write_bytes(b"not a video")
        with self.assertRaises(ValueError): video_info(path)

    def test_valid_video_metadata(self):
        info=video_info(self.make_video())
        self.assertEqual((info["width"],info["height"],info["frames"]),(96,64,5))
        self.assertAlmostEqual(info["fps"],10)

    def test_signal_log_uses_the_same_validated_id_as_the_lane(self):
        config = camera()
        config["signals"][0]["id"] = " signal "
        replay = self.root / "empty-replay.json"
        replay.write_text('{"frames":{}}', encoding="utf-8")
        output = self.root / "out"
        process_video("a", self.make_video(), output, config, "synthetic", None, self.store, replay)
        self.assertEqual(self.store.job("a")["status"], "completed")
        first = json.loads((output / "tracks.jsonl").read_text().splitlines()[0])
        self.assertEqual(first["signals"], {"signal": "unknown", "unrelated": "unknown"})

    def test_pipeline_failure_exposed_in_store(self):
        process_video("a",self.root/"missing.mp4",self.root/"out",camera(),"synthetic",None,self.store)
        job=self.store.job("a")
        self.assertEqual(job["status"],"failed")
        self.assertTrue(job["error"])

    def test_unknown_mode_fails_clearly(self):
        process_video("a",self.make_video(),self.root/"out",camera(),"unknown",None,self.store)
        job=self.store.job("a")
        self.assertEqual(job["status"],"failed")
        self.assertIn("Chế độ",job["error"])

    def test_missing_model_fails_without_fake_success(self):
        process_video("a",self.make_video(),self.root/"out",camera(),"yolo",self.root/"missing.pt",self.store)
        job=self.store.job("a")
        self.assertEqual(job["status"],"failed")
        self.assertIn("trọng số",job["error"])

    def test_nonuniform_source_timing_fails_instead_of_inventing_timestamps(self):
        source=self.make_video()
        replay=self.root/"replay.json";replay.write_text('{"frames":{}}',encoding="utf-8")
        real_capture=cv2.VideoCapture

        class IrregularTimestampCapture:
            def __init__(self,path): self.cap=real_capture(path);self.reads=0
            def read(self):
                self.reads+=1
                return self.cap.read()
            def get(self,prop):
                value=self.cap.get(prop)
                if prop==cv2.CAP_PROP_POS_MSEC and self.reads>=2: return value+1000
                return value
            def release(self): self.cap.release()

        with patch("traffic_violation.pipeline.cv2.VideoCapture",side_effect=IrregularTimestampCapture):
            process_video("a",source,self.root/"out",camera(),"synthetic",None,self.store,replay)
        job=self.store.job("a")
        self.assertEqual(job["status"],"failed",job)
        self.assertIn("CFR",job["error"])

    def test_incomplete_or_mismatched_decode_never_publishes_completion(self):
        source = self.make_video(frames=40)
        replay = self.root / 'empty-replay.json'
        replay.write_text('{"frames":{}}', encoding='utf-8')
        real_capture = cv2.VideoCapture

        # First case reproduces a decoder stopping one frame short (97.5% read).
        # Other cases represent over/understated metadata, not proven corruption.
        for reported, stop_after, decoded in ((40, 39, 39), (41, None, 40), (39, None, 40)):
            with self.subTest(reported=reported, stop_after=stop_after):
                class CountCapture:
                    def __init__(self, path):
                        self.cap = real_capture(path)
                        self.reads = 0

                    def read(self):
                        if stop_after is not None and self.reads >= stop_after:
                            return False, None
                        ok, frame = self.cap.read()
                        self.reads += bool(ok)
                        return ok, frame

                    def get(self, prop):
                        return reported if prop == cv2.CAP_PROP_FRAME_COUNT else self.cap.get(prop)

                    def release(self):
                        self.cap.release()

                job_id = f'count-{reported}'
                self.store.save_job({'id': job_id, 'status': 'queued'})
                with patch('traffic_violation.pipeline.cv2.VideoCapture', side_effect=CountCapture), \
                        patch('traffic_violation.pipeline.browser_video') as transcode:
                    process_video(job_id, source, self.root / job_id, camera(),
                                  'synthetic', None, self.store, replay)
                job = self.store.job(job_id)
                self.assertEqual(job['status'], 'failed', job)
                self.assertLess(job.get('progress', 0), 1)
                self.assertNotIn('output', job)
                self.assertEqual(job['processed_frames'], decoded)
                self.assertEqual(job['decode_audit']['reported_frames'], reported)
                self.assertEqual(job['decode_audit']['frame_delta'], decoded - reported)
                self.assertEqual(job['decode_audit']['count_status'], 'mismatch')
                self.assertAlmostEqual(job['decode_audit']['decoded_duration_seconds'], decoded / 10)
                self.assertIn('số khung', job['error'])
                transcode.assert_not_called()

    def test_unknown_or_nonfinite_frame_count_is_rejected_before_processing(self):
        source = self.make_video()
        real_capture = cv2.VideoCapture
        for count in (0, -1, float('nan'), float('inf')):
            with self.subTest(count=count):
                class UnknownCountCapture:
                    def __init__(self, path): self.cap = real_capture(path)
                    def read(self): return self.cap.read()
                    def get(self, prop):
                        return count if prop == cv2.CAP_PROP_FRAME_COUNT else self.cap.get(prop)
                    def release(self): self.cap.release()

                with patch('traffic_violation.pipeline.cv2.VideoCapture', side_effect=UnknownCountCapture):
                    with self.assertRaisesRegex(ValueError, 'số khung'):
                        video_info(source)

    def test_overlapping_zones_keep_distinct_readable_evidence(self):
        source,replay=create_demo(self.root/"demo")
        config_path=Path(__file__).resolve().parents[1]/"configs"/"camera.example.json"
        config=json.loads(config_path.read_text(encoding="utf-8"))
        red_zone=next(z for z in config["zones"] if z.get("stop_line"))
        duplicate=deepcopy(red_zone);duplicate["id"]="overlap-for-regression"
        config["zones"].append(duplicate)
        folder=self.root/"out"
        process_video("a",source,folder,config,"synthetic",None,self.store,replay)
        job=self.store.job("a")
        self.assertEqual(job["status"],"completed",job)
        self.assertEqual(job['decode_audit']['count_status'], 'matched')
        self.assertEqual(job['decode_audit']['decoded_frames'], 80)
        self.assertEqual(job['decode_audit']['frame_delta'], 0)
        self.assertAlmostEqual(job['decode_audit']['last_frame_timestamp_seconds'], 7.9)
        events=self.store.events("a")
        red_events=[e for e in events if e["kind"]=="red_light"]
        self.assertEqual(len(red_events),2)
        self.assertEqual(len({e["image"] for e in red_events}),2)
        self.assertEqual(len({e["clip"] for e in red_events}),2)
        # Completion must only be published after output files can be opened.
        self.assertEqual(video_info(folder/job["output"])["frames"],80)
        self.assertIn(job["codec"],["avc1","h264-transcoded"])
        capture=cv2.VideoCapture(str(folder/job["output"]))
        try:
            code=int(capture.get(cv2.CAP_PROP_FOURCC))
            fourcc="".join(chr((code>>(8*i))&255) for i in range(4))
            self.assertIn(fourcc.lower(),["avc1","h264"])
        finally:
            capture.release()
        for e in red_events:
            self.assertTrue((folder/e["image"]).is_file())
            self.assertGreater(video_info(folder/e["clip"])["frames"],0)


if __name__=="__main__": unittest.main()

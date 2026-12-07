"""Independent event-matching checks; tracker IDs never define truth identity."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.evaluate_events import evaluate, read_reviewed_truth


def event(t=1.0, x=0.5, y=0.5, kind="red_light", video="source-1", **extra):
    return {"video_id":video,"kind":kind,"timestamp":t,"position":[x,y],**extra}


class EventEvaluationTests(unittest.TestCase):
    def test_coverage_only_counts_reviews_without_emitting_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            positive, negative = [Path(directory) / f'{name}.json' for name in ('positive', 'negative')]
            base = dict(source={'filename': 'sample.mp4'}, annotator='QA', reviewed_full_video=True,
                        duration_seconds=10, position_convention='normalized_bottom_center')
            red = event(certainty='verified', note='fixture', evidence_mode='synthetic')
            positive.write_text(json.dumps(dict(base, video_id='source-1', events=[red, red])))
            negative.write_text(json.dumps(dict(base, video_id='source-2', events=[])))
            script = Path(__file__).resolve().parents[1] / 'scripts/evaluate_events.py'
            proc = subprocess.run([sys.executable, str(script), '--coverage-only', '--review-draft',
                                   str(positive), str(negative), '--allow-synthetic'],
                                  check=True, capture_output=True, encoding='utf-8')
            result = json.loads(proc.stdout)
            self.assertNotIn('per_class', result)
            self.assertEqual(result['coverage']['remaining_to_30_each'],
                             dict(red_light=29, wrong_way=30, fully_reviewed_zero_event_clips=29))

    def test_full_review_preserves_negative_video_and_scores_false_alarm(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "draft.json"
            review = dict(source={"filename":"sample.mp4","video_id":""}, video_id="source-1", annotator="QA",
                          reviewed_full_video=True, duration_seconds=10,
                          position_convention="normalized_bottom_center", events=[])
            path.write_text(json.dumps(review))
            truth, coverage = read_reviewed_truth([path], [event()])
            self.assertEqual(coverage["source-1"]["events"], 0)
            self.assertEqual(self.metrics([event()], truth)["fp"], 1)
            for paths, predictions in (([path, path], []), ([path], [event(video="other")]),
                                       ([path], [event(t=11)])):
                with self.assertRaises(ValueError):
                    read_reviewed_truth(paths, predictions)
            for update in ({"reviewed_full_video":False},
                           {"events":[event(certainty="uncertain", note="unknown signal")]}):
                path.write_text(json.dumps({**review, **update}))
                with self.assertRaises(ValueError):
                    read_reviewed_truth([path], [])

    def metrics(self,pred,gt,**kwargs): return evaluate(pred,gt,**kwargs)["per_class"]["red_light"]

    def test_exact_match(self):
        m=self.metrics([event()],[event()])
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(1,0,0))
        self.assertEqual((m["precision"],m["recall"],m["f1"]),(1,1,1))

    def test_ids_do_not_need_to_match(self):
        self.assertEqual(self.metrics([event(track_id=999)],[event(track_id="annotated-car-A")])["tp"],1)

    def test_duplicate_prediction_is_false_positive(self):
        m=self.metrics([event(),event()],[event()])
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(1,1,0))
        self.assertAlmostEqual(m["precision"],0.5)

    def test_different_source_never_matches(self):
        m=self.metrics([event(video="source-2")],[event(video="source-1")])
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(0,1,1))

    def test_different_class_never_matches(self):
        m=evaluate([event(kind="wrong_way")],[event()])["per_class"]
        self.assertEqual((m["red_light"]["fn"],m["wrong_way"]["fp"]),(1,1))

    def test_outside_time_window_does_not_match(self):
        self.assertEqual(self.metrics([event(t=2.001)],[event(t=1)])["tp"],0)

    def test_time_tolerance_boundary_is_inclusive(self):
        self.assertEqual(self.metrics([event(t=2)],[event(t=1)])["tp"],1)

    def test_spatially_different_car_does_not_match(self):
        self.assertEqual(self.metrics([event(x=0.9)],[event(x=0.1)])["tp"],0)

    def test_position_tolerance_boundary_is_inclusive(self):
        self.assertEqual(self.metrics([event(x=0.1)],[event(x=0)],spatial_tolerance=0.1)["tp"],1)

    def test_maximum_matching_avoids_greedy_under_count(self):
        # First prediction can match either GT; second only the first.
        m=self.metrics([event(t=0.5),event(t=0)],[event(t=0),event(t=1)],time_tolerance=0.6)
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(2,0,0))

    def test_rejected_prediction_still_scored(self):
        self.assertEqual(self.metrics([event(review="rejected")],[event()])["tp"],1)

    def test_no_samples_not_reported_as_perfect(self):
        m=self.metrics([],[])
        self.assertIsNone(m["precision"]);self.assertIsNone(m["recall"]);self.assertIsNone(m["f1"])

    def test_only_prediction(self):
        m=self.metrics([event()],[])
        self.assertEqual((m["tp"],m["fp"],m["fn"],m["precision"],m["f1"]),(0,1,0,0,0))
        self.assertIsNone(m["recall"])

    def test_only_ground_truth(self):
        m=self.metrics([],[event()])
        self.assertEqual((m["tp"],m["fp"],m["fn"],m["recall"],m["f1"]),(0,0,1,0,0))
        self.assertIsNone(m["precision"])

    def test_nan_timestamp_rejected(self):
        with self.assertRaises(ValueError): evaluate([event(t=math.nan)],[])

    def test_negative_timestamp_rejected(self):
        with self.assertRaises(ValueError): evaluate([event(t=-1)],[])

    def test_out_of_bounds_position_rejected(self):
        with self.assertRaises(ValueError): evaluate([event(x=1.1)],[])

    def test_invalid_tolerance_rejected(self):
        with self.assertRaises(ValueError): evaluate([],[],time_tolerance=-1)

    def test_cli_requires_opt_in_for_synthetic(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/"pred.json").write_text(json.dumps([event(evidence_mode="synthetic")]),encoding="utf-8")
            (folder/"gt.json").write_text(json.dumps([event()]),encoding="utf-8")
            script=Path(__file__).resolve().parents[1]/"scripts"/"evaluate_events.py"
            args=[sys.executable,str(script),"--pred",str(folder/"pred.json"),"--gt",str(folder/"gt.json")]
            env={**os.environ,"PYTHONIOENCODING":"utf-8"}
            rejected=subprocess.run(args,capture_output=True,encoding="utf-8",env=env)
            self.assertNotEqual(rejected.returncode,0)
            self.assertIn("mô phỏng",rejected.stderr)
            accepted=subprocess.run(args+["--allow-synthetic"],capture_output=True,encoding="utf-8",env=env)
            self.assertEqual(accepted.returncode,0,accepted.stderr)
            self.assertEqual(json.loads(accepted.stdout)["evidence_mode"],"synthetic")

    def test_cli_flags_disputed_adjudication_sidecar(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/"pred.json").write_text(json.dumps([event(kind="wrong_way")]),encoding="utf-8")
            (folder/"gt.json").write_text(json.dumps([event(kind="wrong_way")]),encoding="utf-8")
            (folder/"sidecar.json").write_text(json.dumps({
                "video_id":"source-1",
                "status":"disputed_do_not_present_as_verified_wrong_way",
                "affected_claims":"wrong_way F1 withdrawn",
            }),encoding="utf-8")
            script=Path(__file__).resolve().parents[1]/"scripts"/"evaluate_events.py"
            proc=subprocess.run(
                [sys.executable,str(script),"--pred",str(folder/"pred.json"),
                 "--gt",str(folder/"gt.json"),"--adjudication",str(folder/"sidecar.json")],
                check=True,capture_output=True,encoding="utf-8",
                env={**os.environ,"PYTHONIOENCODING":"utf-8"},
            )
            payload=json.loads(proc.stdout)
            self.assertTrue(payload["official_metrics_withdrawn"])
            self.assertEqual(payload["disputed_videos"][0]["video_id"],"source-1")
            self.assertTrue(payload["adjudication_warnings"])


if __name__=="__main__": unittest.main()

"""Behavior tests on synthetic tracks; no claim of real-video accuracy."""
from copy import deepcopy
import math
import unittest

from traffic_violation.engine import CameraConfig, TrackObservation, ViolationEngine


def camera(stop_line=True):
    return {
        "name": "synthetic-camera", "vehicle_classes": ["car", "motorcycle"],
        "signals": [{"id": "signal", "roi": [0.05, 0.05, 0.12, 0.2]},
                    {"id": "unrelated", "roi": [0.8, 0.05, 0.9, 0.2]}],
        "zones": [{"id": "lane", "polygon": [[0.1, 0.1], [0.9, 0.1], [0.9, 0.95], [0.1, 0.95]],
                   "allowed_direction": [0, 1], "signal_id": "signal" if stop_line else None,
                   "stop_line": [[0.2, 0.5], [0.8, 0.5]] if stop_line else None,
                   "crossing_direction": [0, 1] if stop_line else None}],
        "wrong_way": {"min_duration": 0.5, "min_displacement": 0.05, "cosine_threshold": -0.5},
        "red_light": {"min_red_duration": 0.2}, "max_track_gap": 1.0,
    }


def obs(y, x=0.5, tid=7, cls="car", conf=0.9):
    return TrackObservation(track_id=tid, bbox=(x - 0.02, y - 0.04, x + 0.02, y),
                            class_name=cls, confidence=conf)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = ViolationEngine(CameraConfig.from_dict(camera()))

    def step(self, t, y, signal="red", **kwargs):
        return self.engine.update([obs(y, **kwargs)], t, {"signal": signal, "unrelated": "green"})

    def crossing(self, **kwargs):
        self.step(0, 0.3, **kwargs)
        self.step(0.3, 0.4, **kwargs)
        return self.step(0.6, 0.6, **kwargs)

    def test_red_crossing(self):
        self.assertEqual([e.kind for e in self.crossing()], ["red_light"])

    def test_source_timestamp_identity(self):
        e = self.crossing()[0]
        self.assertEqual((e.timestamp, e.track_id, e.zone_id), (0.6, 7, "lane"))
        self.assertTrue(e.id)

    def test_confidence_is_detector_score(self):
        self.assertAlmostEqual(self.crossing(conf=0.73)[0].confidence, 0.73)

    def test_green(self): self.assertEqual(self.crossing(signal="green"), [])
    def test_unknown(self): self.assertEqual(self.crossing(signal="unknown"), [])
    def test_yellow(self): self.assertEqual(self.crossing(signal="yellow"), [])

    def test_missing_signal(self):
        self.engine.update([obs(0.3)], 0, {"unrelated": "red"})
        self.assertEqual(self.engine.update([obs(0.6)], 0.5, {"unrelated": "red"}), [])

    def test_unrelated_red(self):
        for t, y in [(0, 0.3), (0.3, 0.4), (0.6, 0.6)]:
            self.assertEqual(self.engine.update([obs(y)], t, {"signal": "green", "unrelated": "red"}), [])

    def test_already_across(self):
        self.step(0, 0.3, "green"); self.step(0.3, 0.6, "green")
        self.step(0.6, 0.65, "red")
        self.assertEqual(self.step(0.9, 0.7, "red"), [])

    def test_reverse_crossing(self):
        self.step(0, 0.6)
        self.assertFalse(any(e.kind == "red_light" for e in self.step(0.3, 0.4)))

    def test_outside_line_segment(self):
        self.assertEqual(self.crossing(x=0.85), [])

    def test_person_outside_scope(self): self.assertEqual(self.crossing(cls="person"), [])
    def test_motorcycle(self): self.assertEqual(self.crossing(cls="motorcycle")[0].kind, "red_light")

    def test_no_repeat(self):
        self.assertEqual(len(self.crossing()), 1)
        for t,y in [(0.7, 0.65), (0.8, 0.7), (0.9, 0.75)]: self.assertEqual(self.step(t,y), [])

    def test_new_red_not_stable(self):
        self.step(0, 0.3, "green"); self.step(0.3, 0.4, "red")
        self.assertEqual(self.step(0.35, 0.6, "red"), [])

    def test_unknown_resets_red(self):
        self.step(0,0.3); self.step(0.3,0.35,"unknown"); self.step(0.4,0.4)
        self.assertEqual(self.step(0.45,0.6), [])

    def test_brief_unknown_flicker_preserved_when_opted_in(self):
        cfg = camera()
        cfg["red_light"]["max_unknown_gap"] = 0.15
        self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
        self.step(0.0, 0.3, "red")
        self.step(0.1, 0.35, "unknown")
        self.step(0.2, 0.4, "red")
        self.assertEqual([e.kind for e in self.step(0.25, 0.6, "red")], ["red_light"])

    def test_unknown_at_crossing_still_blocked_even_with_max_unknown_gap(self):
        cfg = camera()
        cfg["red_light"]["max_unknown_gap"] = 0.15
        self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
        self.step(0.0, 0.3, "red")
        self.step(0.25, 0.4, "red")
        self.assertEqual(self.step(0.3, 0.6, "unknown"), [])

    def test_green_or_yellow_resets_even_with_max_unknown_gap(self):
        for color in ("green", "yellow"):
            cfg = camera()
            cfg["red_light"]["max_unknown_gap"] = 0.15
            self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
            self.step(0.0, 0.3, "red")
            self.step(0.2, 0.35, color)
            self.step(0.25, 0.4, "red")
            self.assertEqual(self.step(0.3, 0.6, "red"), [])

    def test_long_unknown_exceeding_max_unknown_gap_resets(self):
        cfg = camera()
        cfg["red_light"]["max_unknown_gap"] = 0.15
        self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
        self.step(0.0, 0.3, "red")
        self.step(0.2, 0.35, "unknown")
        self.step(0.25, 0.4, "red")
        self.assertEqual(self.step(0.3, 0.6, "red"), [])

    def test_lost_track_during_unknown_still_blocked_with_max_unknown_gap(self):
        cfg = camera()
        cfg["red_light"]["max_unknown_gap"] = 0.15
        self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
        self.step(0.0, 0.3, "red")
        self.engine.update([], 0.05, {"signal": "unknown"})
        self.engine.update([], 0.1, {"signal": "red"})
        self.assertEqual(self.step(0.25, 0.6, "red"), [])

    def test_line_margin_suppresses_stop_line_jitter_but_catches_real_crossing(self):
        cfg = camera()
        cfg["red_light"]["line_margin"] = 0.02
        self.engine = ViolationEngine(CameraConfig.from_dict(cfg))
        self.step(0.0, 0.40, "red")
        # Jitter inside [0.48, 0.52] around stop_line y=0.50 must not trigger.
        self.assertEqual(self.step(0.3, 0.505, "red"), [])
        self.assertEqual(self.step(0.6, 0.495, "red"), [])
        self.assertEqual(self.step(0.9, 0.515, "red"), [])
        # Decisively crossing past +line_margin triggers once.
        self.assertEqual([e.kind for e in self.step(1.2, 0.54, "red")], ["red_light"])

    def test_gap_no_imaginary_crossing(self):
        self.step(0,0.3)
        self.assertEqual(self.step(2,0.6), [])

    def test_short_missing_observation_preserves_red_crossing(self):
        self.step(0, 0.3)
        self.step(0.3, 0.4)
        self.assertEqual(self.engine.update([], 0.4, {"signal": "red"}), [])
        self.assertEqual([e.kind for e in self.step(0.6, 0.6)], ["red_light"])

    def test_unknown_light_during_lost_track_requires_new_before_line_observation(self):
        self.step(0, 0.3)
        self.engine.update([], 0.1, {"signal": "unknown"})
        self.engine.update([], 0.2, {"signal": "red"})
        self.assertEqual(self.step(0.5, 0.6), [])

    def test_empty(self): self.assertEqual(self.engine.update([],0,{}), [])

    def test_distinct_event_ids(self):
        events=[]
        for t,y in [(0,0.3),(0.3,0.4),(0.6,0.6)]:
            events += self.engine.update([obs(y,x=0.4,tid=1),obs(y,x=0.6,tid=2)], t, {"signal":"red"})
        self.assertEqual(len(events),2)
        self.assertEqual(len({e.id for e in events}),2)


class WrongWayTests(unittest.TestCase):
    def setUp(self): self.engine=ViolationEngine(CameraConfig.from_dict(camera(False)))
    def path(self, points, **kwargs):
        events=[]
        for t,y in points: events += self.engine.update([obs(y,**kwargs)],t,{})
        return events

    def test_sustained(self):
        self.assertEqual([e.kind for e in self.path([(0,0.8),(0.3,0.7),(0.6,0.6),(0.9,0.5)])],["wrong_way"])
    def test_legal(self): self.assertEqual(self.path([(0,0.3),(0.3,0.4),(0.6,0.5),(0.9,0.6)]),[])
    def test_jitter(self): self.assertEqual(self.path([(0,0.7),(0.3,0.699),(0.6,0.701),(0.9,0.698)]),[])
    def test_short_reverse(self): self.assertEqual(self.path([(0,0.8),(0.1,0.7)]),[])
    def test_outside_zone(self): self.assertEqual(self.path([(0,0.8),(0.3,0.7),(0.6,0.6),(0.9,0.5)],x=0.05),[])
    def test_once(self): self.assertEqual(len(self.path([(0,0.8),(0.3,0.7),(0.6,0.6),(0.9,0.5),(1.2,0.4),(1.5,0.3)])),1)
    def test_gap(self): self.assertEqual(self.path([(0,0.8),(2,0.6)]),[])

    def test_missing_observation_restarts_duration(self):
        for missing in ([], [obs(0.4, tid=8)], [obs(0.65, cls="person")]):
            with self.subTest(missing=missing):
                self.engine = ViolationEngine(CameraConfig.from_dict(camera(False)))
                self.assertEqual(self.path([(0, 0.8), (0.3, 0.7)]), [])
                self.assertEqual(self.engine.update(missing, 0.4, {}), [])
                # Neither the earlier reverse motion nor the unseen interval counts.
                self.assertEqual(self.path([(0.6, 0.6), (0.9, 0.5)]), [])
                events = self.path([(1.2, 0.4)])
                self.assertEqual([e.kind for e in events], ["wrong_way"])
                self.assertAlmostEqual(events[0].details["duration"], 0.6)
                self.assertAlmostEqual(events[0].details["displacement"], 0.2)

    def test_missing_observation_cannot_supply_first_reverse_step(self):
        self.assertEqual(self.path([(0, 0.8)]), [])
        self.assertEqual(self.engine.update([], 0.3, {}), [])
        self.assertEqual(self.path([(0.6, 0.6)]), [])

    def test_missing_observation_restarts_displacement(self):
        self.assertEqual(self.path([(0, 0.8), (0.3, 0.7)]), [])
        self.engine.update([], 0.4, {})
        self.assertEqual(self.path([(0.6, 0.6), (0.9, 0.59), (1.2, 0.58)]), [])
        events = self.path([(1.5, 0.54)])
        self.assertEqual([e.kind for e in events], ["wrong_way"])
        self.assertAlmostEqual(events[0].details["displacement"], 0.06)

    def test_short_missing_observation_preserves_deduplication(self):
        self.assertEqual(len(self.path([(0, 0.8), (0.3, 0.7), (0.6, 0.6)])), 1)
        self.engine.update([], 0.7, {})
        self.assertEqual(self.path([(0.9, 0.55), (1.2, 0.45), (1.5, 0.35)]), [])

    def test_missing_tracks_still_expire(self):
        self.assertEqual(len(self.path([(0, 0.8), (0.3, 0.7), (0.6, 0.6)])), 1)
        self.engine.update([], 0.7, {})
        self.engine.update([], 1.7, {})
        self.assertEqual(self.engine._tracks, {})
        events = self.path([(1.8, 0.8), (2.1, 0.7), (2.4, 0.6)])
        self.assertEqual([e.kind for e in events], ["wrong_way"])
        self.assertEqual(events[0].id, "event-000002")

    def test_independent_regions(self):
        d=camera(False)
        d["zones"][0]["polygon"]=[[0.1,0.1],[0.49,0.1],[0.49,0.95],[0.1,0.95]]
        other=deepcopy(d["zones"][0]);other.update(id="other_lane",polygon=[[0.51,0.1],[0.9,0.1],[0.9,0.95],[0.51,0.95]],allowed_direction=[0,-1])
        d["zones"].append(other);self.engine=ViolationEngine(CameraConfig.from_dict(d));events=[]
        for t,y in [(0,0.8),(0.3,0.7),(0.6,0.6),(0.9,0.5)]:
            events+=self.engine.update([obs(y,x=0.3,tid=1),obs(y,x=0.7,tid=2)],t,{})
        self.assertEqual([(e.track_id,e.zone_id) for e in events],[(1,"lane")])
    def test_exact_gap_boundary_tolerates_ieee754_float_drift(self):
        # In IEEE-754 float64, 38.2 - 37.2 == 1.0000000000000071 > 1.0 despite exact 5 frames @ 5 FPS.
        self.assertEqual(len(self.path([(36.6, 0.8), (36.9, 0.7), (37.2, 0.6)])), 1)
        self.engine.update([], 37.6, {})
        events = self.path([(38.2, 0.5), (38.5, 0.4), (38.8, 0.3)])
        self.assertEqual(events, [])


class ConfigTests(unittest.TestCase):
    def invalid(self, edit):
        d=camera();edit(d)
        with self.assertRaises((ValueError,TypeError)): CameraConfig.from_dict(d)
    def test_zero_vector(self): self.invalid(lambda d:d["zones"][0].update(allowed_direction=[0,0]))
    def test_unknown_signal(self): self.invalid(lambda d:d["zones"][0].update(signal_id="missing"))
    def test_short_polygon(self): self.invalid(lambda d:d["zones"][0].update(polygon=[[0.1,0.1],[0.9,0.9]]))
    def test_pixel_coordinates(self): self.invalid(lambda d:d["signals"][0].update(roi=[0,0,100,100]))
    def test_nan(self): self.invalid(lambda d:d["zones"][0].update(allowed_direction=[math.nan,1]))
    def test_negative_duration(self): self.invalid(lambda d:d["wrong_way"].update(min_duration=-1))
    def test_negative_max_unknown_gap(self): self.invalid(lambda d:d["red_light"].update(max_unknown_gap=-0.1))
    def test_negative_line_margin(self): self.invalid(lambda d:d["red_light"].update(line_margin=-0.01))
    def test_invalid_signal_smoothing_window(self):
        for bad in (0, -1, 1.5, True):
            self.invalid(lambda d, v=bad: d.update(signal_smoothing_window=v))
    def test_duplicate_zone(self): self.invalid(lambda d:d["zones"].append(deepcopy(d["zones"][0])))
    def test_duplicate_signal(self): self.invalid(lambda d:d["signals"].append(deepcopy(d["signals"][0])))
    def test_invalid_confidence_threshold(self):
        for bad in (0, -0.1, 1.1, math.nan, True):
            self.invalid(lambda d, v=bad: d.update(confidence_threshold=v))
    def test_valid_confidence_threshold(self):
        self.assertIsNone(CameraConfig.from_dict(camera()).confidence_threshold)
        d = camera()
        d["confidence_threshold"] = 0.35
        self.assertAlmostEqual(CameraConfig.from_dict(d).confidence_threshold, 0.35)
    def test_tracker_type_validation_and_default(self):
        self.assertEqual(CameraConfig.from_dict(camera()).tracker_type, "bytetrack")
        d = camera()
        d["tracker_type"] = " OC-SORT ".replace("-", "")
        self.assertEqual(CameraConfig.from_dict(d).tracker_type, "ocsort")
        for bad in ("botsort", 123, "", None):
            self.invalid(lambda cfg, v=bad: cfg.update(tracker_type=v))


if __name__=="__main__": unittest.main()

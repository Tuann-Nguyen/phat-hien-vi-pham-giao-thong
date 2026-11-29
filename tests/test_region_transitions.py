"""Wrong-way evidence for one continuously observed car (synthetic source seconds)."""
import unittest

from traffic_violation.engine import CameraConfig, TrackObservation, ViolationEngine


def lane(name, left, right, dx):
    return {"id": name, "allowed_direction": [dx, 0],
            "polygon": [[left, 0], [right, 0], [right, 1], [left, 1]]}


def replay(samples, zones=None):
    if zones is None:
        zones = [lane("west", 0, .5, 1), lane("east", .5, 1, -1)]
    engine = ViolationEngine(CameraConfig.from_dict({
        "zones": zones, "wrong_way": {"min_duration": .5, "min_displacement": .10},
    }))
    events = []
    for t, x in samples:
        car = TrackObservation(7, (x - .01, .4, x + .01, .5), "car")
        events.extend(engine.update([car], t, {}))
    return events


class RegionTransitionTests(unittest.TestCase):
    def assert_alert(self, events, zone, time, duration, displacement):
        self.assertEqual([(e.kind, e.track_id, e.zone_id, e.timestamp) for e in events],
                         [("wrong_way", 7, zone, time)])
        self.assertAlmostEqual(events[0].details["duration"], duration)
        self.assertAlmostEqual(events[0].details["displacement"], displacement)

    def test_entry_step_cannot_supply_displacement(self):
        # At 1.25 s, time qualifies but only .02 of motion was observed in east.
        events = replay([(0, .20), (.25, .30), (.75, .62), (1.25, .64),
                         (1.5, .72), (1.75, .78)])
        self.assert_alert(events, "east", 1.5, .75, .10)

    def test_excursion_restarts_timer_on_reentry(self):
        # Both east visits cover enough distance. Only the second lasts .5 s.
        events = replay([(0, .54), (.25, .68), (.5, .44), (.75, .52),
                         (1, .64), (1.25, .70)])
        self.assert_alert(events, "east", 1.25, .5, .18)

    def test_shared_edge_is_a_valid_entry_baseline(self):
        # Reverse the trip: east permits decreasing x; west prohibits it.
        events = replay([(0, .72), (.25, .50), (.50, .45), (.75, .40)])
        self.assert_alert(events, "west", .75, .5, .10)

    def test_overlap_does_not_hide_or_restart_qualifying_motion(self):
        zones = [lane("west", 0, .65, 1), lane("east", .45, 1, -1)]
        for order in (zones, zones[::-1]):
            with self.subTest(first=order[0]["id"]):
                # East run starts in the overlap and finishes beyond west's edge.
                events = replay([(0, .35), (.25, .50), (.50, .60), (.75, .70)], order)
                self.assert_alert(events, "east", .75, .5, .20)

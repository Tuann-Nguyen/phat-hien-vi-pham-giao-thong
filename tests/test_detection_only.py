import unittest
from traffic_violation.engine import CameraConfig, TrackObservation, ViolationEngine


class DetectionOnlyTests(unittest.TestCase):
    def test_explicit_no_rules_roundtrip_and_no_events(self):
        config=CameraConfig.from_dict({'detection_only':True,'zones':[],'signals':[]})
        self.assertTrue(CameraConfig.from_dict(config.as_dict()).detection_only)
        engine=ViolationEngine(config)
        for i in range(20):
            self.assertEqual(engine.update([TrackObservation(1,(.1,.1,.2,.2),'car')],i*.1,{}),[])

    def test_empty_zones_still_invalid_in_default_mode(self):
        for cfg in [{'zones':[]},{'detection_only':'true','zones':[]},
                    {'detection_only':True,'zones':[],'signals':[{'id':'light','roi':[.1,.1,.2,.2]}]}]:
            with self.assertRaises(ValueError):CameraConfig.from_dict(cfg)

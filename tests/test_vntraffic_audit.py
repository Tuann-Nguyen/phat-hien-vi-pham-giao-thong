import json
from pathlib import Path
import tempfile
import unittest

from scripts.audit_vntraffic_labels import inspect_labels


class VnTrafficAuditTests(unittest.TestCase):
    def audit(self, tracks, mot):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            annotation, text = root / 'author.json', root / 'author.txt'
            annotation.write_text(json.dumps(tracks), encoding='utf-8')
            text.write_text(mot, encoding='utf-8')
            return inspect_labels(annotation, text, 100, 60, 10)

    def test_consistent_tracking_without_classes_cannot_be_training_ready(self):
        report = self.audit({'1': {'frames': ['img1/000000.jpg'], 'boxes': [[1, 2, 8, 9]]}},
                            '0,1,1,2,8,9,1,-1,-1,-1\n')
        self.assertEqual(report['issues'], {})
        self.assertEqual(report['json_only_records'], 0)
        self.assertEqual(report['mot_only_records'], 0)
        self.assertEqual(report['mot_column_8_values'], {'-1': 1})
        self.assertFalse(report['class_mapping_verified'])
        self.assertFalse(report['ready_for_training'])

    def test_mismatch_duplicates_and_bad_geometry_are_not_hidden(self):
        report = self.audit({'1': {'frames': ['000000.jpg', '000000.jpg', '000010.jpg'],
                                  'boxes': [[1, 2, 8, 9], [1, 2, 8, 9], [95, 2, 8, 9]]}},
                            '0,1,1,2,8,9,1,-1,-1,-1\n')
        self.assertEqual(report['json_only_records'], 2)
        self.assertEqual(report['duplicate_json_records'], 1)
        self.assertEqual(report['issues']['frame_outside_video'], 1)
        self.assertEqual(report['issues']['box_outside_video'], 1)

    def test_unaligned_and_nonfinite_labels_are_reported(self):
        report = self.audit({'1': {'frames': ['000000.jpg', '000001.jpg'],
                                  'boxes': [[1, 2, float('nan'), 9]]}},
                            '0,1,1,2,nan,9,1,-1,-1,-1\n')
        self.assertEqual(report['issues']['unaligned_frames_boxes'], 1)
        self.assertEqual(report['issues']['invalid_box'], 1)
        self.assertEqual(report['issues']['invalid_mot_row'], 1)

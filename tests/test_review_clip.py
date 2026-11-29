from pathlib import Path
import tempfile
import unittest

import cv2
import numpy as np

from scripts.prepare_review_clip import prepare


class ReviewClipTests(unittest.TestCase):
    def test_trim_preserves_recording_mapping_and_never_approves_events(self):
        with tempfile.TemporaryDirectory(prefix='review-clip-') as folder:
            root = Path(folder)
            source = root / 'nguồn.mp4'
            writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*'mp4v'), 10, (64, 48))
            self.assertTrue(writer.isOpened())
            for value in range(30):
                writer.write(np.full((48, 64, 3), value * 7, dtype=np.uint8))
            writer.release()
            output = root / 'đoạn rà soát'
            record = prepare(source, output, 1, 2, 'https://example.com/source', 'session-1')
            self.assertEqual(record['decoded_output_frames'], 10)
            self.assertEqual(record['recording_start_seconds'], 1)
            self.assertEqual(record['source_start_frame'], 10)
            self.assertFalse(record['ready_for_training'])
            self.assertIsNone(record['youtube_player_offset_seconds'])
            cap = cv2.VideoCapture(str(output / 'review.mp4'))
            try:
                ok, first = cap.read()
                self.assertTrue(ok)
                self.assertAlmostEqual(float(first.mean()), 70, delta=8)
            finally:
                cap.release()
            with self.assertRaises(FileExistsError):
                prepare(source, output, 1, 2, 'https://example.com/source', 'session-1')
            for start, end in ((-1, 1), (2, 1), (0, 4), (float('nan'), 2)):
                with self.assertRaises(ValueError):
                    prepare(source, root / 'invalid', start, end, 'https://example.com/source', 'session-1')
            self.assertFalse((root / 'invalid').exists())

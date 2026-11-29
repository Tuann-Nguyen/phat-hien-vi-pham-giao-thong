import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import cv2
import numpy as np

from scripts.screen_videos import build_packet


class VideoScreeningTests(unittest.TestCase):
    def test_packet_decodes_unicode_source_without_approving_events(self):
        with tempfile.TemporaryDirectory(prefix='video-review-') as folder:
            root = Path(folder)
            video = root / 'nguồn thử.mp4'
            writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'mp4v'), 10, (64, 48))
            self.assertTrue(writer.isOpened())
            for i in range(20):
                writer.write(np.full((48, 64, 3), i * 10, dtype=np.uint8))
            writer.release()
            row = dict(file_path=video.name, source_group='session-1',
                       sha256=hashlib.sha256(video.read_bytes()).hexdigest(),
                       source_url='https://example.com/source', license='test fixture')
            inventory = root / 'inventory.csv'
            with inventory.open('w', encoding='utf-8', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=list(row))
                writer.writeheader()
                writer.writerow(row)
            output = root / 'packet'
            summary = build_packet(inventory, root, output)
            self.assertEqual(summary['decoded_count_matches'], 1)
            self.assertFalse(summary['ready_for_training'])
            report = json.loads((output / 'technical-report.json').read_text(encoding='utf-8'))
            self.assertEqual(report['videos'][0]['decoded_frames'], 20)
            self.assertIsNotNone(cv2.imdecode(np.frombuffer((output / '001.jpg').read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR))
            with (output / 'review.csv').open(encoding='utf-8-sig', newline='') as file:
                self.assertEqual(next(csv.DictReader(file))['decision'], '')
            with self.assertRaises(FileExistsError):
                build_packet(inventory, root, output)
            row['sha256'] = '0' * 64
            with inventory.open('w', encoding='utf-8', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=list(row))
                writer.writeheader()
                writer.writerow(row)
            failed = build_packet(inventory, root, root / 'changed-source')
            self.assertEqual(failed['technical_failures'], 1)
            self.assertEqual(failed['event_approved_videos'], 0)

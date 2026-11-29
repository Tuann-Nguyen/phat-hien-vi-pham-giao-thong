"""Offline acquisition boundaries: no real network or application storage."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from scripts.acquire_trafficcam_full import (
    URL, NETWORK_CAP, checkpoint, download, safe_member, save_original, validate_transfer,
)


class Response(io.BytesIO):
    status = 206

    def __init__(self, body, start=0, total=None, modified='Mon, 27 Nov 2023 10:11:44 GMT'):
        super().__init__(body)
        total = total or start + len(body)
        self.headers = {'Content-Length': str(len(body)),
                        'Content-Range': f'bytes {start}-{total - 1}/{total}',
                        'Last-Modified': modified, 'Accept-Ranges': 'bytes'}


class TrafficcamFullTests(unittest.TestCase):
    def test_resume_exact_range_preserves_prefix_and_budget(self):
        body = b'PK-test-archive'
        identity = validate_transfer(Response(body), 0)
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / 'Fully_annotate.zip.part').write_bytes(body[:3])
            checkpoint(folder / 'download.json', {
                'source_url': URL, 'identity': identity, 'network_bytes': 3,
                'downloaded_bytes': 3, 'prefix_sha256': hashlib.sha256(body[:3]).hexdigest(),
                'requests': [], 'status': 'partial'})
            class Opener:
                def open(self, request, timeout):
                    self.request = request
                    return Response(body[3:], 3, len(body))
            opener = Opener()
            path, state = download(folder, opener)
            self.assertEqual(opener.request.get_header('Range'), 'bytes=3-')
            self.assertEqual(path.read_bytes(), body)
            self.assertEqual(state['network_bytes'], len(body))
            self.assertEqual(state['prefix_sha256'], hashlib.sha256(body).hexdigest())
            download(folder, object())  # Completed archive requires no network.

    def test_changed_validator_and_ignored_range_are_rejected(self):
        identity = validate_transfer(Response(b'abc'), 0)
        with self.assertRaisesRegex(ValueError, 'identity changed'):
            validate_transfer(Response(b'bc', 1, 3, 'different'), 1, identity)
        response = Response(b'abc')
        response.status = 200
        with self.assertRaisesRegex(ValueError, 'ignored resume'):
            validate_transfer(response, 1, identity)

    def test_budget_rejects_before_body_and_preserves_original(self):
        class Opener:
            def open(self, request, timeout):
                return Response(b'abc')
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            with self.assertRaisesRegex(ValueError, 'budget'):
                download(folder, Opener(), budget=2)
            self.assertFalse((folder / 'Fully_annotate.zip.part').exists())
            self.assertEqual(json.loads((folder / 'download.json').read_text())['network_bytes'], 0)
            with self.assertRaises(ValueError):
                download(folder, Opener(), budget=NETWORK_CAP + 1)
            save_original(folder, 'Fully_annotate/A/frame0.jpg', b'original')
            with self.assertRaisesRegex(ValueError, 'overwrite'):
                save_original(folder, 'Fully_annotate/A/frame0.jpg', b'changed')
            for name in ('../escape.jpg', '/absolute.jpg', 'A\\escape.jpg', 'C:/escape.jpg', 'A./x'):
                with self.assertRaises(ValueError):
                    safe_member(name)


if __name__ == '__main__':
    unittest.main()

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts.acquire_trafficcam_firstframes import (
    ChunkedRemoteZip, DurableClient, fetch_member, plan_pairs)


class RangeClient:
    def __init__(self, body):
        self.body, self.calls = body, []

    def get(self, url, cap, byte_range):
        self.calls.append((cap, byte_range))
        if byte_range.startswith('-'):
            start, end = max(0, len(self.body) - int(byte_range[1:])), len(self.body) - 1
        else:
            start, end = map(int, byte_range.split('-'))
        raw = self.body[start:end + 1]
        return raw, {'Content-Range': f'bytes {start}-{end}/{len(self.body)}'}


class FirstFrameTests(unittest.TestCase):
    def test_only_explicit_labelled_frame_zero_pairs(self):
        names = ['FirstFrame_annotate-1/ND_1/frame0.json',
                 'FirstFrame_annotate-1/ND_1/frame0.jpg',
                 'FirstFrame_annotate-1/ND_1/frame2.jpg',
                 'FirstFrame_annotate-1/ND_2/frame0.jpg',
                 '__MACOSX/ND_3/frame0.json', '__MACOSX/ND_3/frame0.jpg']
        pairs = plan_pairs([zipfile.ZipInfo(n) for n in names], 1)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]['jpg_path'], 'FirstFrame_annotate/ND_1/frame0.jpg')
        self.assertEqual(pairs[0]['partition'], 1)
        self.assertEqual(pairs[0]['prefix'], 'ND')

    def test_duplicate_member_names_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            plan_pairs([zipfile.ZipInfo('same'), zipfile.ZipInfo('same')], 1)

    def test_fetch_crc_local_name_and_exact_ranges(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('FirstFrame_annotate/a/frame0.json', b'{"shapes":[]}')
        body = buffer.getvalue()
        with zipfile.ZipFile(io.BytesIO(body)) as archive:
            info = archive.infolist()[0]
        client = RangeClient(body)
        self.assertEqual(fetch_member(client, 'url', len(body), info), b'{"shapes":[]}')
        self.assertEqual(len(client.calls), 2)
        info.CRC ^= 1
        with self.assertRaisesRegex(ValueError, 'CRC'):
            fetch_member(client, 'url', len(body), info)

    def test_large_central_directory_read_is_chunked(self):
        body = b'x' * 4_100_000
        client = RangeClient(body)
        remote = ChunkedRemoteZip(client, 'url')
        self.assertEqual(remote.read(len(body)), body)
        self.assertTrue(all(cap <= 4_000_000 for cap, _ in client.calls))

    def test_durable_cap_accounts_prior_usage_and_releases_unused_reservation(self):
        class FakeBounded:
            def __init__(self, **kwargs):
                self.used, self.requests = 0, []

            def get(self, *args):
                self.used = 3
                return b'abc', {}

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with patch('scripts.acquire_trafficcam_firstframes.BoundedClient', FakeBounded):
                client = DurableClient(folder, 10)
                client.get('url', 8, '0-7')
            self.assertEqual(client.state['accounted_body_bytes'], 3)
            resumed = DurableClient(folder, 10)
            with self.assertRaisesRegex(ValueError, 'cap'):
                resumed.get('url', 8, '0-7')
            with self.assertRaisesRegex(ValueError, 'ranges'):
                resumed.get('url', 1)
            self.assertEqual(json.loads((folder / 'network.json').read_text())['accounted_body_bytes'], 3)


if __name__ == '__main__':
    unittest.main()

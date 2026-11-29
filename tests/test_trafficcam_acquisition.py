"""No-network checks of the bounded review downloader's failure boundaries."""
import io
import base64
from collections import Counter
import hashlib
import http.client
import json
from pathlib import Path
import tempfile
import urllib.error
import unittest
from unittest.mock import patch
import zipfile
from email.message import Message

from scripts.acquire_trafficcam_review import (
    BoundedClient, RemoteZip, content_range, select_video_samples, acquire_multivideo,
    member_bytes,
)


class Response(io.BytesIO):
    status = 200

    def __init__(self, body, headers):
        super().__init__(body)
        self.headers = Message()
        for key, value in headers.items():
            self.headers[key] = value
        self.read_calls = 0

    def read(self, size=-1):
        self.read_calls += 1
        return super().read(size)


class Opener:
    def __init__(self, response):
        self.response = response
        self.calls = 0

    def open(self, request, timeout):
        self.calls += 1
        return self.response


class TrafficcamAcquisitionTests(unittest.TestCase):
    def test_checkpoint_retries_transient_windows_replace_lock(self):
        import os
        replace = os.replace
        calls = []
        def locked_once(source, target):
            calls.append(str(target))
            if len(calls) == 1:
                raise PermissionError('temporary Windows reader lock')
            return replace(source, target)
        with tempfile.TemporaryDirectory() as temporary:
            with patch('scripts.acquire_trafficcam_review.os.replace', side_effect=locked_once), \
                    patch('scripts.acquire_trafficcam_review.time.sleep') as sleep:
                report = acquire_multivideo(Path(temporary) / 'locked', client=self.make_review_client())
            self.assertEqual(report['status'], 'complete')
            sleep.assert_called_once_with(0.1)

    def test_recovery_reuses_saved_json_preserves_requests_and_only_fetches_missing(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'recover'
            def interrupt(archive, info, cap):
                if info.filename == 'Fully_annotate/B/frame0.jpg':
                    raise OSError('interrupted')
                return member_bytes(archive, info, cap)
            with patch('scripts.acquire_trafficcam_review.member_bytes', side_effect=interrupt):
                prior = acquire_multivideo(folder, client=self.make_review_client())
            old_requests = json.loads(json.dumps(prior['requests']))
            originals = {p: p.read_bytes() for p in (folder / 'Fully_annotate').rglob('*') if p.is_file()}
            calls = []
            def fetch(archive, info, cap):
                calls.append(info.filename)
                return member_bytes(archive, info, cap)
            with patch('scripts.acquire_trafficcam_review.member_bytes', side_effect=fetch):
                report = acquire_multivideo(folder, client=self.make_review_client(), resume=True)
            self.assertEqual(calls, ['Fully_annotate/B/frame0.jpg'])
            self.assertEqual(report['status'], 'complete')
            self.assertEqual(report['completed_pairs'], 2)
            self.assertEqual(report['requests'][:len(old_requests)], old_requests)
            self.assertGreater(report['new_response_body_bytes'], prior['new_response_body_bytes'])
            self.assertEqual(report['new_response_body_bytes'], sum(r['body_bytes'] for r in report['requests']))
            self.assertTrue(all(p.read_bytes() == body for p, body in originals.items()))
            offline = self.make_review_client()
            again = acquire_multivideo(folder, client=offline, resume=True)
            self.assertEqual(offline.opener.calls, 0)
            self.assertEqual(again['completed_pairs'], 2)

    def test_recovery_rejects_corrupt_original_before_network(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'corrupt'
            acquire_multivideo(folder, client=self.make_review_client())
            (folder / 'Fully_annotate/A/frame0.jpg').write_bytes(b'corrupt')
            client = self.make_review_client()
            with self.assertRaisesRegex(ValueError, 'verification'):
                acquire_multivideo(folder, client=client, resume=True)
            self.assertEqual(client.opener.calls, 0)

    def test_even_spacing_covers_whole_directory_deterministically(self):
        infos = [zipfile.ZipInfo(f'Fully_annotate/{city}_{video:02d}/frame{frame}{suffix}')
                 for city in ('BLR', 'DEL', 'HYD') for video in range(20)
                 for frame in range(100) for suffix in ('.jpg', '.json')]
        selected = select_video_samples(infos, 10, 30, evenly_spaced=True)
        self.assertEqual(len(selected), 30)
        self.assertEqual(selected, select_video_samples(list(reversed(infos)), 10, 30, evenly_spaced=True))
        for names in selected.values():
            self.assertEqual([Path(n).stem for n in names], [f'frame{i}' for i in range(0, 100, 11)])
        self.assertEqual(Counter(v.split('_')[0] for v in selected), {'BLR': 10, 'DEL': 10, 'HYD': 10})

    def test_expanded_budget_requires_explicit_cap(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'expanded'
            with self.assertRaises(ValueError):
                acquire_multivideo(folder, budget=400_000_000)
            self.assertFalse(folder.exists())
            report = acquire_multivideo(folder, budget=400_000_000, allowed_budget=500_000_000,
                                       client=self.make_review_client())
            self.assertEqual(report['status'], 'complete')
            self.assertEqual(report['duplicate_review']['unique_jpg_hashes_this_run'], 1)
            self.assertEqual(report['duplicate_review']['new_unique_jpg_hashes_vs_prior_raw'], 1)

    def test_transport_retries_backoff_counts_bodies_and_stops(self):
        class TransientOpener:
            calls = 0
            def open(self, request, timeout):
                self.calls += 1
                if self.calls < 3:
                    raise urllib.error.URLError('temporary reset')
                return Response(b'ok', {'Content-Length': '2'})
        opener = TransientOpener()
        client = BoundedClient(limit=100, prior=0, opener=opener, retries=2)
        with patch('scripts.acquire_trafficcam_review.time.sleep') as sleep:
            self.assertEqual(client.get('https://example.org', 2)[0], b'ok')
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [2, 4])
        self.assertEqual(len(client.requests), 3)
        self.assertEqual(sum('error' in r for r in client.requests), 2)
        self.assertEqual(client.used, 2)

    def test_selection_is_grouped_numeric_and_prefers_frame_zero(self):
        names = ['Fully_annotate/B/frame10.json', 'Fully_annotate/B/frame2.json',
                 'Fully_annotate/A/frame2.json', 'Fully_annotate/A/frame0.json',
                 'Fully_annotate/A/frame4.json', 'First_frame/C/frame0.json']
        infos = [zipfile.ZipInfo(n) for n in names + [n[:-5] + '.jpg' for n in names]]
        infos.append(zipfile.ZipInfo('Fully_annotate/A/frame1.json'))  # No paired JPG.
        selected = select_video_samples(infos, 2)
        self.assertEqual(list(selected), ['A', 'B'])
        self.assertEqual(selected['A'], ['Fully_annotate/A/frame0.json', 'Fully_annotate/A/frame2.json'])
        self.assertEqual(selected['B'], ['Fully_annotate/B/frame2.json', 'Fully_annotate/B/frame10.json'])
        with self.assertRaises(ValueError):
            select_video_samples(infos, 0)

    def make_review_client(self, limit=200000, videos=('A', 'B')):
        from PIL import Image
        jpg = io.BytesIO()
        Image.new('RGB', (80, 40), 'red').save(jpg, format='JPEG')
        annotation = json.dumps({'imageWidth': 80, 'imageHeight': 40,
                                 'imageData': base64.b64encode(jpg.getvalue()).decode(),
                                 'shapes': [{'label': 'LMV', 'shape_type': 'polygon',
                                             'points': [[1, 1], [20, 1], [20, 20]]}]}).encode()
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as archive:
            for video in videos:
                archive.writestr(f'Fully_annotate/{video}/frame0.json', annotation)
                archive.writestr(f'Fully_annotate/{video}/frame0.jpg', jpg.getvalue())
            archive.writestr('unselected.bin', b'x' * 100000)
        content = buffer.getvalue()

        class RangeOpener:
            calls = 0

            def open(self, request, timeout):
                self.calls += 1
                value = request.get_header('Range')[6:]
                if value.startswith('-'):
                    start, end = max(0, len(content) - int(value[1:])), len(content) - 1
                else:
                    start, end = map(int, value.split('-'))
                body = content[start:end + 1]
                response = Response(body, {'Content-Length': str(len(body)),
                                           'Content-Range': f'bytes {start}-{end}/{len(content)}'})
                response.status = 206
                return response
        return BoundedClient(limit=limit, prior=0, opener=RangeOpener())

    def test_diverse_selection_round_robins_and_spreads_after_exclusion(self):
        names = [f'Fully_annotate/{city}_{i:02d}/frame0{suffix}'
                 for city in ('BLR', 'DEL', 'HYD') for i in range(10)
                 for suffix in ('.json', '.jpg')]
        infos = [zipfile.ZipInfo(n) for n in names]
        selected = select_video_samples(infos, max_videos=6, excluded={'BLR_00'})
        self.assertEqual(list(selected), ['BLR_01', 'DEL_00', 'HYD_00',
                                          'BLR_09', 'DEL_09', 'HYD_09'])
        single_round = select_video_samples(infos, max_videos=3)
        self.assertEqual(list(single_round), ['BLR_05', 'DEL_05', 'HYD_05'])
        self.assertEqual(len(select_video_samples(infos, max_videos=100)), 30)
        with self.assertRaises(ValueError):
            select_video_samples(infos, max_videos=0)

    def test_restart_excludes_completed_ids_but_retries_failed_ids(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prior = root / 'prior.json'
            prior.write_text(json.dumps({'samples': [{'video_id': 'A'}],
                                         'failures': [{'video_id': 'B'}]}), encoding='utf-8')
            report = acquire_multivideo(root / 'restart', client=self.make_review_client(),
                                       max_videos=1, exclude_acquisition=prior)
            self.assertEqual(list(report['selection']), ['B'])
            self.assertEqual([s['video_id'] for s in report['samples']], ['B'])
            self.assertEqual([p['status'] for p in report['pair_plan']], ['completed'])
            self.assertFalse((root / 'restart/Fully_annotate/A').exists())

    def test_blocked_endpoint_persists_cached_plan_without_claiming_downloads(self):
        class BlockedOpener:
            def open(self, request, timeout):
                self.timeout = timeout
                raise urllib.error.URLError('network unreachable')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prior = root / 'prior.json'
            prior.write_text(json.dumps({'samples': [{'video_id': 'A'}]}), encoding='utf-8')
            (root / 'fully-member-listing.json').write_text(json.dumps([
                {'name': f'Fully_annotate/{v}/frame0{s}'}
                for v in ('A', 'B') for s in ('.json', '.jpg')]), encoding='utf-8')
            opener = BlockedOpener()
            client = BoundedClient(limit=200000, prior=0, opener=opener, timeout=20)
            folder = root / 'blocked'
            report = acquire_multivideo(folder, client=client, exclude_acquisition=prior)
            persisted = json.loads((folder / 'acquisition.json').read_text(encoding='utf-8'))
            self.assertEqual(persisted['pair_plan'], [
                {'video_id': 'B', 'member': 'Fully_annotate/B/frame0.json', 'status': 'planned'}])
            self.assertEqual(report['completed_pairs'], 0)
            self.assertEqual(report['new_response_body_bytes'], 0)
            self.assertEqual(len(report['requests']), 1)
            self.assertEqual(opener.timeout, 20)
            self.assertIn('network unreachable', report['blocker'])

    def test_two_consecutive_transport_failures_stop_before_third_pair(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'stopped'
            calls = []
            def fail(archive, info, cap):
                calls.append(info.filename)
                raise urllib.error.URLError('connection reset')
            with patch('scripts.acquire_trafficcam_review.member_bytes', side_effect=fail):
                report = acquire_multivideo(folder, client=self.make_review_client(videos=('A', 'B', 'C')))
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(report['failures']), 2)
            self.assertEqual(report['stop_reason'], 'two consecutive transport failures')
            self.assertEqual(report['pair_plan'][-1]['status'], 'planned')

    def test_acquisition_preserves_paths_decodes_embedded_and_verifies_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'new'
            report = acquire_multivideo(folder, client=self.make_review_client())
            self.assertEqual(report['status'], 'complete')
            self.assertEqual(report['completed_video_directories'], 2)
            self.assertTrue(report['hash_verification'])
            self.assertEqual(report['new_response_body_bytes'], sum(r['body_bytes'] for r in report['requests']))
            self.assertEqual(len(report['contact_sheets']), 1)
            for sample in report['samples']:
                self.assertTrue(sample['review']['embedded_image']['same_bytes_as_jpg'])
                self.assertEqual(sample['review']['LMV_mapping'], 'unapproved')
                self.assertEqual(sample['review']['geometry_issues'], [])
            original = folder / 'Fully_annotate/A/frame0.jpg'
            digest = hashlib.sha256(original.read_bytes()).hexdigest()
            with self.assertRaises(FileExistsError):
                acquire_multivideo(folder, client=self.make_review_client())
            self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(), digest)

    def test_member_failure_keeps_success_and_persists_partial_manifest(self):
        def fail_one(archive, info, cap):
            if info.filename == 'Fully_annotate/B/frame0.jpg':
                raise OSError('simulated interrupted transfer')
            return member_bytes(archive, info, cap)
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'partial'
            with patch('scripts.acquire_trafficcam_review.member_bytes', side_effect=fail_one):
                report = acquire_multivideo(folder, client=self.make_review_client())
            persisted = json.loads((folder / 'acquisition.json').read_text(encoding='utf-8'))
            self.assertEqual(persisted['status'], 'partial')
            self.assertEqual(persisted['completed_pairs'], 1)
            self.assertEqual(len(report['failures']), 1)
            self.assertTrue((folder / 'Fully_annotate/B/frame0.json').is_file())
            self.assertTrue((folder / report['contact_sheets'][0]).is_file())

    def test_new_run_budget_failure_is_persisted_without_historical_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'bounded'
            client = self.make_review_client(limit=100)
            report = acquire_multivideo(folder, budget=100, client=client)
            self.assertEqual(report['status'], 'failed')
            self.assertEqual(report['new_response_body_bytes'], 0)
            self.assertEqual(report['prior_probe_body_bytes'], 0)
            self.assertEqual(client.opener.calls, 0)
            self.assertTrue((folder / 'acquisition.json').is_file())

    def test_interrupted_response_counts_delivered_partial_bytes(self):
        class InterruptedResponse(Response):
            def read(self, size=-1):
                raise http.client.IncompleteRead(b'abc', 7)
        response = InterruptedResponse(b'', {'Content-Length': '10'})
        client = BoundedClient(limit=10, prior=0, opener=Opener(response))
        with self.assertRaises(http.client.IncompleteRead):
            client.get('https://example.org/archive', 10)
        self.assertEqual(client.used, 3)
        self.assertEqual(client.requests[0]['body_bytes'], 3)
        self.assertTrue(response.closed)

    def test_zip_extracts_one_member_without_downloading_large_other_member(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', compression=zipfile.ZIP_STORED) as archive:
            archive.writestr('sample.json', b'{"shapes": []}')
            archive.writestr('unselected.bin', b'x' * 200000)
        content = buffer.getvalue()

        class RangeClient:
            used = 0

            def get(self, url, cap, byte_range):
                if byte_range.startswith('-'):
                    start, end = max(0, len(content) - int(byte_range[1:])), len(content) - 1
                else:
                    start, end = map(int, byte_range.split('-'))
                body = content[start:end + 1]
                self.used += len(body)
                if len(body) > cap:
                    raise AssertionError('Exceeded requested range cap')
                return body, {'Content-Range': f'bytes {start}-{end}/{len(content)}'}

        client = RangeClient()
        with zipfile.ZipFile(RemoteZip(client, 'https://example.org/archive')) as archive:
            self.assertEqual(archive.read('sample.json'), b'{"shapes": []}')
        self.assertLess(client.used, 70000)

    def test_oversized_declared_archive_is_closed_without_body_read(self):
        response = Response(b'not downloaded', {'Content-Length': '1900000000'})
        client = BoundedClient(limit=100, prior=0, opener=Opener(response))
        with self.assertRaisesRegex(ValueError, 'body not read'):
            client.get('https://example.org/archive', 100, '0-99')
        self.assertEqual(response.read_calls, 0)
        self.assertTrue(response.closed)
        self.assertEqual(client.used, 0)

    def test_aggregate_budget_blocks_request_before_open(self):
        opener = Opener(Response(b'', {}))
        client = BoundedClient(limit=100, prior=90, opener=opener)
        with self.assertRaisesRegex(ValueError, 'aggregate'):
            client.get('https://example.org/archive', 11)
        self.assertEqual(opener.calls, 0)

    def test_unknown_length_is_read_only_up_to_cap_and_counted(self):
        client = BoundedClient(limit=10, prior=0, opener=Opener(Response(b'0123456789extra', {})))
        with self.assertRaisesRegex(ValueError, 'cap'):
            client.get('https://example.org/archive', 10)
        self.assertEqual(client.used, 10)
        self.assertEqual(client.requests[0]['body_bytes'], 10)

    def test_full_html_response_cannot_be_treated_as_range_zip(self):
        client = BoundedClient(limit=100000, prior=0,
                               opener=Opener(Response(b'login', {'Content-Length': '5'})))
        with self.assertRaisesRegex(ValueError, 'Content-Range'):
            RemoteZip(client, 'https://example.org/archive')

    def test_wrong_suffix_range_is_rejected(self):
        response = Response(b'abc', {'Content-Length': '3', 'Content-Range': 'bytes 0-2/100'})
        client = BoundedClient(limit=100000, prior=0, opener=Opener(response))
        with self.assertRaisesRegex(ValueError, 'suffix'):
            RemoteZip(client, 'https://example.org/archive')

    def test_unknown_archive_total_is_rejected(self):
        with self.assertRaises(ValueError):
            content_range({'Content-Range': 'bytes 0-10/*'})


if __name__ == '__main__':
    unittest.main()

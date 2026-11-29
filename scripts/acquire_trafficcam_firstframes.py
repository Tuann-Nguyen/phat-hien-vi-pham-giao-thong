"""Range-only, resumable acquisition of author-labelled TrafficCAM first frames."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import struct
import threading
import zipfile
import zlib

from scripts.acquire_trafficcam_review import BoundedClient, RemoteZip, content_range, make_contact_sheets, review_pair
from scripts.acquire_trafficcam_full import checkpoint, save_original, sha256_file, validate_pair

IDS = ['1lYz_aBX-4Ygj-tbUkHvsaPB3vxOIvGBA', '1TmN07tdC5NYpcIPI5tmhOrU1XfK7Yu6V',
       '1cKOpDQ-NvqTxIETXYcDOv_Ojc3UZm2Qq']
DEFAULT_CAP = 2_000_000_000
MAX_CAP = 2_500_000_000


class DurableClient:
    """Reserve each body before I/O; unreconciled reservations survive crashes."""
    def __init__(self, folder, limit):
        self.folder, self.limit, self.lock = folder, limit, threading.Lock()
        path = folder / 'network.json'
        self.state = json.loads(path.read_text()) if path.exists() else {'accounted_body_bytes': 0, 'requests': 0}
        if self.state['accounted_body_bytes'] > limit:
            raise ValueError('Historical usage exceeds cumulative cap')

    def get(self, url, cap, byte_range=None):
        if byte_range is None:
            raise ValueError('Only HTTP ranges permitted')
        with self.lock:
            if self.state['accounted_body_bytes'] + cap > self.limit:
                raise ValueError('Cumulative body cap reached')
            self.state['accounted_body_bytes'] += cap
            self.state['requests'] += 1
            number = self.state['requests']
            checkpoint(self.folder / 'network.json', self.state)
        client = BoundedClient(limit=cap, prior=0, timeout=30, retries=0)
        try:
            return client.get(url, cap, byte_range)
        finally:
            with self.lock:
                self.state['accounted_body_bytes'] -= cap - client.used
                with (self.folder / 'requests.jsonl').open('a', encoding='utf-8') as stream:
                    stream.write(json.dumps({'number': number, 'requests': client.requests}) + '\n')
                    stream.flush()
                checkpoint(self.folder / 'network.json', self.state)


class ChunkedRemoteZip(RemoteZip):
    def read(self, size=-1):
        size = self.size - self.position if size < 0 else min(size, self.size - self.position)
        parts = []
        while size > 0:
            block = super().read(min(size, 4_000_000))
            if not block:
                raise ValueError('Truncated range')
            parts.append(block)
            size -= len(block)
        return b''.join(parts)


def plan_pairs(infos, partition):
    names = {i.filename: i for i in infos}
    if len(names) != len(infos):
        raise ValueError('Duplicate ZIP names')
    pairs = []
    for name in sorted(names):
        path = PurePosixPath(name)
        if (len(path.parts) != 3 or path.parts[0] not in ('FirstFrame_annotate', f'FirstFrame_annotate-{partition}')
                or path.name != 'frame0.json'):
            continue
        jpg = str(path.with_suffix('.jpg'))
        if jpg not in names:
            continue
        group = path.parent.name
        if ':' in group or '\\' in group or group in ('.', '..') or group.endswith((' ', '.')):
            raise ValueError('Unsafe source group')
        pairs.append({'partition': partition, 'source_group': group, 'prefix': group.split('_')[0],
                      'json_member': name, 'jpg_member': jpg,
                      'json_path': f'FirstFrame_annotate/{group}/frame0.json',
                      'jpg_path': f'FirstFrame_annotate/{group}/frame0.jpg'})
    return pairs


def fetch_member(client, url, size, info):
    if info.file_size > 20_000_000 or info.compress_size > 8_000_000 or info.flag_bits & 1:
        raise ValueError('Oversized or encrypted member')
    def exact(start, amount):
        body, headers = client.get(url, amount, f'{start}-{start + amount - 1}')
        if content_range(headers) != (start, start + amount - 1, size) or len(body) != amount:
            raise ValueError('Incorrect HTTP range')
        return body
    header = exact(info.header_offset, 30)
    fields = struct.unpack('<4s5H3I2H', header)
    if fields[0] != b'PK\x03\x04' or fields[3] != info.compress_type:
        raise ValueError('Invalid local ZIP header')
    length, extra = fields[-2:]
    body = exact(info.header_offset + 30, length + extra + info.compress_size)
    encoding = 'utf-8' if fields[2] & 0x800 else 'cp437'
    if body[:length].decode(encoding) != info.filename:
        raise ValueError('Central/local member name mismatch')
    compressed = body[length + extra:]
    if info.compress_type == zipfile.ZIP_STORED:
        raw = compressed
    elif info.compress_type == zipfile.ZIP_DEFLATED:
        decoder = zlib.decompressobj(-15)
        raw = decoder.decompress(compressed, info.file_size + 1)
        if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
            raise ValueError('Invalid deflate stream')
    else:
        raise ValueError('Unsupported ZIP compression')
    if len(raw) != info.file_size or zlib.crc32(raw) != info.CRC:
        raise ValueError('Member size/CRC mismatch')
    return raw


def acquire(folder, budget=DEFAULT_CAP, workers=8, inspect_only=False):
    if not 0 < budget <= MAX_CAP or not 1 <= workers <= 12:
        raise ValueError('Invalid budget/workers')
    if not folder.parent.is_dir():
        raise ValueError('Output parent must exist')
    folder.mkdir(exist_ok=True)
    (folder / 'pairs').mkdir(exist_ok=True)
    client = DurableClient(folder, budget)
    prior_report = folder / 'acquisition.json'
    if prior_report.exists():
        save_original(folder, f'run-history/before-request-{client.state["requests"]}.json', prior_report.read_bytes())
    report = {'attribution': 'TrafficCAM / Math-ML-X; original author annotations',
              'license': 'unknown; public accessibility is not a license',
              'purpose': 'Internal academic source review', 'ready_for_training': False,
              'temporal_events_verified': False, 'archives': [], 'status': 'inspecting',
              'body_cap': budget, 'failures': []}
    archive_data, plan = {}, []
    # Inspect EVERY archive before any image/annotation transfer.
    try:
        for partition, drive_id in enumerate(IDS, 1):
            url = f'https://drive.usercontent.google.com/download?id={drive_id}&export=download&confirm=t'
            remote = ChunkedRemoteZip(client, url)
            with zipfile.ZipFile(remote) as archive:
                infos = archive.infolist()
            listing = [{'name': i.filename, 'bytes': i.file_size, 'compressed_bytes': i.compress_size,
                        'crc32': i.CRC, 'header_offset': i.header_offset} for i in infos]
            save_original(folder, f'partition-{partition}-listing.json', json.dumps(listing, indent=2).encode())
            pairs = plan_pairs(infos, partition)
            plan.extend(pairs)
            archive_data[partition] = (url, remote.size, {i.filename: i for i in infos})
            report['archives'].append({'partition': partition, 'url': url, 'archive_bytes': remote.size,
                                       'members': len(infos), 'paired_frame0': len(pairs),
                                       'selected_compressed_bytes': sum(archive_data[partition][2][p[k]].compress_size
                                           for p in pairs for k in ('jpg_member', 'json_member')),
                                       'prefix_counts': dict(Counter(p['prefix'] for p in pairs))})
            checkpoint(folder / 'acquisition.json', report)
            print(json.dumps(report['archives'][-1]), flush=True)
        if len({p['source_group'] for p in plan}) != len(plan):
            raise ValueError('Source-group collision across partitions; originals retained')
        save_original(folder, 'pair-plan.json', json.dumps(plan, indent=2).encode())
        report['planned_pairs'] = len(plan)
        if inspect_only:
            report['status'] = 'listed'
            return report
        stop = threading.Event()
        failure_lock = threading.Lock()
        consecutive = [0]

        def process(pair):
            if stop.is_set():
                return
            manifest = folder / 'pairs' / (pair['source_group'] + '.json')
            if manifest.exists():
                old = json.loads(manifest.read_text())
                for kind in ('jpg', 'json'):
                    if sha256_file(folder / old[kind + '_path']) != old[kind + '_sha256']:
                        raise ValueError('Retained original hash mismatch')
                return old
            try:
                url, size, infos = archive_data[pair['partition']]
                bodies = {}
                for kind in ('json', 'jpg'):
                    name = pair[kind + '_member']
                    local = folder / pair[kind + '_path']
                    raw = local.read_bytes() if local.exists() else fetch_member(client, url, size, infos[name])
                    if len(raw) != infos[name].file_size or zlib.crc32(raw) != infos[name].CRC:
                        raise ValueError('Existing original CRC/size mismatch')
                    save_original(folder, pair[kind + '_path'], raw)
                    bodies[kind] = raw
                schema = validate_pair(bodies['jpg'], bodies['json'])
                review = review_pair(bodies['jpg'], bodies['json'])
                data = json.loads(bodies['json'])
                schema['finite_points'] = all(math.isfinite(v) for s in data['shapes'] for p in s['points'] for v in p)
                result = dict(pair, video_id=pair['source_group'], schema=schema, review=review,
                              qa_status='pending_visual_and_class_mapping')
                for kind, raw in bodies.items():
                    result[kind + '_sha256'] = hashlib.sha256(raw).hexdigest()
                    result[kind + '_bytes'] = len(raw)
                checkpoint(manifest, result)
                with failure_lock:
                    consecutive[0] = 0
                return result
            except Exception as exc:
                with failure_lock:
                    consecutive[0] += 1
                    report['failures'].append(dict(pair, error=type(exc).__name__ + ': ' + str(exc)))
                    if consecutive[0] >= 2 or 'cap reached' in str(exc):
                        stop.set()
                return None

        report['status'] = 'acquiring'
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [executor.submit(process, p) for p in plan]
            count = 0
            for future in as_completed(futures):
                if future.result():
                    count += 1
                    if count % 100 == 0:
                        print(f'Completed {count}/{len(plan)}; accounted bodies {client.state["accounted_body_bytes"]:,}', flush=True)
                report['completed_pairs'] = count
                checkpoint(folder / 'acquisition.json', report)
        report['status'] = 'complete' if count == len(plan) else 'partial'
    except (Exception, KeyboardInterrupt) as exc:
        report['status'], report['blocker'] = 'partial', type(exc).__name__ + ': ' + str(exc)
    finally:
        report['network'] = client.state
        checkpoint(folder / 'acquisition.json', report)
    return report


def finalize(folder):
    report = json.loads((folder / 'acquisition.json').read_text())
    pairs = [json.loads(p.read_text()) for p in sorted((folder / 'pairs').glob('*.json'))]
    full_hashes = set()
    full_count = 0
    for directory in folder.parent.glob('trafficcam*'):
        if directory == folder:
            continue
        for path in directory.glob('**/Fully_annotate/**/*.jpg'):
            full_hashes.add(sha256_file(path))
            full_count += 1
    hashes = [p['jpg_sha256'] for p in pairs]
    sheet_version = hashlib.sha256('\n'.join(p['jpg_path'] + ':' + p['jpg_sha256'] for p in pairs).encode()).hexdigest()[:12]
    report.update(completed_pairs=len(pairs), remaining_pairs=report.get('planned_pairs', 0) - len(pairs),
                  unique_jpg_hashes=len(set(hashes)), full_raw_jpg_files_hashed=full_count,
                  unique_jpg_matches_full_raw=len(set(hashes) & full_hashes),
                  new_unique_jpg_vs_full_raw=len(set(hashes) - full_hashes),
                  dimension_mismatch_pairs=sum(not p['schema']['dimensions_match'] for p in pairs),
                  geometry_flagged_pairs=sum(bool(p['review']['geometry_issues']) for p in pairs),
                  finite_point_failures=sum(not p['schema']['finite_points'] for p in pairs),
                  hash_verification=all(sha256_file(folder / p[k + '_path']) == p[k + '_sha256']
                                        for p in pairs for k in ('jpg', 'json')),
                  contact_sheets=make_contact_sheets(folder, pairs, page_size=12,
                      directory='contact-sheets/set-' + sheet_version))
    checkpoint(folder / 'acquisition.json', report)
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/raw/trafficcam-firstframes-v1'))
    parser.add_argument('--budget', type=int, default=DEFAULT_CAP)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--inspect-only', action='store_true')
    parser.add_argument('--finalize-only', action='store_true')
    args = parser.parse_args()
    if not args.finalize_only:
        acquire(args.output, args.budget, args.workers, args.inspect_only)
    if not args.inspect_only:
        finalize(args.output)


if __name__ == '__main__':
    main()

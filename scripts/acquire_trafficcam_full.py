"""Retain the official TrafficCAM Fully_annotate ZIP and validate original pairs.

Anonymous download only. Resume with the same URL, size and ETag/Last-Modified;
never truncate or replace differing originals. No conversion or training.
"""
import argparse
from collections import Counter
import hashlib
import http.client
import io
import json
import os
from pathlib import Path, PurePosixPath
import time
import urllib.request
import zipfile

from scripts.acquire_trafficcam_review import FULL, NoRedirect, content_range

URL = FULL + '&confirm=t'
ARCHIVE_CAP = 2_200_000_000
NETWORK_CAP = 2_500_000_000
BLOCK = 2 * 1024 * 1024


def checkpoint(path, data):
    temporary = path.with_suffix(path.suffix + '.tmp')
    with temporary.open('w', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(BLOCK), b''):
            digest.update(block)
    return digest.hexdigest()


def validate_transfer(response, start, identity=None):
    if response.headers.get('Content-Encoding', 'identity') != 'identity':
        raise ValueError('Unexpected content encoding')
    if response.status == 206:
        first, last, size = content_range(dict(response.headers))
        if first != start or last != size - 1:
            raise ValueError('Range is not the exact remaining suffix')
    elif response.status == 200 and start == 0:
        size = int(response.headers.get('Content-Length', '0'))
    else:
        raise ValueError('Server ignored resume range or refused download')
    if not 0 < size <= ARCHIVE_CAP:
        raise ValueError('Archive size exceeds cap or is missing')
    if int(response.headers.get('Content-Length', '0')) != size - start:
        raise ValueError('Response length differs from remaining range')
    current = {'url': URL, 'size': size, 'etag': response.headers.get('ETag'),
               'last_modified': response.headers.get('Last-Modified'),
               'accept_ranges': response.headers.get('Accept-Ranges')}
    if not current['etag'] and not current['last_modified']:
        raise ValueError('No remote identity validator; cannot safely resume')
    if identity and any(current[k] != identity[k] for k in ('url', 'size', 'etag', 'last_modified')):
        raise ValueError('Remote identity changed; original partial retained')
    return current


def download(folder, opener=None, budget=NETWORK_CAP):
    if not 0 < budget <= NETWORK_CAP:
        raise ValueError('Network budget must be within 2500000000 bytes')
    state_path = folder / 'download.json'
    partial, final = folder / 'Fully_annotate.zip.part', folder / 'Fully_annotate.zip'
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding='utf-8'))
    else:
        if partial.exists() or final.exists():
            raise ValueError('Untracked archive exists; refusing overwrite')
        state = {'source_url': URL, 'network_bytes': 0, 'downloaded_bytes': 0,
                 'prefix_sha256': hashlib.sha256(b'').hexdigest(), 'requests': [],
                 'identity': None, 'status': 'pending'}
        checkpoint(state_path, state)
    if state['source_url'] != URL or state['network_bytes'] > budget:
        raise ValueError('Source/budget mismatch')
    local = final if final.exists() else partial
    digest = hashlib.sha256()
    if local.exists():
        if local.stat().st_size != state['downloaded_bytes']:
            raise ValueError('Partial length differs from durable checkpoint; retained for inspection')
        with local.open('rb') as stream:
            for block in iter(lambda: stream.read(BLOCK), b''):
                digest.update(block)
    if digest.hexdigest() != state['prefix_sha256']:
        raise ValueError('Partial hash differs from checkpoint')
    if state['identity'] and state['downloaded_bytes'] == state['identity']['size']:
        if not final.exists():
            partial.rename(final)
        state['status'] = 'download_complete'
        checkpoint(state_path, state)
        return final, state
    opener = opener or urllib.request.build_opener(NoRedirect)
    for attempt in range(4):
        start = state['downloaded_bytes']
        headers = {'User-Agent': 'TrafficLab-H02-acquisition/1.0', 'Accept-Encoding': 'identity'}
        if start:
            headers['Range'] = f'bytes={start}-'
            headers['If-Range'] = state['identity']['etag'] or state['identity']['last_modified']
        request_log = {'start': start, 'body_bytes': 0}
        state['requests'].append(request_log)
        try:
            with opener.open(urllib.request.Request(URL, headers=headers), timeout=90) as response:
                identity = validate_transfer(response, start, state['identity'])
                state['identity'] = identity
                if state['network_bytes'] + identity['size'] - start > budget:
                    raise ValueError('Insufficient cumulative network budget for remaining archive')
                request_log['status'] = response.status
                state['status'] = 'downloading'
                checkpoint(state_path, state)
                with partial.open('ab' if start else 'xb') as stream:
                    while state['downloaded_bytes'] < identity['size']:
                        amount = min(BLOCK, identity['size'] - state['downloaded_bytes'])
                        interrupted = None
                        # Reserve incoming bytes durably before reading: crashes cannot reset cap.
                        state['network_bytes'] += amount
                        checkpoint(state_path, state)
                        try:
                            block = response.read(amount)
                        except http.client.IncompleteRead as exc:
                            block, interrupted = exc.partial, exc
                        state['network_bytes'] -= amount - len(block)
                        request_log['body_bytes'] += len(block)
                        if block:
                            stream.write(block)
                            stream.flush()
                            os.fsync(stream.fileno())
                            digest.update(block)
                            state['downloaded_bytes'] += len(block)
                            state['prefix_sha256'] = digest.hexdigest()
                        checkpoint(state_path, state)
                        if interrupted:
                            raise interrupted
                        if not block:
                            raise OSError('Truncated archive response')
                        if state['downloaded_bytes'] // 100_000_000 != (state['downloaded_bytes'] - len(block)) // 100_000_000:
                            print(f"Downloaded {state['downloaded_bytes']:,}/{identity['size']:,} bytes", flush=True)
                request_log['complete'] = True
            partial.rename(final)
            state['status'] = 'download_complete'
            state.pop('error', None)
            checkpoint(state_path, state)
            return final, state
        except (OSError, http.client.HTTPException) as exc:
            request_log['error'] = type(exc).__name__ + ': ' + str(exc)
            state['status'], state['error'] = 'partial', request_log['error']
            checkpoint(state_path, state)
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError('Download did not finish')


def safe_member(name):
    path = PurePosixPath(name)
    if (path.is_absolute() or '\\' in name or ':' in name or '..' in path.parts
            or any(p.endswith((' ', '.')) for p in path.parts)):
        raise ValueError('Unsafe ZIP member: ' + name)
    return path


def save_original(folder, name, body):
    path = folder.joinpath(*safe_member(name).parts)
    if not path.resolve().is_relative_to(folder.resolve()):
        raise ValueError('Member escapes output directory')
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != body:
            raise ValueError('Refusing overwrite of differing original: ' + name)
    else:
        with path.open('xb') as stream:
            stream.write(body)


def validate_pair(jpg, annotation):
    from PIL import Image
    data = json.loads(annotation)
    if not isinstance(data, dict) or not isinstance(data.get('shapes'), list):
        raise ValueError('Expected LabelMe object with shapes list')
    for shape in data['shapes']:
        if (not isinstance(shape, dict) or not isinstance(shape.get('label'), str)
                or not isinstance(shape.get('points'), list)):
            raise ValueError('Invalid author shape schema')
        for point in shape['points']:
            if (not isinstance(point, list) or len(point) != 2
                    or any(type(v) not in (int, float) for v in point)):
                raise ValueError('Invalid author point schema')
    with Image.open(io.BytesIO(jpg)) as image:
        if image.format != 'JPEG':
            raise ValueError('JPG member is not JPEG')
        image.load()
        dimensions = list(image.size)
    declared = [data.get('imageWidth'), data.get('imageHeight')]
    return {'dimensions': dimensions, 'json_dimensions': declared,
            'dimensions_match': dimensions == declared,
            'label_counts': dict(Counter(s['label'] for s in data['shapes']))}


def extract(folder, archive_path, state):
    report_path = folder / 'acquisition.json'
    report = {'source_url': URL, 'attribution': 'TrafficCAM / Math-ML-X; original publisher annotations',
              'license': 'unknown; public access does not establish a license',
              'ready_for_training': False, 'temporal_events_verified': False,
              'archive_path': str(archive_path), 'archive_bytes': archive_path.stat().st_size,
              'archive_sha256': sha256_file(archive_path), 'network_bytes': state['network_bytes'],
              'status': 'extracting', 'pairs': [], 'failures': []}
    # Hash all earlier raw TrafficCAM JPGs, excluding derived sheets/overlays.
    prior = {}
    for directory in sorted(folder.parent.glob('trafficcam*')):
        if directory.resolve() == folder.resolve() or not directory.is_dir():
            continue
        for path in directory.rglob('*.jpg'):
            if any('contact-sheet' in p for p in path.parts) or 'overlay' in path.name:
                continue
            prior.setdefault(sha256_file(path), []).append(str(path.relative_to(folder.parent)))
    report['prior_raw_jpg_files'] = sum(map(len, prior.values()))
    report['prior_unique_jpg_hashes'] = len(prior)
    checkpoint(report_path, report)
    with zipfile.ZipFile(archive_path) as archive:
        infos = archive.infolist()
        if len({i.filename for i in infos}) != len(infos):
            raise ValueError('Duplicate ZIP member names')
        by_name = {i.filename: i for i in infos}
        for info in infos:
            safe_member(info.filename)
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('ZIP symlink refused')
        checkpoint(folder / 'archive-members.json', [
            {'name': i.filename, 'bytes': i.file_size, 'compressed_bytes': i.compress_size,
             'crc32': f'{i.CRC:08x}'} for i in infos])
        # Read every member, including macOS metadata, to check the whole ZIP's CRCs.
        corrupt = archive.testzip()
        if corrupt:
            raise ValueError('Archive CRC failure: ' + corrupt)
        report['zip_integrity_all_members'] = True
        names = sorted(n for n in by_name if len(PurePosixPath(n).parts) == 3
                       and n.startswith('Fully_annotate/') and n.endswith('.jpg')
                       and n[:-4] + '.json' in by_name and '__MACOSX' not in n)
        report['planned_pairs'] = len(names)
        for index, name in enumerate(names):
            annotation_name = name[:-4] + '.json'
            try:
                if any(by_name[n].file_size > 20_000_000 for n in (name, annotation_name)):
                    raise ValueError('Pair member exceeds 20 MB safety cap')
                jpg, annotation = archive.read(name), archive.read(annotation_name)
                review = validate_pair(jpg, annotation)
                # Preserve author bytes even when dimensions disagree; flag for later review.
                save_original(folder, name, jpg)
                save_original(folder, annotation_name, annotation)
                report['pairs'].append({
                    'jpg_member': name, 'json_member': annotation_name,
                    'source_group': PurePosixPath(name).parent.name,
                    'jpg_bytes': len(jpg), 'json_bytes': len(annotation),
                    'jpg_sha256': hashlib.sha256(jpg).hexdigest(),
                    'json_sha256': hashlib.sha256(annotation).hexdigest(), 'review': review})
            except (ValueError, OSError, KeyError, TypeError) as exc:
                report['failures'].append({'jpg_member': name, 'error': str(exc)})
            if (index + 1) % 100 == 0:
                checkpoint(report_path, report)
                print(f"Validated {len(report['pairs'])}/{len(names)} pairs", flush=True)
    hashes = {p['jpg_sha256'] for p in report['pairs']}
    report.update({'completed_pairs': len(report['pairs']),
                   'remaining_pairs': len(names) - len(report['pairs']),
                   'source_directories': len({p['source_group'] for p in report['pairs']}),
                   'unique_jpg_hashes': len(hashes),
                   'new_unique_jpg_vs_prior_raw': len(hashes - prior.keys()),
                   'unique_jpg_matching_prior_raw': len(hashes & prior.keys()),
                   'dimension_mismatch_pairs': sum(not p['review']['dimensions_match'] for p in report['pairs']),
                   'original_bytes': sum(p['jpg_bytes'] + p['json_bytes'] for p in report['pairs']),
                   'hash_verification': all(
                       sha256_file(folder / p[k + '_member']) == p[k + '_sha256']
                       for p in report['pairs'] for k in ('jpg', 'json')),
                   'status': 'complete' if len(report['pairs']) == len(names) else 'partial'})
    checkpoint(report_path, report)
    print(json.dumps({k: v for k, v in report.items() if k not in ('pairs', 'failures')}, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/raw/trafficcam-full-v1'))
    args = parser.parse_args()
    if not args.output.parent.is_dir():
        raise ValueError('Output parent must already exist')
    args.output.mkdir(exist_ok=True)
    archive, state = download(args.output)
    report = extract(args.output, archive, state)
    if report['remaining_pairs']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()

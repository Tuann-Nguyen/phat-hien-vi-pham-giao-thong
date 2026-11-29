"""Anonymous, range-only TrafficCAM pilot. Never downloads the full media ZIP."""
import argparse
import base64
from collections import Counter
import hashlib
import http.client
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import time
from datetime import datetime, timezone
import urllib.error
import urllib.request
import zipfile

SPLITS = 'https://drive.usercontent.google.com/download?id=1GcQ3J56kU-6TwRqRjzvI28-OF6QUdHeR&export=download'
FULL = 'https://drive.usercontent.google.com/download?id=1h4oUqECDF05vSYMkYgz0aUc_RRzHlh3e&export=download'
LIMIT = 50_000_000
PRIOR_PROBE_BYTES = 18_850
MULTIVIDEO_LIMIT = 200_000_000
EXPANDED_LIMIT = 500_000_000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class BoundedClient:
    def __init__(self, limit=LIMIT, prior=PRIOR_PROBE_BYTES, opener=None, timeout=25, retries=0):
        self.limit, self.used = limit, prior
        self.timeout = timeout
        self.requests = []
        self.retries = retries
        self.on_progress = lambda: None
        self.opener = opener or urllib.request.build_opener(NoRedirect)

    def get(self, url, cap, byte_range=None):
        for attempt in range(self.retries + 1):
            try:
                return self._get_once(url, cap, byte_range)
            except Exception as exc:
                if self.requests:
                    self.requests[-1]['error'] = type(exc).__name__ + ': ' + str(exc)
                if not transport_failure(exc) or attempt == self.retries:
                    raise
                time.sleep(2 ** (attempt + 1))
            finally:
                self.on_progress()

    def _get_once(self, url, cap, byte_range=None):
        if cap <= 0 or self.used + cap > self.limit:
            raise ValueError('Insufficient aggregate incoming-body budget')
        headers = {'User-Agent': 'TrafficLab-H02-source-review/1.0',
                   'Accept-Encoding': 'identity'}
        if byte_range:
            headers['Range'] = 'bytes=' + byte_range
        request = urllib.request.Request(url, headers=headers)
        entry = {'url': url, 'range': byte_range, 'status': None, 'headers': {}, 'body_bytes': 0}
        self.requests.append(entry)
        try:
            response = self.opener.open(request, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            response = exc
        except Exception as exc:
            entry['error'] = type(exc).__name__ + ': ' + str(exc)
            raise
        entry.update({'status': response.status,
                      'headers': {k: v for k, v in response.headers.items()
                                  if k.lower() in ('content-type', 'content-length', 'content-range',
                                                   'accept-ranges', 'content-encoding', 'location',
                                                   'etag', 'last-modified')}})
        with response:
            length = response.headers.get('Content-Length')
            if length is not None and int(length) > cap:
                raise ValueError('Response larger than per-request cap; body not read')
            if response.headers.get('Content-Encoding', 'identity') != 'identity':
                raise ValueError('Unexpected transfer content encoding')
            parts = []
            while entry['body_bytes'] < cap:
                try:
                    block = response.read(min(65536, cap - entry['body_bytes']))
                except http.client.IncompleteRead as exc:
                    self.used += len(exc.partial)
                    entry['body_bytes'] += len(exc.partial)
                    entry['error'] = 'IncompleteRead'
                    self.on_progress()
                    raise
                if not block:
                    break
                parts.append(block)
                self.used += len(block)
                entry['body_bytes'] += len(block)
                self.on_progress()
            body = b''.join(parts)
            entry['sha256'] = hashlib.sha256(body).hexdigest()
            if length is None and len(body) == cap:
                raise ValueError('Response reached cap without known completion')
            if length is not None and len(body) != int(length):
                raise ValueError('Truncated response')
            if response.status not in (200, 206):
                raise ValueError('HTTP ' + str(response.status))
            entry['completed'] = True
            return body, dict(response.headers)


def content_range(headers):
    value = next((v for k, v in headers.items() if k.lower() == 'content-range'), '')
    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', value)
    if not match:
        raise ValueError('Missing/invalid Content-Range; refusing full archive')
    return tuple(map(int, match.groups()))


class RemoteZip(io.RawIOBase):
    def __init__(self, client, url):
        self.client, self.url, self.position = client, url, 0
        tail, headers = client.get(url, 65557, '-65557')
        start, end, self.size = content_range(headers)
        if end != self.size - 1 or start != max(0, self.size - 65557) or len(tail) != end - start + 1:
            raise ValueError('Unexpected suffix range')
        self.tail, self.tail_start = tail, start

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        position = offset + (0 if whence == 0 else self.position if whence == 1 else self.size)
        if position < 0:
            raise ValueError('Negative seek')
        self.position = position
        return position

    def read(self, size=-1):
        size = self.size - self.position if size < 0 else min(size, self.size - self.position)
        if size <= 0:
            return b''
        if size > 4_000_000:
            raise ValueError('ZIP read exceeds 4 MB range cap')
        start = self.position
        if start >= self.tail_start:
            body = self.tail[start - self.tail_start:start - self.tail_start + size]
        else:
            body, headers = self.client.get(self.url, size, f'{start}-{start + size - 1}')
            if content_range(headers) != (start, start + size - 1, self.size) or len(body) != size:
                raise ValueError('Server did not honor exact requested range')
        self.position += len(body)
        return body


def member_bytes(archive, info, cap):
    path = PurePosixPath(info.filename)
    if path.is_absolute() or '..' in path.parts or '\\' in info.filename:
        raise ValueError('Unsafe ZIP member name')
    if info.file_size > cap or info.compress_size > 4_000_000:
        raise ValueError('ZIP member exceeds sample cap')
    return archive.read(info)  # zipfile verifies decompression length and CRC.


def summarize_annotation(data):
    summary = {'root_type': type(data).__name__}
    if isinstance(data, dict):
        summary['root_keys'] = sorted(data)
        for key in ('shapes', 'objects', 'annotations', 'categories'):
            items = data.get(key)
            if isinstance(items, list):
                summary[key + '_count'] = len(items)
                summary[key + '_sample'] = items[:2]
        labels = []
        def walk(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key in ('label', 'classTitle', 'class_name', 'category') and isinstance(item, str):
                        labels.append(item)
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)
        walk(data)
        summary['observed_label_strings'] = sorted(set(labels))
    return summary


def select_video_samples(infos, per_video=1, max_videos=None, excluded=(), evenly_spaced=False):
    """Round-robin prefixes, evenly spaced directories; prefixes are not cameras."""
    if per_video < 1:
        raise ValueError('samples-per-video must be positive')
    if max_videos is not None and max_videos < 1:
        raise ValueError('max-videos must be positive')
    by_name = {i.filename: i for i in infos}
    groups = {}
    for name in by_name:
        path = PurePosixPath(name)
        if (len(path.parts) == 3 and path.parts[0] == 'Fully_annotate'
                and path.suffix == '.json' and name[:-5] + '.jpg' in by_name):
            if path.parts[1] not in excluded:
                groups.setdefault(path.parts[1], []).append(name)
    def frame_key(name):
        stem = PurePosixPath(name).stem
        match = re.fullmatch(r'frame(\d+)', stem)
        return (0, int(match[1]), name) if match else (1, 0, name)
    cities = {}
    for video in sorted(groups):
        cities.setdefault(video.split('_', 1)[0], []).append(video)
    # Allocate slots fairly before choosing evenly spread indices within each prefix.
    slots = {city: 0 for city in cities}
    order = []
    target = min(len(groups), max_videos if max_videos is not None else len(groups))
    while len(order) < target:
        for city, videos in cities.items():
            if slots[city] < len(videos) and len(order) < target:
                order.append((city, slots[city]))
                slots[city] += 1
    spread = {}
    for city, count in slots.items():
        videos = cities[city]
        indices = ([len(videos) // 2] if count == 1 else
                   [i * (len(videos) - 1) // (count - 1) for i in range(count)] if count else [])
        spread[city] = [videos[i] for i in indices]
    selected = {}
    for city, index in order:
        video = spread[city][index]
        names = sorted(groups[video], key=frame_key)
        count = min(per_video, len(names))
        indices = ([0] if count == 1 else
                   [i * (len(names) - 1) // (count - 1) for i in range(count)])
        selected[video] = [names[i] for i in indices] if evenly_spaced else names[:count]
    return selected


def transport_failure(exc):
    return (isinstance(exc, (OSError, http.client.HTTPException))
            or str(exc).startswith('HTTP ')
            or str(exc) == 'Truncated response')


def review_pair(jpg, annotation):
    """Decode both renditions; preserve source labels without a class remap."""
    from PIL import Image
    data = json.loads(annotation)
    with Image.open(io.BytesIO(jpg)) as image:
        image.load()
        size, pixels = image.size, image.convert('RGB').tobytes()
    result = {'jpg_dimensions': list(size), 'imagePath': data.get('imagePath'),
              'json_dimensions': [data.get('imageWidth'), data.get('imageHeight')],
              'label_counts': dict(Counter(s.get('label', '<missing>') for s in data.get('shapes', []))),
              'shape_types': dict(Counter(str(s.get('shape_type')) for s in data.get('shapes', []))),
              'geometry_issues': [], 'shape_extents': [],
              'daylight_review': 'unreviewed', 'LMV_mapping': 'unapproved'}
    result['dimensions_match_json'] = list(size) == result['json_dimensions']
    for index, shape in enumerate(data.get('shapes', [])):
        points = shape.get('points', [])
        try:
            xs, ys = [float(p[0]) for p in points], [float(p[1]) for p in points]
            bbox = [min(xs), min(ys), max(xs), max(ys)]
            valid = (len(points) >= (2 if shape.get('shape_type') == 'rectangle' else 3)
                     and 0 <= bbox[0] < bbox[2] <= size[0]
                     and 0 <= bbox[1] < bbox[3] <= size[1])
        except (ValueError, TypeError, IndexError):
            bbox, valid = None, False
        if not valid:
            result['geometry_issues'].append(index)
        result['shape_extents'].append({'index': index, 'label': shape.get('label'),
                                        'points': len(points), 'xyxy_extent': bbox})
    embedded = data.get('imageData')
    result['embedded_image'] = {'present': bool(embedded)}
    if embedded:
        try:
            body = base64.b64decode(embedded, validate=True)
            with Image.open(io.BytesIO(body)) as image:
                image.load()
                result['embedded_image'].update({
                    'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(),
                    'dimensions': list(image.size), 'decoded': True,
                    'same_bytes_as_jpg': body == jpg,
                    'same_rgb_pixels_as_jpg': image.size == size and image.convert('RGB').tobytes() == pixels})
        except Exception as exc:
            result['embedded_image'].update({'decoded': False, 'error': str(exc)})
    return result


def make_contact_sheets(folder, samples, page_size=12, directory='contact-sheets'):
    from PIL import Image, ImageDraw
    import textwrap
    paths = []
    for offset in range(0, len(samples), page_size):
        page = samples[offset:offset + page_size]
        sheet = Image.new('RGB', (1440, 4 * 330), 'white')
        draw = ImageDraw.Draw(sheet)
        for index, sample in enumerate(page):
            x, y = (index % 3) * 480, (index // 3) * 330
            with Image.open(folder / sample['jpg_path']) as original:
                image = original.convert('RGB')
                image.thumbnail((474, 240))
                sheet.paste(image, (x, y))
            review = sample['review']
            lines = [sample['video_id'] + '/' + PurePosixPath(sample['jpg_path']).stem,
                     '{}x{}; shapes={}; geometry issues={}'.format(
                         *review['jpg_dimensions'], sum(review['label_counts'].values()),
                         len(review['geometry_issues']))]
            lines += textwrap.wrap(', '.join(f'{k}:{v}' for k, v in review['label_counts'].items()), 72)
            lines += ['Daylight: UNREVIEWED; LMV mapping: UNAPPROVED']
            draw.multiline_text((x + 3, y + 242), '\n'.join(lines), fill='black', spacing=2)
        name = f'{directory}/page-{offset // page_size + 1:02d}.jpg'
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        buffer = io.BytesIO()
        sheet.save(buffer, format='JPEG', quality=90)
        if path.exists():
            if path.read_bytes() != buffer.getvalue():
                raise ValueError('Existing contact sheet differs: ' + name)
        else:
            with path.open('xb') as stream:
                stream.write(buffer.getvalue())
        paths.append(name)
    return paths


def acquire_multivideo(folder, per_video=1, budget=MULTIVIDEO_LIMIT, client=None,
                       max_videos=None, exclude_acquisition=None, timeout=25,
                       allowed_budget=MULTIVIDEO_LIMIT, evenly_spaced=False, retries=0,
                       resume=False):
    """New-run budget, append-only originals, checkpointed partial acquisition."""
    if not 0 < budget <= allowed_budget <= EXPANDED_LIMIT or per_video < 1:
        raise ValueError('Budget must fit explicit allowed cap (at most 500000000 bytes); samples-per-video must be positive')
    if not 0 <= retries <= 2:
        raise ValueError('retries must be 0..2')
    if max_videos is not None and max_videos < 1:
        raise ValueError('max-videos must be positive')
    if not 15 <= timeout <= 30:
        raise ValueError('timeout must be 15..30 seconds')
    excluded = set()
    cached_infos = None
    if exclude_acquisition is not None:
        exclude_acquisition = Path(exclude_acquisition)
        prior = json.loads(exclude_acquisition.read_text(encoding='utf-8'))
        excluded = {s['video_id'] for s in prior.get('samples', [])}
        listing = exclude_acquisition.parent / 'fully-member-listing.json'
        if listing.is_file():
            cached_infos = [zipfile.ZipInfo(i['name']) for i in
                            json.loads(listing.read_text(encoding='utf-8'))]
    if not folder.parent.is_dir():
        raise ValueError('Output parent must already exist')
    if not resume:
        folder.mkdir(exist_ok=False)
    client = client or BoundedClient(limit=budget, prior=0, timeout=timeout, retries=retries)
    if client.used != 0 or client.limit > budget:
        raise ValueError('Multivideo client must start at zero within requested budget')
    report = {'schema_version': 1, 'started_utc': datetime.now(timezone.utc).isoformat(),
              'mode': 'per-video-review', 'limit_response_body_bytes': budget,
              'prior_probe_body_bytes': 0, 'samples_per_video': per_video,
              'source_archive': FULL, 'attribution': 'TrafficCAM / Math-ML-X publisher annotations',
              'data_license': 'unknown; no license inferred from public access',
              'purpose': 'Internal academic thesis source review',
              'ready_for_training': False, 'status': 'running', 'files': [], 'samples': [],
              'failures': [], 'requests': client.requests,
              'max_videos': max_videos, 'timeout_seconds': client.timeout,
               'max_consecutive_transport_failures': 2,
               'transport_retries': client.retries, 'allowed_budget_bytes': allowed_budget,
               'frame_selection': 'evenly spaced numeric frame ranks including endpoints' if evenly_spaced else 'first numeric frames',
              'excluded_completed_video_ids': sorted(excluded),
              'exclude_acquisition': str(exclude_acquisition) if exclude_acquisition else None,
              'selection_strategy': 'round-robin city prefixes; evenly spaced sorted directories; '
                  'prefixes do not verify camera identity or source independence',
               'manifest_notes': 'Original members stored at their exact archive-relative paths. '
                  'Video_ID is a publisher directory, not verified camera/session or cadence. '
                  'JSON imageData and external JPG are two renditions, not independent samples. '
                   'Single frames do not establish temporal violations.'}

    if resume:
        report = json.loads((folder / 'acquisition.json').read_text(encoding='utf-8'))
        if report['source_archive'] != FULL or not report.get('pair_plan'):
            raise ValueError('Missing or incompatible recovery plan')
        for item in report['files']:
            body = (folder / item['path']).read_bytes()
            if len(body) != item['bytes'] or hashlib.sha256(body).hexdigest() != item['sha256']:
                raise ValueError('Retained original failed verification: ' + item['path'])
        accounted = max(report.get('new_response_body_bytes', 0),
                        sum(r.get('body_bytes', 0) for r in report['requests']))
        if accounted > budget:
            raise ValueError('Historical bodies exceed cumulative budget')
        client.used = accounted
        client.requests = report['requests']
        report.setdefault('recoveries', []).append({
            'started_utc': datetime.now(timezone.utc).isoformat(),
            'prior_status': report['status'], 'prior_response_body_bytes': accounted,
            'prior_samples': len(report['samples'])})
        report['limit_response_body_bytes'] = budget
        report['allowed_budget_bytes'] = allowed_budget
        report['status'] = 'running'
        for key in ('blocker', 'stop_reason', 'finalization_error', 'finished_utc'):
            report.pop(key, None)

    def checkpoint():
        report['new_response_body_bytes'] = client.used
        temporary = folder / 'acquisition.json.tmp'
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        # Windows indexers/readers can briefly deny replacement of an open file.
        for attempt in range(6):
            try:
                os.replace(temporary, folder / 'acquisition.json')
                break
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.1 * (attempt + 1))

    client.on_progress = checkpoint

    def save(name, body, source):
        path = folder / name
        if path.exists():
            if path.read_bytes() != body:
                raise ValueError('Refusing to overwrite differing original: ' + name)
            if any(f['path'] == name for f in report['files']):
                return
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            with path.open('xb') as stream:
                stream.write(body)
        report['files'].append({'path': name, 'bytes': len(body),
                                'sha256': hashlib.sha256(body).hexdigest(), 'source': source})
        checkpoint()

    def plan(infos, source):
        selected = select_video_samples(infos, per_video, max_videos, excluded, evenly_spaced)
        report['selection'] = selected
        report['selection_listing_source'] = source
        report['video_directories'] = len(selected)
        report['planned_pairs'] = sum(map(len, selected.values()))
        report['pair_plan'] = [{'video_id': video, 'member': name, 'status': 'planned'}
                               for video, names in selected.items() for name in names]
        checkpoint()
        return selected

    if cached_infos is not None and not resume:
        plan(cached_infos, 'prior local listing; not yet revalidated remotely')
    checkpoint()
    try:
        # Reconcile saved pairs even if interrupted between saving and checkpointing.
        if resume:
            tracked = {f['path'] for f in report['files']}
            report['samples'] = []
            for state in report['pair_plan']:
                name, jpg_name = state['member'], state['member'][:-5] + '.jpg'
                if name in tracked and jpg_name in tracked:
                    review = review_pair((folder / jpg_name).read_bytes(), (folder / name).read_bytes())
                    report['samples'].append({'video_id': state['video_id'], 'json_path': name,
                                              'jpg_path': jpg_name, 'review': review})
                    state['status'] = 'completed'
                    state.pop('error', None)
                else:
                    state['status'] = 'planned'
            checkpoint()
        pending = any(p['status'] != 'completed' for p in report.get('pair_plan', []))
        remote = RemoteZip(client, FULL + '&confirm=t') if not resume or pending else None
        if remote is None:
            report['status'] = 'complete'
            return report
        if resume and remote.size != report['remote_archive_bytes']:
            raise ValueError('Remote archive size changed')
        report['remote_archive_bytes'] = remote.size
        with zipfile.ZipFile(remote) as archive:
            infos = archive.infolist()
            by_name = {i.filename: i for i in infos}
            listing_body = json.dumps([
                {'name': i.filename, 'bytes': i.file_size, 'compressed_bytes': i.compress_size}
                for i in infos], indent=2).encode()
            save('fully-member-listing.json', listing_body, FULL)
            selected = report['selection'] if resume else plan(infos, 'current remote ZIP central directory')
            if not selected:
                raise ValueError('No paired Fully_annotate video directories')
            consecutive_transport_failures = 0
            pair_states = {p['member']: p for p in report['pair_plan']}
            for video, names in selected.items():
                for name in names:
                    if pair_states[name]['status'] == 'completed':
                        continue
                    try:
                        def load_member(member):
                            path = folder / member
                            if path.exists():
                                import zlib
                                body = path.read_bytes()
                                info = by_name[member]
                                if len(body) != info.file_size or zlib.crc32(body) != info.CRC:
                                    raise ValueError('Existing member differs from archive: ' + member)
                                return body
                            return member_bytes(archive, by_name[member], 8_000_000)
                        annotation = load_member(name)
                        save(name, annotation, {'archive': FULL, 'member': name})
                        jpg_name = name[:-5] + '.jpg'
                        jpg = load_member(jpg_name)
                        save(jpg_name, jpg, {'archive': FULL, 'member': jpg_name})
                        review = review_pair(jpg, annotation)
                        report['samples'].append({'video_id': video, 'json_path': name,
                                                    'jpg_path': jpg_name, 'review': review})
                        pair_states[name]['status'] = 'completed'
                        consecutive_transport_failures = 0
                    except Exception as exc:
                        pair_states[name]['status'] = 'failed'
                        pair_states[name]['error'] = type(exc).__name__ + ': ' + str(exc)
                        report['failures'].append({'video_id': video, 'member': name,
                                                    'error': type(exc).__name__ + ': ' + str(exc)})
                        consecutive_transport_failures = (consecutive_transport_failures + 1
                                                          if transport_failure(exc) else 0)
                        if (transport_failure(exc) and client.retries) or consecutive_transport_failures >= 2:
                            report['stop_reason'] = ('transport retries exhausted' if client.retries
                                                     else 'two consecutive transport failures')
                            raise
                        if client.used >= client.limit or 'aggregate incoming-body budget' in str(exc):
                            raise
                    finally:
                        checkpoint()
            report['status'] = ('complete' if all(p['status'] == 'completed' for p in report['pair_plan'])
                                else 'partial')
    except (Exception, KeyboardInterrupt) as exc:
        report['status'] = 'partial' if report['samples'] else 'failed'
        report['blocker'] = type(exc).__name__ + ': ' + str(exc)
    finally:
        try:
            directory = ('contact-sheets/recovery-' + str(len(report['recoveries'])).zfill(2)
                         if resume else 'contact-sheets')
            report['contact_sheets'] = make_contact_sheets(folder, report['samples'], directory=directory)
            # Re-read every retained original, rather than trusting write-time hashes.
            report['hash_verification'] = all(
                hashlib.sha256((folder / item['path']).read_bytes()).hexdigest() == item['sha256']
                for item in report['files'])
            prior_hashes, prior_videos = {}, set()
            for prior_folder in sorted(folder.parent.glob('trafficcam*')):
                if prior_folder.resolve() == folder.resolve() or not prior_folder.is_dir():
                    continue
                for path in sorted(prior_folder.rglob('*.jpg')):
                    if 'contact-sheets' in path.parts or 'overlay' in path.name:
                        continue
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    prior_hashes.setdefault(digest, []).append(str(path.relative_to(folder.parent)))
                    if 'Fully_annotate' in path.parts:
                        prior_videos.add(path.parent.name)
            image_files = {f['path']: f for f in report['files'] if f['path'].endswith('.jpg')}
            hashes = [image_files[s['jpg_path']]['sha256'] for s in report['samples']]
            report['duplicate_review'] = {
                'method': 'exact JPG SHA-256; near duplicates and camera identity not established',
                'prior_raw_image_files_hashed': sum(map(len, prior_hashes.values())),
                'unique_jpg_hashes_this_run': len(set(hashes)),
                'new_unique_jpg_hashes_vs_prior_raw': len(set(hashes) - prior_hashes.keys()),
                'pairs_matching_prior_raw': sum(h in prior_hashes for h in hashes),
                'overlapping_prior_video_ids': sorted({s['video_id'] for s in report['samples']} & prior_videos),
                'prior_exact_matches': {h: prior_hashes[h] for h in sorted(set(hashes) & prior_hashes.keys())}}
        except Exception as exc:
            report['finalization_error'] = type(exc).__name__ + ': ' + str(exc)
            report['status'] = 'partial'
        report['completed_pairs'] = len(report['samples'])
        report['completed_requests'] = sum(bool(r.get('completed')) for r in client.requests)
        report['failed_requests'] = sum('error' in r for r in client.requests)
        report['failed_pairs'] = sum(p['status'] == 'failed' for p in report.get('pair_plan', []))
        report['unattempted_pairs'] = sum(p['status'] == 'planned' for p in report.get('pair_plan', []))
        report['completed_video_directories'] = len({s['video_id'] for s in report['samples']})
        report['finished_utc'] = datetime.now(timezone.utc).isoformat()
        checkpoint()
    print(json.dumps({k: report.get(k) for k in (
        'status', 'completed_pairs', 'completed_video_directories', 'new_response_body_bytes',
        'failed_pairs', 'unattempted_pairs', 'duplicate_review',
        'hash_verification', 'contact_sheets', 'blocker', 'finalization_error')}, indent=2))
    return report


def inspect_local(folder):
    """Offline inspection; derived artifacts are new, originals remain intact."""
    from PIL import Image, ImageDraw
    data = json.loads((folder / 'sample.json').read_text(encoding='utf-8'))
    listing = json.loads((folder / 'fully-member-listing.json').read_text(encoding='utf-8'))
    originals = [i for i in listing if i['name'].startswith('Fully_annotate/')
                 and not i['name'].endswith('/')]
    jpgs = {i['name'][:-4] for i in originals if i['name'].endswith('.jpg')}
    annotations = {i['name'][:-5] for i in originals if i['name'].endswith('.json')}
    groups = Counter(str(PurePosixPath(n).parent) for n in jpgs & annotations)
    report = {'network_bytes': 0, 'schema': summarize_annotation(data),
              'archive_listing_only': {'jpg_members': len(jpgs), 'json_members': len(annotations),
                                      'paired_stems': len(jpgs & annotations),
                                      'jpg_without_json': len(jpgs - annotations),
                                      'json_without_jpg': len(annotations - jpgs),
                                      'video_directories': len(groups),
                                      'pairs_per_directory_histogram': dict(Counter(groups.values())),
                                      'other_file_extensions': dict(Counter(
                                          PurePosixPath(i['name']).suffix for i in originals
                                          if PurePosixPath(i['name']).suffix not in ('.jpg', '.json')))},
              'annotation_version': data.get('version'),
              'imagePath': data.get('imagePath'),
              'embedded_imageData_type': type(data.get('imageData')).__name__,
              'embedded_imageData_characters': len(data.get('imageData') or ''),
              'label_counts': dict(Counter(s['label'] for s in data['shapes'])),
              'shape_types': dict(Counter(s.get('shape_type') for s in data['shapes'])),
              'group_ids': dict(Counter(str(s.get('group_id')) for s in data['shapes'])),
              'geometry_issues': [], 'shape_extents': []}
    with Image.open(folder / 'sample.jpg') as image:
        image = image.convert('RGB')
    report['dimensions_match_json'] = image.size == (data['imageWidth'], data['imageHeight'])
    draw = ImageDraw.Draw(image)
    for index, shape in enumerate(data['shapes']):
        points = [tuple(p) for p in shape['points']]
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        bbox = [min(xs), min(ys), max(xs), max(ys)]
        if len(points) < 3 or not (0 <= bbox[0] < bbox[2] <= image.width
                                  and 0 <= bbox[1] < bbox[3] <= image.height):
            report['geometry_issues'].append(index)
        report['shape_extents'].append({'index': index, 'label': shape['label'],
                                        'points': len(points), 'xyxy_extent': bbox})
        color = 'cyan' if shape['label'] == 'MotorBike' else 'yellow' if shape['label'] == 'LMV' else 'magenta'
        draw.line(points + points[:1], fill=color, width=2)
        draw.text((bbox[0], max(0, bbox[1] - 12)), str(index) + ':' + shape['label'], fill=color,
                  stroke_width=1, stroke_fill='black')
    with (folder / 'sample-author-overlay.jpg').open('xb') as stream:
        image.save(stream, format='JPEG', quality=90)
    split_groups = {}
    report['local_split_inventory'] = {}
    with zipfile.ZipFile(folder / 'splits.zip') as archive:
        for name in ('splits/benchmark/train/supervised/train.txt',
                     'splits/benchmark/val.txt', 'splits/benchmark/test.txt', 'splits/leave-out.txt'):
            lines = member_bytes(archive, archive.getinfo(name), 4_000_000).decode('utf-8-sig').splitlines()
            ids = {str(PurePosixPath(line).parent) for line in lines if line.strip()}
            split_groups[name] = ids
            report['local_split_inventory'][name] = {'lines': len(lines), 'unique_lines': len(set(lines)),
                                                     'video_directories': len(ids),
                                                     'source_partitions': dict(Counter(
                                                         PurePosixPath(line).parts[1] for line in lines))}
    report['split_video_directory_intersections'] = {
        a + ' vs ' + b: sorted(split_groups[a] & split_groups[b])
        for a in split_groups for b in split_groups if a < b}
    report['note'] = 'Listing counts are remote members, not downloaded or accepted frames. No class mapping or training.'
    with (folder / 'local-inspection.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k not in ('schema', 'shape_extents')}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--inspect-only', action='store_true', help='Inspect existing pilot offline; no network')
    parser.add_argument('--per-video', action='store_true', help='Review paired samples from every Fully_annotate video')
    parser.add_argument('--resume', action='store_true', help='Recover existing plan with cumulative body accounting')
    parser.add_argument('--samples-per-video', type=int, default=1, help='Per-video count; numeric frame order')
    parser.add_argument('--evenly-spaced', action='store_true', help='Spread frames across each directory including endpoints')
    parser.add_argument('--allowed-budget-bytes', type=int, default=MULTIVIDEO_LIMIT, help='Explicit budget ceiling, at most 500 MB')
    parser.add_argument('--retries', type=int, default=0, help='Transport retries per request, 0..2, exponential backoff')
    parser.add_argument('--budget-bytes', type=int, default=MULTIVIDEO_LIMIT, help='New per-video run body budget, at most 200 MB')
    parser.add_argument('--max-videos', type=int, help='Maximum distinct directories, spread across city prefixes')
    parser.add_argument('--exclude-acquisition', type=Path, help='Prior acquisition.json; skip completed video IDs')
    parser.add_argument('--timeout', type=int, default=25, help='Network timeout in seconds (15..30)')
    args = parser.parse_args()
    if args.inspect_only:
        inspect_local(args.output)
        return
    if args.per_video:
        acquire_multivideo(args.output, args.samples_per_video, args.budget_bytes,
                          max_videos=args.max_videos, exclude_acquisition=args.exclude_acquisition,
                          timeout=args.timeout, allowed_budget=args.allowed_budget_bytes,
                           evenly_spaced=args.evenly_spaced, retries=args.retries, resume=args.resume)
        return
    if not args.output.parent.is_dir():
        raise ValueError('Output parent must already exist')
    args.output.mkdir(exist_ok=False)
    client = BoundedClient()
    report = {'started_utc': datetime.now(timezone.utc).isoformat(),
              'limit_response_body_bytes': LIMIT, 'prior_probe_body_bytes': PRIOR_PROBE_BYTES,
              'ready_for_training': False, 'files': [], 'requests': client.requests}

    def save(name, body, source):
        with (args.output / name).open('xb') as stream:
            stream.write(body)
        report['files'].append({'path': name, 'bytes': len(body),
                                'sha256': hashlib.sha256(body).hexdigest(), 'source': source})

    try:
        for name, url in (
            ('publisher-download.md', 'https://raw.githubusercontent.com/Math-ML-X/TrafficCAM/5aafc6df5bd2a1eb64270a4043b59f550a36df8e/TrafficCAM-download.md'),
            ('publisher-tree.json', 'https://api.github.com/repos/Math-ML-X/TrafficCAM/git/trees/5aafc6df5bd2a1eb64270a4043b59f550a36df8e?recursive=1'),
        ):
            body, _ = client.get(url, 100_000)
            save(name, body, url)
        body, headers = client.get(SPLITS, 1_000_000)
        if not body.startswith(b'PK'):
            raise ValueError('splits response is not ZIP')
        save('splits.zip', body, SPLITS)
        with zipfile.ZipFile(io.BytesIO(body)) as archive:
            report['split_members'] = [{'name': i.filename, 'bytes': i.file_size} for i in archive.infolist()]
            text_members = [i for i in archive.infolist() if i.filename.endswith('.txt') and '__MACOSX' not in i.filename]
            report['split_text_examples'] = {
                i.filename: member_bytes(archive, i, 1_000_000).decode('utf-8-sig').splitlines()[:5]
                for i in text_members[:4]}
        body, _ = client.get(FULL, 16_384, '0-16383')
        if body.startswith(b'<!DOCTYPE') or body.startswith(b'<html'):
            save('fully-download-warning.html', body, FULL)
            if b'Virus scan warning' not in body or b'download-form' not in body:
                raise ValueError('Unexpected Drive page; no automatic authentication')
        # Standard anonymous virus-scan confirmation, not a login/consent flow.
        remote = RemoteZip(client, FULL + '&confirm=t')
        report['remote_archive_bytes'] = remote.size
        with zipfile.ZipFile(remote) as archive:
            infos = archive.infolist()
            listing = [{'name': i.filename, 'bytes': i.file_size,
                        'compressed_bytes': i.compress_size} for i in infos]
            save('fully-member-listing.json', json.dumps(listing, indent=2).encode(), FULL)
            by_name = {i.filename: i for i in infos}
            report['license_guide_members'] = [i.filename for i in infos if re.search(
                r'license|readme|class.?guide|categories', i.filename, re.I)]
            candidates = [i for i in infos if i.filename.endswith('.json')
                          and '__MACOSX' not in i.filename
                          and i.filename[:-5] + '.jpg' in by_name]
            if not candidates:
                raise ValueError('No JSON+JPG pair in archive listing')
            candidate = sorted(candidates, key=lambda i: i.filename)[0]
            annotation = member_bytes(archive, candidate, 2_000_000)
            report['annotation_schema'] = summarize_annotation(json.loads(annotation))
            save('sample.json', annotation, {'archive': FULL, 'member': candidate.filename})
            jpg_info = by_name[candidate.filename[:-5] + '.jpg']
            jpg = member_bytes(archive, jpg_info, 8_000_000)
            from PIL import Image
            with Image.open(io.BytesIO(jpg)) as image:
                report['sample_image'] = {'width': image.width, 'height': image.height,
                                          'format': image.format}
                image.verify()
            save('sample.jpg', jpg, {'archive': FULL, 'member': jpg_info.filename})
    except Exception as exc:
        report['blocker'] = type(exc).__name__ + ': ' + str(exc)
    finally:
        report['finished_utc'] = datetime.now(timezone.utc).isoformat()
        report['total_response_body_bytes_including_prior_probe'] = client.used
        report['new_response_body_bytes'] = client.used - PRIOR_PROBE_BYTES
        with (args.output / 'acquisition.json').open('x', encoding='utf-8') as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
        print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

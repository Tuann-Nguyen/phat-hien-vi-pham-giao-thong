"""Download a small, source-grouped author-labelled AAU RainSnow review batch.

Uses the public university Kaggle release, no credentials. Author annotations
are retained unchanged; this does not accept images for H02 automatically.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import urllib.parse
import urllib.request
import zipfile

from PIL import Image, ImageDraw

BASE = 'https://www.kaggle.com/api/v1/datasets/download/aalborguniversity/aau-rainsnow/'


def read_public_file(name):
    url = BASE + urllib.parse.quote(name, safe='') + '?dataset_version_number=1'
    request = urllib.request.Request(url, headers={'User-Agent': 'TrafficLab-H02/1.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        content = response.read(30 * 1024 * 1024 + 1)
    if len(content) > 30 * 1024 * 1024:
        raise ValueError('Sample exceeds bounded download size')
    if content.startswith(b'PK'):
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = [n for n in archive.namelist() if PurePosixPath(n).name == PurePosixPath(name).name]
            if len(members) != 1 or archive.getinfo(members[0]).file_size > 30 * 1024 * 1024:
                raise ValueError('Unexpected sample ZIP')
            content = archive.read(members[0])
    return content, url


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--annotations', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--per-sequence', type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.per_sequence <= 100:
        raise ValueError('per-sequence must be 1..100')
    annotations_path = Path(args.annotations)
    data = json.loads(annotations_path.read_text(encoding='utf-8'))
    names = {c['id']: c['name'] for c in data['categories']}
    indexed = defaultdict(list)
    for annotation in data['annotations']:
        indexed[annotation['image_id']].append(annotation)
    groups = defaultdict(list)
    for image in data['images']:
        groups[str(PurePosixPath(image['file_name']).parent)].append(image)
    counts = Counter(names[a['category_id']] for a in data['annotations'])
    print(json.dumps({'author_class_counts': dict(counts), 'sequences': len(groups)}, indent=2), flush=True)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    records, tiles = [], []
    for sequence, images in sorted(groups.items()):
        # Include examples containing motorbike if actually annotated, then
        # evenly distributed frames; neither class names nor counts are invented.
        preferred = [im for im in images if any(names[a['category_id']] == 'motorbike' for a in indexed[im['id']])]
        chosen = preferred[:args.per_sequence]
        for index in range(args.per_sequence):
            image = images[min(len(images) - 1, index * len(images) // args.per_sequence)]
            if len(chosen) < args.per_sequence and image not in chosen:
                chosen.append(image)
        for image in chosen:
            name = image['file_name']
            relative = PurePosixPath(name)
            if relative.is_absolute() or '..' in relative.parts or '\\' in name:
                raise ValueError('Unsafe author image path')
            downloaded = None
            errors = []
            for candidate in ('aaurainsnow/' + name, name):
                try:
                    content, url = read_public_file(candidate)
                    with Image.open(io.BytesIO(content)) as check:
                        check.verify()
                    downloaded = (content, url)
                    break
                except (OSError, ValueError) as exc:
                    errors.append(str(exc))
            if downloaded is None:
                raise ValueError(f'Failed image {name}: {errors}')
            content, url = downloaded
            target = output / 'images' / Path(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            with Image.open(io.BytesIO(content)) as opened:
                frame = opened.convert('RGB')
            if frame.size != (image['width'], image['height']):
                raise ValueError('Image dimensions differ from author COCO')
            draw = ImageDraw.Draw(frame)
            invalid_boxes = 0
            for ann in indexed[image['id']]:
                if 'bbox' not in ann:
                    continue
                x, y, w, h = ann['bbox']
                if w <= 0 or h <= 0:
                    invalid_boxes += 1
                    continue
                draw.rectangle((x, y, x + w, y + h), outline='yellow', width=2)
                draw.text((x, y), names[ann['category_id']], fill='yellow')
            frame.thumbnail((320, 240))
            tile = Image.new('RGB', (320, 270))
            tile.paste(frame, (0, 0))
            ImageDraw.Draw(tile).text((5, 245), sequence, fill='white')
            tiles.append(tile)
            records.append(dict(file_name=name, source_sequence=sequence,
                                image_id=image['id'], sha256=hashlib.sha256(content).hexdigest(),
                                download_url=url, annotation_origin='author_provided',
                                invalid_boxes_not_drawn=invalid_boxes,
                                annotation_counts=dict(Counter(names[a['category_id']] for a in indexed[image['id']]))))
    sheet = Image.new('RGB', (1280, ((len(tiles) + 3) // 4) * 270))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % 4) * 320, (i // 4) * 270))
    sheet.save(output / 'author-labels-preview.jpg')
    result = dict(dataset='AAU RainSnow', source_url='https://www.kaggle.com/datasets/aalborguniversity/aau-rainsnow',
                  publisher='Aalborg University / Chris H. Bahnsen', license='CC-BY-4.0 (publisher metadata)',
                  annotation_sha256=hashlib.sha256(annotations_path.read_bytes()).hexdigest(),
                  author_annotation_images=len(data['images']), author_annotation_boxes=len(data['annotations']),
                  author_class_counts=dict(counts), source_sequences=len(groups), downloaded_images=len(records),
                  records=records, ready_for_training=False,
                  note='Public author labels; daylight, class semantics, quality and source-group split still need review.')
    (output / 'acquisition.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

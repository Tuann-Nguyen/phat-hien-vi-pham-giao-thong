"""Convert selected public author COCO labels to a review-stage YOLO package.

Selection CSV: file_name,source_video,camera_group,split,source_url,license.
Images keep original bytes. Bicycle is NEVER mapped to motorcycle.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile

from PIL import Image
import yaml

NAMES = ['car', 'motorcycle']
CLASS_MAP = {'car': 0, 'motorcycle': 1, 'motorbike': 1}


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def coco_box(annotation, width, height, ignore_empty=False):
    bbox = annotation.get('bbox')
    # AAU's export has explicit absent-instance placeholders. Only discard
    # this exact sentinel with the caller's opt-in and report every ID.
    if (ignore_empty and bbox == [1000, 1000, -1000, -1000]
            and annotation.get('area') == 0 and annotation.get('segmentation') == []):
        return None
    if (not isinstance(bbox, list) or len(bbox) != 4
            or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in bbox)):
        raise ValueError('Invalid COCO bbox')
    x, y, w, h = bbox
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > width + 1e-6 or y + h > height + 1e-6:
        raise ValueError('COCO bbox outside image or nonpositive; no silent clipping')
    if annotation.get('iscrowd', 0):
        raise ValueError('Target crowd region needs an explicit annotation review')
    return (x + w / 2) / width, (y + h / 2) / height, w / width, h / height


def assemble(annotations, selection, images_root, output, dataset_id, ignore_empty_author_instances=False):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', dataset_id):
        raise ValueError('Use a simple dataset ID')
    annotations, selection = Path(annotations), Path(selection)
    images_root, output = Path(images_root).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new output version')
    data = json.loads(annotations.read_text(encoding='utf-8'))
    images, categories, annotation_ids = {}, {}, set()
    for image in data['images']:
        if image['file_name'] in images or any(im['id'] == image['id'] for im in images.values()):
            raise ValueError('Duplicate COCO image name or ID')
        images[image['file_name']] = image
    for category in data['categories']:
        if category['id'] in categories:
            raise ValueError('Duplicate COCO category ID')
        categories[category['id']] = category['name']
    indexed = defaultdict(list)
    image_ids = {im['id'] for im in images.values()}
    for ann in data['annotations']:
        if ann['id'] in annotation_ids or ann['image_id'] not in image_ids or ann['category_id'] not in categories:
            raise ValueError('Duplicate or dangling COCO annotation')
        annotation_ids.add(ann['id'])
        indexed[ann['image_id']].append(ann)
    with selection.open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    required = {'file_name', 'source_video', 'camera_group', 'split', 'source_url', 'license'}
    if not rows or not required.issubset(rows[0]):
        raise ValueError('Missing selection/source columns')
    groups, cameras, hashes, selected = {}, {}, {}, set()
    planned, manifest, placeholders = [], [], []
    counts = {split: Counter() for split in ('train', 'val', 'test')}
    annotation_hash, selection_hash = digest(annotations), digest(selection)
    for row in rows:
        if any(not row[key].strip() for key in required) or row['split'] not in counts:
            raise ValueError('Missing source information or invalid split')
        name, split = row['file_name'], row['split']
        if name in selected or name not in images:
            raise ValueError('Duplicate selection or image absent from COCO')
        selected.add(name)
        relative = PurePosixPath(name)
        if relative.is_absolute() or '..' in relative.parts or '\\' in name:
            raise ValueError('Unsafe COCO image path')
        source = (images_root / Path(*relative.parts)).resolve()
        if not source.is_relative_to(images_root) or not source.is_file():
            raise ValueError('Missing or unsafe image path')
        image = images[name]
        width, height = image['width'], image['height']
        if any(isinstance(v, bool) or not isinstance(v, int) or v <= 0 for v in (width, height)):
            raise ValueError('Invalid image dimensions')
        with Image.open(source) as opened:
            if opened.size != (width, height):
                raise ValueError('COCO/image size mismatch')
            opened.verify()
        image_hash = digest(source)
        for key, table in ((row['source_video'], groups), (row['camera_group'], cameras), (image_hash, hashes)):
            if key in table and table[key] != split:
                raise ValueError('Source/camera/duplicate-image leakage between splits')
            table[key] = split
        lines = []
        for ann in indexed[image['id']]:
            category = categories[ann['category_id']]
            if category not in CLASS_MAP:
                continue
            box = coco_box(ann, width, height, ignore_empty_author_instances)
            if box is None:
                placeholders.append({'annotation_id': ann['id'], 'file_name': name, 'reason': 'explicit_empty_author_instance_sentinel'})
                continue
            class_id = CLASS_MAP[category]
            counts[split][NAMES[class_id]] += 1
            lines.append(str(class_id) + ' ' + ' '.join(f'{v:.10g}' for v in box))
        target_name = f'{dataset_id}_{image["id"]}{source.suffix.lower()}'
        target_path = f'images/{split}/{target_name}'
        planned.append((source, target_path, '\n'.join(lines) + ('\n' if lines else ''), image_hash))
        manifest.append(dict(image_path=target_path, source_video=row['source_video'],
                             camera_group=row['camera_group'], split=split, sha256=image_hash,
                             license=row['license'], source_url=row['source_url'],
                             author_file_name=name, author_image_id=image['id'],
                             annotation_origin='author_provided_converted_not_student_manual',
                             annotation_sha256=annotation_hash, selection_sha256=selection_hash))
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.public-coco-', dir=output.parent))
    try:
        for split in counts:
            (staging / 'images' / split).mkdir(parents=True)
            (staging / 'labels' / split).mkdir(parents=True)
        for source, target, text, expected_hash in planned:
            copied = staging / target
            shutil.copyfile(source, copied)
            if digest(copied) != expected_hash:
                raise ValueError('Image changed while copying')
            (staging / 'labels' / copied.parent.name / (copied.stem + '.txt')).write_text(text, encoding='utf-8')
        with (staging / 'sources.csv').open('w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(manifest[0]))
            writer.writeheader()
            writer.writerows(manifest)
        (staging / 'data.yaml').write_text(yaml.safe_dump(dict(train='images/train', val='images/val', test='images/test', names=NAMES), sort_keys=False), encoding='utf-8')
        report = dict(dataset_id=dataset_id, images=len(planned), source_videos=len(groups), camera_groups=len(cameras),
                      split_images=dict(Counter(row['split'] for row in manifest)),
                      split_boxes={split: dict(counts[split]) for split in counts},
                      missing_class_coverage={split: [name for name in NAMES if counts[split][name] == 0] for split in counts},
                      ignored_empty_instances=placeholders, annotation_sha256=annotation_hash,
                      selection_sha256=selection_hash, annotation_origin='author_provided',
                      ready_for_training=False,
                      note='Review-stage conversion only. Verify daylight, visual labels, source independence, class coverage and H02 data volume before training. No event annotations are generated.')
        (staging / 'import-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        staging.rename(output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--annotations', required=True)
    parser.add_argument('--selection', required=True)
    parser.add_argument('--images-root', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--dataset-id', required=True)
    parser.add_argument('--ignore-empty-author-instances', action='store_true', help='Discard only the exact AAU zero-area absent-instance sentinel; log every ID')
    print(json.dumps(assemble(**vars(parser.parse_args())), ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

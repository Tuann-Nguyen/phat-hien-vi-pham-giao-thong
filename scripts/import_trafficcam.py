"""Convert reviewed TrafficCAM LabelMe polygons + external JPGs to YOLO staging.

Selection CSV (paths relative to --source-root, POSIX separators):
annotation_path,image_path,source_video,source_group,split,source_url,license,
daylight_verified,labels_reviewed[,review_notes]. Both review flags must be true.
Unknown license terms may be recorded as 'unknown'; this grants no permission.
"""
import argparse
import base64
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile

from PIL import Image
import yaml

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from traffic_violation.geometry import point, validate_polygon

NAMES = ['car', 'motorcycle']
SPLITS = ('train', 'val', 'test')
REQUIRED = {'annotation_path', 'image_path', 'source_video', 'source_group',
            'split', 'source_url', 'license', 'daylight_verified', 'labels_reviewed'}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def source_path(root, value, suffixes):
    relative = PurePosixPath(value)
    if (not value or relative.is_absolute() or '..' in relative.parts
            or '\\' in value or ':' in value):
        raise ValueError('Unsafe relative source path: ' + value)
    path = (root / Path(*relative.parts)).resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower() not in suffixes:
        raise ValueError('Missing or invalid source file: ' + value)
    return path


def image_size(data, jpeg=False):
    with Image.open(io.BytesIO(data)) as image:
        if jpeg and image.format != 'JPEG':
            raise ValueError('External image must be a real JPEG')
        size = image.size
        image.verify()
    return size


def polygon_box(shape, width, height, bbox_extent_only=False):
    if shape.get('shape_type') != 'polygon':
        raise ValueError('Every reviewed shape must be an explicit polygon')
    raw = shape.get('points')
    if not isinstance(raw, list):
        raise ValueError('Missing polygon points')
    # Validate raw numeric types before normalization (in particular, reject bool).
    pixels = [point(p, 'author polygon', normalized=False) for p in raw]
    polygon = [[x / width, y / height] for x, y in pixels]
    if bbox_extent_only:
        if len(pixels) < 3:
            raise ValueError('author polygon must have at least three vertices')
        # Check source coordinates too: no epsilon tolerance or boundary snapping.
        if any(not (0 <= x <= width and 0 <= y <= height) for x, y in pixels):
            raise ValueError('author polygon coordinates must be within image bounds')
    else:
        polygon = validate_polygon(polygon, 'author polygon')
    xs, ys = zip(*polygon)
    left, right, top, bottom = min(xs), max(xs), min(ys), max(ys)
    if bbox_extent_only and not (right > left and bottom > top):
        raise ValueError('author polygon bbox must have positive width and height')
    return ((left + right) / 2, (top + bottom) / 2, right - left, bottom - top)


def assemble(selection, source_root, output, dataset_id, map_motorbike=False, confirm_lmv_car=False,
             bbox_extent_only=False, deduplicate_exact_shapes=False):
    """Publish a new directory only after all rows and copied bytes validate."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+', dataset_id):
        raise ValueError('Use a simple dataset ID')
    if not map_motorbike:
        raise ValueError('Explicit --map-motorbike opt-in is required (MotorBike -> motorcycle)')
    root, output, selection = Path(source_root).resolve(), Path(output).resolve(), Path(selection)
    if output.exists():
        raise FileExistsError('Use a new output version')
    selection_bytes = selection.read_bytes()
    reader = csv.DictReader(io.StringIO(selection_bytes.decode('utf-8-sig'), newline=''))
    if not REQUIRED.issubset(reader.fieldnames or []):
        raise ValueError('Missing selection columns: ' + ', '.join(sorted(REQUIRED - set(reader.fieldnames or []))))
    rows = list(reader)
    if not rows:
        raise ValueError('Empty selection')
    mapping = {'MotorBike': 1}
    if confirm_lmv_car:
        mapping['LMV'] = 0
    leakage = {key: {} for key in ('source_video', 'source_group', 'sha256')}
    seen_annotations, seen_images = set(), set()
    planned, manifest = [], []
    counts = {split: Counter({name: 0 for name in NAMES}) for split in SPLITS}
    excluded = Counter()
    source_counts = {}
    geometry_policy = 'bbox_extent_only_v1' if bbox_extent_only else 'strict_polygon_v1'
    transformations = []
    transformation_counts = Counter(shapes=0, strict_invalid_shapes=0, boxes_preserved=0,
                                    boxes_extent_derived=0, boxes_altered=0,
                                    duplicate_shapes_removed=0, duplicate_target_boxes_removed=0)
    for index, original_row in enumerate(rows, 1):
        if None in original_row or any(original_row.get(k) is None for k in REQUIRED):
            raise ValueError(f'Malformed CSV row {index}')
        row = {k: (v or '').strip() for k, v in original_row.items()}
        if any(not row[k] for k in REQUIRED) or row['split'] not in SPLITS:
            raise ValueError(f'Missing source information or invalid split at row {index}')
        if any(row[k].lower() != 'true' for k in ('daylight_verified', 'labels_reviewed')):
            raise ValueError('daylight_verified and labels_reviewed must explicitly be true')
        ann_path = source_path(root, row['annotation_path'], {'.json'})
        jpg_path = source_path(root, row['image_path'], {'.jpg', '.jpeg'})
        if ann_path in seen_annotations or jpg_path in seen_images:
            raise ValueError('Duplicate selection of annotation or image')
        seen_annotations.add(ann_path)
        seen_images.add(jpg_path)
        if ann_path.with_suffix('') != jpg_path.with_suffix(''):
            raise ValueError('Annotation and external JPG must be same-stem source siblings')
        ann_bytes, jpg_bytes = ann_path.read_bytes(), jpg_path.read_bytes()
        data = json.loads(ann_bytes)
        if not isinstance(data, dict):
            raise ValueError('Annotation must be a LabelMe object')
        width, height = data.get('imageWidth'), data.get('imageHeight')
        if any(type(v) is not int or v <= 0 for v in (width, height)):
            raise ValueError('Invalid LabelMe dimensions')
        if image_size(jpg_bytes, jpeg=True) != (width, height):
            raise ValueError('External JPG/LabelMe dimensions mismatch')
        author_image_path = data.get('imagePath')
        if (not isinstance(author_image_path, str)
                or PurePosixPath(author_image_path.replace('\\', '/')).name != jpg_path.name):
            raise ValueError('LabelMe imagePath does not identify the selected external JPG')
        embedded_hash, embedded_matches = '', ''
        embedded = data.get('imageData')
        if embedded is not None:
            if not isinstance(embedded, str) or not embedded:
                raise ValueError('Invalid embedded imageData')
            embedded_bytes = base64.b64decode(embedded, validate=True)
            if image_size(embedded_bytes) != (width, height):
                raise ValueError('Embedded image/LabelMe dimensions mismatch')
            embedded_hash = sha256(embedded_bytes)
            embedded_matches = str(embedded_hash == sha256(jpg_bytes)).lower()
        shapes = data.get('shapes')
        if not isinstance(shapes, list):
            raise ValueError('Missing shapes list; cannot silently produce a negative image')
        split, image_hash = row['split'], sha256(jpg_bytes)
        for key, value in (('source_video', row['source_video']), ('source_group', row['source_group']), ('sha256', image_hash)):
            if value in leakage[key] and leakage[key][value] != split:
                raise ValueError(f'{key} leakage across splits')
            leakage[key][value] = split
        lines, image_excluded = [], Counter()
        shape_records, representatives = [], {}
        for shape_index, shape in enumerate(shapes):
            if not isinstance(shape, dict) or not isinstance(shape.get('label'), str) or not shape['label'].strip():
                raise ValueError('Missing shape label')
            label = shape['label']
            box = polygon_box(shape, width, height, bbox_extent_only)  # Also validate excluded annotations.
            strict_error = None
            if bbox_extent_only:
                try:
                    polygon_box(shape, width, height)
                except ValueError as error:
                    strict_error = str(error)
            if label == 'LMV' and not confirm_lmv_car:
                raise ValueError('LMV requires human review and --confirm-lmv-car; cannot silently exclude a candidate car')
            transformation_counts['shapes'] += 1
            transformation_counts['strict_invalid_shapes'] += strict_error is not None
            record = dict(original_shape_index=shape_index, original_shape_indices=[shape_index],
                          author_shape=shape, original_class=label,
                          target_class=NAMES[mapping[label]] if label in mapping else None,
                          geometry_policy=geometry_policy, strict_polygon_valid=strict_error is None,
                          strict_polygon_error=strict_error, segmentation_valid=strict_error is None,
                          bbox_extent_derived=bbox_extent_only, bbox=list(box), clipped=False,
                          coordinates_altered=False, excluded_class=label not in mapping,
                          review_status='selection_labels_reviewed', review_notes=row.get('review_notes', ''),
                          representative_shape_index=shape_index, duplicate_removed=False,
                          output_label_index=None)
            shape_records.append(record)
            # Full records include class, ordered points, flags, group_id and any
            # publisher extensions. Different metadata is conservatively distinct.
            key = json.dumps(shape, sort_keys=True, ensure_ascii=False) if deduplicate_exact_shapes else None
            if deduplicate_exact_shapes and key in representatives:
                representative = representatives[key]
                representative['original_shape_indices'].append(shape_index)
                record['representative_shape_index'] = representative['original_shape_index']
                record['duplicate_removed'] = True
                record['output_label_index'] = representative['output_label_index']
                transformation_counts['duplicate_shapes_removed'] += 1
                transformation_counts['duplicate_target_boxes_removed'] += label in mapping
                continue
            representatives[key] = record
            if label not in mapping:
                excluded[label] += 1
                image_excluded[label] += 1
                continue
            class_id = mapping[label]
            record['output_label_index'] = len(lines)
            transformation_counts['boxes_extent_derived' if strict_error else 'boxes_preserved'] += 1
            counts[split][NAMES[class_id]] += 1
            lines.append(str(class_id) + ' ' + ' '.join(f'{v:.12g}' for v in box))
        stem = f'{dataset_id}_{index:06d}'
        target = f'images/{split}/{stem}.jpg'
        author_target = f'originals/annotations/{stem}.json'
        transformations.append(dict(image_path=target, annotation_path=row['annotation_path'],
                                    preserved_annotation_path=author_target, annotation_sha256=sha256(ann_bytes),
                                    image_sha256=image_hash, image_width=width, image_height=height,
                                    source_url=row['source_url'], shapes=shape_records))
        planned.append((jpg_path, target, image_hash, ann_path, author_target, sha256(ann_bytes), '\n'.join(lines) + ('\n' if lines else '')))
        manifest.append(dict(image_path=target, source_video=row['source_video'], source_group=row['source_group'],
                             split=split, sha256=image_hash, source_url=row['source_url'], license=row['license'],
                             annotation_path=row['annotation_path'], original_image_path=row['image_path'],
                             preserved_annotation_path=author_target, annotation_sha256=sha256(ann_bytes),
                             selection_sha256=sha256(selection_bytes), author_image_path=author_image_path,
                             embedded_image_sha256=embedded_hash, embedded_matches_external=embedded_matches,
                              image_policy='selected_external_jpg_authoritative',
                              geometry_policy=geometry_policy, transformation_path='transformations.json',
                             annotation_origin='author_provided_converted_not_student_manual',
                             daylight_verified='true', labels_reviewed='true', review_notes=row.get('review_notes', ''),
                             negative_image=str(not lines).lower(), excluded_classes=json.dumps(dict(image_excluded))))
        source_key = (row['source_video'], row['source_group'], split)
        entry = source_counts.setdefault(source_key, dict(images=0, boxes=Counter({name: 0 for name in NAMES})))
        entry['images'] += 1
        entry['boxes'].update(NAMES[int(line.split()[0])] for line in lines)
    report = dict(dataset_id=dataset_id, images=len(manifest), ready_for_training=False,
                   geometry_policy=geometry_policy, deduplicate_exact_shapes=deduplicate_exact_shapes,
                   deduplication_policy='full_author_shape_record_equality_v1',
                   transformation_path='transformations.json', transformation_counts=dict(transformation_counts),
                   transformation_count_policy='boxes_preserved: emitted strict-valid extents; boxes_extent_derived: emitted strict-invalid extents; boxes_altered: coordinate repairs (always zero). Counts exclude removed duplicates and unmapped classes.',
                  class_mapping={key: NAMES[value] for key, value in mapping.items()},
                  mapping_policy='Explicit reviewed conversion policy; LMV->car is provisional, not a universal publisher taxonomy claim.',
                  selection_sha256=sha256(selection_bytes), source_videos=len(leakage['source_video']),
                  source_groups=len(leakage['source_group']), split_images=dict(Counter(r['split'] for r in manifest)),
                  split_boxes={s: dict(counts[s]) for s in SPLITS},
                  class_boxes={n: sum(counts[s][n] for s in SPLITS) for n in NAMES},
                  source_counts=[dict(source_video=k[0], source_group=k[1], split=k[2], images=v['images'], boxes=dict(v['boxes'])) for k, v in source_counts.items()],
                  excluded_classes=dict(excluded), negative_images=sum(r['negative_image'] == 'true' for r in manifest),
                  embedded_external_mismatches=sum(r['embedded_matches_external'] == 'false' for r in manifest),
                   limitations=['Review-stage detector boxes only; no tracking IDs or event ground truth. group_id is not interpreted.',
                                'Extent-only acceptance does not validate or repair segmentation, or establish object coverage; all original vertices are retained without clipping/reordering.',
                               'External JPG explicitly chosen; same dimensions do not prove embedded/external pixel alignment. Human labels_reviewed attests external-image review.',
                               'Exact byte leakage checked; near-duplicates and incorrect source grouping require review.',
                               'Unknown license is retained as unknown, not permission. No H02 metrics or training readiness claimed.'])
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.trafficcam-', dir=output.parent))
    try:
        for split in SPLITS:
            (staging / 'images' / split).mkdir(parents=True)
            (staging / 'labels' / split).mkdir(parents=True)
        (staging / 'originals' / 'annotations').mkdir(parents=True)
        for jpg, target, jpg_hash, ann, ann_target, ann_hash, text in planned:
            for source, destination, expected in ((jpg, target, jpg_hash), (ann, ann_target, ann_hash)):
                shutil.copyfile(source, staging / destination)
                if sha256((staging / destination).read_bytes()) != expected:
                    raise ValueError('Source changed during staging')
            (staging / 'labels' / Path(target).parent.name / (Path(target).stem + '.txt')).write_text(text, encoding='utf-8')
        (staging / 'originals' / 'selection.csv').write_bytes(selection_bytes)
        with (staging / 'sources.csv').open('w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(manifest[0]))
            writer.writeheader()
            writer.writerows(manifest)
        (staging / 'data.yaml').write_text(yaml.safe_dump(dict(train='images/train', val='images/val', test='images/test', names=NAMES), sort_keys=False), encoding='utf-8')
        (staging / 'import-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        (staging / 'transformations.json').write_text(json.dumps(transformations, ensure_ascii=False, indent=2), encoding='utf-8')
        staging.rename(output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selection', required=True)
    parser.add_argument('--source-root', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--dataset-id', required=True)
    parser.add_argument('--map-motorbike', action='store_true', help='Explicitly map MotorBike to motorcycle')
    parser.add_argument('--confirm-lmv-car', action='store_true', help='Confirm provisional LMV to car mapping after human review')
    parser.add_argument('--bbox-extent-only', action='store_true', help='Explicitly derive finite in-bounds positive bboxes without requiring valid segmentation topology')
    parser.add_argument('--deduplicate-exact-shapes', action='store_true', help='Remove only identical complete author shape records, retaining original index attribution')
    print(json.dumps(assemble(**vars(parser.parse_args())), ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

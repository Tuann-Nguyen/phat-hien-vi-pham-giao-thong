"""Inspect downloaded tracking labels; never infer vehicle classes from geometry."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inspect_labels(json_path, mot_path, width, height, frame_count):
    data = json.loads(Path(json_path).read_text(encoding='utf-8'))
    records = Counter()
    fields = Counter()
    issues = Counter()
    frames = set()
    for track_id, track in data.items():
        fields.update(track.keys())
        paths, boxes = track.get('frames', []), track.get('boxes', [])
        if len(paths) != len(boxes):
            issues['unaligned_frames_boxes'] += 1
        for name, box in zip(paths, boxes):
            try:
                frame = int(Path(name).stem)
                tid = int(track_id)
            except (ValueError, TypeError):
                issues['invalid_frame_or_track_id'] += 1
                continue
            frames.add(frame)
            if not 0 <= frame < frame_count:
                issues['frame_outside_video'] += 1
            if (not isinstance(box, list) or len(box) != 4 or
                    any(isinstance(v, bool) or not isinstance(v, (int, float)) or
                        not math.isfinite(v) for v in box)):
                issues['invalid_box'] += 1
                continue
            x, y, w, h = box
            if w <= 0 or h <= 0:
                issues['nonpositive_box'] += 1
            elif x < 0 or y < 0 or x + w > width or y + h > height:
                issues['box_outside_video'] += 1
            records[(frame, tid, *box)] += 1
    mot = Counter()
    mot_classes = Counter()
    with Path(mot_path).open(encoding='utf-8-sig', newline='') as file:
        for row in csv.reader(file):
            if not row:
                continue
            if len(row) != 10:
                issues['invalid_mot_row'] += 1
                continue
            try:
                frame, tid = int(row[0]), int(row[1])
                box = tuple(float(v) for v in row[2:6])
                if not all(math.isfinite(v) for v in box):
                    raise ValueError('nonfinite')
                mot[(frame, tid, *box)] += 1
                mot_classes[row[7]] += 1
            except ValueError:
                issues['invalid_mot_row'] += 1
    return {
        'annotation_sha256': digest(json_path), 'mot_sha256': digest(mot_path),
        'tracks': len(data), 'json_track_fields': dict(fields),
        'json_box_records': sum(records.values()), 'mot_records': sum(mot.values()),
        'annotated_frame_indices': len(frames),
        'frame_index_range': [min(frames), max(frames)] if frames else None,
        'mot_column_8_values': dict(mot_classes),
        'json_only_records': sum((records - mot).values()),
        'mot_only_records': sum((mot - records).values()),
        'duplicate_json_records': sum(n - 1 for n in records.values() if n > 1),
        'geometry_assumption': 'xywh pixels, frame indices zero-based; compared with MOT export',
        'issues': dict(issues),
        'class_mapping_verified': False,
        'ready_for_training': False,
        'note': 'Tracking consistency is not detector class or event ground truth. '
                'Review field semantics, vehicle classes and geometry before any conversion. '
                'Keep all frames from this source in one split; do not count as student labels.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Use a new report path')
    import cv2
    video = args.source / 'VNTraffic_Original-video.mp4'
    cap = cv2.VideoCapture(str(video))
    try:
        if not cap.isOpened():
            raise ValueError('Cannot open original video')
        width, height, count = (int(cap.get(key)) for key in
                                (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT,
                                 cv2.CAP_PROP_FRAME_COUNT))
    finally:
        cap.release()
    if min(width, height, count) <= 0:
        raise ValueError('Invalid video metadata')
    report = inspect_labels(args.source / 'VNTraffic_GroundTruth.json',
                            args.source / 'VNTraffic_GroundTruth.txt', width, height, count)
    report['video'] = {'sha256': digest(video), 'width': width, 'height': height,
                       'reported_frames': count, 'full_decode_performed': False}
    report['source'] = json.loads((args.source / 'source.json').read_text(encoding='utf-8'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

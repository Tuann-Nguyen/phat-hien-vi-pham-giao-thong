"""Validate YOLO labels against supported class IDs; no image quality claims."""
import argparse
import csv
import math
from pathlib import Path
import yaml

TARGET_CLASSES = ['car', 'motorcycle']
AUXILIARY_CLASSES = ['car', 'motorcycle', 'person', 'other_vehicle']
SUPPORTED_CLASS_SCHEMAS = (TARGET_CLASSES, AUXILIARY_CLASSES)


def _normalize_names(names):
    if isinstance(names, dict):
        if set(names) != set(range(len(names))):
            return None
        return [names[k] for k in range(len(names))]
    return list(names) if isinstance(names, list) else None


def _count_yolo_boxes(path, class_count):
    """Validate finite normalized YOLO bbox lines for one label file; return (all_boxes, target_boxes)."""
    all_boxes = 0
    target_boxes = 0
    for line_no, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        try:
            values = [float(v) for v in line.split()]
            if len(values) != 5 or not all(math.isfinite(v) for v in values):
                raise ValueError()
            cls, x, y, w, h = values
            if cls != int(cls) or not 0 <= cls < class_count:
                raise ValueError()
            if not 0 <= x <= 1 or not 0 <= y <= 1 or not 0 < w <= 1 or not 0 < h <= 1:
                raise ValueError()
            if x - w / 2 < -1e-5 or x + w / 2 > 1.00001 or y - h / 2 < -1e-5 or y + h / 2 > 1.00001:
                raise ValueError()
        except ValueError as exc:
            raise ValueError(f'{path.name}:{line_no}: nhãn YOLO không hợp lệ') from exc
        all_boxes += 1
        if int(cls) in (0, 1):
            target_boxes += 1
    return all_boxes, target_boxes


def audit_training_labels(manifest, data_yaml):
    """Every listed image needs an explicit label file, including negatives."""
    manifest = Path(manifest)
    spec = yaml.safe_load(Path(data_yaml).read_text(encoding='utf-8'))
    names = _normalize_names(spec.get('names') if isinstance(spec, dict) else None)
    if names not in SUPPORTED_CLASS_SCHEMAS:
        return {'valid': False, 'errors': ['Thứ tự lớp chuẩn phải là car, motorcycle (hoặc kèm person, other_vehicle)'], 'boxes': 0}
    errors = []
    boxes = 0
    target_boxes = 0
    images = 0
    with manifest.open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        relative = Path(row['image_path'])
        if len(relative.parts) < 3 or relative.parts[0] != 'images':
            errors.append('Cần cấu trúc images/<split> và labels/<split>')
            continue
        label = manifest.parent / Path('labels', *relative.parts[1:]).with_suffix('.txt')
        if not label.is_file():
            errors.append(f'Thiếu nhãn: {label.name}')
            continue
        try:
            all_count, target_count = _count_yolo_boxes(label, len(names))
            boxes += all_count
            target_boxes += target_count
            images += 1
        except ValueError as exc:
            errors.append(str(exc))
    if not boxes:
        errors.append('Không có khung bao phương tiện')
    elif not target_boxes:
        errors.append('Không có khung bao car/motorcycle mục tiêu')
    return {'valid': not errors, 'images': images, 'boxes': boxes, 'target_boxes': target_boxes, 'errors': errors}


def validate_labels(labels_dir, names):
    normalized = _normalize_names(names)
    if not normalized:
        return {'valid': False, 'boxes': 0, 'errors': ['Danh sách tên lớp không hợp lệ']}
    errors = []
    boxes = 0
    for path in Path(labels_dir).rglob('*.txt'):
        try:
            count, _ = _count_yolo_boxes(path, len(normalized))
            boxes += count
        except ValueError as exc:
            errors.append(str(exc))
    return {'valid': not errors and boxes > 0, 'boxes': boxes, 'errors': errors or ([] if boxes else ['Không có khung bao để kiểm tra'])}


if __name__=='__main__':
    import json
    p=argparse.ArgumentParser();p.add_argument('labels');p.add_argument('--data',required=True);args=p.parse_args()
    names=yaml.safe_load(Path(args.data).read_text(encoding='utf-8'))['names']
    result=validate_labels(args.labels,names);print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['valid'] else 1)

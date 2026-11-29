"""Read-only check of Labelme rectangle drafts beside the student kit's PNGs."""
import argparse
import base64
import csv
import hashlib
import io
import json
import math
from pathlib import Path

from PIL import Image


def boxes(doc, path):
    with Image.open(path) as image:
        w, h = image.size
        if (doc['imagePath'], doc['imageWidth'], doc['imageHeight']) != (path.name, w, h):
            raise ValueError('imagePath or dimensions differ from source')
        if doc.get('imageData') is not None:
            raw = base64.b64decode(doc['imageData'], validate=True)
            with Image.open(io.BytesIO(raw)) as embedded:
                if embedded.size != image.size or embedded.convert('RGB').tobytes() != image.convert('RGB').tobytes():
                    raise ValueError('embedded pixels differ from source')
    shapes = doc['shapes']
    if not isinstance(shapes, list) or not shapes:
        raise ValueError('no boxes saved; check the draft')
    for i, shape in enumerate(shapes, 1):
        if shape['label'] not in ('car', 'motorcycle') or shape['shape_type'] != 'rectangle':
            raise ValueError(f'box {i}: expected car/motorcycle rectangle')
        (x1, y1), (x2, y2) = shape['points']
        if not all(type(v) in (float, int) and math.isfinite(v) for v in (x1, y1, x2, y2)) or not (
                0 <= min(x1, x2) < max(x1, x2) <= w and 0 <= min(y1, y2) < max(y1, y2) <= h):
            raise ValueError(f'box {i}: invalid coordinates')
    return len(shapes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    kit = parser.parse_args().kit
    with (kit / 'frames.csv').open(encoding='utf-8-sig', newline='') as src:
        rows = list(csv.DictReader(src))
    checked = pending = errors = 0
    expected = set()
    for row in rows:
        path = kit / row['image']
        label = path.with_suffix('.json')
        expected.add(label)
        try:
            if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
                raise ValueError('source hash mismatch')
            if not label.exists():
                pending += 1
                continue
            n = boxes(json.loads(label.read_text(encoding='utf-8-sig')), path)
            print(f'{label.name}: {n} boxes')
            checked += 1
        except (ValueError, TypeError, KeyError, OSError) as exc:
            errors += 1
            print(f'{path.name}: {exc}')
    for extra in sorted(set((kit / 'images').glob('*.json')) - expected):
        errors += 1
        print(f'{extra.name}: no matching manifest entry')
    print(f'checked={checked} pending={pending} errors={errors}')
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())

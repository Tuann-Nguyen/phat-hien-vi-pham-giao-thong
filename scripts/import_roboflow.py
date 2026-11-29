"""Bind a manually annotated, UNTRANSFORMED YOLO ZIP back to source groups.

Use original images, not Roboflow's random splits or reencoded images. Requires
an explicit confirmation: no resize/letterbox/crop/augmentation/rotation applied.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile
import zipfile
import yaml

CLASSES = ['car', 'motorcycle']


def label_key(name):
    stem = PurePosixPath(name).stem.split('.rf.')[0]
    return re.sub(r'_(jpg|jpeg|png)$', '', stem, flags=re.I)


def remap_labels(content, names, polygon_to_box=False, stats=None):
    lines = []
    for index, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        try:
            values = [float(v) for v in line.split()]
            if not values or not all(math.isfinite(v) for v in values):
                raise ValueError()
            cls=values[0]
            if cls != int(cls) or not 0 <= cls < len(names):
                raise ValueError()
            if len(values)==5:
                _,x,y,w,h=values
            elif polygon_to_box and len(values)>=7 and len(values)%2==1:
                # YOLO segment row: class x1 y1 ... xn yn, all normalized.
                points=list(zip(values[1::2],values[2::2]))
                if any(not 0<=v<=1 for v in values[1:]) or len(set(points))<3:
                    raise ValueError()
                area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))) / 2
                if area<=1e-12:
                    raise ValueError()
                left=min(p[0] for p in points);right=max(p[0] for p in points)
                top=min(p[1] for p in points);bottom=max(p[1] for p in points)
                x,y,w,h=(left+right)/2,(top+bottom)/2,right-left,bottom-top
                if stats is not None:
                    stats['converted_polygons']=stats.get('converted_polygons',0)+1
            else:
                raise ValueError()
            if not 0 < w <= 1 or not 0 < h <= 1 or not w/2-1e-6 <= x <= 1-w/2+1e-6 or not h/2-1e-6 <= y <= 1-h/2+1e-6:
                raise ValueError()
            lines.append(f'{CLASSES.index(names[int(cls)])} {x:.10g} {y:.10g} {w:.10g} {h:.10g}')
        except (ValueError, OverflowError) as exc:
            raise ValueError(f'Nhãn YOLO sai ở dòng {index}') from exc
    return '\n'.join(lines) + ('\n' if lines else '')


def assemble(batches, exports, output, confirm_untransformed=False, polygon_to_box=False):
    if not confirm_untransformed:
        raise ValueError('Cần xác nhận version không resize, crop, letterbox, rotate hoặc augmentation.')
    if len(batches) != len(exports) or not batches:
        raise ValueError('Mỗi batch phải có đúng một ZIP nhãn.')
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Thư mục đích đã tồn tại; dùng phiên bản mới để giữ dữ liệu cũ.')
    planned = []; filenames = set(); groups = {}; source_hashes = {}; image_splits = {}; conversion_stats={}
    for batch, archive in zip(batches, exports):
        batch = Path(batch).resolve(); archive = Path(archive)
        with (batch/'sources.csv').open(encoding='utf-8-sig', newline='') as file:
            rows = list(csv.DictReader(file))
        if not rows:
            raise ValueError('Batch trống')
        export_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
        with zipfile.ZipFile(archive) as zip_file:
            files = [i for i in zip_file.infolist() if not i.is_dir()]
            if len(files) > 100000 or sum(i.file_size for i in files) > 4*1024**3:
                raise ValueError('ZIP vượt giới hạn đọc an toàn')
            # Never extract paths from ZIP. Read bounded label/YAML entries only.
            specs = [i for i in files if PurePosixPath(i.filename).name == 'data.yaml']
            if len(specs) != 1 or specs[0].file_size > 1024*1024:
                raise ValueError('ZIP cần đúng một data.yaml')
            spec = yaml.safe_load(zip_file.read(specs[0]))
            names = spec.get('names') if isinstance(spec, dict) else None
            if isinstance(names, dict):
                if set(names) != set(range(len(names))):
                    raise ValueError('ID lớp phải liên tiếp từ 0')
                names = [names[k] for k in sorted(names)]
            if not isinstance(names, list) or len(names) != 2 or set(names) != set(CLASSES):
                raise ValueError('Tên lớp phải đúng car và motorcycle')
            labels = {}
            for item in files:
                path = PurePosixPath(item.filename)
                if path.suffix.lower() == '.txt' and 'labels' in path.parts:
                    key = label_key(item.filename)
                    if key in labels or item.file_size > 10*1024*1024:
                        raise ValueError('Nhãn trùng/ảnh augmentation hoặc tệp nhãn quá lớn')
                    labels[key] = remap_labels(zip_file.read(item).decode('utf-8-sig'), names, polygon_to_box, conversion_stats)
            expected = {Path(r['image_path']).stem for r in rows}
            if set(labels) != expected:
                raise ValueError(f'Ảnh/nhãn không khớp batch: thiếu {len(expected-set(labels))}, thừa {len(set(labels)-expected)}. Ảnh âm tính cần tệp nhãn rỗng rõ ràng.')
        for row in rows:
            image = (batch/row['image_path']).resolve()
            if not image.is_relative_to(batch) or not image.is_file():
                raise ValueError('Ảnh nguồn không hợp lệ')
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            if digest != row['sha256']:
                raise ValueError('Ảnh nguồn bị thay đổi so với manifest')
            split = row['split']; group = row['source_video']
            if split not in ('train','val','test') or not group or not row['license'] or not row['source_url']:
                raise ValueError('Thiếu nguồn/giấy phép hoặc split sai')
            for key, table in [(group, groups), (row.get('source_sha256'), source_hashes), (digest, image_splits)]:
                if key and key in table and table[key] != split:
                    raise ValueError('Rò rỉ video nguồn/ảnh giữa train, val, test')
                if key:
                    table[key] = split
            if image.stem in filenames:
                raise ValueError('Tên ảnh trùng giữa các batch')
            filenames.add(image.stem)
            copied = dict(row, image_path=f'images/{split}/{image.name}', annotation_status='manual_import_pending_visual_review', export_sha256=export_hash)
            planned.append((image, labels[image.stem], copied))
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.dataset-import-', dir=output.parent))
    try:
        for split in ('train','val','test'):
            (staging/'images'/split).mkdir(parents=True)
            (staging/'labels'/split).mkdir(parents=True)
        for image, text, row in planned:
            shutil.copyfile(image, staging/row['image_path'])
            (staging/'labels'/row['split']/(image.stem+'.txt')).write_text(text, encoding='utf-8')
        fields = sorted(set().union(*(r.keys() for _,_,r in planned)))
        with (staging/'sources.csv').open('w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fields); writer.writeheader()
            writer.writerows(r for _,_,r in planned)
        (staging/'data.yaml').write_text(yaml.safe_dump({'train':'images/train','val':'images/val','test':'images/test','names':CLASSES}, sort_keys=False), encoding='utf-8')
        counts = {s:sum(r['split']==s for _,_,r in planned) for s in ('train','val','test')}
        report = {'images':len(planned), 'counts':counts, 'ready_for_training':False,
                  'next':'Rà soát nhãn trực quan, bổ sung nguồn độc lập cho tập trống, chạy validate_dataset và kiểm tra nhãn trước train.',
                  'geometry_confirmation':'User confirms export without preprocessing or augmentation; normalized boxes mapped to original images.'}
        report['label_conversion']={'polygon_to_box_enabled':polygon_to_box,
                                    'converted_polygons':conversion_stats.get('converted_polygons',0),
                                    'method':'normalized polygon min/max to axis-aligned bounding box; no new objects generated'}
        (staging/'import-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        staging.rename(output)
        return report
    finally:
        if staging.exists():
            if staging.resolve().parent != output.parent:
                raise RuntimeError('Không dọn thư mục tạm ngoài thư mục đích đã xác minh')
            shutil.rmtree(staging)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--batch', action='append', required=True)
    parser.add_argument('--export', action='append', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--confirm-untransformed', action='store_true')
    parser.add_argument('--polygon-to-box', action='store_true', help='Explicitly convert YOLO segment polygons into detection boxes; review visually afterwards')
    args = parser.parse_args()
    print(json.dumps(assemble(args.batch, args.export, args.output, args.confirm_untransformed,args.polygon_to_box), ensure_ascii=True, indent=2))

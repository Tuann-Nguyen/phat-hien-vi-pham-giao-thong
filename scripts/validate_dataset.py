"""Audit source-group splits and exact duplicates before training.

Manifest CSV: image_path,source_video,split,sha256,license,source_url.
Paths are relative to manifest directory. This validates provenance/split only,
not visual label quality or near-duplicates.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def validate(path, data_yaml=None):
    path=Path(path)
    errors=[]
    groups={}
    source_groups={}
    hashes={}
    counts={}
    seen_images=set()
    listed={split:set() for split in ['train','val','test']}
    with path.open(encoding='utf-8-sig',newline='') as file:
        reader=csv.DictReader(file)
        required={'image_path','source_video','split','sha256','license','source_url'}
        if not required.issubset(reader.fieldnames or []):
            return {'valid':False,'errors':['Thiếu cột: '+', '.join(sorted(required-set(reader.fieldnames or [])))],'counts':{}}
        has_source_group='source_group' in (reader.fieldnames or [])
        for i,row in enumerate(reader,2):
            split=row['split'];group=row['source_video'].strip()
            if split not in ['train','val','test']:
                errors.append(f'Dòng {i}: split không hợp lệ')
            if not group:
                errors.append(f'Dòng {i}: thiếu nguồn/phiên ghi hình')
            elif group in groups and groups[group]!=split:
                errors.append(f'Dòng {i}: nguồn {group} xuất hiện ở nhiều tập')
            groups[group]=split
            if has_source_group:
                sg=(row.get('source_group') or '').strip()
                if not sg:
                    errors.append(f'Dòng {i}: thiếu source_group')
                elif sg in source_groups and source_groups[sg]!=split:
                    errors.append(f'Dòng {i}: source_group {sg} xuất hiện ở nhiều tập')
                if sg:
                    source_groups[sg]=split
            for field in ['license','source_url']:
                if not row[field].strip(): errors.append(f'Dòng {i}: thiếu {field}')
            image=(path.parent/row['image_path']).resolve()
            if not image.is_file():
                errors.append(f'Dòng {i}: không tìm thấy ảnh')
                continue
            if image in seen_images:
                errors.append(f'Dòng {i}: ảnh bị lặp trong manifest: {row["image_path"]}')
            seen_images.add(image)
            digest=hashlib.sha256(image.read_bytes()).hexdigest()
            if row['sha256'] and row['sha256'].lower()!=digest: errors.append(f'Dòng {i}: hash không khớp')
            if digest in hashes and hashes[digest]!=split: errors.append(f'Dòng {i}: ảnh trùng giữa các tập')
            hashes[digest]=split
            counts[split]=counts.get(split,0)+1
            if split in listed: listed[split].add(image)
    for split in ['train','val','test']:
        if counts.get(split,0)==0: errors.append(f'Tập {split} trống')
    if data_yaml is not None:
        import yaml
        data_path=Path(data_yaml).resolve()
        spec=yaml.safe_load(data_path.read_text(encoding='utf-8'))
        if not isinstance(spec,dict):
            errors.append('data.yaml không phải cấu hình hợp lệ')
        else:
            base=Path(spec.get('path') or data_path.parent)
            if not base.is_absolute(): base=(data_path.parent/base).resolve()
            suffixes={'.jpg','.jpeg','.png','.bmp','.tif','.tiff','.webp'}
            for split in ['train','val','test']:
                found=set()
                entries=spec.get(split,[])
                if entries is None:
                    entries=[]
                entries=entries if isinstance(entries,list) else [entries]
                for entry in entries:
                    if not isinstance(entry, str) or not entry.strip():
                        errors.append(f'data.yaml: đường dẫn {split} rỗng hoặc không hợp lệ: {entry}')
                        continue
                    target=(base/entry).resolve()
                    if target.is_dir():
                        found.update(p.resolve() for p in target.rglob('*') if p.suffix.lower() in suffixes)
                    elif target.is_file() and target.suffix=='.txt':
                        for line in target.read_text(encoding='utf-8').splitlines():
                            if line.strip():
                                item=Path(line.strip())
                                found.add((target.parent/item).resolve() if not item.is_absolute() else item.resolve())
                    else:
                        errors.append(f'data.yaml: đường dẫn {split} không hợp lệ: {entry}')
                if found!=listed[split]:
                    errors.append(f'data.yaml: ảnh tập {split} không khớp manifest (YAML {len(found)}, manifest {len(listed[split])})')
    return {'valid':not errors,'errors':errors,'counts':counts,'limitations':['Không kiểm tra nhãn sai hoặc ảnh gần trùng; cần kiểm tra thủ công.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('--data',help='Bind audit to YOLO YAML train/val/test paths');args=p.parse_args()
    result=validate(args.manifest,args.data);print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['valid'] else 1)

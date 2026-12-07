"""Build an audited, portable diagnostic Colab ZIP without starting training."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import platform
import sys
import uuid
import zipfile

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.validate_dataset import validate
from scripts.validate_training_labels import SUPPORTED_CLASS_SCHEMAS, _normalize_names, audit_training_labels

SPLITS = ('train', 'val', 'test')
ZIP_NAME = 'trafficcam-colab-pilot.zip'
SCOPE = ('Diagnostic pilot only. Exceptional approximately 90.6/6.1/3.3 split; '
         'NOT official 70/15/15 and NOT a final test. No training or metrics claimed. '
         'Image count >=2000 meets numeric scale only; provenance, temporal event '
         'ground truth, video sufficiency and final split remain open.')


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')


def digest_stream(stream):
    digest = hashlib.sha256()
    size = 0
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        digest.update(block)
        size += len(block)
    return {'sha256': digest.hexdigest(), 'bytes': size}


def file_identity(path):
    with Path(path).open('rb') as stream:
        return digest_stream(stream)


def safe_relative(value):
    """Reject Windows paths even when packaging/verifying on Linux."""
    path = PurePosixPath(value)
    if (not value or '\\' in value or ':' in value or path.is_absolute()
            or PureWindowsPath(value).drive or any(p in ('', '.', '..') for p in value.split('/'))):
        raise ValueError(f'Unsafe relative path: {value}')
    return path


def local_file(base, relative):
    path = base.joinpath(*safe_relative(relative).parts)
    if not path.resolve().is_relative_to(base.resolve()) or not path.is_file():
        raise ValueError(f'Missing or escaping source file: {relative}')
    return path


def audit_dataset(dataset):
    """Audit containment before calling legacy validators that resolve CSV paths."""
    from PIL import Image
    dataset = Path(dataset).resolve()
    manifest, data = dataset / 'sources.csv', dataset / 'data.yaml'
    with manifest.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    required = {'image_path', 'source_video', 'source_group', 'split', 'sha256', 'license', 'source_url'}
    if not required.issubset(fields or []):
        raise ValueError('Manifest missing required provenance/source_group columns')
    groups = {key: {} for key in ('source_video', 'source_group')}
    seen, files, counts = set(), {}, Counter()
    class_boxes = Counter()
    for row in rows:
        relative = safe_relative(row['image_path'])
        split = row['split']
        if split not in SPLITS or len(relative.parts) < 3 or relative.parts[:2] != ('images', split):
            raise ValueError('Image must be images/<manifest split>/<name>')
        if str(relative).casefold() in seen:
            raise ValueError('Duplicate/case-colliding image path')
        seen.add(str(relative).casefold())
        for key, mapping in groups.items():
            group = row[key].strip()
            if not group or (group in mapping and mapping[group] != split):
                raise ValueError(f'{key} leakage or missing group: {group}')
            mapping[group] = split
        image = local_file(dataset, str(relative))
        label_relative = str(PurePosixPath('labels', *relative.parts[1:]).with_suffix('.txt'))
        label = local_file(dataset, label_relative)
        identity = file_identity(image)
        if identity['sha256'] != row['sha256'].lower():
            raise ValueError(f'Image hash differs from manifest: {relative}')
        with Image.open(image) as decoded:
            decoded.load()
            if min(decoded.size) < 1:
                raise ValueError(f'Undecodable image: {relative}')
        files['dataset/' + str(relative)] = (image, identity)
        files['dataset/' + label_relative] = (label, file_identity(label))
        for line in label.read_text(encoding='utf-8-sig').splitlines():
            if line.strip():
                class_boxes[line.split()[0]] += 1
        counts[split] += 1
    audit = validate(manifest, data)
    labels = audit_training_labels(manifest, data)
    if not audit['valid'] or not labels['valid']:
        raise ValueError(json.dumps({'manifest': audit, 'labels': labels}, ensure_ascii=False))
    pcts = {s: round(100 * counts[s] / len(rows), 3) for s in SPLITS}
    scope_desc = (
        f"Group-disjoint TrafficCAM dataset ({pcts['train']}% / {pcts['val']}% / {pcts['test']}%, "
        f"{len(rows)} images). Not random-split; preserves zero source_group/source_video leakage. "
        "License unknown; internal academic H02 use only; author labels preserved."
    )
    return rows, fields, files, {
        'scope': scope_desc, 'images': len(rows), 'split_images': dict(counts),
        'split_percent': pcts,
        'source_videos': len(groups['source_video']), 'source_groups': len(groups['source_group']),
        'group_assignments': groups['source_group'], 'group_leakage': False,
        'class_boxes': dict(class_boxes), 'manifest_audit': audit, 'label_audit': labels,
        'licenses': dict(Counter(r['license'] for r in rows)),
        'annotation_origins': dict(Counter(r.get('annotation_origin', 'unspecified') for r in rows)),
        'limitations': ['No near-duplicate or visual-label correctness certification',
                        'Source identifiers do not prove independent continuous videos',
                        'Author labels are not student labels or temporal event GT',
                        'LMV to car provisional; MotorBike to motorcycle retains rider extents',
                        'Unknown license remains unknown; local academic pilot, not redistribution clearance'],
    }


def verify_zip(path):
    """CRC, exact inventory, content hashes and manifest/image/label readback."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        for name in names:
            safe_relative(name)
        if len(set(n.casefold() for n in names)) != len(names):
            raise ValueError('Duplicate ZIP members')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC failed')
        inventory = json.loads(archive.read('PACKAGE_INVENTORY.json'))
        if set(names) != set(inventory) | {'PACKAGE_INVENTORY.json'}:
            raise ValueError('ZIP inventory/list differs')
        for name, expected in inventory.items():
            with archive.open(name) as stream:
                actual = digest_stream(stream)
            if actual != expected:
                raise ValueError(f'ZIP hash/byte count mismatch: {name}')
        rows = list(csv.DictReader(io.StringIO(archive.read('dataset/sources.csv').decode('utf-8-sig'))))
        expected_images, expected_labels = set(), set()
        groups = {key: {} for key in ('source_video', 'source_group')}
        for row in rows:
            relative = safe_relative(row['image_path'])
            image = 'dataset/' + str(relative)
            label = 'dataset/' + str(PurePosixPath('labels', *relative.parts[1:]).with_suffix('.txt'))
            if image not in inventory or label not in inventory or inventory[image]['sha256'] != row['sha256'].lower():
                raise ValueError('ZIP manifest image/label binding differs')
            expected_images.add(image)
            expected_labels.add(label)
            for key, mapping in groups.items():
                group = row[key].strip()
                if not group or (group in mapping and mapping[group] != row['split']):
                    raise ValueError(f'ZIP {key} leakage')
                mapping[group] = row['split']
        if expected_images != {n for n in names if n.startswith('dataset/images/')} or expected_labels != {n for n in names if n.startswith('dataset/labels/')}:
            raise ValueError('ZIP dataset list differs from manifest')
        import yaml
        spec = yaml.safe_load(archive.read('dataset/data.yaml'))
        if (not isinstance(spec, dict)
                or set(spec) - {'train', 'val', 'test', 'names', 'nc'}
                or spec.get('train') != 'images/train'
                or spec.get('val') != 'images/val'
                or spec.get('test') != 'images/test'
                or _normalize_names(spec.get('names')) not in SUPPORTED_CLASS_SCHEMAS):
            raise ValueError('ZIP YAML is not the portable audited spec')
    return {'crc_valid': True, 'inventory_hashes_valid': True, 'manifest_readback_valid': True,
            'members': len(names), 'images': len(expected_images), 'labels': len(expected_labels),
            'uncompressed_bytes': sum(item['bytes'] for item in inventory.values())}


def package_training(dataset, output, project=ROOT, zip_name=ZIP_NAME):
    dataset, output, project = [Path(p).resolve() for p in (dataset, output, project)]
    if output.exists():
        raise FileExistsError(f'Refusing existing output: {output}')
    if not output.parent.is_dir():
        raise ValueError('Output parent must already exist')
    rows, fields, files, report = audit_dataset(dataset)
    # Explicit allowlist: no raw ZIPs, weights, runtime, credentials, caches or run output.
    for folder in ('scripts', 'traffic_violation'):
        for source in sorted((project / folder).glob('*.py')):
            files[f'{folder}/{source.name}'] = (source, file_identity(source))
    for name in ('pyproject.toml', 'notebooks/train_colab.ipynb', 'docs/history/COLAB_PILOT_20261119.md'):
        source = local_file(project, name)
        files[name] = (source, file_identity(source))
    dataset_inputs = ['sources.csv', 'import-report.json', 'REVIEW_SCOPE.md']
    if (dataset / 'transformations.json').is_file():
        dataset_inputs.append('transformations.json')
    for name in dataset_inputs:
        source = local_file(dataset, name)
        files['dataset/' + name] = (source, file_identity(source))
    # Hash the local reference material without embedding original author JSON/images twice.
    references = {}
    for row in rows:
        relative = row.get('preserved_annotation_path')
        if relative:
            reference = local_file(dataset, relative)
            identity = file_identity(reference)
            if identity['sha256'] != row.get('annotation_sha256', '').lower():
                raise ValueError(f'Author annotation hash differs: {relative}')
            references[relative] = identity
    versions = {}
    for name in ('ultralytics', 'torch', 'torchvision', 'numpy', 'Pillow', 'PyYAML', 'opencv-python'):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    report_inputs = ['sources.csv', 'data.yaml', 'import-report.json', 'REVIEW_SCOPE.md']
    if (dataset / 'transformations.json').is_file():
        report_inputs.append('transformations.json')
    report['source_inputs'] = {name: file_identity(dataset / name) for name in report_inputs}
    report['local_reference_policy'] = ('Original author JSON retained locally under dataset originals/annotations; '
                                        'manifest annotation paths are provenance references, not bundled training dependencies. '
                                        'Retain source acquisition archives and selection records locally; do not delete them.')
    report['local_reference_annotations'] = len(references)
    notebook = json.loads((project / 'notebooks/train_colab.ipynb').read_text(encoding='utf-8'))
    if any(cell.get('outputs') or cell.get('execution_count') is not None for cell in notebook['cells'] if cell['cell_type'] == 'code'):
        raise ValueError('Notebook must have no saved execution output')
    import yaml
    source_spec = yaml.safe_load((dataset / 'data.yaml').read_text(encoding='utf-8'))
    zip_names = _normalize_names(source_spec.get('names') if isinstance(source_spec, dict) else None)
    if zip_names not in SUPPORTED_CLASS_SCHEMAS:
        raise ValueError('Dataset YAML names must match supported audited schemas')
    portable_yaml = yaml.safe_dump(
        {'train': 'images/train', 'val': 'images/val', 'test': 'images/test', 'names': zip_names},
        sort_keys=False,
    ).encode('utf-8')
    generated = {
        'dataset/data.yaml': portable_yaml,
        'PACKAGE_REPORT.json': json_bytes(report),
        'LOCAL_REFERENCE_HASHES.json': json_bytes(references),
        'ENVIRONMENT.json': json_bytes({'python': platform.python_version(), 'packages': versions,
                                       'note': 'Packaging host metadata, not Colab/GPU training environment; requirements in pyproject.toml'}),
        'README.md': b'# TrafficCAM Colab diagnostic pilot\n\nRead docs/history/COLAB_PILOT_20261119.md before running the notebook.\n',
    }
    inventory = {name: identity for name, (_, identity) in files.items()}
    inventory.update({name: {'sha256': hashlib.sha256(value).hexdigest(), 'bytes': len(value)} for name, value in generated.items()})
    generated['PACKAGE_INVENTORY.json'] = json_bytes(inventory)
    output.mkdir(exist_ok=False)
    temporary = output / ('.' + uuid.uuid4().hex + '.zip.tmp')
    final = output / zip_name
    try:
        with temporary.open('xb') as stream:
            with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as archive:
                for name, (source, expected) in sorted(files.items()):
                    archive.write(source, name)
                for name, value in sorted(generated.items()):
                    archive.writestr(name, value)
            stream.flush()
            os.fsync(stream.fileno())
        verification = verify_zip(temporary)
        # Hard-link publication is atomic and fails if the destination exists,
        # including on POSIX where rename() would silently replace it.
        os.link(temporary, final)
        temporary.unlink()
        receipt = {'zip': zip_name, **file_identity(final), **verification,
                   'split_images': report['split_images'], 'split_percent': report['split_percent'],
                   'class_boxes': report['class_boxes'], 'source_groups': report['source_groups'],
                   'scope': report['scope']}
        with (output / 'PACKAGE_RECEIPT.json').open('x', encoding='utf-8') as stream:
            stream.write(json_bytes(receipt).decode('utf-8'))
        with (output / 'FILE_INVENTORY.json').open('x', encoding='utf-8') as stream:
            stream.write(json_bytes(inventory).decode('utf-8'))
        return receipt
    finally:
        if temporary.exists():
            temporary.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--zip-name', default=ZIP_NAME, help='Output ZIP filename inside --output directory')
    parser.add_argument('--verify', type=Path, help='Read-only ZIP CRC/inventory/manifest verification')
    args = parser.parse_args()
    if args.verify:
        result = verify_zip(args.verify)
    else:
        if not args.dataset or not args.output:
            parser.error('--dataset and --output are required when building')
        result = package_training(args.dataset, args.output, zip_name=args.zip_name)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

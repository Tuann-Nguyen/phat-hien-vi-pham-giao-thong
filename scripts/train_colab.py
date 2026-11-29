"""Train two baselines; resume only locally recorded, hash-bound checkpoints.

Legacy/unrecorded checkpoints fail closed. Keep the output directory and dataset
at their recorded absolute paths when resuming (including after a Colab restart).
Resume recovers the two-model plan, skipping verified completed baselines and
continuing or starting pending ones. Use only one invocation per output at a time.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import inspect
import json
import math
from pathlib import Path
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.evaluate_detectors import sha256_file, environment, _write_record
from scripts.validate_dataset import validate
from scripts.validate_training_labels import _normalize_names, audit_training_labels

OPTIMIZERS = ('auto', 'SGD', 'Adam', 'AdamW', 'RMSProp')
AUG_PRESETS = ('traffic-domain-v2',)


def _json_value(value):
    return json.loads(json.dumps(value, default=str, allow_nan=False))


def _dataset(data, manifest):
    """Hash actual bytes, not optional manifest digests or label file sizes."""
    import yaml

    audit = validate(manifest, data)
    labels = audit_training_labels(manifest, data)
    if not audit['valid'] or not labels['valid']:
        raise ValueError(json.dumps({'audit': audit, 'label_audit': labels}, ensure_ascii=False))
    raw_spec = yaml.safe_load(Path(data).read_text(encoding='utf-8'))
    names = _normalize_names(raw_spec.get('names') if isinstance(raw_spec, dict) else None) or ['car', 'motorcycle']
    grouped = {split: [] for split in ('train', 'val', 'test')}
    train_meta = {}
    files = []
    with manifest.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    for row in sorted(rows, key=lambda item: (item['split'], item['image_path'])):
        relative = Path(row['image_path'])
        image = (manifest.parent / relative).resolve()
        label = (manifest.parent / Path('labels', *relative.parts[1:])).with_suffix('.txt').resolve()
        # Ultralytics derives labels by replacing the final /images/ component.
        parts = list(image.parts)
        if 'images' not in parts:
            raise ValueError('Image must resolve beneath images/<split>')
        index = len(parts) - 1 - parts[::-1].index('images')
        parts[index] = 'labels'
        if Path(*parts).with_suffix('.txt').resolve() != label:
            raise ValueError('Resolved image and audited label paths disagree')
        grouped[row['split']].append(str(image))
        if row['split'] == 'train':
            cls_ids = {
                int(float(line.split()[0]))
                for line in label.read_text(encoding='utf-8-sig').splitlines()
                if line.strip()
            }
            train_meta[str(image)] = {
                'source_group': (row.get('source_group') or row['source_video']).strip(),
                'source_video': row['source_video'].strip(),
                'class_ids': cls_ids,
            }
        files.append([row['split'], str(image), sha256_file(image), str(label), sha256_file(label)])
    identity = {'data': str(data), 'data_sha256': sha256_file(data),
                'manifest': str(manifest), 'manifest_sha256': sha256_file(manifest),
                'files': files}
    identity['sha256'] = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    return identity, grouped, audit, labels, names, train_meta


def _parse_rfs_rules(rules, names):
    parsed = []
    for item in rules or ():
        parts = [p.strip() for p in str(item).split(':')]
        if len(parts) != 3 or not parts[0] or parts[1] not in names:
            raise ValueError(f'Invalid --rfs-repeat spec (expected GROUP:CLASS:FACTOR): {item}')
        try:
            factor = int(parts[2])
        except ValueError as exc:
            raise ValueError(f'Invalid repeat factor in --rfs-repeat: {item}') from exc
        if not 2 <= factor <= 10:
            raise ValueError(f'RFS repeat factor must be 2..10: {item}')
        parsed.append((parts[0], names.index(parts[1]), factor))
    return parsed


def _build_aug_preset(name):
    if name is None:
        return None
    if name not in AUG_PRESETS:
        raise ValueError(f'Unsupported --aug-preset: {name}')
    try:
        import albumentations as A
    except ImportError as exc:
        raise ValueError(f'albumentations is required for --aug-preset {name}') from exc
    ic_params = inspect.signature(A.ImageCompression.__init__).parameters
    comp = (
        A.ImageCompression(quality_range=(35, 85), p=0.25)
        if 'quality_range' in ic_params
        else A.ImageCompression(quality_lower=35, quality_upper=85, p=0.25)
    )
    transforms = [
        A.GaussianBlur(blur_limit=(3, 5), p=0.15),
        A.MotionBlur(blur_limit=(3, 5), p=0.10),
        comp,
        A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.25),
        A.RandomGamma(gamma_limit=(80, 120), p=0.15),
        A.CLAHE(clip_limit=2.0, p=0.10),
        A.ToGray(p=0.05),
    ]
    return [A.to_dict(t) for t in transforms]


def _snapshot(directory, grouped, *, names=None, train_meta=None, rfs_rules=None):
    """Never pass source YAML download hooks or ambiguous relative paths to YOLO."""
    import yaml
    names = list(names) if names else ['car', 'motorcycle']
    spec = {'names': names, 'nc': len(names)}
    artifacts = {}
    parsed_rfs = _parse_rfs_rules(rfs_rules, names)
    for split, images in grouped.items():
        effective = list(images)
        if split == 'train' and parsed_rfs and train_meta is not None:
            effective = []
            for image in images:
                meta = train_meta.get(image, {})
                repeat = 1
                for target_group, cls_id, factor in parsed_rfs:
                    if meta.get('source_group') == target_group and cls_id in meta.get('class_ids', ()):
                        repeat = max(repeat, factor)
                effective.extend([image] * repeat)
        listing = directory / (split + '.txt')
        listing.write_text('\n'.join(effective) + '\n', encoding='utf-8')
        spec[split] = str(listing)
        artifacts[str(listing)] = sha256_file(listing)
    path = directory / 'audited-data.yaml'
    path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding='utf-8')
    artifacts[str(path)] = sha256_file(path)
    return str(path), artifacts


def _check_artifacts(artifacts):
    for path, digest in artifacts.items():
        if not Path(path).is_file() or sha256_file(path) != digest:
            raise ValueError(f'Recorded training artifact missing or changed: {path}')


def _clear_label_caches(identity):
    # Ultralytics' on-disk label cache uses paths/file sizes, not label hashes.
    # cache=False disables image caching, not this annotation cache. Rebuild it
    # so a same-length label edit cannot silently use stale annotations.
    removed = []
    for path in sorted({str(Path(row[3]).parent.with_suffix('.cache')) for row in identity['files']}):
        cache = Path(path)
        if cache.is_file():
            cache.unlink()
            removed.append(path)
    return removed


def _resume_link(checkpoint, output, identity):
    if checkpoint.suffix.lower() != '.pt' or not checkpoint.is_file():
        raise ValueError('--resume requires an existing local .pt file; no download or latest-run lookup')
    sidecar = checkpoint.with_suffix('.pt.provenance.json')
    if not sidecar.is_file():
        raise ValueError('Checkpoint has no recorded provenance; start a fresh training run')
    link = json.loads(sidecar.read_text(encoding='utf-8'))
    if link.get('schema_version') != 1 or link.get('checkpoint') != str(checkpoint):
        raise ValueError('Unsupported provenance or checkpoint moved from recorded path')
    if sha256_file(checkpoint) != link['checkpoint_sha256']:
        raise ValueError('Checkpoint bytes differ from recorded checkpoint')
    binding_path = Path(link['binding'])
    _check_artifacts({str(binding_path): link['binding_sha256']})
    binding = json.loads(binding_path.read_text(encoding='utf-8'))
    if binding['output'] != str(output) or binding['dataset'] != identity:
        raise ValueError('Resume output/dataset differs from recorded run (images, labels, manifest or YAML)')
    if checkpoint.parent != Path(binding['run_dir']) / 'weights':
        raise ValueError('Checkpoint is not in its recorded model run')
    _check_artifacts(binding['artifacts'])
    settings = link['train_args']
    for key, value in binding['settings'].items():
        if settings.get(key) != value:
            raise ValueError(f'Checkpoint settings differ from run binding: {key}')
    return link, binding


def _verify_dataset_hashes(identity):
    """Verify recorded dataset bytes once per checkpoint instead of full manifest re-audits."""
    checks = [
        (identity['data'], identity['data_sha256']),
        (identity['manifest'], identity['manifest_sha256']),
    ]
    for _split, image, image_digest, label, label_digest in identity['files']:
        checks.append((image, image_digest))
        checks.append((label, label_digest))
    for path_str, expected in checks:
        path = Path(path_str)
        if not path.is_file() or sha256_file(path) != expected:
            raise ValueError('Dataset changed during training; checkpoint cannot be certified')


def _save_links(trainer, binding_path, identity, data, manifest):
    """Runs after checkpoint saves, so interrupted sessions have resumable proof."""
    _verify_dataset_hashes(identity)
    binding = json.loads(binding_path.read_text(encoding='utf-8'))
    _check_artifacts(binding['artifacts'])
    settings = _json_value(vars(trainer.args))
    if Path(settings.get('save_dir', '')).resolve() != Path(binding['run_dir']):
        raise ValueError('Effective trainer save directory differs from recorded run')
    for key, value in binding['settings'].items():
        if settings.get(key) != value:
            raise ValueError(f'Effective trainer setting differs from audited run: {key}')
    for checkpoint in (Path(binding['run_dir']) / 'weights').glob('*.pt'):
        sidecar = checkpoint.with_suffix('.pt.provenance.json')
        # Do not recertify an older epoch with the current epoch's arguments.
        digest = sha256_file(checkpoint)
        if sidecar.exists() and json.loads(sidecar.read_text(encoding='utf-8')).get('checkpoint_sha256') == digest:
            continue
        _write_record(sidecar, {'schema_version': 1, 'checkpoint': str(checkpoint),
                              'checkpoint_sha256': digest, 'binding': str(binding_path),
                              'binding_sha256': sha256_file(binding_path), 'train_args': settings})


def _completion_path(binding_path):
    return binding_path.with_name(binding_path.stem + '-completed.json')


def _completed(binding_path):
    receipt_path = _completion_path(binding_path)
    if not receipt_path.exists():
        return False
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    if receipt.get('status') != 'completed' or receipt.get('binding_sha256') != sha256_file(binding_path):
        raise ValueError('Completion receipt disagrees with recorded binding')
    if not receipt.get('checkpoints'):
        raise ValueError('Completion receipt has no checkpoint evidence')
    _check_artifacts(receipt['checkpoints'])
    return True


def _record_completion(binding, binding_path):
    weights = Path(binding['run_dir']) / 'weights'
    if not (weights / 'last.pt').is_file():
        raise ValueError('Training returned without last.pt; cannot record baseline completion')
    # Capture final bytes AFTER train() returns: Ultralytics may strip optimizer
    # state at normal completion, invalidating the earlier resumable sidecar.
    _write_record(_completion_path(binding_path), {
        'status': 'completed', 'binding_sha256': sha256_file(binding_path),
        'completed_at': datetime.now(timezone.utc).isoformat(),
        'checkpoints': {str(path): sha256_file(path) for path in weights.glob('*.pt')},
    })


def _recovery_jobs(output, identity, checkpoint):
    plan_path = output / 'experiment-plan.json'
    if not plan_path.is_file():
        _resume_link(checkpoint, output, identity)  # retain precise local/provenance errors
        raise ValueError('Recorded two-model experiment plan missing; cannot infer pending baselines')
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    if plan.get('schema_version') != 1 or plan.get('output') != str(output):
        raise ValueError('Unsupported or moved experiment plan')
    if set(plan.get('bindings', {})) != {'yolov8n', 'yolov8s'}:
        raise ValueError('Experiment plan must contain both baselines')
    bindings = []
    for name in ('yolov8n', 'yolov8s'):
        entry = plan['bindings'][name]
        path = Path(entry['path'])
        _check_artifacts({str(path): entry['sha256']})
        binding = json.loads(path.read_text(encoding='utf-8'))
        if binding['dataset'] != identity or binding['output'] != str(output):
            raise ValueError('Resume output/dataset differs from recorded run (images, labels, manifest or YAML)')
        if (binding['settings']['name'] != name or binding['run_dir'] != str(output / name)
                or binding.get('plan') != str(plan_path)):
            raise ValueError('Experiment plan binding points to an unexpected model run')
        _check_artifacts(binding['artifacts'])
        bindings.append((name, binding, path))
    if checkpoint.parent not in {Path(binding['run_dir']) / 'weights' for _, binding, _ in bindings}:
        _resume_link(checkpoint, output, identity)
        raise ValueError('Checkpoint is not part of the recorded two-model plan')
    if checkpoint.suffix.lower() != '.pt' or not checkpoint.is_file():
        raise ValueError('--resume requires an existing local .pt file; no download or latest-run lookup')
    jobs, skipped = [], []
    for name, binding, path in bindings:
        if _completed(path):
            skipped.append({'name': name, 'binding': str(path), 'status': 'already_completed'})
            continue
        run_dir = Path(binding['run_dir'])
        if checkpoint.parent == run_dir / 'weights':
            weights = checkpoint
        elif run_dir.exists():
            weights = run_dir / 'weights' / 'last.pt'
        else:
            jobs.append((name + '.pt', binding, path, None))
            continue
        link, _ = _resume_link(weights, output, identity)
        if link['binding'] != str(path):
            raise ValueError('Checkpoint binding is not the binding in the experiment plan')
        jobs.append((weights, binding, path, link))
    return jobs, skipped, bindings[0][1]['settings']


def _validate_float_opt(name, value, low, high, *, strict_low=False):
    if value is None:
        return
    if type(value) is bool or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValueError(f'{name} must be a finite number')
    val = float(value)
    if (val <= low if strict_low else val < low) or val > high:
        raise ValueError(f'{name} must be within [{low}, {high}]')


def run_training(data, manifest, output, *, epochs=None, batch=None, device=None, patience=None,
                 workers=None, close_mosaic=None, cos_lr=None, imgsz=None,
                 optimizer=None, lr0=None, weight_decay=None, warmup_epochs=None,
                 mixup=None, degrees=None, scale=None, aug_preset=None, rfs_repeat=None,
                 resume=None, model_factory=None, env_provider=None):
    """Mocks are test seams only, never measured model evidence."""
    data, manifest, output = [Path(p).expanduser().resolve() for p in (data, manifest, output)]
    invocation = output / 'invocations' / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex)
    invocation.mkdir(parents=True, exist_ok=False)
    record_path = invocation / 'experiment.json'
    rfs_list = list(rfs_repeat) if rfs_repeat else []
    record = {'schema_version': 1, 'status': 'preflight', 'models': [],
              'created_at': datetime.now(timezone.utc).isoformat(),
              'arguments': {'data': str(data), 'manifest': str(manifest), 'output': str(output),
                            'epochs': epochs, 'batch': batch, 'device': device, 'patience': patience,
                            'workers': workers, 'close_mosaic': close_mosaic, 'cos_lr': cos_lr,
                            'imgsz': imgsz, 'optimizer': optimizer, 'lr0': lr0,
                            'weight_decay': weight_decay, 'warmup_epochs': warmup_epochs,
                            'mixup': mixup, 'degrees': degrees, 'scale': scale,
                            'aug_preset': aug_preset, 'rfs_repeat': rfs_list,
                            'resume': str(resume) if resume else None},
              'evidence_mode': 'mock_training' if model_factory else 'actual_training', 'metrics': None}
    _write_record(record_path, record)
    try:
        for key, value in [('epochs', epochs), ('batch', batch), ('imgsz', imgsz)]:
            if value is not None and (type(value) is not int or value < 1):
                raise ValueError(f'{key} must be a positive integer')
        for key, value in [('patience', patience), ('workers', workers), ('close_mosaic', close_mosaic)]:
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError(f'{key} must be a nonnegative integer')
        if cos_lr is not None and type(cos_lr) is not bool:
            raise ValueError('cos_lr must be a boolean')
        if optimizer is not None and optimizer not in OPTIMIZERS:
            raise ValueError(f'optimizer must be one of {OPTIMIZERS}')
        _validate_float_opt('lr0', lr0, 0.0, 1.0, strict_low=True)
        _validate_float_opt('weight_decay', weight_decay, 0.0, 0.5)
        _validate_float_opt('warmup_epochs', warmup_epochs, 0.0, 10.0)
        _validate_float_opt('mixup', mixup, 0.0, 1.0)
        _validate_float_opt('degrees', degrees, 0.0, 180.0)
        _validate_float_opt('scale', scale, 0.0, 1.0)
        aug_transforms = _build_aug_preset(aug_preset) if not resume else None
        identity, grouped, audit, labels, names, train_meta = _dataset(data, manifest)
        _parse_rfs_rules(rfs_list, names)
        record.update(dataset=identity, audit=audit, label_audit=labels)
        if resume:
            checkpoint = Path(resume).expanduser().resolve()
            jobs, skipped, shared = _recovery_jobs(output, identity, checkpoint)
            for key, value in [('epochs', epochs), ('batch', batch), ('device', device),
                               ('imgsz', imgsz), ('patience', patience), ('workers', workers),
                               ('close_mosaic', close_mosaic), ('cos_lr', cos_lr),
                               ('optimizer', optimizer), ('lr0', lr0),
                               ('weight_decay', weight_decay), ('warmup_epochs', warmup_epochs),
                               ('mixup', mixup), ('degrees', degrees), ('scale', scale)]:
                if value is not None and value != shared.get(key):
                    raise ValueError(f'Resume cannot change recorded {key}; omit it or start a fresh run')
            for extra_key, extra_val in [('aug_preset', aug_preset), ('rfs_repeat', rfs_list or None)]:
                if extra_val is not None:
                    raise ValueError(f'Resume cannot change recorded {extra_key}; omit it or start a fresh run')
            device = shared['device']
            record['skipped_models'] = skipped
        else:
            plan_path = output / 'experiment-plan.json'
            if plan_path.exists():
                raise ValueError('Experiment plan already exists; use --resume or a new --output')
            epochs, batch, device = epochs or 50, batch or 8, device or '0'
            snapshot, artifacts = _snapshot(invocation, grouped, names=names, train_meta=train_meta, rfs_rules=rfs_list)
            jobs = []
            plan = {'schema_version': 1, 'output': str(output), 'bindings': {}}
            for name in ('yolov8n', 'yolov8s'):
                run_dir = output / name
                if run_dir.exists():
                    raise ValueError(f'Model run already exists: {run_dir}; use --resume or a new --output')
                settings = {'data': snapshot, 'epochs': epochs, 'batch': batch, 'device': device,
                            'imgsz': imgsz or 640, 'seed': 42, 'deterministic': True,
                            'project': str(output), 'name': name, 'save': True, 'save_period': 5, 'plots': True}
                for opt_key, opt_val in [('patience', patience), ('workers', workers),
                                         ('close_mosaic', close_mosaic), ('cos_lr', cos_lr),
                                         ('optimizer', optimizer), ('lr0', lr0),
                                         ('weight_decay', weight_decay), ('warmup_epochs', warmup_epochs),
                                         ('mixup', mixup), ('degrees', degrees), ('scale', scale),
                                         ('augmentations', aug_transforms)]:
                    if opt_val is not None:
                        settings[opt_key] = opt_val
                binding = {'schema_version': 1, 'output': str(output), 'run_dir': str(run_dir),
                           'dataset': identity, 'settings': settings, 'artifacts': artifacts,
                           'plan': str(plan_path)}
                if aug_preset:
                    binding['aug_preset'] = aug_preset
                if rfs_list:
                    binding['rfs_repeat'] = rfs_list
                binding_path = invocation / (name + '-binding.json')
                _write_record(binding_path, binding)
                plan['bindings'][name] = {'path': str(binding_path), 'sha256': sha256_file(binding_path)}
                jobs.append((name + '.pt', binding, binding_path, None))
            # Claim the output exactly once, before any model work. Never replace
            # an existing plan, even when interruption left no model directory.
            with plan_path.open('x', encoding='utf-8') as stream:
                json.dump(plan, stream, ensure_ascii=False, indent=2)
        record['plan'] = str(output / 'experiment-plan.json')
        # All dataset and sidecar validation happens before imports/GPU/model work.
        if jobs:
            record['environment'] = (env_provider or environment)(device)
        if jobs and model_factory is None:
            from ultralytics import YOLO
            model_factory = YOLO
        record['status'] = 'running'
        _write_record(record_path, record)
        for weights, binding, binding_path, link in jobs:
            current, _, _, _, _, _ = _dataset(data, manifest)
            if current != identity:
                raise ValueError('Dataset changed between model runs')
            _check_artifacts(binding['artifacts'])
            if link:
                _resume_link(Path(weights), output, identity)
            elif Path(binding['run_dir']).exists():
                raise ValueError('Pending model directory appeared; refusing fresh training over an existing run')
            if _completed(binding_path):
                raise ValueError('Baseline completed after preflight; refusing to retrain')
            model = model_factory(str(weights))
            if link:
                if _json_value(model.ckpt.get('train_args')) != link['train_args']:
                    raise ValueError('Loaded checkpoint train_args disagree with recorded settings')
                if model.ckpt.get('epoch', -1) < 0 or model.ckpt.get('optimizer') is None:
                    raise ValueError('Checkpoint has no resumable epoch/optimizer state; refusing a fresh restart')
            model.add_callback('on_model_save', lambda trainer, path=binding_path: _save_links(trainer, path, identity, data, manifest))
            entry = {'weights': str(weights), 'binding': str(binding_path), 'status': 'running',
                     'resume_link': link,
                     'removed_label_caches': _clear_label_caches(identity)}
            record['models'].append(entry)
            _write_record(record_path, record)
            settings = dict(binding['settings'])
            if link:
                settings['resume'] = str(weights)
            model.train(**settings)
            current, _, _, _, _, _ = _dataset(data, manifest)
            if current != identity:
                raise ValueError('Dataset changed during training')
            _check_artifacts(binding['artifacts'])
            _record_completion(binding, binding_path)
            entry['status'] = 'completed'
            _write_record(record_path, record)
        record['status'] = 'completed'
    except BaseException as exc:
        record['status'] = 'interrupted' if isinstance(exc, (KeyboardInterrupt, SystemExit)) else 'failed'
        record['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        _write_record(record_path, record)
    return record_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', required=True)
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--output', required=True, help='Persistent Drive directory; fresh runs require unused model directories')
    parser.add_argument('--epochs', type=int, help='Fresh default: 50; resume must match recorded value')
    parser.add_argument('--batch', type=int, help='Fresh default: 8; resume must match recorded value')
    parser.add_argument('--device', help='Fresh default: 0; resume must match recorded value')
    parser.add_argument('--imgsz', type=int, help='Fresh default: 640; resume must match recorded value')
    parser.add_argument('--patience', type=int, help='Early stopping patience; 0 disables it. Omit on resume to retain recorded settings')
    parser.add_argument('--workers', type=int, help='Dataloader worker count; omit on resume to retain recorded settings')
    parser.add_argument('--close-mosaic', type=int, help='Disable mosaic augmentation in last N epochs; omit on resume to retain recorded settings')
    parser.add_argument('--cos-lr', action=argparse.BooleanOptionalAction, default=None, help='Use cosine learning rate scheduler; omit on resume to retain recorded settings')
    parser.add_argument('--optimizer', choices=list(OPTIMIZERS), help='Explicit Ultralytics optimizer')
    parser.add_argument('--lr0', type=float, help='Initial learning rate')
    parser.add_argument('--weight-decay', type=float, help='Decoupled weight decay coefficient')
    parser.add_argument('--warmup-epochs', type=float, help='Warmup duration in epochs')
    parser.add_argument('--mixup', type=float, help='MixUp probability [0, 1]')
    parser.add_argument('--degrees', type=float, help='Rotation jitter +/- degrees')
    parser.add_argument('--scale', type=float, help='Scale jitter gain [0, 1]')
    parser.add_argument('--aug-preset', choices=list(AUG_PRESETS), help='Named serialized Albumentations pipeline preset')
    parser.add_argument('--rfs-repeat', action='append', help='Repeat matching train images in train.txt as GROUP:CLASS:FACTOR')
    parser.add_argument('--resume', help='Local checkpoint from the recorded plan; recover unfinished baselines and skip completed ones')
    args = parser.parse_args()
    try:
        print(run_training(**vars(args)))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f'Training refused: {exc}\n')


if __name__ == '__main__':
    main()

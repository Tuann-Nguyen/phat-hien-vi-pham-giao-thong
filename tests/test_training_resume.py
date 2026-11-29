"""Training provenance behavior using temporary files and fake trainers, no GPU."""
import csv
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import yaml

from scripts import train_colab as training


class TrainingResumeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.data = self.root / 'data.yaml'
        self.manifest = self.root / 'sources.csv'
        self.output = self.root / 'experiments'
        self.calls = []
        rows = []
        for split in ('train', 'val', 'test'):
            image = self.root / 'images' / split / 'one.jpg'
            label = self.root / 'labels' / split / 'one.txt'
            image.parent.mkdir(parents=True)
            label.parent.mkdir(parents=True)
            # No image decoding/model work is performed by this software test.
            image.write_bytes(('mock-image-' + split).encode())
            label.write_text('0 0.5 0.5 0.2 0.2\n1 0.5 0.5 0.2 0.2\n', encoding='utf-8')
            rows.append({'image_path': image.relative_to(self.root).as_posix(),
                         'split': split, 'source_video': split, 'sha256': '',
                         'license': 'test-only', 'source_url': 'https://example.invalid/test'})
        with self.manifest.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        self.spec = {'path': str(self.root), 'train': 'images/train', 'val': 'images/val',
                     'test': 'images/test', 'names': ['car', 'motorcycle'],
                     'download': 'raise RuntimeError("must never execute")'}
        self.write_yaml()
        self.env = Mock(return_value={'test_only': True})

    def write_yaml(self):
        self.data.write_text(yaml.safe_dump(self.spec), encoding='utf-8')

    def factory(self, *, interrupt=False, alter_args=False, stripped=False, mutate=None):
        owner = self

        class FakeModel:
            def __init__(self, weights):
                self.weights = weights
                self.callbacks = {}
                self.ckpt = json.loads(Path(weights).read_text()) if Path(weights).is_file() else None
                if alter_args and self.ckpt:
                    self.ckpt['train_args']['seed'] = 999
                if stripped and self.ckpt:
                    self.ckpt['optimizer'] = None
                    self.ckpt['epoch'] = -1

            def add_callback(self, event, callback):
                self.callbacks[event] = callback

            def train(self, **settings):
                owner.calls.append((self.weights, settings))
                run_dir = Path(settings['project']) / settings['name']
                weights = run_dir / 'weights'
                weights.mkdir(parents=True, exist_ok=True)
                checkpoint = weights / 'last.pt'
                args = dict(settings, model=self.weights, save_dir=str(run_dir))
                checkpoint.write_text(json.dumps({'train_args': args, 'epoch': 1, 'optimizer': {'test': True}}), encoding='utf-8')
                if mutate:
                    mutate()
                self.callbacks['on_model_save'](SimpleNamespace(args=SimpleNamespace(**args)))
                if interrupt is True or interrupt == settings['name']:
                    raise RuntimeError('simulated session interruption')
                # Simulate Ultralytics' normal final checkpoint rewrite. A
                # completed run is verified by its completion receipt, not by
                # the now-stale resumable sidecar or optimizer state.
                checkpoint.write_text(json.dumps({'train_args': args, 'epoch': -1, 'optimizer': None}), encoding='utf-8')

        return FakeModel

    def run_training(self, **kwargs):
        return training.run_training(self.data, self.manifest, self.output,
                                     model_factory=kwargs.pop('model_factory', self.factory()),
                                     env_provider=self.env, **kwargs)

    def checkpoint(self):
        with self.assertRaisesRegex(RuntimeError, 'simulated session'):
            self.run_training(epochs=7, batch=2, device='cpu', model_factory=self.factory(interrupt=True))
        return self.output / 'yolov8n' / 'weights' / 'last.pt'

    def assert_preflight_rejected(self, checkpoint, message, **kwargs):
        factory = Mock(side_effect=AssertionError('must fail before model construction'))
        self.env.reset_mock()
        with self.assertRaisesRegex((ValueError, FileNotFoundError), message):
            self.run_training(resume=checkpoint, model_factory=factory, **kwargs)
        factory.assert_not_called()
        self.env.assert_not_called()

    def test_fresh_two_models_use_same_sanitized_absolute_snapshot(self):
        self.output.mkdir()
        legacy = self.output / 'experiment.json'
        legacy.write_text('preserve previous history', encoding='utf-8')
        path = self.run_training(device='cpu')
        record = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(record['status'], 'completed')
        self.assertIsNone(record['metrics'])
        self.assertEqual([Path(w).name for w, _ in self.calls], ['yolov8n.pt', 'yolov8s.pt'])
        settings = [settings for _, settings in self.calls]
        self.assertEqual(settings[0]['data'], settings[1]['data'])
        self.assertEqual((settings[0]['epochs'], settings[0]['batch']), (50, 8))
        spec = yaml.safe_load(Path(settings[0]['data']).read_text())
        self.assertNotIn('download', spec)
        self.assertNotIn('path', spec)
        for split in ('train', 'val', 'test'):
            listing = Path(spec[split])
            self.assertTrue(listing.is_absolute())
            self.assertTrue(all(Path(line).is_absolute() for line in listing.read_text().splitlines()))
        self.assertEqual(legacy.read_text(), 'preserve previous history')

    def test_interrupted_first_model_resume_completes_both_and_preserves_history(self):
        checkpoint = self.checkpoint()
        old = {path: path.read_bytes() for path in (self.output / 'invocations').glob('*/experiment.json')}
        self.calls.clear()
        new = self.run_training(resume=checkpoint)
        self.assertEqual(len(self.calls), 2)
        weights, settings = self.calls[0]
        self.assertEqual(weights, str(checkpoint))
        self.assertEqual(settings['resume'], str(checkpoint))
        self.assertEqual((settings['epochs'], settings['batch'], settings['device']), (7, 2, 'cpu'))
        self.assertNotIn(new, old)
        for path, content in old.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertTrue(checkpoint.with_suffix('.pt.provenance.json').is_file())
        second_weights, second_settings = self.calls[1]
        self.assertEqual(second_weights, 'yolov8s.pt')
        self.assertNotIn('resume', second_settings)
        for key in ('data', 'epochs', 'batch', 'device', 'seed', 'imgsz'):
            self.assertEqual(settings[key], second_settings[key])
        record = json.loads(new.read_text())
        self.assertEqual(record['status'], 'completed')
        self.assertEqual([entry['status'] for entry in record['models']], ['completed', 'completed'])
        plan = json.loads((self.output / 'experiment-plan.json').read_text())
        self.assertEqual(set(plan['bindings']), {'yolov8n', 'yolov8s'})
        for entry in plan['bindings'].values():
            self.assertTrue(training._completed(Path(entry['path'])))

    def test_interrupt_second_model_resume_skips_completed_first_model(self):
        with self.assertRaisesRegex(RuntimeError, 'simulated session'):
            self.run_training(device='cpu', model_factory=self.factory(interrupt='yolov8s'))
        first = self.output / 'yolov8n/weights/last.pt'
        first_bytes = first.read_bytes()
        self.calls.clear()
        path = self.run_training(resume=self.output / 'yolov8s/weights/last.pt')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][1]['name'], 'yolov8s')
        self.assertEqual(first.read_bytes(), first_bytes)
        self.assertEqual(json.loads(path.read_text())['skipped_models'][0]['name'], 'yolov8n')

    def test_interrupt_between_baselines_starts_only_missing_second_baseline(self):
        default_factory = self.factory()

        def stop_before_second(weights):
            if weights == 'yolov8s.pt':
                raise KeyboardInterrupt('stopped between baselines')
            return default_factory(weights)

        with self.assertRaisesRegex(KeyboardInterrupt, 'between baselines'):
            self.run_training(device='cpu', model_factory=stop_before_second)
        checkpoint = self.output / 'yolov8n/weights/last.pt'
        completed_bytes = checkpoint.read_bytes()
        self.assertFalse((self.output / 'yolov8s').exists())
        self.calls.clear()
        path = self.run_training(resume=checkpoint)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][0], 'yolov8s.pt')
        self.assertNotIn('resume', self.calls[0][1])
        self.assertEqual(checkpoint.read_bytes(), completed_bytes)
        self.assertEqual(json.loads(path.read_text())['status'], 'completed')

    def test_completed_checkpoint_can_recover_pending_s_and_completed_plan_is_noop(self):
        with self.assertRaisesRegex(RuntimeError, 'simulated session'):
            self.run_training(device='cpu', model_factory=self.factory(interrupt='yolov8s'))
        first = self.output / 'yolov8n/weights/last.pt'
        self.calls.clear()
        self.run_training(resume=first)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][1]['name'], 'yolov8s')
        self.assertIn('resume', self.calls[0][1])
        factory = Mock(side_effect=AssertionError('completed baselines must not load'))
        self.env.reset_mock()
        path = self.run_training(resume=first, model_factory=factory)
        factory.assert_not_called()
        self.env.assert_not_called()
        record = json.loads(path.read_text())
        self.assertEqual(record['status'], 'completed')
        self.assertEqual(len(record['skipped_models']), 2)
        self.assertEqual(record['models'], [])

    def test_pending_binding_tamper_rejected_before_resuming_first_model(self):
        checkpoint = self.checkpoint()
        plan = json.loads((self.output / 'experiment-plan.json').read_text())
        binding_path = Path(plan['bindings']['yolov8s']['path'])
        binding = json.loads(binding_path.read_text())
        binding['settings']['batch'] = 99
        binding_path.write_text(json.dumps(binding), encoding='utf-8')
        self.assert_preflight_rejected(checkpoint, 'artifact missing or changed')

    def test_completed_checkpoint_changes_cannot_trigger_retraining(self):
        self.run_training(device='cpu')
        checkpoint = self.output / 'yolov8n/weights/last.pt'
        checkpoint.write_bytes(checkpoint.read_bytes() + b' ')
        self.assert_preflight_rejected(checkpoint, 'artifact missing or changed')

    def test_label_change_still_passes_old_audits_but_resume_is_rejected(self):
        checkpoint = self.checkpoint()
        label = self.root / 'labels/train/one.txt'
        label.write_text(label.read_text().replace('0.2', '0.3'), encoding='utf-8')
        self.assertTrue(training.validate(self.manifest, self.data)['valid'])
        self.assertTrue(training.audit_training_labels(self.manifest, self.data)['valid'])
        self.assert_preflight_rejected(checkpoint, 'dataset differs')

    def test_image_change_even_without_manifest_hash_is_rejected(self):
        checkpoint = self.checkpoint()
        (self.root / 'images/train/one.jpg').write_bytes(b'different-image')
        self.assert_preflight_rejected(checkpoint, 'dataset differs')

    def test_yaml_or_manifest_byte_changes_rejected(self):
        checkpoint = self.checkpoint()
        for path in (self.data, self.manifest):
            original = path.read_bytes()
            path.write_bytes(original + b'\n')
            self.assert_preflight_rejected(checkpoint, 'dataset differs')
            path.write_bytes(original)

    def test_missing_local_checkpoint_or_sidecar_never_auto_downloads(self):
        self.assert_preflight_rejected(self.root / 'last.pt', 'existing local')
        legacy = self.root / 'legacy.pt'
        legacy.write_bytes(b'legacy checkpoint')
        self.assert_preflight_rejected(legacy, 'no recorded provenance')

    def test_changed_checkpoint_or_snapshot_rejected_before_model(self):
        checkpoint = self.checkpoint()
        original = checkpoint.read_bytes()
        checkpoint.write_bytes(original + b' ')
        self.assert_preflight_rejected(checkpoint, 'Checkpoint bytes differ')
        checkpoint.write_bytes(original)
        link = json.loads(checkpoint.with_suffix('.pt.provenance.json').read_text())
        binding = json.loads(Path(link['binding']).read_text())
        snapshot = Path(binding['settings']['data'])
        for remove in (False, True):
            if remove:
                snapshot.unlink()
            else:
                snapshot.write_text('download: malicious\n')
            self.assert_preflight_rejected(checkpoint, 'artifact missing or changed')

    def test_moved_checkpoint_and_other_output_rejected(self):
        checkpoint = self.checkpoint()
        moved = self.root / 'copy.pt'
        moved.write_bytes(checkpoint.read_bytes())
        moved.with_suffix('.pt.provenance.json').write_bytes(checkpoint.with_suffix('.pt.provenance.json').read_bytes())
        self.assert_preflight_rejected(moved, 'moved')
        self.output = self.root / 'other-output'
        self.assert_preflight_rejected(checkpoint, 'output/dataset differs')

    def test_changed_resume_settings_rejected_before_model(self):
        checkpoint = self.checkpoint()
        for override in ({'batch': 3}, {'epochs': 8}, {'device': '0'}, {'patience': 10}):
            self.assert_preflight_rejected(checkpoint, 'cannot change recorded', **override)

    def test_patience_is_shared_and_preserved_after_interruption(self):
        with self.assertRaisesRegex(RuntimeError, 'simulated session'):
            self.run_training(device='cpu', patience=10, model_factory=self.factory(interrupt=True))
        self.calls.clear()
        checkpoint = self.output / 'yolov8n/weights/last.pt'
        self.assert_preflight_rejected(checkpoint, 'cannot change recorded', patience=5)
        self.run_training(resume=checkpoint)
        self.assertEqual([settings['patience'] for _, settings in self.calls], [10, 10])

    def test_recorded_checkpoint_settings_must_match_run_binding(self):
        checkpoint = self.checkpoint()
        sidecar = checkpoint.with_suffix('.pt.provenance.json')
        link = json.loads(sidecar.read_text())
        link['train_args']['batch'] = 999
        sidecar.write_text(json.dumps(link), encoding='utf-8')
        self.assert_preflight_rejected(checkpoint, 'settings differ from run binding: batch')

    def test_missing_effective_image_list_rejected_before_model(self):
        checkpoint = self.checkpoint()
        link = json.loads(checkpoint.with_suffix('.pt.provenance.json').read_text())
        binding = json.loads(Path(link['binding']).read_text())
        snapshot = yaml.safe_load(Path(binding['settings']['data']).read_text())
        Path(snapshot['train']).unlink()
        self.assert_preflight_rejected(checkpoint, 'artifact missing or changed')

    def test_loaded_checkpoint_args_checked_before_train(self):
        checkpoint = self.checkpoint()
        self.calls.clear()
        with self.assertRaisesRegex(ValueError, 'train_args disagree'):
            self.run_training(resume=checkpoint, model_factory=self.factory(alter_args=True))
        self.assertEqual(self.calls, [])

    def test_dataset_change_during_training_cannot_certify_checkpoint(self):
        label = self.root / 'labels/train/one.txt'
        with self.assertRaisesRegex(ValueError, 'changed during training'):
            self.run_training(device='cpu', model_factory=self.factory(mutate=lambda: label.write_text('')))
        checkpoint = self.output / 'yolov8n/weights/last.pt'
        self.assertFalse(checkpoint.with_suffix('.pt.provenance.json').exists())

    def test_stripped_checkpoint_cannot_silently_restart_training(self):
        checkpoint = self.checkpoint()
        self.calls.clear()
        with self.assertRaisesRegex(ValueError, 'no resumable epoch/optimizer'):
            self.run_training(resume=checkpoint, model_factory=self.factory(stripped=True))
        self.assertEqual(self.calls, [])

    def test_fresh_training_invalidates_size_based_label_caches(self):
        caches = [self.root / 'labels' / (split + '.cache') for split in ('train', 'val', 'test')]
        for cache in caches:
            cache.write_bytes(b'stale label cache')
        path = self.run_training(device='cpu')
        self.assertTrue(all(not cache.exists() for cache in caches))
        record = json.loads(path.read_text())
        self.assertEqual(set(record['models'][0]['removed_label_caches']), {str(cache) for cache in caches})

    def test_existing_model_directory_refuses_fresh_rerun(self):
        self.run_training(device='cpu')
        factory = Mock()
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.run_training(device='cpu', model_factory=factory)
        factory.assert_not_called()
        records = list((self.output / 'invocations').glob('*/experiment.json'))
        self.assertEqual(len(records), 2)
        self.assertEqual(sorted(json.loads(path.read_text())['status'] for path in records), ['completed', 'failed'])


if __name__ == '__main__':
    unittest.main()

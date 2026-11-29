"""Independent failure/portability checks for the diagnostic training handoff."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from PIL import Image
import yaml

from scripts.package_training import ROOT, ZIP_NAME, audit_dataset, package_training, verify_zip


class TrainingPackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.dataset = self.base / 'source'
        self.dataset.mkdir()
        self.output = self.base / 'bundle'
        self.rows = []
        for index, split in enumerate(('train', 'val', 'test')):
            relative = f'images/{split}/sample.png'
            image = self.dataset / relative
            image.parent.mkdir(parents=True)
            Image.new('RGB', (16, 12), (index * 90, 40, 80)).save(image)
            label = self.dataset / f'labels/{split}/sample.txt'
            label.parent.mkdir(parents=True)
            label.write_text('0 0.5 0.5 0.4 0.4\n1 0.2 0.2 0.1 0.1\n', encoding='utf-8')
            self.rows.append({'image_path': relative, 'source_video': 'video-' + split,
                              'source_group': 'group-' + split, 'split': split,
                              'sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
                              'license': 'unknown', 'source_url': 'https://example.org/public-data'})
        self.write_manifest()
        # Absolute SOURCE YAML is valid locally, but must never escape into the ZIP.
        self.yaml = self.dataset / 'data.yaml'
        self.yaml.write_text(yaml.safe_dump({'path': str(self.dataset),
            'train': 'images/train', 'val': 'images/val', 'test': 'images/test',
            'names': ['car', 'motorcycle']}), encoding='utf-8')
        for name, value in [('import-report.json', '{"ready_for_training": false}'),
                            ('transformations.json', '{}'), ('REVIEW_SCOPE.md', 'Diagnostic fixture')]:
            (self.dataset / name).write_text(value, encoding='utf-8')

    def write_manifest(self):
        with (self.dataset / 'sources.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)

    def test_portable_bundle_and_isolated_training_imports(self):
        before = self.yaml.read_bytes()
        # Unrelated artifacts must not be swept into an upload.
        (self.dataset / 'secret.env').write_text('PRIVATE_FIXTURE=not-for-bundle')
        (self.dataset / 'best.pt').write_bytes(b'not-a-model')
        receipt = package_training(self.dataset, self.output)
        archive_path = self.output / ZIP_NAME
        self.assertEqual(receipt['images'], 3)
        self.assertEqual(receipt['labels'], 3)
        self.assertEqual(self.yaml.read_bytes(), before)
        self.assertEqual(receipt['sha256'], hashlib.sha256(archive_path.read_bytes()).hexdigest())
        extracted = self.base / 'moved' / 'project'
        with zipfile.ZipFile(archive_path) as archive:
            names = set(archive.namelist())
            self.assertFalse(any('secret.env' in n or n.endswith('.pt') for n in names))
            self.assertEqual({p.name for p in (ROOT / 'scripts').glob('*.py')},
                             {Path(n).name for n in names if n.startswith('scripts/')})
            spec = yaml.safe_load(archive.read('dataset/data.yaml'))
            self.assertNotIn('path', spec)
            self.assertNotIn(str(self.dataset).encode(), archive.read('dataset/data.yaml'))
            archive.extractall(extracted)
        audit = audit_dataset(extracted / 'dataset')[3]
        self.assertFalse(audit['group_leakage'])
        for script in ('train_colab.py', 'evaluate_detectors.py', 'import_trafficcam.py'):
            result = subprocess.run([sys.executable, str(extracted / 'scripts' / script), '--help'],
                                    cwd=extracted, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(verify_zip(archive_path)['manifest_readback_valid'])

    def test_path_traversal_and_cross_platform_absolute_paths_refused(self):
        for path in ('../outside.png', '/tmp/outside.png', 'C:/source/image.png',
                     'C:\\source\\image.png', 'images/train/../../outside.png'):
            with self.subTest(path=path):
                self.rows[0]['image_path'] = path
                self.write_manifest()
                with self.assertRaisesRegex(ValueError, 'Unsafe relative path'):
                    package_training(self.dataset, self.output)
                self.assertFalse(self.output.exists())

    def test_source_group_leakage_even_when_video_ids_differ(self):
        self.rows[1]['source_group'] = self.rows[0]['source_group']
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'source_group leakage'):
            package_training(self.dataset, self.output)

    def test_changed_image_bytes_fail_manifest_hash(self):
        image = self.dataset / self.rows[0]['image_path']
        Image.new('RGB', (16, 12), 'white').save(image)
        with self.assertRaisesRegex(ValueError, 'hash differs'):
            package_training(self.dataset, self.output)

    def test_hash_matching_undecodable_image_is_rejected(self):
        image = self.dataset / self.rows[0]['image_path']
        image.write_bytes(b'not an image')
        self.rows[0]['sha256'] = hashlib.sha256(image.read_bytes()).hexdigest()
        self.write_manifest()
        with self.assertRaises(OSError):
            package_training(self.dataset, self.output)

    def test_missing_label_and_invalid_geometry_rejected(self):
        label = self.dataset / 'labels/train/sample.txt'
        label.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            package_training(self.dataset, self.output)
        label.write_text('0 0.1 0.1 0.8 0.8\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            package_training(self.dataset, self.output)

    def test_existing_output_never_overwritten(self):
        self.output.mkdir()
        old = self.output / ZIP_NAME
        old.write_bytes(b'existing user artifact')
        with self.assertRaises(FileExistsError):
            package_training(self.dataset, self.output)
        self.assertEqual(old.read_bytes(), b'existing user artifact')
        self.assertEqual(list(self.output.iterdir()), [old])

    def test_valid_crc_but_altered_content_or_extra_member_is_rejected(self):
        package_training(self.dataset, self.output)
        original = self.output / ZIP_NAME
        for mode in ('alter', 'extra', 'manifest'):
            bad = self.base / (mode + '.zip')
            with zipfile.ZipFile(original) as source, zipfile.ZipFile(bad, 'w') as target:
                for name in source.namelist():
                    value = source.read(name)
                    if mode == 'alter' and name == 'dataset/labels/train/sample.txt':
                        value = b'0 0.5 0.5 0.1 0.1\n'
                    if mode == 'manifest' and name == 'PACKAGE_INVENTORY.json':
                        inventory = json.loads(value)
                        del inventory['dataset/images/train/sample.png']
                        value = json.dumps(inventory).encode()
                    target.writestr(name, value)
                if mode == 'extra':
                    target.writestr('runtime/hidden.pt', b'unwanted')
            with zipfile.ZipFile(bad) as archive:
                self.assertIsNone(archive.testzip(), 'fixture has valid CRC to exercise stronger checks')
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                verify_zip(bad)


if __name__ == '__main__':
    unittest.main()

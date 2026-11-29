import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from scripts.import_public_coco import assemble, coco_box
from scripts.validate_dataset import validate
from scripts.validate_training_labels import audit_training_labels


class PublicCocoTests(unittest.TestCase):
    def fixture(self, root):
        images = root / 'ảnh tác giả'
        images.mkdir()
        data = {'images': [], 'categories': [{'id': 3, 'name': 'car'}, {'id': 4, 'name': 'motorbike'},
                                           {'id': 2, 'name': 'bicycle'}, {'id': 8, 'name': 'truck'}], 'annotations': []}
        rows = []
        for index, split in enumerate(('train', 'val', 'test')):
            name = f'camera{index}/frame.png'
            target = images / name
            target.parent.mkdir()
            Image.new('RGB', (20, 12), (index * 60, 25, 50)).save(target)
            data['images'].append({'id': index, 'file_name': name, 'width': 20, 'height': 12})
            for category in (3, 4, 2, 8):
                data['annotations'].append({'id': index * 10 + category, 'image_id': index,
                                            'category_id': category, 'bbox': [2, 3, 7, 6], 'iscrowd': 0})
            rows.append(dict(file_name=name, source_video=f'video-{index}', camera_group=f'camera-{index}',
                             split=split, source_url='https://example.com/author', license='CC-BY-4.0'))
        annotation = root / 'author.json'
        selection = root / 'selection.csv'
        self.write_inputs(annotation, selection, data, rows)
        return images, annotation, selection, data, rows

    def write_inputs(self, annotation, selection, data, rows):
        annotation.write_text(json.dumps(data), encoding='utf-8')
        with selection.open('w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def test_author_boxes_class_semantics_provenance_and_source_grouped_split(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images, annotation, selection, data, rows = self.fixture(root)
            output = root / 'converted'
            record = assemble(annotation, selection, images, output, 'public-test')
            self.assertEqual(record['split_boxes']['train'], {'car': 1, 'motorcycle': 1})
            self.assertFalse(record['ready_for_training'])
            text = (output / 'labels/train/public-test_0.txt').read_text()
            self.assertEqual(len(text.splitlines()), 2)  # bicycle/truck never relabelled
            self.assertEqual([float(v) for v in text.splitlines()[1].split()], [1, .275, .5, .35, .5])
            original = images / rows[0]['file_name']
            self.assertEqual(original.read_bytes(), (output / 'images/train/public-test_0.png').read_bytes())
            self.assertTrue(validate(output / 'sources.csv', output / 'data.yaml')['valid'])
            self.assertTrue(audit_training_labels(output / 'sources.csv', output / 'data.yaml')['valid'])
            with (output / 'sources.csv').open(encoding='utf-8-sig') as file:
                first = next(csv.DictReader(file))
            self.assertEqual(first['annotation_sha256'], hashlib.sha256(annotation.read_bytes()).hexdigest())
            self.assertEqual(first['annotation_origin'], 'author_provided_converted_not_student_manual')
            with self.assertRaises(FileExistsError):
                assemble(annotation, selection, images, output, 'public-test')

    def test_camera_leakage_blocks_even_when_video_ids_differ(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images, annotation, selection, data, rows = self.fixture(root)
            rows[1]['camera_group'] = rows[0]['camera_group']
            self.write_inputs(annotation, selection, data, rows)
            with self.assertRaisesRegex(ValueError, 'leakage'):
                assemble(annotation, selection, images, root / 'out', 'aau')
            self.assertFalse((root / 'out').exists())

    def test_invalid_target_is_not_silently_dropped_or_clipped(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images, annotation, selection, data, rows = self.fixture(root)
            for bad in ([2, 3, -1, 6], [19, 3, 7, 6], [2, 3, float('nan'), 6]):
                data['annotations'][0]['bbox'] = bad
                self.write_inputs(annotation, selection, data, rows)
                with self.assertRaises(ValueError):
                    assemble(annotation, selection, images, root / 'out', 'aau')
                self.assertFalse((root / 'out').exists())

    def test_empty_sentinel_requires_exact_evidence_and_opt_in(self):
        sentinel = dict(bbox=[1000, 1000, -1000, -1000], area=0, segmentation=[])
        with self.assertRaises(ValueError):
            coco_box(sentinel, 640, 480)
        self.assertIsNone(coco_box(sentinel, 640, 480, True))
        with self.assertRaises(ValueError):
            coco_box(dict(sentinel, area=1), 640, 480, True)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images, annotation, selection, data, rows = self.fixture(root)
            data['annotations'][0].update(sentinel)
            self.write_inputs(annotation, selection, data, rows)
            report = assemble(annotation, selection, images, root / 'out', 'aau', True)
            self.assertEqual(report['ignored_empty_instances'][0]['annotation_id'], 3)
            self.assertEqual(report['missing_class_coverage']['train'], ['car'])

    def test_duplicate_hash_and_unsafe_paths_do_not_publish(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images, annotation, selection, data, rows = self.fixture(root)
            (images / rows[1]['file_name']).write_bytes((images / rows[0]['file_name']).read_bytes())
            with self.assertRaisesRegex(ValueError, 'leakage'):
                assemble(annotation, selection, images, root / 'out', 'aau')
            self.assertFalse((root / 'out').exists())
            rows[0]['file_name'] = '../outside.png'
            data['images'][0]['file_name'] = '../outside.png'
            self.write_inputs(annotation, selection, data, rows)
            with self.assertRaisesRegex(ValueError, 'Unsafe'):
                assemble(annotation, selection, images, root / 'out', 'aau')

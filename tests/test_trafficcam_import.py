"""Isolated converter checks: author preservation, rejection and split integrity."""
import base64
import csv
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from scripts.import_trafficcam import assemble, REQUIRED
from scripts.validate_dataset import validate
from scripts.validate_training_labels import audit_training_labels


class TrafficCAMImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.selection = self.root / 'selection.csv'
        self.output = self.root / 'staging'

    def sample(self, name='frame0', split='train', color='red', label='MotorBike'):
        Image.new('RGB', (100, 80), color).save(self.root / (name + '.jpg'))
        data = dict(version='5.0.1', imageWidth=100, imageHeight=80, imagePath=name + '.jpg',
                    imageData=None, shapes=[dict(label=label, shape_type='polygon', group_id=None,
                                                points=[[10, 10], [50, 10], [50, 50], [10, 50]])])
        self.save(name, data)
        return dict(annotation_path=name + '.json', image_path=name + '.jpg', source_video=name,
                    source_group=name + '-session', split=split, source_url='https://example.org/author',
                    license='unknown', daylight_verified='true', labels_reviewed='true'), data

    def save(self, name, data):
        (self.root / (name + '.json')).write_text(json.dumps(data), encoding='utf-8')

    def run_import(self, rows, **kwargs):
        with self.selection.open('w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=sorted(REQUIRED))
            writer.writeheader()
            writer.writerows(rows)
        return assemble(self.selection, self.root, self.output, 'trafficcam', **({'map_motorbike': True} | kwargs))

    def test_preservation_discrepancy_counts_and_existing_validators(self):
        rows = []
        originals = {}
        for i, (split, color) in enumerate(zip(('train', 'val', 'test'), ('red', 'blue', 'green'))):
            name = f'frame{i}'
            row, data = self.sample(name, split, color, 'LMV' if i == 1 else 'MotorBike')
            embedded = io.BytesIO()
            Image.new('RGB', (100, 80), 'black').save(embedded, format='PNG')
            data['imageData'] = base64.b64encode(embedded.getvalue()).decode()
            self.save(name, data)
            rows.append(row)
            for suffix in ('.jpg', '.json'):
                path = self.root / (name + suffix)
                originals[path] = path.read_bytes()
        report = self.run_import(rows, confirm_lmv_car=True)
        self.assertFalse(report['ready_for_training'])
        self.assertEqual(report['class_boxes'], {'car': 1, 'motorcycle': 2})
        self.assertEqual(report['embedded_external_mismatches'], 3)
        self.assertTrue(validate(self.output / 'sources.csv', self.output / 'data.yaml')['valid'])
        self.assertTrue(audit_training_labels(self.output / 'sources.csv', self.output / 'data.yaml')['valid'])
        with (self.output / 'sources.csv').open(encoding='utf-8-sig', newline='') as file:
            manifest = list(csv.DictReader(file))
        for row in manifest:
            self.assertEqual(row['license'], 'unknown')
            self.assertTrue(row['embedded_image_sha256'])
            self.assertEqual((self.output / row['image_path']).read_bytes(), (self.root / row['original_image_path']).read_bytes())
            self.assertEqual((self.output / row['preserved_annotation_path']).read_bytes(), (self.root / row['annotation_path']).read_bytes())
        for path, content in originals.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertEqual((self.output / 'labels/train/trafficcam_000001.txt').read_text().strip(), '1 0.3 0.375 0.4 0.5')
        with self.assertRaises(FileExistsError):
            self.run_import(rows, confirm_lmv_car=True)

    def test_malformed_polygons_never_publish(self):
        invalid = [None, [[1, 1], [2, 2]], [[1, 1], [2, 2], [3, 3]],
                   [[1, 1], [2, 1], [2, 1]], [[True, 1], [20, 1], [20, 20]],
                   [[float('nan'), 1], [20, 1], [20, 20]],
                   [[float('inf'), 1], [20, 1], [20, 20]],
                   [[-1, 1], [20, 1], [20, 20]], [[101, 1], [20, 1], [20, 20]],
                   [[1, 1], [20, 20], [1, 20], [20, 1]]]
        for points in invalid:
            with self.subTest(points=points):
                row, data = self.sample()
                data['shapes'][0]['points'] = points
                self.save('frame0', data)
                with self.assertRaises(ValueError):
                    self.run_import([row])
                self.assertFalse(self.output.exists())

    def test_wrong_image_and_dimensions(self):
        for mode in ('dimensions', 'name', 'embedded_dimensions', 'not_jpeg'):
            with self.subTest(mode=mode):
                row, data = self.sample()
                if mode == 'dimensions':
                    data['imageWidth'] = 101
                elif mode == 'name':
                    data['imagePath'] = 'other.jpg'
                elif mode == 'embedded_dimensions':
                    stream = io.BytesIO()
                    Image.new('RGB', (5, 5)).save(stream, format='PNG')
                    data['imageData'] = base64.b64encode(stream.getvalue()).decode()
                else:
                    Image.new('RGB', (100, 80)).save(self.root / 'frame0.jpg', format='PNG')
                self.save('frame0', data)
                with self.assertRaises(ValueError):
                    self.run_import([row])
                self.assertFalse(self.output.exists())

    def test_each_leakage_key(self):
        for key in ('source_video', 'source_group', 'bytes'):
            with self.subTest(key=key):
                first, _ = self.sample()
                second, _ = self.sample('frame1', 'val', 'blue')
                if key == 'bytes':
                    (self.root / 'frame1.jpg').write_bytes((self.root / 'frame0.jpg').read_bytes())
                else:
                    second[key] = first[key]
                with self.assertRaisesRegex(ValueError, 'leakage'):
                    self.run_import([first, second])

    def test_explicit_opt_ins_and_review_gates(self):
        row, _ = self.sample()
        with self.assertRaisesRegex(ValueError, 'map-motorbike'):
            self.run_import([row], map_motorbike=False)
        row, _ = self.sample(label='LMV')
        with self.assertRaisesRegex(ValueError, 'confirm-lmv-car'):
            self.run_import([row])
        for key in ('daylight_verified', 'labels_reviewed'):
            for value in ('', 'false', '1'):
                bad = dict(row, **{key: value})
                with self.assertRaises(ValueError):
                    self.run_import([bad], confirm_lmv_car=True)

    def test_reviewed_negatives_exclusions_and_missing_labels(self):
        row, data = self.sample(label='Bicycle')
        report = self.run_import([row])
        self.assertEqual(report['excluded_classes'], {'Bicycle': 1})
        self.assertEqual(report['negative_images'], 1)
        self.assertEqual((self.output / 'labels/train/trafficcam_000001.txt').read_text(), '')
        self.output = self.root / 'second-output'
        del data['shapes']
        self.save('frame0', data)
        with self.assertRaisesRegex(ValueError, 'Missing shapes'):
            self.run_import([row])
        data['shapes'] = []
        self.save('frame0', data)
        self.assertEqual(self.run_import([row])['negative_images'], 1)

    def test_atomic_copy_failure_cleans_staging(self):
        row, _ = self.sample()
        with patch('scripts.import_trafficcam.shutil.copyfile', side_effect=OSError('copy failed')):
            with self.assertRaises(OSError):
                self.run_import([row])
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob('.trafficcam-*')), [])

    def transformations(self):
        return json.loads((self.output / 'transformations.json').read_text(encoding='utf-8'))

    def test_extent_opt_in_preserves_invalid_topology_and_excluded_shapes(self):
        row, data = self.sample()
        data['shapes'][0]['points'] = [[10, 10], [50, 50], [10, 50], [50, 10]]
        excluded = copy.deepcopy(data['shapes'][0])
        excluded.update(label='Bus', points=[[10, 10], [50, 10], [50, 50], [10, 10]])
        data['shapes'].append(excluded)
        self.save('frame0', data)
        author_bytes = (self.root / 'frame0.json').read_bytes()
        with self.assertRaises(ValueError):
            self.run_import([row])
        self.assertFalse(self.output.exists())
        report = self.run_import([row], bbox_extent_only=True)
        self.assertEqual(report['geometry_policy'], 'bbox_extent_only_v1')
        self.assertEqual(report['excluded_classes'], {'Bus': 1})
        self.assertEqual(report['transformation_counts']['strict_invalid_shapes'], 2)
        self.assertEqual(report['transformation_counts']['boxes_extent_derived'], 1)
        self.assertEqual(report['transformation_counts']['boxes_altered'], 0)
        sidecar = self.transformations()[0]
        self.assertEqual(sidecar['image_width'], 100)
        self.assertEqual(sidecar['image_height'], 80)
        self.assertEqual(sidecar['annotation_sha256'], hashlib.sha256(author_bytes).hexdigest())
        for index, record in enumerate(sidecar['shapes']):
            self.assertEqual(record['author_shape'], data['shapes'][index])
            self.assertEqual(record['original_shape_indices'], [index])
            self.assertFalse(record['segmentation_valid'])
            self.assertFalse(record['strict_polygon_valid'])
            self.assertTrue(record['strict_polygon_error'])
            self.assertTrue(record['bbox_extent_derived'])
            self.assertFalse(record['clipped'])
            self.assertFalse(record['coordinates_altered'])
            self.assertEqual(record['bbox'], [0.3, 0.375, 0.4, 0.5])
        self.assertTrue(sidecar['shapes'][1]['excluded_class'])
        self.assertIsNone(sidecar['shapes'][1]['output_label_index'])
        self.assertEqual((self.output / sidecar['preserved_annotation_path']).read_bytes(), author_bytes)
        self.assertEqual((self.root / 'frame0.json').read_bytes(), author_bytes)
        self.assertEqual((self.output / 'labels/train/trafficcam_000001.txt').read_text().strip(), '1 0.3 0.375 0.4 0.5')

    def test_extent_numeric_bounds_and_shape_failures_never_publish_even_excluded(self):
        invalid = [None, [], [[1, 1], [2, 2]],
                   [[True, 1], [20, 1], [20, 20]],
                   [['1', 1], [20, 1], [20, 20]],
                   [[float('nan'), 1], [20, 1], [20, 20]],
                   [[1, float('inf')], [20, 1], [20, 20]],
                   [[1, -float('inf')], [20, 1], [20, 20]],
                   [[-1e-14, 1], [20, 1], [20, 20]],
                   [[100.000000001, 1], [20, 1], [20, 20]],
                   [[1, 80.000000001], [20, 1], [20, 20]],
                   [[1, -1e-14], [20, 1], [20, 20]],
                   [[1, 1, 2], [20, 1], [20, 20]],
                   [[1, 1], [1, 2], [1, 3]],
                   [[1, 1], [2, 1], [3, 1]]]
        for label in ('MotorBike', 'Bus'):
            for points in invalid:
                with self.subTest(label=label, points=points):
                    row, data = self.sample(label=label)
                    data['shapes'][0]['points'] = points
                    self.save('frame0', data)
                    with self.assertRaises(ValueError):
                        self.run_import([row], bbox_extent_only=True, deduplicate_exact_shapes=True)
                    self.assertFalse(self.output.exists())
        for shape_type in (None, 'rectangle'):
            row, data = self.sample()
            data['shapes'][0]['shape_type'] = shape_type
            self.save('frame0', data)
            with self.assertRaisesRegex(ValueError, 'explicit polygon'):
                self.run_import([row], bbox_extent_only=True)

    def test_extent_policy_requires_positive_extents_not_valid_segmentation(self):
        # The reviewed policy deliberately does not impose unique-point or area
        # constraints beyond >=3 supplied points and a positive bounding rectangle.
        for index, points in enumerate(([[1, 1], [2, 2], [3, 3]],
                                        [[1, 1], [3, 3], [1, 1]],
                                        [[0, 0], [100, 0], [100, 80], [0, 80]])):
            with self.subTest(points=points):
                self.output = self.root / f'extent-{index}'
                row, data = self.sample()
                data['shapes'][0]['points'] = points
                self.save('frame0', data)
                self.run_import([row], bbox_extent_only=True)
                self.assertEqual(self.transformations()[0]['shapes'][0]['author_shape']['points'], points)

    def test_deduplication_opt_in_and_exact_original_index_attribution(self):
        row, data = self.sample()
        data['shapes'][0].update(flags={'occluded': True}, description='author annotation')
        data['shapes'].extend(copy.deepcopy(data['shapes']) * 2)
        self.save('frame0', data)
        original = (self.root / 'frame0.json').read_bytes()
        report = self.run_import([row])
        self.assertEqual(report['class_boxes']['motorcycle'], 3)
        self.assertEqual(report['transformation_counts']['duplicate_shapes_removed'], 0)
        self.assertEqual([r['original_shape_indices'] for r in self.transformations()[0]['shapes']], [[0], [1], [2]])
        self.output = self.root / 'deduplicated'
        report = self.run_import([row], deduplicate_exact_shapes=True)
        self.assertEqual(report['class_boxes']['motorcycle'], 1)
        self.assertEqual(report['transformation_counts']['boxes_preserved'], 1)
        self.assertEqual(report['transformation_counts']['duplicate_shapes_removed'], 2)
        self.assertEqual(report['transformation_counts']['duplicate_target_boxes_removed'], 2)
        records = self.transformations()[0]['shapes']
        self.assertEqual(records[0]['original_shape_indices'], [0, 1, 2])
        for index, record in enumerate(records):
            self.assertEqual(record['original_shape_index'], index)
            self.assertEqual(record['representative_shape_index'], 0)
            self.assertEqual(record['output_label_index'], 0)
            self.assertEqual(record['duplicate_removed'], index > 0)
            self.assertEqual(record['author_shape'], data['shapes'][index])
        self.assertEqual((self.output / 'originals/annotations/trafficcam_000001.json').read_bytes(), original)

    def test_dedup_does_not_merge_equal_boxes_overlap_different_classes_or_metadata(self):
        row, data = self.sample()
        base = data['shapes'][0]
        for change in (dict(points=[[10, 10], [50, 50], [10, 50], [50, 10]]),
                       dict(points=list(reversed(base['points']))),
                       dict(points=[[11, 10], [50, 10], [50, 50], [11, 50]]),
                       dict(label='LMV'), dict(group_id=42), dict(flags={'occluded': True}),
                       dict(description='different author object')):
            shape = copy.deepcopy(base)
            shape.update(change)
            data['shapes'].append(shape)
        self.save('frame0', data)
        report = self.run_import([row], bbox_extent_only=True, deduplicate_exact_shapes=True, confirm_lmv_car=True)
        self.assertEqual(sum(report['class_boxes'].values()), 8)
        self.assertEqual(report['transformation_counts']['duplicate_shapes_removed'], 0)
        self.assertEqual(len(self.transformations()[0]['shapes']), 8)

    def test_dedup_does_not_bypass_strict_topology_validation(self):
        row, data = self.sample()
        data['shapes'][0]['points'] = [[10, 10], [50, 50], [10, 50], [50, 10]]
        data['shapes'].append(copy.deepcopy(data['shapes'][0]))
        self.save('frame0', data)
        with self.assertRaises(ValueError):
            self.run_import([row], deduplicate_exact_shapes=True)
        self.assertFalse(self.output.exists())
        report = self.run_import([row], deduplicate_exact_shapes=True, bbox_extent_only=True)
        self.assertEqual(report['transformation_counts']['strict_invalid_shapes'], 2)
        self.assertEqual(report['transformation_counts']['boxes_extent_derived'], 1)
        self.assertEqual(self.transformations()[0]['shapes'][0]['original_shape_indices'], [0, 1])


if __name__ == '__main__':
    unittest.main()

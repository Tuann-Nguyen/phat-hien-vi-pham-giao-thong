"""Artificial fixtures check provenance binding, never model quality."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
import zipfile
import yaml
from scripts.import_roboflow import assemble, remap_labels
from scripts.validate_dataset import validate
from scripts.validate_training_labels import audit_training_labels


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def fixture(self, key='sample', split='train', group='recording1', label='0 .5 .5 .2 .2', names=None):
        folder=self.root/key;folder.mkdir()
        image=folder/'frame.jpg';image.write_bytes(key.encode())
        row={'image_path':'frame.jpg','sha256':hashlib.sha256(image.read_bytes()).hexdigest(),
             'split':split,'source_video':group,'source_sha256':hashlib.sha256(group.encode()).hexdigest(),
             'license':'CC-BY-4.0','source_url':'https://example.org/video'}
        with (folder/'sources.csv').open('w',newline='',encoding='utf-8') as file:
            writer=csv.DictWriter(file,fieldnames=list(row));writer.writeheader();writer.writerow(row)
        archive=self.root/(key+'.zip')
        with zipfile.ZipFile(archive,'w') as file:
            file.writestr('data.yaml',yaml.safe_dump({'names':names or ['motorcycle','car']}))
            if label is not None:file.writestr('valid/labels/frame_jpg.rf.abcdef.txt',label)
        return folder,archive

    def test_remap_keep_original_and_train_group_not_roboflow_split(self):
        batch,archive=self.fixture()
        dest=self.root/'assembled'
        report=assemble([batch],[archive],dest,True)
        self.assertEqual((dest/'images/train/frame.jpg').read_bytes(),b'sample')
        self.assertTrue((dest/'labels/train/frame.txt').read_text().startswith('1 '))
        self.assertFalse(report['ready_for_training'])
        self.assertEqual(report['counts'],{'train':1,'val':0,'test':0})
        self.assertFalse(validate(dest/'sources.csv',dest/'data.yaml')['valid'])
        self.assertTrue(audit_training_labels(dest/'sources.csv',dest/'data.yaml')['valid'])
        (dest/'labels/train/frame.txt').unlink()
        self.assertFalse(audit_training_labels(dest/'sources.csv',dest/'data.yaml')['valid'])

    def test_missing_labels_are_not_silently_negatives(self):
        batch,archive=self.fixture(label=None)
        with self.assertRaisesRegex(ValueError,'thiếu 1'):assemble([batch],[archive],self.root/'out',True)
        self.assertFalse((self.root/'out').exists())

    def test_requires_geometry_confirmation_and_rejects_invalid_box(self):
        batch,archive=self.fixture(label='0 .1 .1 .9 .9')
        with self.assertRaisesRegex(ValueError,'xác nhận'):assemble([batch],[archive],self.root/'out')
        with self.assertRaisesRegex(ValueError,'YOLO sai'):assemble([batch],[archive],self.root/'out',True)

    def test_duplicate_augmentation_and_unknown_classes_rejected(self):
        batch,archive=self.fixture()
        with zipfile.ZipFile(archive,'a') as file:file.writestr('train/labels/frame_jpg.rf.other.txt','0 .5 .5 .2 .2')
        with self.assertRaisesRegex(ValueError,'trùng'):assemble([batch],[archive],self.root/'out',True)
        batch2,archive2=self.fixture('other',names=['car','truck'])
        with self.assertRaisesRegex(ValueError,'Tên lớp'):assemble([batch2],[archive2],self.root/'out',True)

    def test_source_hash_leakage_rejected_even_with_different_source_names(self):
        a,za=self.fixture('a')
        b,zb=self.fixture('b',split='test',group='renamed')
        with (b/'sources.csv').open(encoding='utf-8') as file:rows=list(csv.DictReader(file))
        rows[0]['source_sha256']=hashlib.sha256(b'recording1').hexdigest()
        with (b/'sources.csv').open('w',encoding='utf-8',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
        with self.assertRaisesRegex(ValueError,'Rò rỉ'):assemble([a,b],[za,zb],self.root/'out',True)

    def test_modified_source_refused_and_empty_negative_kept(self):
        batch,archive=self.fixture(label='')
        dest=self.root/'out';assemble([batch],[archive],dest,True)
        self.assertEqual((dest/'labels/train/frame.txt').read_text(),'')
        (batch/'frame.jpg').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'thay đổi'):assemble([batch],[archive],self.root/'second',True)

    def test_polygon_requires_separate_explicit_opt_in_and_writes_nothing(self):
        batch,archive=self.fixture(label='0 .1 .2 .7 .2 .4 .8')
        dest=self.root/'out'
        with self.assertRaisesRegex(ValueError,'YOLO sai'):
            assemble([batch],[archive],dest,True)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.root.glob('.dataset-import-*')),[])

    def test_polygon_conversion_preserves_original_image_source_and_export_hash(self):
        batch,archive=self.fixture(label='0 .1 .2 .7 .2 .4 .8',split='val',group='camera-A')
        with (batch/'sources.csv').open(encoding='utf-8') as file:
            original=next(csv.DictReader(file))
        dest=self.root/'out'
        report=assemble([batch],[archive],dest,True,polygon_to_box=True)
        self.assertEqual([float(v) for v in (dest/'labels/val/frame.txt').read_text().split()],
                         [1,.4,.5,.6,.6])
        self.assertEqual((dest/'images/val/frame.jpg').read_bytes(),(batch/'frame.jpg').read_bytes())
        with (dest/'sources.csv').open(encoding='utf-8') as file:
            saved=next(csv.DictReader(file))
        for field in ('sha256','split','source_video','source_sha256','license','source_url'):
            self.assertEqual(saved[field],original[field],field)
        self.assertEqual(saved['export_sha256'],hashlib.sha256(archive.read_bytes()).hexdigest())
        self.assertEqual(saved['annotation_status'],'manual_import_pending_visual_review')
        self.assertEqual(report['label_conversion']['converted_polygons'],1)
        self.assertTrue(report['label_conversion']['polygon_to_box_enabled'])
        self.assertFalse(report['ready_for_training'])
        self.assertEqual(json.loads((dest/'import-report.json').read_text(encoding='utf-8')),report)

    def test_polygon_mixed_with_boxes_remaps_classes_and_counts_only_segments(self):
        stats={}
        converted=remap_labels('0 .5 .5 .2 .4\n1 0 0 1 0 1 1 0 1\n\n',
                               ['motorcycle','car'],polygon_to_box=True,stats=stats)
        rows=[[float(v) for v in row.split()] for row in converted.splitlines()]
        self.assertEqual(rows,[[1,.5,.5,.2,.4],[0,.5,.5,1,1]])
        self.assertEqual(stats,{'converted_polygons':1})

    def test_polygon_accepts_concave_shape_reversed_winding_and_closed_ring(self):
        polygons=['0 .1 .1 .9 .1 .5 .5 .9 .9 .1 .9',
                  '0 .1 .9 .9 .9 .5 .5 .9 .1 .1 .1',
                  '0 .1 .1 .9 .1 .5 .5 .9 .9 .1 .9 .1 .1']
        for label in polygons:
            with self.subTest(label=label):
                values=[float(v) for v in remap_labels(label,['car','motorcycle'],True).split()]
                self.assertEqual(values,[0,.5,.5,.8,.8])

    def test_polygon_rejects_nonfinite_outside_degenerate_and_malformed_rows(self):
        invalid=[
            '0 nan .1 .8 .1 .5 .8', '0 .1 inf .8 .1 .5 .8',
            '0 .1 .1 .8 .1 -inf .8', '0 -0.001 .1 .8 .1 .5 .8',
            '0 .1 .1 1.001 .1 .5 .8', '0 .1 -.001 .8 .1 .5 .8',
            '0 .1 .1 .8 .1 .5 1.001',
            '0 .1 .1 .1 .1 .1 .1',  # one distinct point
            '0 .1 .1 .8 .8 .1 .1',  # only two distinct points
            '0 .1 .1 .4 .4 .8 .8',  # collinear vertices
            '0 .1 .1 .9 .9 .1 .9 .9 .1',  # zero-area crossed polygon
            '0 .1 .1 .8 .1 .5',  # unpaired coordinate
            '0.5 .1 .1 .8 .1 .5 .8', '2 .1 .1 .8 .1 .5 .8',
            '0 .1 .1 .8 .1 invalid .8',
        ]
        for label in invalid:
            with self.subTest(label=label):
                with self.assertRaisesRegex(ValueError,'YOLO sai ở dòng 2'):
                    remap_labels('0 .5 .5 .2 .2\n'+label,['car','motorcycle'],True)

    def test_bad_polygon_does_not_publish_partial_dataset(self):
        batch,archive=self.fixture(label='0 .1 .1 .8 .1 .5 .8\n0 .2 .2 .4 .4 .6 .6')
        dest=self.root/'out'
        with self.assertRaisesRegex(ValueError,'dòng 2'):
            assemble([batch],[archive],dest,True,polygon_to_box=True)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.root.glob('.dataset-import-*')),[])

    def test_motobike_is_not_silently_renamed_even_with_conversion(self):
        batch,archive=self.fixture(names=['car','motobike'],label='1 .1 .1 .8 .1 .5 .8')
        with self.assertRaisesRegex(ValueError,'Tên lớp'):
            assemble([batch],[archive],self.root/'out',True,polygon_to_box=True)
        self.assertFalse((self.root/'out').exists())

    def test_polygon_cli_requires_flag_and_records_conversion(self):
        batch,archive=self.fixture(label='0 .1 .2 .7 .2 .4 .8')
        dest=self.root/'out'
        command=[sys.executable,str(Path(__file__).resolve().parents[1]/'scripts/import_roboflow.py'),
                 '--batch',str(batch),'--export',str(archive),'--output',str(dest),
                 '--confirm-untransformed']
        denied=subprocess.run(command,capture_output=True,text=True)
        self.assertNotEqual(denied.returncode,0)
        self.assertFalse(dest.exists())
        allowed=subprocess.run(command+['--polygon-to-box'],capture_output=True,text=True)
        self.assertEqual(allowed.returncode,0,allowed.stderr)
        report=json.loads(allowed.stdout)
        self.assertEqual(report['label_conversion']['converted_polygons'],1)
        self.assertTrue(report['label_conversion']['polygon_to_box_enabled'])


if __name__=='__main__':unittest.main()

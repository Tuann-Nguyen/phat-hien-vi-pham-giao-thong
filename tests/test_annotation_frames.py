import csv
import importlib.util
from pathlib import Path
import tempfile
import unittest
import cv2
import numpy as np

SPEC=importlib.util.spec_from_file_location('annotation_frames',Path(__file__).resolve().parents[1]/'scripts/extract_annotation_frames.py')
module=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(module)


class AnnotationFrameTests(unittest.TestCase):
    def test_manual_batch_unicode_and_split_provenance(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)/'Đồ án gán nhãn';base.mkdir()
            video=base/'nguồn.mp4'
            writer=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*'mp4v'),4,(96,64))
            self.assertTrue(writer.isOpened())
            for i in range(8):writer.write(np.full((64,96,3),i*25,dtype=np.uint8))
            writer.release()
            output=base/'ảnh'
            result=module.extract(video,output,'VN01','https://example.org/source','CC-BY-4.0','train',.5,3)
            self.assertEqual(result['extracted'],3)
            with (output/'sources.csv').open(encoding='utf-8',newline='') as file:rows=list(csv.DictReader(file))
            self.assertEqual([int(r['source_frame']) for r in rows],[0,2,4])
            for row in rows:
                self.assertEqual(row['annotation_status'],'unlabelled_manual_batch')
                self.assertEqual(row['split'],'train')
                self.assertEqual(module.digest(output/row['image_path']),row['sha256'])
                image=cv2.imdecode(np.frombuffer((output/row['image_path']).read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
                self.assertEqual(image.shape[:2],(64,96))
            with self.assertRaises(ValueError):module.extract(video,output,'OTHER_ID','https://example.org/source','CC-BY-4.0','test',.5,3)
            with self.assertRaises(FileExistsError):module.extract(video,output,'VN01','https://example.org/source','CC-BY-4.0','train',.5,3)

    def test_rejects_unsafe_id_and_bad_sampling(self):
        for args in [('../outside',1.,0.),('VN',0.,0.),('VN',float('nan'),0.),('VN',1.,-1.)]:
            with self.assertRaises(ValueError):module.extract('missing.mp4','unused',args[0],'https://example.org','CC-BY-4.0',every_seconds=args[1],start_seconds=args[2])


if __name__=='__main__':unittest.main()

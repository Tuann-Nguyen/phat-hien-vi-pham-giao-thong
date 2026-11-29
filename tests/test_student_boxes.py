import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from scripts.check_student_boxes import boxes


class StudentBoxesTest(unittest.TestCase):
    def test_pixel_binding_and_rectangle_bounds(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'frame.png'
            Image.new('RGB', (12, 8), 'blue').save(path)
            shape = dict(label='motorcycle', shape_type='rectangle', points=[[10, 7], [2, 1]])
            doc = dict(imagePath=path.name, imageWidth=12, imageHeight=8, shapes=[shape],
                       imageData=base64.b64encode(path.read_bytes()).decode())
            self.assertEqual(boxes(doc, path), 1)
            shape['points'][0] = [13, 7]
            with self.assertRaisesRegex(ValueError, 'coordinates'):
                boxes(doc, path)
            Image.new('RGB', (12, 8), 'red').save(path)
            with self.assertRaisesRegex(ValueError, 'pixels'):
                boxes(doc, path)

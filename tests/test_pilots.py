"""Pilot APIs use isolated media, fake weights and mocked inference."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import cv2
import numpy as np
from fastapi.testclient import TestClient
from traffic_violation.app import create_app


class PilotAPITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        folder=self.root/'data/real-pilots';folder.mkdir(parents=True)
        writer=cv2.VideoWriter(str(folder/'clip.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),10,(96,64))
        self.assertTrue(writer.isOpened())
        for i in range(3):writer.write(np.full((64,96,3),i*30,dtype=np.uint8))
        writer.release()
        self.config={'name':'Pilot','detection_only':True,'zones':[],'signals':[]}
        (folder/'camera.json').write_text(json.dumps(self.config),encoding='utf-8')
        self.entry={'id':'pilot-vn','title':'Hanoi','video':'clip.mp4','config':'camera.json',
                    'source_video_id':'recording1','source_clip':'original.mp4',
                    'prepared_sha256':'fixture','split':'train_source_pilot_not_test','notice':'Detector only'}
        (folder/'manifest.json').write_text(json.dumps([self.entry]),encoding='utf-8')
        (self.root/'models').mkdir();(self.root/'models/custom.pt').write_bytes(b'fake weights never used')
        self.patch=patch('traffic_violation.app.ROOT',self.root);self.patch.start();self.addCleanup(self.patch.stop)
        self.app=create_app(self.root/'runtime')
        self.client=TestClient(self.app);self.client.__enter__();self.addCleanup(self.client.__exit__,None,None,None)

    def test_catalog_preview_video_and_missing(self):
        row=self.client.get('/api/pilots').json()[0]
        self.assertTrue(row['camera_config']['detection_only'])
        response=self.client.get(row['preview_url']);self.assertEqual(response.status_code,200)
        self.assertIsNotNone(cv2.imdecode(np.frombuffer(response.content,np.uint8),cv2.IMREAD_COLOR))
        self.assertEqual(self.client.get(row['video_url']).status_code,200)
        self.assertEqual(self.client.get('/api/pilots/missing/preview').status_code,404)

    def test_chosen_model_metadata_and_busy(self):
        with patch('traffic_violation.app.process_video') as process:
            response=self.client.post('/api/pilots/pilot-vn/start?model=custom.pt')
            self.assertEqual(response.status_code,200,response.text)
            job=response.json()
            self.assertEqual(job['model'],'custom.pt')
            self.assertEqual(job['split'],'train_source_pilot_not_test')
            self.assertTrue(job['config']['detection_only'])
            self.assertEqual(self.client.post('/api/pilots/pilot-vn/start?model=custom.pt').status_code,409)
        self.app.state.executor.shutdown(wait=True)
        self.assertEqual(process.call_count,1)

    def test_bad_model_and_manifest_paths_rejected(self):
        for model in ['../other.pt','custom.onnx','absent.pt']:
            self.assertEqual(self.client.post('/api/pilots/pilot-vn/start',params={'model':model}).status_code,400)
        self.entry['video']='../escape.mp4'
        (self.root/'data/real-pilots/manifest.json').write_text(json.dumps([self.entry]),encoding='utf-8')
        self.assertEqual(self.client.get('/api/pilots/pilot-vn/video').status_code,400)

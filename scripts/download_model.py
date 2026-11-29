"""Explicit download of official pretrained weights, kept outside web requests."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import os

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=['yolov8n.pt','yolov8s.pt'],default='yolov8n.pt')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent.parent
    os.environ.setdefault('YOLO_CONFIG_DIR',str(root/'runtime'/'ultralytics'))
    from ultralytics import YOLO
    dest=root/'models'/args.model
    model=YOLO(str(dest))
    source=Path(model.ckpt_path).resolve()
    if source != dest.resolve():
        shutil.copy2(source,dest)
    metadata={'model':args.model,'source':'https://github.com/ultralytics/assets','evidence':'pretrained_not_student_trained',
              'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
    dest.with_suffix('.source.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(dest)

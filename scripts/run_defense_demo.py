"""Run the development demos with local checkpoints; no locked-test scoring."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from traffic_violation.engine import CameraConfig
from traffic_violation.pipeline import process_video
from traffic_violation.store import Store

CASES = ('defense-north-miami', 'defense-m4', 'defense-west-miami',
         'defense-aventura', 'defense-sarasota', 'defense-divided-road')


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            result.update(chunk)
    return result.hexdigest()


def decoded(path):
    cap = cv2.VideoCapture(str(path))
    try:
        count = 0
        while cap.read()[0]:
            count += 1
        return count
    finally:
        cap.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=CASES, nargs='+', default=list(CASES))
    parser.add_argument('--models', choices=('s', 'n'), nargs='+', default=['s', 'n'])
    parser.add_argument('--inputs', type=Path, default=ROOT/'data/real-pilots')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check-only', action='store_true', help='Validate local inputs/configs/weights without inference')
    args = parser.parse_args()
    cases = list(dict.fromkeys(args.case)); models = list(dict.fromkeys(args.models))
    inputs = {}
    for case in cases:
        source = args.inputs/(case+'.mp4')
        config = ROOT/'configs'/(case+'.json')
        if not source.is_file():
            parser.error(f'Missing local demo input: {source}. See docs/DEMO_GUIDE.md; no automatic download.')
        camera = json.loads(config.read_text(encoding='utf8'))
        CameraConfig.from_dict(camera)
        inputs[case] = (source, config, camera)
    weights = {m: ROOT/'models'/f'yolov8{m}_trafficcam_run35_v2_best.pt' for m in models}
    for path in weights.values():
        if not path.is_file():
            parser.error(f'Missing local checkpoint: {path}')
    if args.check_only:
        print(json.dumps({'cases': cases, 'models': models, 'local_inputs_valid': True}))
        return
    out = args.output or ROOT/'output'/('Defense_Run_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True, exist_ok=False)
    os.environ.update(YOLO_AUTOINSTALL='false', YOLO_CONFIG_DIR=str(out/'ultralytics'))
    store = Store(out/'jobs.sqlite'); results = []
    for case, (source, config_path, camera) in inputs.items():
        for model, checkpoint in weights.items():
            job_id = f'{case}-{model}'; dest = out/job_id
            dest.mkdir()
            (dest/'camera.json').write_text(json.dumps(camera, indent=2), encoding='utf8')
            store.save_job(dict(id=job_id, video_id=case, source=str(source), mode='yolo', status='queued'))
            process_video(job_id, source, dest, camera, 'yolo', checkpoint, store)
            job = store.job(job_id)
            if job['status'] != 'completed':
                raise RuntimeError(job)
            count = decoded(dest/job['output'])
            if count != job['processed_frames']:
                raise ValueError('Output decoded frame count does not match processed frames')
            record = dict(job=job, events=store.events(job_id), source_sha256=digest(source),
                          config_sha256=digest(config_path), weights_sha256=digest(checkpoint),
                          output_frames_decoded=count, evidence_level='development_demo_not_independent_test',
                          versions={p: version(p) for p in ('ultralytics', 'torch', 'opencv-python')})
            (dest/'run-audit.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
            results.append(record)
            (out/'run-summary.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
            print(json.dumps(dict(job_id=job_id, frames=count, events=len(record['events']))), flush=True)
    print(str(out))


if __name__ == '__main__':
    main()

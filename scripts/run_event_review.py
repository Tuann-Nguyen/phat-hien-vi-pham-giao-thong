"""Run frozen review clips without publishing unadjudicated event metrics."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_defense_demo import digest, decoded
from traffic_violation.engine import CameraConfig
from traffic_violation.pipeline import process_video
from traffic_violation.store import Store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--models', nargs='+', choices=('s', 'n'), default=['s', 'n'])
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    manifest = args.manifest.resolve()
    freeze_path = manifest.parent/'pre-inference-freeze.json'
    freeze = json.loads(freeze_path.read_text(encoding='utf8'))
    # Bind every original review/config/input byte, including empty labels.
    for name, expected in freeze['files'].items():
        source = (manifest.parent/name).resolve()
        if source.parent != manifest.parent or digest(source) != expected:
            raise ValueError(f'Frozen review input changed: {name}')
    data = json.loads(manifest.read_text(encoding='utf8'))
    cases = []
    models = list(dict.fromkeys(args.models))
    for row in data['videos']:
        source = ROOT/row['file_path']; config_path = ROOT/row['config_path']
        if digest(source) != row['sha256'] or digest(config_path) != row['config_sha256']:
            raise ValueError('Manifest hash mismatch')
        camera = json.loads(config_path.read_text(encoding='utf8'))
        CameraConfig.from_dict(camera)
        cases.append((row, source, camera))
    weights = {m: ROOT/'models'/f'yolov8{m}_trafficcam_run35_v2_best.pt' for m in models}
    for model, path in weights.items():
        if digest(path) != freeze['checkpoints'][model]:
            raise ValueError('Checkpoint differs from pre-inference freeze')
    if args.check_only:
        print(json.dumps(dict(frozen_inputs_valid=True, clips=len(cases), official_event_metrics=False)))
        return
    out = args.output or ROOT/'output'/('Event_Review_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True, exist_ok=False)
    os.environ.update(YOLO_AUTOINSTALL='false', YOLO_CONFIG_DIR=str(out/'ultralytics'))
    store = Store(out/'jobs.sqlite'); records = []
    for row, source, camera in cases:
        for model, checkpoint in weights.items():
            job_id = row['video_id']+'-'+model; dest = out/job_id; dest.mkdir()
            store.save_job(dict(id=job_id,video_id=row['video_id'],source=str(source),mode='yolo',status='queued'))
            process_video(job_id,source,dest,camera,'yolo',checkpoint,store)
            job = store.job(job_id)
            if job['status'] != 'completed':raise RuntimeError(job)
            frames = decoded(dest/job['output'])
            if frames != job['processed_frames']:raise ValueError('Output frame mismatch')
            record = dict(job=job,events=store.events(job_id),source_sha256=row['sha256'],config_sha256=row['config_sha256'],weights_sha256=freeze['checkpoints'][model],output_frames_decoded=frames,manifest_sha256=digest(manifest),human_adjudication=data.get('human_adjudication'),event_quality_metrics=None,evidence_level='previously_unused_source_with_frozen_AI_review_draft_not_final_event_test')
            (dest/'run-audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
            records.append(record)
            (out/'run-summary.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
            print(json.dumps(dict(job_id=job_id,frames=frames,events=len(record['events']))),flush=True)


if __name__ == '__main__':main()

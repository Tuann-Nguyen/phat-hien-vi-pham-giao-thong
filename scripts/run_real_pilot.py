"""Run a cataloged real clip through actual YOLO inference, persist for web review."""
from pathlib import Path
from datetime import datetime,timezone
import argparse
import hashlib
import json
import sys
import uuid
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))

if __name__=='__main__':
    from traffic_violation.pipeline import process_video
    from traffic_violation.store import Store
    p=argparse.ArgumentParser();p.add_argument('--id',required=True);p.add_argument('--model',default='yolov8n.pt');args=p.parse_args()
    root=Path(__file__).resolve().parent.parent
    rows=json.loads((root/'data/real-pilots/manifest.json').read_text(encoding='utf-8'))
    entry=next(r for r in rows if r['id']==args.id)
    if Path(args.model).name!=args.model or not args.model.endswith('.pt'):raise SystemExit('Invalid model')
    source=root/'data/real-pilots'/entry['video'];config=json.loads((root/'data/real-pilots'/entry['config']).read_text(encoding='utf-8'))
    store=Store(root/'runtime/research.sqlite3')
    if any(j['status'] in ['queued','running'] for j in store.jobs()):raise SystemExit('Có tác vụ đang chạy; chờ hoàn tất.')
    job_id=uuid.uuid4().hex;out=root/'runtime/jobs'/job_id
    job={'id':job_id,'video_id':entry['id'],'name':entry['title'],'mode':'yolo','status':'queued','progress':0,
         'config':config,'created_at':datetime.now(timezone.utc).isoformat(),'model':args.model,'pilot':True,
         'source_video_id':entry['source_video_id'],'source_clip':entry['source_clip'],
         'prepared_sha256':entry['prepared_sha256'],'split':entry['split'],'notice':entry['notice']}
    store.save_job(job)
    process_video(job_id,source,out,config,'yolo',root/'models'/args.model,store)
    report={'job':store.job(job_id),'events':store.events(job_id),'quality_metrics':None,
            'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'evidence':'real video + pretrained inference; human review required'}
    (out/'pilot-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

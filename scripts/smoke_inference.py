"""Exercise pretrained detector + tracker + pipeline; NOT real-video evaluation."""
from pathlib import Path
import argparse
import json
import os
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--image',required=True);args=p.parse_args()
    root=Path(__file__).resolve().parent.parent
    os.environ.setdefault('YOLO_CONFIG_DIR',str(root/'runtime'/'ultralytics'))
    import cv2
    import numpy as np
    from ultralytics import YOLO
    from traffic_violation.pipeline import process_video,video_info
    from traffic_violation.store import Store
    image=cv2.imdecode(np.frombuffer(Path(args.image).read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
    assert image is not None
    image=cv2.resize(image,(480,640))
    model=YOLO(str(root/'models'/'yolov8n.pt'))
    result=model.predict(image,device='cpu',verbose=False)[0]
    classes=[result.names[int(i)] for i in result.boxes.cls.tolist()]
    assert 'bus' in classes,classes
    folder=root/'runtime'/'inference-smoke';folder.mkdir(parents=True,exist_ok=True)
    path=folder/'repeated-still.mp4'
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),5,(480,640))
    assert writer.isOpened()
    for _ in range(8):writer.write(image)
    writer.release()
    config={'name':'Runtime smoke only','vehicle_classes':['bus'], 'signals':[],
            'zones':[{'id':'smoke','polygon':[[0,0],[1,0],[1,1],[0,1]],'allowed_direction':[1,0]}]}
    store=Store(folder/'smoke.sqlite3')
    # Fresh IDs avoid colliding with prior smoke executions.
    import uuid
    job_id=uuid.uuid4().hex
    store.save_job({'id':job_id,'video_id':'repeated-still-not-real-video','status':'queued'})
    process_video(job_id,path,folder/job_id,config,'yolo',root/'models'/'yolov8n.pt',store)
    job=store.job(job_id)
    assert job['status']=='completed',job
    assert video_info(folder/job_id/'annotated.mp4')['frames']==8
    report={'passed':True,'fixture':'official example image repeated eight frames; NOT real traffic video',
            'source':'https://github.com/ultralytics/assets/blob/main/im/bus.jpg',
            'pretrained_detected_classes':classes,'pipeline_job':job,'trained_by_student':False,
            'quality_metrics':None,'note':'This verifies CPU inference and file processing only.'}
    (folder/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

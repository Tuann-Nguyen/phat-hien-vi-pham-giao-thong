"""Generate declared synthetic fixtures; replay uses known tracks, never YOLO."""
from pathlib import Path
import json
import cv2


def create_demo(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'synthetic.mp4'
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'mp4v'), 10, (640,360))
    if not writer.isOpened():
        raise RuntimeError('Không tạo được video mô phỏng.')
    import numpy as np
    frames = {}
    try:
        for i in range(80):
            t = i/10
            frame = np.full((360,640,3), (30,35,42), dtype=np.uint8)
            cv2.rectangle(frame, (32,79), (608,180), (58,62,69), -1)
            cv2.rectangle(frame, (32,216), (608,324), (58,62,69), -1)
            color = (0,0,255) if t >= 2 else (0,255,0)
            cv2.rectangle(frame, (544,7), (608,57), (0,0,0), -1)
            cv2.circle(frame, (576,32), 16, color, -1)
            cv2.line(frame, (352,79), (352,180), (245,245,245), 3)
            obs=[]
            for tid,x,y,cls,bgr in [(1,.10+.09*t,.43,'car',(200,150,70)),(2,.88-.075*t,.78,'motorcycle',(70,150,220))]:
                bbox=[x-.035,y-.055,x+.035,y]
                cv2.rectangle(frame,(int(bbox[0]*640),int(bbox[1]*360)),(int(bbox[2]*640),int(bbox[3]*360)),bgr,-1)
                obs.append({'track_id':tid,'bbox':bbox,'class_name':cls,'confidence':1.0})
            cv2.putText(frame, 'SYNTHETIC FIXTURE - KNOWN TRACKS', (10,350), cv2.FONT_HERSHEY_SIMPLEX,.43,(245,245,245),1)
            frames[str(i)] = obs
            writer.write(frame)
    finally:
        writer.release()
    replay = directory/'replay.json'
    replay.write_text(json.dumps({'evidence_mode':'synthetic','frames':frames}), encoding='utf-8')
    return path, replay

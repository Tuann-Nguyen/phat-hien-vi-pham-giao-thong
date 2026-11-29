"""Extract spaced, unlabelled real-video frames with provenance for manual labels.

No detector or automatic labels are used. One source/recording stays in one split.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))


def digest(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as file:
        for block in iter(lambda:file.read(1024*1024),b''):result.update(block)
    return result.hexdigest()


def extract(video,output,source_id,source_url,license_name,split='train',every_seconds=2.,limit=50,start_seconds=0.):
    import cv2
    from traffic_violation.pipeline import video_info,write_jpeg
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',source_id):raise ValueError('source_id chỉ dùng chữ ASCII, số, _ hoặc -')
    if split not in ['train','val','test']:raise ValueError('Split không hợp lệ')
    if not source_url.strip() or not license_name.strip():raise ValueError('Cần ghi nguồn và điều kiện sử dụng')
    if not math.isfinite(every_seconds) or every_seconds<=0 or not math.isfinite(start_seconds) or start_seconds<0 or not 1<=limit<=1000:raise ValueError('Thông số trích ảnh không hợp lệ')
    video=Path(video);output=Path(output)
    info=video_info(video);source_sha=digest(video)
    path=output/'sources.csv'
    rows=[]
    if path.exists():
        with path.open(encoding='utf-8-sig',newline='') as file:rows=list(csv.DictReader(file))
        if any((r['source_video']==source_id or r.get('source_sha256')==source_sha) and r['split']!=split for r in rows):
            raise ValueError('Video/phiên ghi hình này đã nằm ở tập khác; không chia ngẫu nhiên theo ảnh')
    folder=output/'images'/split;folder.mkdir(parents=True,exist_ok=True)
    cap=cv2.VideoCapture(str(video))
    made=[]
    try:
        for i in range(limit):
            frame_index=round((start_seconds+i*every_seconds)*info['fps'])
            if info['frames'] and frame_index>=info['frames']:break
            image=folder/f'{source_id}_f{frame_index:07d}.jpg'
            if image.exists():raise FileExistsError(f'Ảnh đã tồn tại: {image.name}. Chọn batch/thư mục mới.')
            cap.set(cv2.CAP_PROP_POS_FRAMES,frame_index)
            ok,frame=cap.read()
            if not ok:break
            pts=cap.get(cv2.CAP_PROP_POS_MSEC)/1000.
            write_jpeg(image,frame)
            row={'image_path':image.relative_to(output).as_posix(),'source_video':source_id,'split':split,
                 'sha256':digest(image),'license':license_name,'source_url':source_url,
                 'source_frame':frame_index,'video_seconds':pts if pts>0 or frame_index==0 else frame_index/info['fps'],
                 'source_sha256':source_sha,'annotation_status':'unlabelled_manual_batch'}
            made.append(row)
    finally:cap.release()
    if not made:raise ValueError('Không trích được ảnh trong khoảng đã chọn')
    rows.extend(made)
    with path.open('w',encoding='utf-8',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(made[0]));writer.writeheader();writer.writerows(rows)
    report={'source':str(video.resolve()),'source_id':source_id,'source_sha256':source_sha,'split':split,
            'extracted':len(made),'every_seconds':every_seconds,'labels':'NONE — student annotates manually',
            'source_info':{k:v for k,v in info.items() if k!='preview'}}
    (output/f'{source_id}.batch.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--video',required=True);p.add_argument('--output',required=True)
    p.add_argument('--source-id',required=True);p.add_argument('--source-url',required=True);p.add_argument('--license',required=True)
    p.add_argument('--split',choices=['train','val','test'],default='train');p.add_argument('--every-seconds',type=float,default=2.)
    p.add_argument('--limit',type=int,default=50);p.add_argument('--start-seconds',type=float,default=0.)
    a=p.parse_args();print(json.dumps(extract(a.video,a.output,a.source_id,a.source_url,a.license,a.split,a.every_seconds,a.limit,a.start_seconds),ensure_ascii=False,indent=2))

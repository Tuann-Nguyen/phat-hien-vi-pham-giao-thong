"""Prepare a provenance-recorded real-video pilot, never a held-out test set."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent.parent


def main():
    source=ROOT/'data/raw/fetv/clips/002_014.mp4'
    if not source.is_file():raise SystemExit('Tải FETV public clips từ nguồn tác giả trước.')
    output=ROOT/'data/real-pilots';output.mkdir(parents=True,exist_ok=True)
    dest=output/'fetv-002-014.mp4'
    command=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-i',str(source),
             '-vf','crop=1080:1080:420:0,scale=960:960,fps=15','-an','-c:v','libx264','-pix_fmt','yuv420p',
             '-crf','20','-movflags','+faststart',str(dest)]
    subprocess.run(command,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    config={'name':'FETV 002 — thử nghiệm đường vào giao lộ bên trái',
            'vehicle_classes':['car','motorcycle'],'signals':[],
            'zones':[{'id':'left-approach','polygon':[[.035,.36],[.53,.36],[.50,.76],[.035,.76]],
                      'allowed_direction':[1,-.55]}],
            'wrong_way':{'min_duration':.6,'min_displacement':.03,'cosine_threshold':-.5},
            'red_light':{'min_red_duration':.2},'max_track_gap':1.0}
    (output/'fetv-002-014.config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    from datetime import datetime,timezone
    row={'id':'fetv-002-014','title':'Video thật FETV · ví dụ đi ngược chiều',
         'video':'fetv-002-014.mp4','config':'fetv-002-014.config.json','source_video_id':'FETV-002',
         'source_clip':'002_014.mp4','source_url':'https://github.com/MoyoG/FETV',
         'raw_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'prepared_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
         'preprocessing':'center crop x=420,y=0,w=1080,h=1080; scale960x960; CFR15fps; no synthetic objects or signal',
         'split':'pilot_not_test','label_status':'Author README identifies wrong_way. Event time/track and zone direction require independent confirmation.',
         'expected_rule':'wrong_way','review_required':True,'prepared_at':datetime.now(timezone.utc).isoformat(),
         'notice':'Video giao thông thật, mô hình pretrained. Đây là chạy thử, chưa phải đánh giá độc lập; clip không đủ căn cứ đọc đèn nên chỉ xét hướng xe.'}
    manifest=output/'manifest.json'
    rows=json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []
    rows=[r for r in rows if r['id']!=row['id']]+[row]
    manifest.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(row,ensure_ascii=False,indent=2))

if __name__=='__main__':main()

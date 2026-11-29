"""Prepare the licensed Hanoi clip for detector/tracker inspection, not rule scoring."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent


def main():
    source = ROOT/'data/raw/vntraffic/VNTraffic_Original-video.mp4'
    if not source.is_file():
        raise SystemExit('Thiếu VnTraffic gốc; xem docs/DATASETS.md.')
    folder = ROOT/'data/real-pilots'
    folder.mkdir(parents=True, exist_ok=True)
    target = folder/'vntraffic-hanoi.mp4'
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y',
                    '-i', str(source), '-vf', 'scale=1280:720,fps=10', '-an', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', str(target)],
                   check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    config = {'name':'Hà Nội — kiểm tra nhận diện phương tiện', 'vehicle_classes':['car','motorcycle'],
              'signals':[], 'zones':[], 'detection_only':True}
    (folder/'vntraffic-hanoi.config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    entry = {'id':'vntraffic-hanoi', 'title':'Hà Nội · nhận diện ô tô, xe máy',
             'video':target.name, 'config':'vntraffic-hanoi.config.json',
             'source_video_id':'VN_Hanoi_QuangTrung_LeTrongTan_01', 'source_clip':source.name,
             'source_url':'https://zenodo.org/records/18195750', 'license':'CC-BY-4.0',
             'raw_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
             'prepared_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
             'preprocessing':'scale1280x720; CFR10fps; no crop, no synthetic objects',
             'split':'train_source_pilot_not_test', 'label_status':'30 frames awaiting student manual annotation',
             'review_required':True, 'prepared_at':datetime.now(timezone.utc).isoformat(),
             'notice':'Video thật Hà Nội, YOLO pretrained. Chỉ kiểm tra nhận diện/theo dõi; chưa cấu hình hướng đường và đèn nên không phát cảnh báo vi phạm. Cùng nguồn lô ảnh train, không dùng làm test độc lập.'}
    manifest = folder/'manifest.json'
    rows = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []
    rows = [r for r in rows if r['id'] != entry['id']]
    rows.insert(0, entry)
    manifest.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(entry, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()

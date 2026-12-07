"""Measure downloaded original media; derivatives/annotated renders are excluded."""
from pathlib import Path
import csv
import hashlib
import json
import cv2

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'output/archive/Tuan1_DuLieu'


def digest(path):
    value=hashlib.sha256()
    with path.open('rb') as file:
        for block in iter(lambda:file.read(1024*1024),b''):value.update(block)
    return value.hexdigest()


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cache={}
    previous=OUT/'Danh_muc_video.csv'
    if previous.exists():
        with previous.open(encoding='utf-8-sig',newline='') as file:
            cache={row['file_path']:row for row in csv.DictReader(file)}
    sources=[('VnTraffic', [ROOT/'data/raw/vntraffic/VNTraffic_Original-video.mp4'],
              'https://zenodo.org/records/18195750','CC-BY-4.0','Vietnam',
              'Manual vehicle annotation pilot; event GT not verified'),
             ('FETV', sorted((ROOT/'data/raw/fetv/clips').glob('*.mp4')),
              'https://github.com/MoyoG/FETV','MEDIA_TERMS_UNCONFIRMED','Taiwan (source review)',
              'Candidate event clips; fisheye; downloaded archive lacks event JSON'),
             ('TrafficEvaluation', sorted((ROOT/'data/raw/zenodo-14041920').glob('*.mp4')),
              'https://zenodo.org/records/14041920','CC-BY-4.0','Foreign; author affiliated with Lisbon',
              'Candidate red-light footage; temporal events/signals need manual verification')]
    rows=[];summary=[]
    for dataset,paths,url,license_name,location,usage in sources:
        group_rows=[]
        for path in paths:
            key=path.relative_to(ROOT).as_posix();hashed=digest(path)
            old=cache.get(key)
            if old and old['sha256']==hashed:
                readable=old['first_frame_readable']=='True'
                fps=float(old['fps']);count=int(old['frames']);width=int(old['width']);height=int(old['height'])
            else:
                cap=cv2.VideoCapture(str(path))
                try:
                    readable,frame=cap.read()
                    fps=cap.get(cv2.CAP_PROP_FPS);count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                finally:cap.release()
            try:
                duration=count/fps if fps>0 else None
                if dataset=='FETV':group='FETV-source-'+path.stem.split('_')[0]
                elif dataset=='VnTraffic':group='VN_Hanoi_QuangTrung_LeTrongTan_01'
                else:group='zenodo-14041920-all-recordings-pending-source-mapping'
                row={'dataset':dataset,'file_path':path.relative_to(ROOT).as_posix(),'source_group':group,
                     'bytes':path.stat().st_size,'sha256':hashed,'width':width,'height':height,
                     'fps':round(fps,6),'frames':count,'nominal_seconds':round(duration,6) if duration is not None else '',
                     'first_frame_readable':bool(readable),'source_url':url,'license':license_name,
                     'location_note':location,'split':'unassigned_pilot_not_independent_test',
                     'event_gt_status':'NOT_VERIFIED','usage':usage,
                     'scope_screening':'manual_review_pending','content_overlap_note':''}
                if dataset=='VnTraffic':row['scope_screening']='daylight_vehicle_annotation_pilot_only'
                elif path.name in ['2024-04-24 10-35-00.mp4','2024-11-04 12-00-31.mp4']:
                    row['scope_screening']='EXCLUDED_FROM_DAYLIGHT_SCOPE_night_or_dusk_screen_recording'
                elif path.name=='rlr_occasions.mp4':
                    row['scope_screening']='mixed_day_night_compilation_needs_segmentation_and_source_verification'
                elif path.name=='video3.mp4':
                    row['scope_screening']='daylight_candidate_visible_signal_line_needs_event_direction_and_media_terms_review'
                    row['content_overlap_note']='Visual overlap with opening of rlr_occasions.mp4; NOT an independent recording'
                rows.append(row);group_rows.append(row)
            finally:pass
        summary.append({'dataset':dataset,'downloaded_original_videos':len(paths),
                        'readable_first_frames':sum(r['first_frame_readable'] for r in group_rows),
                        'nominal_seconds':round(sum(float(r['nominal_seconds'] or 0) for r in group_rows),3),
                        'bytes':sum(r['bytes'] for r in group_rows),
                        'source_groups':len({r['source_group'] for r in group_rows}),
                        'source_url':url,'license':license_name,'location_note':location,'usage':usage})
    with (OUT/'Danh_muc_video.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    with (OUT/'Tong_hop_nguon.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(summary[0]));writer.writeheader();writer.writerows(summary)
    result={'inventory_date':'2026-11-18','week':'12/11/2026–18/11/2026','sources':summary,
            'total_original_video_files':len(rows),'unique_file_hashes':len({r['sha256'] for r in rows}),
            'total_nominal_seconds':round(sum(float(r['nominal_seconds'] or 0) for r in rows),3),
            'unreadable_first_frames':[r['file_path'] for r in rows if not r['first_frame_readable']],
            'manual_annotation_batch_images':len(list((ROOT/'data/annotation/vn-batch01/images/train').glob('*.jpg'))),
            'manual_label_review':'Student screenshot shows 11 draft annotations on one image; no export received, not final verified labels',
            'limitations':['Nominal durations come from frame_count/FPS; not a full-frame decoder audit or a guarantee of CFR.',
                           'Clip duration sums may overlap recordings; do not call this independent test duration.',
                           'Annotated render videos, prepared pilots and AICC videos inside the downloaded ZIP are not counted as new original videos.',
                           'No independent verified event ground truth or training/test split yet.']}
    (OUT/'Kiem_ke_du_lieu.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True,indent=2))


if __name__=='__main__':main()

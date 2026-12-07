"""One-to-one event evaluation; spatial matching avoids comparing tracker IDs.

Both JSON files are arrays of {video_id, kind, timestamp, position:[x,y]}.
Positions must use the same normalized bottom-center convention as annotation.
All raw predictions are scored, including those rejected by manual reviewers.
"""
import argparse
import json
import math
import sys
from pathlib import Path


def _validate(events):
    if not isinstance(events, (list, tuple)):
        raise ValueError('Cần danh sách sự kiện')
    for i,event in enumerate(events):
        if not isinstance(event, dict):
            raise ValueError(f'Sự kiện {i}: sai cấu trúc')
        if not isinstance(event.get('video_id'),str) or not event['video_id'].strip(): raise ValueError(f'Sự kiện {i}: thiếu video_id nguồn')
        if event.get('kind') not in ['red_light','wrong_way']: raise ValueError(f'Sự kiện {i}: loại không hợp lệ')
        if type(event.get('timestamp')) not in (float,int) or not math.isfinite(event['timestamp']) or event['timestamp']<0: raise ValueError(f'Sự kiện {i}: thời điểm không hợp lệ')
        point=event.get('position')
        if not isinstance(point,(list,tuple)) or len(point)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in point): raise ValueError(f'Sự kiện {i}: vị trí không hợp lệ')


def evaluate(predictions,ground_truth,time_tolerance=1.,spatial_tolerance=.1):
    if (type(time_tolerance) not in (int,float) or type(spatial_tolerance) not in (int,float)
            or not math.isfinite(time_tolerance) or not math.isfinite(spatial_tolerance)
            or time_tolerance<0 or not 0<=spatial_tolerance<=math.sqrt(2)): raise ValueError('Ngưỡng đánh giá không hợp lệ')
    _validate(predictions);_validate(ground_truth)
    results={}
    for kind in ['red_light','wrong_way']:
        pred=[e for e in predictions if e['kind']==kind]
        gt=[e for e in ground_truth if e['kind']==kind]
        candidates=[]
        for event in pred:
            matches=[j for j,truth in enumerate(gt) if event['video_id']==truth['video_id']
                     and abs(event['timestamp']-truth['timestamp'])<=time_tolerance
                     and math.dist(event['position'],truth['position'])<=spatial_tolerance]
            candidates.append(sorted(matches,key=lambda j:abs(event['timestamp']-gt[j]['timestamp'])))
        assigned={}
        def augment(i,visited):
            for j in candidates[i]:
                if j in visited: continue
                visited.add(j)
                if j not in assigned or augment(assigned[j],visited):
                    assigned[j]=i;return True
            return False
        # Maximum-cardinality bipartite matching prevents greedy under-counting.
        for i in range(len(pred)): augment(i,set())
        tp=len(assigned);fp=len(pred)-tp;fn=len(gt)-tp
        precision=tp/(tp+fp) if tp+fp else None
        recall=tp/(tp+fn) if tp+fn else None
        f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None
        results[kind]={'tp':tp,'fp':fp,'fn':fn,'precision':precision,'recall':recall,'f1':f1,'predicted':len(pred),'ground_truth':len(gt)}
    return {'per_class':results,'time_tolerance':time_tolerance,'spatial_tolerance':spatial_tolerance,
            'matching':'one_to_one_same_source_video_class_time_and_position',
            'note':'null = không có mẫu/số chia; không được diễn giải là đạt yêu cầu. Không phải mAP phát hiện xe.'}


def read_reviewed_truth(paths, predictions):
    """Read full-video reviews exported by annotate.html, including empty reviews."""
    coverage = {}
    truth = []
    for path in paths:
        review = json.loads(Path(path).read_text(encoding='utf-8-sig'))
        if not isinstance(review, dict):
            raise ValueError(f'{path}: cần bản nháp từ trang gán nhãn')
        video = review.get('video_id')
        duration = review.get('duration_seconds')
        author = review.get('annotator')
        if (not isinstance(video, str) or not video.strip() or video in coverage
                or not isinstance(author, str) or not author.strip()
                or review.get('reviewed_full_video') is not True
                or review.get('position_convention') != 'normalized_bottom_center'
                or type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0
                or not isinstance(review.get('source'), dict) or not review['source']):
            raise ValueError(f'{path}: thiếu thông tin duyệt toàn bộ video hoặc trùng video_id')
        source_id = review['source'].get('video_id')
        if source_id and source_id != video:
            raise ValueError(f'{path}: mã nguồn không khớp với video đã duyệt')
        events = review.get('events')
        if not isinstance(events, list) or not all(isinstance(e, dict) for e in events):
            raise ValueError(f'{path}: thiếu danh sách sự kiện')
        _validate(events)
        for event in events:
            if (event['video_id'] != video or event.get('certainty') != 'verified'
                    or event['timestamp'] > duration or not isinstance(event.get('note'), str)
                    or not event['note'].strip()):
                raise ValueError(f'{path}: sự kiện chưa xác minh hoặc sai nguồn/thời gian')
        truth.extend(events)
        coverage[video] = dict(duration_seconds=duration, annotator=author, events=len(events))
    _validate(predictions)
    for event in predictions:
        video = event['video_id']
        if video not in coverage or event['timestamp'] > coverage[video]['duration_seconds']:
            raise ValueError('Dự đoán nằm ngoài video hoặc thời lượng đã duyệt')
    return truth, coverage


def summarize_coverage(truth, coverage):
    """Report a conservative count from full-video review drafts, not acceptance."""
    counts = {}
    for kind in ('red_light', 'wrong_way'):
        counts[kind] = len({(e['video_id'], e['timestamp'], tuple(e['position']))
                            for e in truth if e['kind'] == kind})
    counts['fully_reviewed_zero_event_clips'] = sum(row['events'] == 0 for row in coverage.values())
    return {
        'reviewed_clips': len(coverage),
        'reviewed_clip_seconds': sum(row['duration_seconds'] for row in coverage.values()),
        'counts': counts,
        'remaining_to_30_each': {name: max(0, 30 - count) for name, count in counts.items()},
        'note': ('Đếm theo bản nháp: mỗi clip rỗng đã duyệt tính tối đa một đoạn; không kiểm tra '
                 'quyền dùng, độ rõ của hai hành vi, nguồn trùng, phiên độc lập hoặc kết quả chạy pipeline.'),
    }


def load_adjudications(paths):
    """Read adjudication sidecars and return disputed records keyed by video_id."""
    disputed = {}
    for raw in paths or ():
        path = Path(raw)
        payload = json.loads(path.read_text(encoding='utf-8-sig'))
        if not isinstance(payload, dict):
            continue
        vid = str(payload.get('video_id', '')).strip()
        status = str(payload.get('status', '')).strip()
        if vid and status.lower().startswith('disputed'):
            disputed[vid] = {
                'video_id': vid,
                'status': status,
                'sidecar': str(path),
                'affected_claims': str(payload.get('affected_claims', '')).strip(),
            }
    return disputed


if __name__=='__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser();parser.add_argument('--pred')
    labels = parser.add_mutually_exclusive_group(required=True)
    labels.add_argument('--gt')
    labels.add_argument('--review-draft', nargs='+', help='Bản nháp đã duyệt toàn bộ từ trang gán nhãn')
    parser.add_argument('--coverage-only', action='store_true', help='Chỉ kiểm kê bản nháp, chưa tính F1')
    parser.add_argument('--output');parser.add_argument('--time-tolerance',type=float,default=1.)
    parser.add_argument('--spatial-tolerance',type=float,default=.1);parser.add_argument('--allow-synthetic',action='store_true')
    parser.add_argument('--adjudication', nargs='*', default=[], help='Tệp sidecar phân xử tranh luận')
    parser.add_argument('--manifest', help='Manifest tùy chọn để tự động phát hiện sidecar phân xử')
    args=parser.parse_args()
    if args.coverage_only:
        if not args.review_draft or args.pred:
            parser.error('--coverage-only cần --review-draft và không dùng --pred')
    elif not args.pred:
        parser.error('Cần --pred để chấm sự kiện')
    pred=json.loads(Path(args.pred).read_text(encoding='utf-8-sig')) if args.pred else []
    if args.review_draft:
        try:
            gt, coverage = read_reviewed_truth(args.review_draft, pred)
        except ValueError as error:
            parser.error(str(error))
    else:
        gt=json.loads(Path(args.gt).read_text(encoding='utf-8-sig'))
    if not isinstance(pred, list) or not isinstance(gt, list):
        parser.error('Cần danh sách sự kiện JSON cho --pred và --gt')
    synthetic=any(isinstance(e, dict) and e.get('evidence_mode')=='synthetic' for e in pred+gt)
    if synthetic and not args.allow_synthetic: raise SystemExit('Có dữ liệu mô phỏng. Dùng --allow-synthetic chỉ để kiểm tra công cụ, không báo cáo chất lượng thực.')
    adjudication_paths = list(args.adjudication or [])
    if args.manifest:
        adjudication_paths.extend(str(p) for p in sorted(Path(args.manifest).resolve().parent.glob('*adjudication*.json')))
    disputed_map = load_adjudications(adjudication_paths)
    gt_video_ids = {e.get('video_id') for e in gt if isinstance(e, dict)}
    active_disputed = [disputed_map[vid] for vid in sorted(gt_video_ids & set(disputed_map))]
    result = {} if args.coverage_only else evaluate(pred,gt,args.time_tolerance,args.spatial_tolerance)
    result['evidence_mode']='synthetic' if synthetic else 'requires_verified_real_annotations'
    if active_disputed:
        result['disputed_videos'] = active_disputed
        result['official_metrics_withdrawn'] = True
        result['adjudication_warnings'] = [
            f"Kết quả chứa nhãn đang tranh luận ({', '.join(d['video_id'] for d in active_disputed)}); không công bố thành F1 xác nhận."
        ]
    if args.review_draft:
        result['reviewed_videos'] = coverage
        result['coverage'] = summarize_coverage(gt, coverage)
    content=json.dumps(result,ensure_ascii=False,indent=2)
    if args.output: Path(args.output).write_text(content,encoding='utf-8')
    print(content)

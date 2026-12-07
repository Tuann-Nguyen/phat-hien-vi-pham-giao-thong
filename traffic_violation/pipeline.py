"""Recorded-video pipeline. Synthetic replay and YOLO inference stay explicit."""
from dataclasses import asdict
from collections import deque
from pathlib import Path
import json
import math
import time
import os
import subprocess
import threading
import cv2

from .engine import CameraConfig, TrackObservation, ViolationEngine
from .signals import SignalSmoother, signal_states


def write_jpeg(path, frame):
    """OpenCV imwrite can fail on Vietnamese Windows paths; write encoded bytes."""
    ok, encoded = cv2.imencode('.jpg', frame)
    if not ok:
        raise ValueError('Không mã hóa được ảnh minh chứng.')
    Path(path).write_bytes(encoded.tobytes())


def transcode_h264(source, target):
    """Transcode a video to browser-compatible H264 MP4 atomically at target."""
    import imageio_ffmpeg
    source = Path(source)
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(f'{target.stem}.{os.getpid()}.{threading.get_ident()}.tmp.mp4')
    command = [imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y',
               '-i', str(source), '-an', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', str(temp)]
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    result = subprocess.run(command, capture_output=True, timeout=600, creationflags=flags)
    if result.returncode or not temp.is_file():
        temp.unlink(missing_ok=True)
        raise ValueError('Không chuyển được video sang H264: ' + result.stderr.decode(errors='replace')[-300:])
    temp.replace(target)
    return target


def browser_video(path):
    """Transcode fallback mp4v into browser-compatible H264 with bundled ffmpeg."""
    path = Path(path)
    return transcode_h264(path, path)


def is_browser_h264_mp4(path):
    """Return True only for MP4 files already using an H264 video stream."""
    path = Path(path)
    if path.suffix.lower() != '.mp4' or not path.is_file():
        return False
    cap = cv2.VideoCapture(str(path))
    try:
        if not cap.isOpened():
            return False
        code = int(cap.get(cv2.CAP_PROP_FOURCC))
        fourcc = ''.join(chr((code >> (8 * idx)) & 0xFF) for idx in range(4)).lower()
        return fourcc in {'avc1', 'h264', 'x264'}
    finally:
        cap.release()


def ensure_browser_video(source, cache_path):
    """Return a browser-playable video path, caching H264 MP4 outside raw uploads."""
    source = Path(source)
    if is_browser_h264_mp4(source):
        return source
    cache_path = Path(cache_path)
    if cache_path.is_file() and cache_path.stat().st_mtime_ns >= source.stat().st_mtime_ns:
        return cache_path
    try:
        return transcode_h264(source, cache_path)
    except (OSError, ValueError, ImportError, subprocess.SubprocessError):
        return source


def video_info(path):
    cap = cv2.VideoCapture(str(path))
    try:
        ok, frame = cap.read()
        if not ok:
            raise ValueError('Không đọc được video. Hãy dùng MP4/AVI hợp lệ.')
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not 0 < fps <= 240:
            raise ValueError('Video thiếu FPS hợp lệ (0 < FPS ≤ 240).')
        h, w = frame.shape[:2]
        if w * h > 3840 * 2160:
            raise ValueError('Bản thử nghiệm hỗ trợ tối đa 3840 × 2160.')
        frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        if not math.isfinite(frames) or frames <= 0 or not float(frames).is_integer():
            raise ValueError('Video thiếu số khung hình khai báo hợp lệ; kiểm tra hoặc chuẩn hóa bản sao nguồn trước khi xử lý.')
        return {'width': w, 'height': h, 'fps': fps, 'frames': int(frames), 'preview': frame}
    finally:
        cap.release()


def _draw(frame, observations, camera_config, states, violations):
    h, w = frame.shape[:2]
    def point(p): return int(p[0] * w), int(p[1] * h)
    import numpy as np
    zones = camera_config.zones if hasattr(camera_config, 'zones') else camera_config.get('zones', ())
    for zone in zones:
        polygon = zone.polygon if hasattr(zone, 'polygon') else zone['polygon']
        stop_line = zone.stop_line if hasattr(zone, 'stop_line') else zone.get('stop_line')
        cv2.polylines(frame, [np.array([point(p) for p in polygon], dtype=np.int32)], True, (130, 180, 70), 1)
        if stop_line:
            cv2.line(frame, point(stop_line[0]), point(stop_line[1]), (60, 180, 255), 2)
    for obs in observations:
        a, b, c, d = obs.bbox
        bad = obs.track_id in violations
        color = (70, 70, 240) if bad else (70, 220, 110)
        cv2.rectangle(frame, point((a, b)), point((c, d)), color, 2)
        cv2.putText(frame, f'{obs.class_name} #{obs.track_id}', point((a, max(0.02, b - .015))), cv2.FONT_HERSHEY_SIMPLEX, .45, color, 1)
    cv2.putText(frame, '  '.join(f'{k}: {v}' for k, v in states.items()), (12, h-12), cv2.FONT_HERSHEY_SIMPLEX, .45, (245, 245, 245), 1)
    return frame


def _resolve_track_class_ids(model, allowed_classes):
    """Map configured vehicle class names to integer YOLO class IDs for pre-tracker filtering."""
    raw_names = getattr(model, 'names', None)
    if isinstance(raw_names, dict):
        names = {int(cid): str(name).strip() for cid, name in raw_names.items()}
    elif isinstance(raw_names, (list, tuple)):
        names = {idx: str(name).strip() for idx, name in enumerate(raw_names)}
    else:
        names = {}
    if not names:
        return None
    class_ids = [cid for cid, name in sorted(names.items()) if name in allowed_classes]
    if not class_ids:
        raise ValueError(f'Mô hình không chứa lớp phương tiện khớp cấu hình: {", ".join(sorted(allowed_classes))}.')
    return class_ids


def _job_tracker(output_dir, fps, max_track_gap, tracker_type='bytetrack'):
    """Sync tracker track_buffer frames (ByteTrack/OC-SORT) to max_track_gap seconds at video FPS."""
    tracker_name = str(tracker_type or 'bytetrack').strip().lower()
    if tracker_name not in ('bytetrack', 'ocsort'):
        raise ValueError(f'Unsupported tracker_type: {tracker_type}')
    try:
        import ultralytics
        import yaml
        base = Path(ultralytics.__file__).resolve().parent / 'cfg' / 'trackers' / f'{tracker_name}.yaml'
        if base.is_file():
            cfg = yaml.safe_load(base.read_text(encoding='utf-8')) or {}
            allowed_gap_frames = math.floor(fps * max_track_gap + 1e-9)
            # Ultralytics checks _remove_stale_lost after association and updates removed_stracks
            # after filtering lost_stracks, so lost tracks stay re-associable for track_buffer + 2 frames.
            cfg['track_buffer'] = max(0, allowed_gap_frames - 2)
            target = Path(output_dir) / f'{tracker_name}-job.yaml'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding='utf-8')
            return str(target)
    except Exception:
        pass
    return f'{tracker_name}.yaml'


def process_video(job_id, source, output_dir, raw_config, mode, weights, store, replay_path=None):
    start = time.perf_counter()
    cap = None
    writer = None
    track_log = None
    try:
        config = CameraConfig.from_dict(raw_config)
        info = video_info(source)
        engine = ViolationEngine(config)
        smoother = SignalSmoother(config.signal_smoothing_window)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir/'config.json').write_text(json.dumps(raw_config, ensure_ascii=False, indent=2), encoding='utf-8')
        track_log = (output_dir/'tracks.jsonl').open('w',encoding='utf-8')
        model = None
        replay = None
        allowed_classes = set(config.vehicle_classes)
        track_class_ids = None
        if mode == 'synthetic':
            replay = json.loads(Path(replay_path).read_text(encoding='utf-8'))
        elif mode == 'yolo':
            if not Path(weights).is_file():
                raise ValueError('Chưa có trọng số trong models/. Xem hướng dẫn cài mô hình.')
            try:
                os.environ.setdefault('YOLO_CONFIG_DIR',str(Path(output_dir).parent.parent/'ultralytics'))
                os.environ.setdefault('YOLO_AUTOINSTALL','false')
                from ultralytics import YOLO
            except ImportError as exc:
                raise ValueError('Chưa cài thư viện suy luận. Cài nhóm inference theo README.') from exc
            model = YOLO(str(weights))
            track_class_ids = _resolve_track_class_ids(model, allowed_classes)
        else:
            raise ValueError('Chế độ xử lý không hợp lệ.')
        cap = cv2.VideoCapture(str(source))
        fps = info['fps']
        size = (info['width'], info['height'])
        result_path = output_dir/'annotated.mp4'
        writer = cv2.VideoWriter(str(result_path), cv2.VideoWriter_fourcc(*'avc1'), fps, size)
        codec = 'avc1'
        if not writer.isOpened():
            writer.release()
            writer = cv2.VideoWriter(str(result_path), cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
            codec = 'mp4v'
        if not writer.isOpened():
            raise ValueError('Không khởi tạo được bộ ghi MP4.')
        store.update(job_id, status='running', progress=0, info={k:v for k,v in info.items() if k!='preview'})
        # A 2-second 4K buffer would consume gigabytes; cap pre-roll at 96 MiB.
        pre_frames = max(1, min(int(fps * 2), (96*1024*1024)//(size[0]*size[1]*3)))
        buffer = deque(maxlen=pre_frames)
        pending_clips = []
        seen = set()
        last_seen = {}
        frame_idx = 0
        detected_frames = 0
        observation_count = 0
        unknown = {}
        unknown_raw = {}
        tracker_cfg = _job_tracker(output_dir, fps, config.max_track_gap, config.tracker_type) if mode == 'yolo' else f'{config.tracker_type}.yaml'
        base_time = 0.0
        clip_needs_transcode = False
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            timestamp = frame_idx/fps
            observed_time = cap.get(cv2.CAP_PROP_POS_MSEC)/1000.
            if frame_idx == 0 and observed_time > 0:
                base_time = observed_time
            rel_observed = observed_time - base_time if observed_time > 0 else observed_time
            if frame_idx > 0 and observed_time > 0 and abs(rel_observed-timestamp) > max(.1, 1.5/fps):
                raise ValueError('Video có thời gian khung hình không đều. Chuyển sang video CFR trước khi xử lý.')
            if replay is not None:
                values = replay['frames'].get(str(frame_idx), [])
                observations = [TrackObservation(**value) for value in values]
            else:
                device = os.environ.get('TRAFFIC_DEVICE', 'cpu')
                track_kwargs = dict(persist=True, tracker=tracker_cfg, device=device, imgsz=640, verbose=False)
                if track_class_ids is not None:
                    track_kwargs['classes'] = track_class_ids
                if config.confidence_threshold is not None:
                    track_kwargs['conf'] = config.confidence_threshold
                result = model.track(frame, **track_kwargs)[0]
                observations = []
                if result.boxes is not None and result.boxes.id is not None:
                    for box, tid, cls, score in zip(result.boxes.xyxyn.tolist(), result.boxes.id.tolist(), result.boxes.cls.tolist(), result.boxes.conf.tolist()):
                        name = str(result.names[int(cls)]).strip()
                        if name in allowed_classes:
                            x1, y1, x2, y2 = (max(0., min(1., float(v))) for v in box)
                            if x1 >= x2 or y1 >= y2:
                                continue
                            observations.append(TrackObservation(int(tid), (x1, y1, x2, y2), name, float(score)))
            raw_states, states = smoother.update_detailed(frame, config.signals)
            detected_frames += bool(observations)
            observation_count += len(observations)
            track_log.write(json.dumps({'frame':frame_idx,'timestamp':timestamp,'evidence_mode':mode,
                                        'signals':states,'signals_raw':raw_states,'observations':[asdict(obs) for obs in observations]},ensure_ascii=False)+'\n')
            for tid in list(last_seen):
                if timestamp - last_seen[tid] > config.max_track_gap + 1e-9:
                    last_seen.pop(tid)
                    seen.discard(tid)
            for obs in observations:
                last_seen[obs.track_id] = timestamp
            for key, value in states.items():
                unknown[key] = unknown.get(key, 0) + (value == 'unknown')
            for key, value in raw_states.items():
                unknown_raw[key] = unknown_raw.get(key, 0) + (value == 'unknown')
            events = engine.update(observations, timestamp, states, raw_signal_states=raw_states)
            seen.update(event.track_id for event in events)
            annotated = _draw(frame.copy(), observations, config, states, seen)
            if mode == 'synthetic':
                cv2.putText(annotated, 'SYNTHETIC REPLAY - NOT MODEL PREDICTIONS', (8, 18), cv2.FONT_HERSHEY_SIMPLEX, .4, (40, 210, 255), 1)
            writer.write(annotated)
            buffer.append(annotated.copy())
            for clip in list(pending_clips):
                clip['writer'].write(annotated)
                if timestamp >= clip['until']:
                    clip['writer'].release()
                    pending_clips.remove(clip)
            for event in events:
                filename = event.id
                image_path = output_dir/f'{filename}.jpg'
                write_jpeg(image_path, annotated)
                clip_path = output_dir/f'{filename}.mp4'
                cw = cv2.VideoWriter(str(clip_path), cv2.VideoWriter_fourcc(*codec), fps, size)
                if not cw.isOpened() and codec != 'mp4v':
                    cw.release()
                    cw = cv2.VideoWriter(str(clip_path), cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
                    clip_needs_transcode = True
                if not cw.isOpened():
                    cw.release()
                    raise ValueError('Không ghi được video minh chứng.')
                for past in buffer:
                    cw.write(past)
                pending_clips.append({'writer':cw, 'until':timestamp+2.})
                record = asdict(event)
                record.update(image=image_path.name, clip=clip_path.name, evidence_mode=mode,
                              pre_roll_seconds=max(0, (len(buffer)-1)/fps), requested_post_roll_seconds=2.,
                              confidence_meaning='detector_score_not_event_probability')
                store.add_event(job_id, record)
            frame_idx += 1
            if frame_idx % max(1, int(fps)) == 0:
                store.update(job_id, progress=min(.99, frame_idx/max(1, info['frames'])), processed_frames=frame_idx)
        for clip in pending_clips:
            clip['writer'].release()
        pending_clips.clear()
        # read()==False does not distinguish clean EOF from decoder failure.
        # Never silently accept missing tail frames under a percentage tolerance.
        decode_audit = {'reported_frames': info['frames'], 'decoded_frames': frame_idx,
                        'frame_delta': frame_idx - info['frames'],
                        'count_status': 'matched' if frame_idx == info['frames'] else 'mismatch',
                        'decoded_duration_seconds': frame_idx / fps,
                        'last_frame_timestamp_seconds': (frame_idx - 1) / fps if frame_idx else None,
                        'timing_basis': 'frame_index_over_declared_fps'}
        store.update(job_id, processed_frames=frame_idx, decode_audit=decode_audit)
        if frame_idx == 0 or frame_idx != info['frames']:
            raise ValueError(f'Không khớp số khung hình: khai báo {info["frames"]}, giải mã {frame_idx}. '
                             'Chưa xác minh xử lý đủ nguồn; kiểm tra giải mã/metadata hoặc chuẩn hóa bản sao có provenance trước khi đánh giá.')
        writer.release()
        writer = None
        track_log.close()
        track_log = None
        if codec == 'mp4v':
            for media in output_dir.glob('*.mp4'):
                browser_video(media)
            codec = 'h264-transcoded'
        elif clip_needs_transcode:
            for media in output_dir.glob('event-*.mp4'):
                browser_video(media)
        elapsed = time.perf_counter()-start
        store.update(job_id, status='completed', progress=1., processed_frames=frame_idx,
                     output='annotated.mp4', elapsed_seconds=round(elapsed,3), processing_fps=round(frame_idx/max(elapsed,1e-6),3),
                     unknown_signal_frames=unknown, unknown_raw_signal_frames=unknown_raw, codec=codec,
                     detected_frames=detected_frames,track_observations=observation_count,tracks='tracks.jsonl')
    except Exception as exc:
        store.update(job_id, status='failed', error=str(exc))
    finally:
        if cap is not None:
            cap.release()
        if writer is not None:
            writer.release()
        if track_log is not None:
            track_log.close()
        for clip in locals().get('pending_clips', []):
            clip['writer'].release()

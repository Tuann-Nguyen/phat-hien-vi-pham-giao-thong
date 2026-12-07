"""Local, single-user application. Bind to 127.0.0.1 by default."""
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
import csv
import hashlib
import io
import json
import os
import shutil
import uuid
import threading

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .demo import create_demo
from .engine import CameraConfig
from .pipeline import ensure_browser_video, process_video, video_info, write_jpeg
from .signals import signal_states
from .store import Store

ROOT = Path(__file__).resolve().parent.parent
_UPLOAD_EXTENSIONS = ('.mp4', '.avi', '.mov', '.mkv')
PREFERRED_MODELS = (
    'yolov8s_trafficcam_run35_v2_best.pt',
    'yolov8n_trafficcam_run35_v2_best.pt',
    'yolov8s_trafficcam_run30_best.pt',
    'yolov8n_trafficcam_run30_best.pt',
    'yolov8s.pt',
    'yolov8n.pt',
)


def _default_config_path():
    custom = os.environ.get('TRAFFIC_CONFIG_PATH')
    return Path(custom).resolve() if custom else (ROOT / 'configs' / 'camera.example.json')


def _models_dir():
    custom = os.environ.get('TRAFFIC_MODELS_DIR')
    return Path(custom).resolve() if custom else (ROOT / 'models')


DEFAULT_CONFIG = _default_config_path()


def _available_models():
    names = [p.name for p in sorted(_models_dir().glob('*.pt'))]
    rank = {name: idx for idx, name in enumerate(PREFERRED_MODELS)}
    return sorted(names, key=lambda name: (rank.get(name, len(PREFERRED_MODELS)), name))


def _default_model():
    models = _available_models()
    return models[0] if models else 'yolov8n.pt'


class JobRequest(BaseModel):
    video_id: str
    config: dict
    mode: Literal['yolo'] = 'yolo'
    model: str | None = None


class ReviewRequest(BaseModel):
    status: Literal['pending','confirmed','rejected']
    note: str = Field(default='', max_length=2000)


def create_app(data_dir=None):
    runtime = Path(data_dir or os.environ.get('TRAFFIC_DATA_DIR', ROOT/'runtime')).resolve()
    runtime.mkdir(parents=True, exist_ok=True)
    (runtime/'uploads').mkdir(exist_ok=True)
    (runtime/'jobs').mkdir(exist_ok=True)
    store = Store(runtime/'research.sqlite3')
    queue_lock = threading.RLock()
    transcode_guard = threading.Lock()
    transcode_locks = {}

    @asynccontextmanager
    async def lifespan(app):
        for job in store.jobs():
            if job['status'] in ['queued','running']:
                store.update(job['id'], status='interrupted', error='Ứng dụng đã dừng. Tạo tác vụ mới để chạy lại.')
        app.state.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='video')
        yield
        app.state.executor.shutdown(wait=True)

    app = FastAPI(title='H02 · Phát hiện phương tiện vi phạm giao thông', lifespan=lifespan)
    app.state.store = store
    app.state.runtime = runtime

    @app.middleware('http')
    async def disable_static_ui_cache(request, call_next):
        response = await call_next(request)
        path = request.url.path
        if path in ('/', '/index.html', '/app.js', '/styles.css', '/annotate.html', '/annotate.js', '/annotation-draft.mjs'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    def config_valid(raw):
        try:
            return CameraConfig.from_dict(raw)
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(400, f'Cấu hình không hợp lệ: {exc}') from exc

    def _serve_browser_video(source: Path, cache_path: Path):
        key = str(cache_path.resolve())
        with transcode_guard:
            lock = transcode_locks.setdefault(key, threading.Lock())
        with lock:
            served = ensure_browser_video(source, cache_path)
        return FileResponse(served, media_type='video/mp4') if served.suffix.lower() == '.mp4' else FileResponse(served)

    def _resolve_upload(upload_dir: Path):
        if not upload_dir.is_dir():
            return None, None
        source = None
        job_meta = None
        meta_path = upload_dir / 'metadata.json'
        if meta_path.is_file():
            try:
                loaded_meta = json.loads(meta_path.read_text(encoding='utf-8'))
            except (json.JSONDecodeError, OSError):
                loaded_meta = {}
            stored_name = Path(str(loaded_meta.get('filename', ''))).name
            if stored_name and (upload_dir / stored_name).is_file():
                source = upload_dir / stored_name
            if isinstance(loaded_meta.get('name'), str) and loaded_meta['name'].strip():
                job_meta = {'name': loaded_meta['name'].strip()}
        if source is None:
            source = next((upload_dir / f'source{ext}' for ext in _UPLOAD_EXTENSIONS if (upload_dir / f'source{ext}').is_file()), None)
        if source is None or not source.is_file():
            return None, job_meta
        return source, job_meta

    def _pilot_cache_path(source: Path):
        stat = source.stat()
        key = hashlib.sha256(f'{source.resolve()}:{stat.st_size}:{stat.st_mtime_ns}'.encode('utf-8')).hexdigest()
        return runtime / 'pilot_videos' / f'{key}.browser.mp4'

    def _job_source_pair(job: dict):
        video_id = str(job.get('video_id', ''))
        if job.get('pilot'):
            try:
                _, source, _ = pilot_files(video_id)
                return source, _pilot_cache_path(source)
            except HTTPException:
                return None
        if video_id == 'synthetic-demo' or job.get('mode') == 'synthetic':
            demo_id = str(job.get('demo_id', ''))
            if _valid_id(demo_id):
                demo_dir = runtime / 'demo' / demo_id
                source = demo_dir / 'synthetic.mp4'
                if source.is_file():
                    return source, demo_dir / 'synthetic.browser.mp4'
            return None
        if _valid_id(video_id):
            upload_dir = runtime / 'uploads' / video_id
            source, _ = _resolve_upload(upload_dir)
            if source is not None:
                return source, upload_dir / 'source.browser.mp4'
        return None

    def _decorate_job(job: dict):
        return {**job, 'source_video_url': f"/api/jobs/{job['id']}/source-video" if _job_source_pair(job) else None}

    def get_job(job_id):
        job = store.job(job_id)
        if not job:
            raise HTTPException(404, 'Không tìm thấy tác vụ.')
        return _decorate_job(job)

    def queue_job(source, video_id, raw, mode, weights=None, replay=None, metadata=None):
        config_valid(raw)
        with queue_lock:
            if any(j['status'] in ['queued','running'] for j in store.jobs()):
                raise HTTPException(409, 'Đang có tác vụ xử lý. Chờ hoàn tất trước khi chạy tiếp.')
            job_id = uuid.uuid4().hex
            out = runtime/'jobs'/job_id
            job = {'id':job_id, 'video_id':video_id, 'name':Path(source).name, 'mode':mode, 'status':'queued',
                   'progress':0., 'config':raw, 'created_at':datetime.now(timezone.utc).isoformat(),
                   'model':Path(weights).name if weights else None,
                   'notice':'Dữ liệu mô phỏng với quỹ đạo cho trước, không phải kết quả mô hình.' if mode=='synthetic' else 'Kết quả nghi vi phạm cần được xem lại.'}
            if metadata:
                job.update(metadata)
            store.save_job(job)
            app.state.executor.submit(process_video, job_id, source, out, raw, mode, weights, store, replay)
        return _decorate_job(job)

    @app.get('/api/health')
    def health():
        import importlib.util
        models = _available_models()
        return {'status':'ok', 'inference_installed':importlib.util.find_spec('ultralytics') is not None,
                'models':models, 'default_model':models[0] if models else None, 'version':'0.1.0'}

    @app.get('/api/config')
    def read_config():
        path = runtime/'camera.json'
        return json.loads((path if path.exists() else _default_config_path()).read_text(encoding='utf-8'))

    @app.put('/api/config')
    def save_config(raw:dict):
        config_valid(raw)
        (runtime/'camera.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        return raw

    def _finalize_upload(folder: Path, source: Path, original_name: str, video_id: str) -> dict:
        info = video_info(source)
        preview = folder / 'preview.jpg'
        write_jpeg(preview, info.pop('preview'))
        metadata = {
            'id': video_id,
            'name': original_name,
            'filename': source.name,
            **info,
            'preview_url': f'/api/videos/{video_id}/preview',
            'video_url': f'/api/videos/{video_id}/video',
        }
        (folder / 'metadata.json').write_text(json.dumps(metadata, ensure_ascii=False), encoding='utf-8')
        return metadata

    @app.post('/api/videos')
    async def upload(file:UploadFile=File(...)):
        suffix = Path(file.filename or '').suffix.lower()
        if suffix not in _UPLOAD_EXTENSIONS:
            raise HTTPException(400,'Chỉ nhận video MP4, AVI, MOV hoặc MKV.')
        video_id = uuid.uuid4().hex
        folder = runtime/'uploads'/video_id
        folder.mkdir()
        source = folder / f'source{suffix}'
        output = None
        try:
            count = 0
            output = await run_in_threadpool(source.open, 'wb')
            while chunk := await file.read(1024*1024):
                count += len(chunk)
                if count > 500*1024*1024:
                    raise HTTPException(413,'Video vượt giới hạn 500 MB của bản thử nghiệm.')
                await run_in_threadpool(output.write, chunk)
            await run_in_threadpool(output.close)
            output = None
            return await run_in_threadpool(_finalize_upload, folder, source, Path(file.filename).name, video_id)
        except ValueError as exc:
            if output is not None:
                await run_in_threadpool(output.close)
                output = None
            await run_in_threadpool(shutil.rmtree, folder, True)
            raise HTTPException(400,str(exc)) from exc
        except HTTPException:
            if output is not None:
                await run_in_threadpool(output.close)
                output = None
            await run_in_threadpool(shutil.rmtree, folder, True)
            raise
        except Exception:
            if output is not None:
                await run_in_threadpool(output.close)
                output = None
            await run_in_threadpool(shutil.rmtree, folder, True)
            raise
        finally:
            await file.close()

    @app.get('/api/videos/{video_id}/preview')
    def preview(video_id:str):
        if not _valid_id(video_id):
            raise HTTPException(404)
        path=runtime/'uploads'/video_id/'preview.jpg'
        if not path.exists():
            raise HTTPException(404)
        return FileResponse(path)

    def _detect_signal_candidates(preview_path: Path) -> dict:
        coco_path = next((_models_dir() / name for name in ('yolov8s.pt', 'yolov8n.pt') if (_models_dir() / name).is_file()), None)
        if coco_path is None:
            return {'candidates': [], 'model': None, 'notice': 'Chưa có trọng số COCO (yolov8s.pt / yolov8n.pt) để gợi ý vùng đèn.'}
        buf = np.frombuffer(preview_path.read_bytes(), dtype=np.uint8)
        frame = cv2.imdecode(buf, cv2.IMREAD_COLOR) if buf.size else None
        if frame is None:
            raise HTTPException(400, 'Không đọc được ảnh xem trước của video.')
        from ultralytics import YOLO
        detector = YOLO(str(coco_path))
        results = detector.predict(frame, classes=[9], conf=0.08, verbose=False)
        candidates = []
        if results and results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes_norm = results[0].boxes.xyxyn.tolist()
            confs = results[0].boxes.conf.tolist()
            for idx, (xyxyn, conf) in enumerate(zip(boxes_norm, confs)):
                roi = [round(max(0.0, min(1.0, float(v))), 4) for v in xyxyn]
                if roi[0] >= roi[2] or roi[1] >= roi[3]:
                    continue
                state = signal_states(frame, [{'id': f'tl-{idx}', 'roi': roi}])[f'tl-{idx}']
                candidates.append({'roi': roi, 'confidence': round(float(conf), 3), 'state': state})
        priority = {'red': 0, 'yellow': 1, 'green': 2, 'unknown': 3}
        candidates.sort(key=lambda item: (priority.get(item['state'], 9), -item['confidence']))
        return {'candidates': candidates, 'model': coco_path.name}

    @app.post('/api/videos/{video_id}/detect-signals')
    async def detect_signals(video_id: str):
        if not _valid_id(video_id):
            raise HTTPException(404, 'Video không tồn tại.')
        preview_path = runtime / 'uploads' / video_id / 'preview.jpg'
        if not preview_path.is_file():
            raise HTTPException(404, 'Không tìm thấy khung hình xem trước của video.')
        return await run_in_threadpool(_detect_signal_candidates, preview_path)

    @app.get('/api/videos/{video_id}/video')
    async def upload_video(video_id:str):
        if not _valid_id(video_id):
            raise HTTPException(404)
        upload_dir = runtime/'uploads'/video_id
        source, _ = _resolve_upload(upload_dir)
        if source is None:
            raise HTTPException(404)
        return await run_in_threadpool(_serve_browser_video, source, upload_dir/'source.browser.mp4')

    @app.post('/api/jobs')
    def start_job(request:JobRequest):
        if not _valid_id(request.video_id):
            raise HTTPException(404,'Video không tồn tại.')
        upload_dir = runtime/'uploads'/request.video_id
        source, job_meta = _resolve_upload(upload_dir)
        if source is None:
            raise HTTPException(404,'Video không tồn tại.')
        config_valid(request.config)
        model_name = _default_model() if request.model is None else request.model
        if Path(model_name).name != model_name or not model_name.endswith('.pt'):
            raise HTTPException(400,'Chọn tên trọng số trong thư mục models/.')
        weights=_models_dir()/model_name
        if not weights.is_file():
            raise HTTPException(400,'Chưa có trọng số. Xem models/README.md để tải mô hình ban đầu hoặc dùng trọng số Colab.')
        return queue_job(source,request.video_id,request.config,'yolo',weights,metadata=job_meta)

    @app.post('/api/demo')
    def demo():
        with queue_lock:
            if any(j['status'] in ['queued','running'] for j in store.jobs()):
                raise HTTPException(409, 'Đang có tác vụ xử lý. Chờ hoàn tất trước khi chạy tiếp.')
            demo_id = uuid.uuid4().hex
            source,replay=create_demo(runtime/'demo'/demo_id)
            raw=json.loads(_default_config_path().read_text(encoding='utf-8'))
            return queue_job(source,'synthetic-demo',raw,'synthetic',replay=replay,metadata={'demo_id':demo_id})

    def available_pilots():
        manifest = ROOT/'data'/'real-pilots'/'manifest.json'
        return json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []

    def pilot_files(pilot_id):
        pilot = next((p for p in available_pilots() if p['id']==pilot_id),None)
        if pilot is None:
            raise HTTPException(404,'Không tìm thấy video thử nghiệm thật.')
        base=ROOT/'data'/'real-pilots'
        if any(Path(pilot[k]).name!=pilot[k] for k in ['video','config']):
            raise HTTPException(400,'Đường dẫn video thử nghiệm không hợp lệ.')
        source=base/pilot['video'];config_file=base/pilot['config']
        if not source.is_file() or not config_file.is_file():
            raise HTTPException(404,'Video thử nghiệm chưa được chuẩn bị.')
        return pilot,source,json.loads(config_file.read_text(encoding='utf-8'))

    @app.get('/api/pilots')
    def pilots():
        result=[]
        for item in available_pilots():
            try:
                pilot,source,camera=pilot_files(item['id'])
            except HTTPException as exc:
                if exc.status_code == 404:
                    continue
                raise
            result.append({**pilot,'camera_config':camera,'video_url':f"/api/pilots/{item['id']}/video",
                           'preview_url':f"/api/pilots/{item['id']}/preview"})
        return result

    @app.get('/api/pilots/{pilot_id}/video')
    async def pilot_video(pilot_id:str):
        _,source,_=pilot_files(pilot_id)
        return await run_in_threadpool(_serve_browser_video, source, _pilot_cache_path(source))

    @app.get('/api/pilots/{pilot_id}/preview')
    def pilot_preview(pilot_id:str):
        pilot,source,_=pilot_files(pilot_id)
        # Cache by content hash; never use an untrusted manifest ID as a path.
        digest = hashlib.sha256()
        with source.open('rb') as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
        key = digest.hexdigest()
        folder=runtime/'previews';folder.mkdir(exist_ok=True)
        target=folder/(key+'.jpg')
        if not target.exists():
            write_jpeg(target,video_info(source)['preview'])
        return FileResponse(target)

    @app.post('/api/pilots/{pilot_id}/start')
    def start_pilot(pilot_id:str,model:str|None=None):
        pilot,source,camera=pilot_files(pilot_id)
        model_name=_default_model() if model is None else model
        if Path(model_name).name!=model_name or not model_name.endswith('.pt'):
            raise HTTPException(400,'Chọn tên mô hình trong models/.')
        weights=_models_dir()/model_name
        if not weights.is_file():
            raise HTTPException(400,'Chưa có mô hình đã chọn trong models/.')
        metadata={'name':pilot['title'],'notice':pilot['notice'],'pilot':True,
                  'source_video_id':pilot['source_video_id'],'source_clip':pilot['source_clip'],
                  'prepared_sha256':pilot['prepared_sha256'],'split':pilot['split']}
        return queue_job(source,pilot_id,camera,'yolo',weights,metadata=metadata)

    @app.get('/api/jobs')
    def list_jobs():
        return [_decorate_job(j) for j in store.jobs()]

    @app.get('/api/jobs/{job_id}')
    def job(job_id:str):
        return get_job(job_id)

    @app.get('/api/jobs/{job_id}/source-video')
    async def job_source_video(job_id:str):
        pair = _job_source_pair(get_job(job_id))
        if pair is None:
            raise HTTPException(404,'Không tìm thấy video gốc của tác vụ.')
        source, cache_path = pair
        return await run_in_threadpool(_serve_browser_video, source, cache_path)

    @app.get('/api/events')
    def events(job_id:str|None=None):
        if job_id:
            get_job(job_id)
        return store.events(job_id)

    @app.patch('/api/events/{event_id}')
    def review(event_id:str,request:ReviewRequest):
        try:
            return store.review(event_id,request.status,request.note)
        except KeyError as exc:
            raise HTTPException(404,'Sự kiện không tồn tại.') from exc

    @app.get('/api/export.csv')
    def export(job_id:str|None=None):
        if job_id:
            get_job(job_id)
        out=io.StringIO(newline='')
        fields=['id','job_id','video_id','kind','track_id','timestamp','class_name','confidence','confidence_meaning','evidence_mode','review','review_note','image','clip',
                'job_status','decode_count_status','reported_frames','processed_frames']
        writer=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore')
        writer.writeheader()
        jobs={}
        for event in store.events(job_id):
            # CSV is a review/diagnostic export, not the evaluation JSON endpoint.
            # Keep partial predictions but make their source completeness explicit.
            event_job_id=event.get('job_id')
            if event_job_id not in jobs:
                jobs[event_job_id]=store.job(event_job_id) or {}
            job=jobs[event_job_id]
            audit=job.get('decode_audit',{})
            values={**event,'job_status':job.get('status','unknown'),
                    'decode_count_status':audit.get('count_status','unknown'),
                    'reported_frames':audit.get('reported_frames',job.get('info',{}).get('frames','')),
                    'processed_frames':job.get('processed_frames','')}
            # Prevent spreadsheet formula execution when user notes are exported.
            row={k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v) for k,v in values.items()}
            writer.writerow(row)
        return Response('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="events.csv"'})

    @app.get('/api/export.json')
    def export_predictions(job_id:str):
        job=get_job(job_id)
        if job['status']!='completed':
            raise HTTPException(409,'Chỉ xuất dự đoán để đánh giá sau khi tác vụ hoàn tất.')
        # Include EVERY raw prediction, even manually rejected ones, to retain FPs.
        fields=('video_id','kind','timestamp','position','evidence_mode','id','review')
        return JSONResponse([{k:e[k] for k in fields} for e in store.events(job_id)],
                            headers={'Content-Disposition':'attachment; filename="predicted-events.json"'})

    @app.get('/api/media/{job_id}/{filename}')
    def media(job_id:str,filename:str):
        get_job(job_id)
        if not _valid_id(job_id) or Path(filename).name!=filename or Path(filename).suffix not in ['.mp4','.jpg','.json','.jsonl']:
            raise HTTPException(404)
        path=runtime/'jobs'/job_id/filename
        if not path.is_file():
            raise HTTPException(404)
        return FileResponse(path)

    app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='web')
    return app


def _valid_id(value):
    return len(value)==32 and all(c in '0123456789abcdef' for c in value)


app=create_app()

# Phương án Đưa Traffic Lab (H02) lên Production

> **Giới hạn vận hành hiện hành (Localhost-Only):** Phiên bản đồ án H02 hiện tại **chưa có xác thực người dùng** (`PUT /api/config`, `PATCH /api/events/{id}`) và phải giữ truy cập cục bộ (`127.0.0.1`) theo `AGENTS.md`. Khi chạy `Dockerfile` trên máy cá nhân, **bắt buộc** chỉ publish về loopback: `docker run --rm -p 127.0.0.1:8000:8000 <image>` (không dùng `-p 8000:8000` và không bật tunnel/public trước khi hoàn thành các bước bảo mật ở Mục 5). Ba kiến trúc bên dưới là phương án tham khảo cho giai đoạn phát triển tiếp theo sau đồ án.

Tài liệu đối chiếu **trực tiếp mã nguồn hiện tại** (`traffic_violation/app.py`, `pipeline.py`, `store.py`, `engine.py`, `signals.py`, `Dockerfile`) để đánh giá các nút thắt kỹ thuật và thiết kế 3 phương án triển khai thực tế: **Cloudflare (Tunnel + Access + R2)**, **Render (PaaS)** và **GPU VPS (Docker Compose)**.

---

## 1. Các nút thắt cố hữu trong bản MVP hiện tại (cần xử lý trước khi public)

| Điểm nghẽn xác minh trong mã nguồn | Vị trí mã | Tác động khi lên Production |
|---|---|---|
| **Thực thi đơn tiến trình trong API** | `app.py` (`queue_lock`, `ThreadPoolExecutor(max_workers=1)`, `lifespan` gán mọi job thành `interrupted`) | Không thể chạy `--workers > 1`; rolling deploy làm chết job đang chạy; 1 video dài khóa toàn bộ người dùng khác (`HTTP 409`). |
| **I/O đồng bộ chặn event loop** | `app.py` `upload()` gọi đồng bộ `video_info()` + `write_jpeg()`; `pilot_preview` gọi `read_bytes()` | Video nặng làm đứng `/api/health` và API polling tiến độ của mọi phiên truy cập khác. |
| **SQLite cục bộ theo file + full-table scan** | `store.py` (`PRAGMA journal_mode=WAL`, JSON blob `jobs()`/`events()` không phân trang) | Không chia sẻ được giữa Web và Worker trên nhiều container; không dùng được qua NFS/SMB; đọc chậm khi dữ liệu lớn. |
| **Suy luận CPU & double-encode MP4** | `pipeline.py` (`device` mặc định `cpu`, load lại `YOLO(weights)` mỗi job; ghi `mp4v` rồi chạy tiếp `imageio-ffmpeg` `libx264` timeout 600s) | RSS đạt ~`533–1.064 MiB` (tràn RAM container `512 MB`), CPU ~`3,5–8,5 FPS`, gấp đôi ghi đĩa và dễ timeout trên video dài. |
| **Upload trực tiếp 500 MB & thiếu bảo mật** | `app.py` (`POST /api/videos` đến 500 MB), `app.js`, chưa có Auth/CORS/Rate-limit, `camera.json` dùng chung toàn cục | Vượt ngưỡng **100 MB** của Cloudflare Tunnel proxy (trả `413`); ai cũng sửa cấu hình camera, xem/duyệt/xóa dữ liệu của người khác được; `runtime/` phình vô hạn. |

---

## 2. Phương án 1 — Cloudflare Tunnel + Access + R2 (Ưu tiên cho Server phòng Lab / Máy có sẵn GPU)

Phù hợp nhất khi nhóm/nhà trường **đã có PC/Server cục bộ gắn GPU (ví dụ RTX 3060/4060 hoặc T4)** muốn public ra Internet an toàn mà **không tốn phí thuê VPS GPU hàng tháng** và không mở port router.

### Kiến trúc đề xuất
- **Cloudflare Zero Trust Tunnel (`cloudflared`):** tạo đường hầm TLS outbound từ máy server/lab ra edge Cloudflare (`traffic.domain.com` → `127.0.0.1:8000`). Chạy Uvicorn với `--proxy-headers`.
- **Cloudflare Access:** đặt lớp đăng nhập (Google/GitHub/Email OTP) ngay trước tên miền. Backend kiểm chứng header `Cf-Access-Jwt-Assertion` theo JWKS + `ACCESS_AUD` và gắn `owner_email` cho từng job/cấu hình.
- **Cloudflare R2 (Object Storage thay upload trực tiếp):** **bắt buộc** nếu nhận video > 100 MB vì Cloudflare Tunnel proxy chặn HTTP body `> 100 MB`.
  - Luồng mới: Browser xin Presigned PUT URL → đẩy thẳng MP4 lên R2 → gọi `/api/jobs` kèm `object_key` → Worker GPU kéo file từ R2, xử lý và đẩy `annotated.mp4` + ảnh/clip ±2s ngược lên R2 → UI phát bằng Presigned GET URL (có chính sách Lifecycle xóa sau 7–30 ngày).
- **Ưu điểm:** 0đ chi phí mở port/IP tĩnh, DDoS + SSL + Access SSO miễn phí (gói Free ≤ 50 user), tận dụng tối đa GPU nội bộ.
- **Nhược điểm:** Phụ thuộc đường truyền/điện của máy chủ đặt tại lab nếu dùng máy cá nhân.

---

## 3. Phương án 2 — Render.com (PaaS nhanh gọn cho bản Demo Online ít tải)

Phù hợp để **giảng viên/nhà tuyển dụng dùng thử trực tuyến (`live demo`)** từ repo GitHub mà không cần quản trị Linux/VPS.

### Kiến trúc bắt buộc trên Render
**Không** chạy gói Web đơn lẻ với SQLite + Persistent Disk (vì Disk chỉ gắn vào đúng 1 service và không chia sẻ được giữa Web và Worker; gói Starter CPU 512 MB RAM sẽ **OOM** ngay khi nạp PyTorch + YOLO + OpenCV). Cấu trúc tối thiểu gồm:
1. **Render Web Service (`uvicorn`):** chỉ phục vụ giao diện, xác thực, nhận cấu hình, trả JSON/CSV (không cài hoặc không nạp PyTorch nặng, RAM 512 MB đủ).
2. **Render Background Worker (hoặc dịch vụ GPU riêng):** đóng gói từ `Dockerfile` trong repo, tối thiểu **≥ 2 GB RAM** (gói Standard), chạy **Redis Queue (Celery / RQ / Arq)** với `YOLOv8n_run30` hoặc bản xuất **ONNX / OpenVINO** để giữ RSS < 1,2 GB.
3. **Render Managed PostgreSQL + Key Value (Redis):** thay `traffic_violation/store.py` (SQLite) và `ThreadPoolExecutor(max_workers=1)`.
4. **Cloudflare R2 / AWS S3:** lưu video upload & kết quả thay cho thư mục `runtime/` vốn bị xóa mỗi lần redeploy (ephemeral disk) và tránh timeout HTTP của Render.

- **Ưu điểm:** Deploy tự động khi `git push` từ GitHub, quản lý TLS/domain sẵn.
- **Nhược điểm:** Render không có GPU chuyên dụng giá rẻ; suy luận CPU trên video dài (> 2–3 phút 720p) rất chậm (`~4–8 FPS`) và chi phí worker ≥ 2 GB RAM khá cao so với VPS.

---

## 4. Phương án 3 — GPU VPS + Docker Compose (Khuyến nghị cho Production thực sự)

Phù hợp khi cần xử lý **nhiều camera / video 720p–1080p liên tục đạt tốc độ thực tế `≥ 20–60 FPS`**.

### Kiến trúc Docker Compose chuẩn hóa
- **Reverse Proxy:** Caddy hoặc Nginx (hoặc Cloudflare Tunnel phía trước) quản lý HTTPS, giới hạn rate-limit và `client_max_body_size`.
- **Container `api`:** FastAPI + Gunicorn/Uvicorn (`--workers 2 --proxy-headers`), JWT Auth, CORS theo whitelist domain, phân trang `/api/jobs` và `/api/events`.
- **Container `worker-gpu`:** NVIDIA Container Toolkit (`--gpus all`), biến môi trường `TRAFFIC_DEVICE=0`, nạp sẵn mô hình `YOLO` một lần trong tiến trình worker (không load lại mỗi job), pipe thẳng frame ra `ffmpeg` (`h264_nvenc` hoặc `libx264 -movflags +faststart`) thay vì ghi `mp4v` rồi transcode lại.
- **Container `postgres` + `redis` + MinIO/R2:** lưu trữ bền vững, tìm kiếm lịch sử có chỉ mục và dọn rác tự động sau N ngày.

---

## 5. Lộ trình nâng cấp mã nguồn để sẵn sàng lên Production

1. **Bước 1 (Tách hàng đợi & DB):** chuyển `store.py` sang tầng repository hỗ trợ **PostgreSQL** (`SQLAlchemy` + `Alembic`), chuyển `queue_job` sang hàng đợi **Redis + Arq/RQ**, bỏ `ThreadPoolExecutor(max_workers=1)` trong `app.py`.
2. **Bước 2 (Lưu trữ S3/R2 & Upload Presigned):** thay upload multipart 500 MB bằng S3/R2 Presigned PUT/GET URL để vượt qua giới hạn 100 MB của Cloudflare và giải phóng bộ nhớ API.
3. **Bước 3 (Bảo mật & đa người dùng):** thêm xác thực (Cloudflare Access JWT hoặc OIDC/JWT nội bộ), tách `camera.json` thành bảng `camera_configs(id, owner_id, ...)` trong DB, bật CORS/Security Headers/Rate Limit và che mờ PII nếu chia sẻ video ra ngoài.
4. **Bước 4 (Tối ưu pipeline Video):** thêm nhánh chuẩn hóa VFR→CFR bằng FFmpeg ở worker thay vì từ chối cứng video điện thoại, xuất trực tiếp 1 lượt H.264 qua pipe FFmpeg, và xuất mô hình sang **ONNX/OpenVINO** (cho CPU/Render) hoặc **TensorRT** (cho GPU VPS).

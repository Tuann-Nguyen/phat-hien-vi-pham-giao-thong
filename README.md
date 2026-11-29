# Traffic Lab · Đề tài Tốt nghiệp H02

Hệ thống thử nghiệm phát hiện **nghi vượt đèn đỏ (`red_light`) và nghi đi ngược chiều (`wrong_way`)** đối với **ô tô (`car`) và xe máy (`motorcycle`)** trên video giao thông ban ngày từ camera cố định ghi sẵn.

- **Sinh viên thực hiện:** Nguyễn Đắc Tuấn · MSV `DTC235200800` · Lớp `CN CNTTK22A`
- **Giảng viên hướng dẫn:** ThS. Nguyễn Văn Việt · Khoa CNTT · Bộ môn Công nghệ phần mềm
- **Đề cương chuẩn:** `output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx` (giữ cố định CLO/PI Mục 6 và cấu trúc 3 chương Mục 8)

> **Lưu ý phạm vi:** Hệ thống là công cụ rà soát ngoại tuyến có người duyệt (`pending / confirmed / rejected`), không tự động xử phạt, chưa bao gồm nhận dạng biển số (ALPR/OCR), đo tốc độ, ban đêm hoặc luồng camera trực tiếp (RTSP).

---

## Cấu trúc thư mục

```text
.
├── traffic_violation/      # Ứng dụng FastAPI, pipeline YOLO+(ByteTrack/OC-SORT), SignalSmoother fail-closed, engine luật & UI tĩnh
├── configs/                # Cấu hình camera mẫu chuẩn hóa [0, 1] (camera.example.json)
├── scripts/                # CLI chuẩn bị 80/10/10 v1/v2, huấn luyện Colab, đánh giá detector/sự kiện & manifest
├── notebooks/              # Notebook Colab Pha 2 (run35-v2, đồng bộ output/H02_Colab_801010_v2.ipynb)
├── tests/                  # Kiểm thử tự động Python (unittest) & JavaScript (node)
├── models/                 # Metadata provenance (*.source.json); file trọng số *.pt giữ cục bộ (gitignored)
├── data/                   # manifest & schema; tập ảnh/video nặng nằm ngoài Git (.gitignore)
├── docs/                   # Tài liệu kỹ thuật, đối chiếu PI, kết quả thực nghiệm, rà soát đa agent & production
├── team/skills/            # Hướng dẫn vai trò development, qa, thesis-tutor, model-data-auditor, research-optimizer
├── output/                 # Đề cương gốc, bản thảo Word, notebook Colab & JSON tổng hợp thực nghiệm đã chọn lọc
├── Dockerfile              # Đóng gói FastAPI + OpenCV + FFmpeg + PyTorch cho môi trường container
├── .env.example            # Mẫu biến môi trường (TRAFFIC_DATA_DIR, TRAFFIC_MODELS_DIR, TRAFFIC_DEVICE...)
└── Start-TrafficLab.cmd    # Khởi chạy nhanh máy chủ cục bộ trên Windows
```

---

## Cài đặt & khởi chạy cục bộ

### 1. Chạy nhanh trên Windows (đã có `.venv`)

```cmd
.\Start-TrafficLab.cmd
```

Hoặc từ PowerShell:

```powershell
.\.venv\Scripts\python.exe -m uvicorn traffic_violation.app:app --host 127.0.0.1 --port 8000
```

Mở [http://127.0.0.1:8000](http://127.0.0.1:8000). Bấm **Chạy minh họa mô phỏng** để kiểm tra nhanh toàn chuỗi (`tạo video tổng hợp → engine luật → ảnh/clip ±2s → duyệt → CSV`). Khi suy luận video thật, mở [http://127.0.0.1:8000/annotate.html](http://127.0.0.1:8000/annotate.html) nếu cần gán nhãn thời điểm sự kiện chuẩn.

### 2. Dựng lại môi trường từ mã nguồn sạch

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

Để bật suy luận YOLO/ByteTrack thật và chạy các script chuẩn bị/đánh giá:

```powershell
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -e ".[inference,scripts]"
.\.venv\Scripts\python.exe scripts/download_model.py --model yolov8n.pt
```

Trên máy có GPU CUDA hoặc container sản phẩm, thiết lập biến môi trường `TRAFFIC_DEVICE=0` (mặc định `cpu`).

---

## Tóm tắt kết quả thực nghiệm (cập nhật tối 29/11/2026)

1. **Dữ liệu & chính sách nhãn (`R6`):** Giữ nguyên lô thực hành bổ sung **30 ảnh Việt Nam tự gán nhãn (`data/annotation/vn-batch01/`)** tách biệt khỏi nhãn tác giả, không mở rộng khối lượng gán nhãn thủ công của sinh viên. Dữ liệu chuẩn `80/10/10` sạch (`0%` rò rỉ nhóm nguồn):
   - **Pha 1 (`trafficcam-801010-v1`):** `2.257` ảnh (`1.783 train` `BLR + Mumbai` / `242 val` `NoidaSW + NT2 + UCF` / `232 test` `Viaduct`), `2` lớp (`car`, `motorcycle`).
   - **Pha 2 (`trafficcam-801010-v2`):** giữ nguyên 100% từng byte `val=242` và `test=232` (vẫn khóa `RUN_LOCKED_TEST_EVAL = False`), mở rộng riêng `train` lên **`1.933` ảnh (`80,31%`) / `4` lớp** (`car`, `motorcycle`, `person`, `other_vehicle`) + **`150` ảnh `AAU RainSnow` (`CC-BY-4.0`) ban ngày** đã rà soát trực quan (đóng gói tại [trafficcam-colab-801010-v2.zip](output/TrafficCAM_Colab_801010_v2_20261127/PACKAGE_RECEIPT.json) và [H02_Colab_801010_v2.ipynb](output/H02_Colab_801010_v2.ipynb)).
2. **Kết quả Colab trên `val=242` (`1.516` hộp) và tập `test` duy nhất `Viaduct=232` (`3.855` hộp):**
   - **Pha 2 `run35-v2` (mặc định mới trong `models/`):** trên `val=242`, `YOLOv8n_run35-v2` đạt `mAP@0,50 = 0,7943` (`mAP50-95 = 0,5635`; `NoidaSW 0,9652 / NT2 0,5329 / UCF 0,3445`); **`YOLOv8s_run35-v2`** đạt **`mAP@0,50 = 0,8699`**, **`mAP@0,50:0,95 = 0,6579`** (`P = 0,9167 / R = 0,7538`; `motorcycle mAP50 = 0,8540 / R = 0,7286`; `NoidaSW 0,9883 / NT2 0,6586 / UCF 0,4567`). Trên **`Viaduct` (`test=232`)**, **`YOLOv8s_run35-v2`** đạt **`mAP@0,50 = 0,6126 / mAP50-95 = 0,4169`** (`YOLOv8n_run35-v2`: **`0,5558 / 0,3486`**), tăng đồng đều `+4,56` đến `+4,67` điểm `mAP@0,50` so với Pha 1 (`0,5670` và `0,5091`).
   - **Baseline Pha 1 `run35-801010`:** trên `val=242`, `YOLOv8n_run35` đạt `0,7308 / 0,5314` (`NoidaSW 0,9625 / NT2 0,5485 / UCF 0,1446`); `YOLOv8s_run35` đạt `0,7636 / 0,5758` (`NoidaSW 0,9414 / NT2 0,6217 / UCF 0,2004`).
3. **Đánh giá sự kiện (8 clip phát triển & tập khóa độc lập `data/event-test/manifest.json`):**
   - **Tập khóa `event-test` (`locked=true`, 4 clip / 3 nguồn `OTA`, `Zenodo Friant video6`, `FETV 005_000`):** `YOLOv8n_run35-v2` đạt `6,799 FPS` CPU (`0 FP` normal, đúng `OTA wrong-way`, nhưng ghép proxy nhầm `car #5` thay xe máy trên `video6`); `YOLOv8s_run35-v2` đạt `3,268 FPS` CPU (`0 FP` normal, đúng `OTA wrong-way #4` tại `4,30s`, bắt đúng `motorcycle #37` ở `video6` dù ID switch `#16→#37` sau xe #9 làm lệch tọa độ `0,117 > 0,10`).
   - **Tập phát triển 8 clip Post-H1/H2 (`run35-v2`, `29/11/2026`):** cả `n_v2` (`7,961 FPS`), `s_v2` (`3,818 FPS`), `s_v2 + OC-SORT` (`3,807 FPS`) và `s_v2 conf=0,25` (`3,893 FPS`) đều đạt **`0 FP` trên 3 clip bình thường** và bắt đúng `IIHS scene-3` (`1,335s`, sửa nhầm lớp `motorcycle` thành **`car` `0,764`**), bắt thật `Medical Drive` tại `14,3–14,4s` (sớm hơn neo GT `15,628s`); trên clip VHS mờ `IIHS scene-2`, hộp sedan vượt vạch bị phân sang `other_vehicle` trước lọc `H2`.
   - **Baseline Post-R1 trên `run30 / run35` (`28/11/2026`):** `YOLOv8n_run30` (`6,211 FPS`) đạt vượt đỏ `F1 = 0,800` / ngược chiều `0,667`; `YOLOv8n_run35` (`5,848 FPS`) đạt `0,500 / 0,000`; `YOLOv8s_run35 + ByteTrack` (`2,657 FPS`) đạt `0,800 / 0,667` (cao hơn `OC-SORT` `0,500 / 0,667`), dù `scene-3` bị gán nhầm `motorcycle #11`.
4. **Kiểm chứng vận hành 600 giây bật đủ luật (`Idiap first-600s-5fps.avi`, `3.000` khung):** trên **`YOLOv8s_run35-v2`** hoàn tất `3.000/3.000` khung (`1.293,624s` = `2,319 FPS` CPU, RSS `544,1 MiB`), `20.480` quan sát chỉ gồm `car/motorcycle`, `0` lặp ID (`repeated_track_events={}` vs `4` ở `run30`) và `0 red_light` khi đèn `unknown`. (Đo baseline trước đó trên `run30`: `849,001s` = `3,534 FPS`, RSS `532,6 MiB`.)

Chi tiết xem tại [COLAB_RUN35_V2_REVIEW_20261129.md](docs/COLAB_RUN35_V2_REVIEW_20261129.md), [COLAB_RUN35_REVIEW_20261127.md](docs/COLAB_RUN35_REVIEW_20261127.md), [DETECTOR_COMPARISON.md](docs/DETECTOR_COMPARISON.md), [QUALITY_REPORT.md](docs/QUALITY_REPORT.md) và [PROJECT_REVIEW_20261128.md](docs/PROJECT_REVIEW_20261128.md).

---

## Kiểm thử & xác minh

```powershell
# Kiểm thử Python (286/286 ca trong workspace)
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Kiểm thử frontend gán nhãn sự kiện (yêu cầu Node.js >= 18)
node --test tests/test_annotation_draft.mjs

# Kiểm tra dữ liệu Pha 2 & manifest tập video sự kiện
.\.venv\Scripts\python.exe -X utf8 scripts/validate_dataset.py data/staging/trafficcam-801010-v2/sources.csv --data data/staging/trafficcam-801010-v2/data.yaml
.\.venv\Scripts\python.exe scripts/validate_event_test_manifest.py data/event-test/manifest.json
```

---

## Triển khai Cục bộ, Docker & Lộ trình Production

Phiên bản hiện tại thiết kế cho **1 máy local (`127.0.0.1`)** với `ThreadPoolExecutor(max_workers=1)` và `SQLite WAL`. Nếu chạy qua Docker ở chế độ cục bộ, chỉ mở cổng loopback:

```powershell
docker build -t traffic-lab-h02 .
docker run --rm -p 127.0.0.1:8000:8000 traffic-lab-h02
```

Không publish `-p 8000:8000` ra mạng ngoài hoặc mở tunnel công khai khi chưa bổ sung lớp xác thực. Kiến trúc mở rộng lên production (Cloudflare Tunnel + Access + R2, Render, hoặc Docker GPU VPS) cho pha phát triển sau xem tại:

- [Phương án đưa lên Production (Cloudflare / Render / GPU VPS)](docs/PRODUCTION_DEPLOYMENT.md)
- [Báo cáo rà soát đa Agent & Phương hướng giải pháp](docs/AGENT_REVIEW_AND_ROADMAP.md)
- [Kịch bản Demo bảo vệ H02 (PI 4.2)](docs/DEMO_GUIDE.md)
- [Báo cáo hoàn thiện H02 (.docx · 29/11/2026)](output/H02_Ban_thao_bao_cao_20261129.docx)

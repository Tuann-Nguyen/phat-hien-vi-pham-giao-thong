# Rà soát Toàn bộ Dự án Traffic Lab H02 (Trước khi Chạy Colab Pha 2 `run35-v2` · 28/11/2026)

> **Mục đích:** Kiểm định độc lập toàn bộ mã nguồn ứng dụng, pipeline AI/tracker, gói Colab Pha 2 (`trafficcam-colab-801010-v2.zip` + `H02_Colab_801010_v2.ipynb`), dữ liệu `80/10/10 v2`, bảo mật/GitHub, tài liệu kỹ thuật và đối chiếu đề cương gốc `output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx` trước khi bấm chạy Google Colab `run35-v2`.
> **Phạm vi thực hiện:** Chỉ rà soát, chạy kiểm thử và tái hiện bằng chứng thực địa — **không** sửa đổi mã ứng dụng, trọng số, dữ liệu chia tập, bản đề cương gốc hoặc mở khóa tập `test` (`Viaduct`, `232` ảnh).

---

## 1. Kết luận nhanh: Có thể chạy Colab `run35-v2` ngay không?

| Cổng đánh giá | Kết luận | Tóm tắt căn cứ trực tiếp |
|---|---|---|
| **Chạy Google Colab Pha 2 (`run35-v2` trên `H02_Colab_801010_v2.ipynb`)** | **GO (Sẵn sàng chạy ngay)** | Gói `trafficcam-colab-801010-v2.zip` (`2.407` ảnh, `55.156` hộp), notebook, validator, parity `val/test`, cờ Phase 2 (`nc=4`, `AdamW`, `cos_lr`, `mixup`, `rfs_repeat`, `--per-group`) và phục hồi `--resume` đã kiểm chứng trực tiếp trên `ultralytics==8.4.215`. `RUN_LOCKED_TEST_EVAL` giữ `False`. |
| **Tích hợp trọng số 4 lớp `run35-v2` vào Web App (`traffic_violation/`)** | **CHƯA GO (Vá bug H2 trước)** | `pipeline.py:173-185` hiện chạy `model.track()` **trước khi lọc lớp** và đọc `raw_config` chưa `strip()`. Đưa model 4 lớp (`car, motorcycle, person, other_vehicle`) vào trực tiếp có thể khiến người đi bộ/`Auto` cướp `#ID` của xe trong ByteTrack. |
| **Chốt Benchmark / Chấm `event-test` & Bảo vệ trước hội đồng** | **CHƯA GO (Còn lỗi H1 & 3 cổng H02)** | Còn lỗi lệch biên `track_buffer` ở `pipeline.py:90` (đã tái hiện gây trùng sự kiện cùng `track_id=1`); `data/event-test/manifest.json` còn `locked=false` (`0` accepted); `output/archive/H02_Ban_thao_bao_cao_20261125.docx` đã lỗi thời và chứa mục tiêu quy kết nhầm trong Bảng 10; `test` (`Viaduct`) chờ `run35-v2` `val` trước khi mở khóa 1 lần. |

---

## 2. Kết quả kiểm chứng trực tiếp trong phiên rà soát (`28/11/2026`)

Mọi phép kiểm tra bên dưới được chạy mới lại trực tiếp trong môi trường `.venv` (`Python 3.12.14`, `ultralytics==8.4.215`, `torch==2.15.0+cpu`) và Node.js:

| Hạng mục kiểm chứng | Lệnh / Công cụ | Kết quả quan sát thực tế |
|---|---|---|
| **Bộ test tự động Python** | `.venv\Scripts\python.exe -m unittest discover -s tests -v` | **`283/283` đạt** trong `57,427s` (`0` lỗi, `0` bỏ qua). |
| **Bộ test frontend gán nhãn** | `node --test tests\test_annotation_draft.mjs` | **`5/5` đạt** trong `293,26 ms`. |
| **Kiểm tra nguồn & split `v2`** | `scripts/validate_dataset.py data/staging/trafficcam-801010-v2/sources.csv --data .../data.yaml` | **`valid: true`**, `train=1.933`, `val=242`, `test=232`, `0` lỗi rò rỉ/hash. |
| **Kiểm tra nhãn `v2`** | `scripts/validate_training_labels.py data/staging/trafficcam-801010-v2/labels --data .../data.yaml` | **`valid: true`**, `55.156` khung bao (`44.460` mục tiêu `car/motorcycle`, `16` ảnh nền rỗng `AAU`). |
| **Toàn vẹn `val/test` `v1 == v2`** | Đối chiếu SHA-256 `images/{val,test}` & `labels/{val,test}` | **`948/948` tệp khớp 100% từng byte** (`MISMATCHES: []`). |
| **Kiểm chứng Colab ZIP `v2`** | `scripts/package_training.py --verify output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip` | **`crc_valid: true`**, `inventory_hashes_valid: true`, `manifest_readback_valid: true`, `4.865` member, `2.407` ảnh/nhãn, `1.234.346.478` byte giải nén (`1.030.858.794` byte nén, SHA-256 `5a3ac3c58394beebf0f48f467542548931db8e4faa2a57eeb9400c825411dba9`). |
| **Đồng bộ Notebook & Mã trong ZIP** | So sánh SHA-256 workspace vs ZIP & `notebooks/train_colab.ipynb` | `output/H02_Colab_801010_v2.ipynb == notebooks/train_colab.ipynb == zip!notebooks/train_colab.ipynb`; `zip vs workspace code diffs: []`; `0` cell còn output. |
| **Probe Ultralytics `8.4.215` thật** | (1) `YOLODataset` trên `train.txt` có dòng lặp;<br>(2) `train_colab.run_training` với `nc=4`, `AdamW`, `cos_lr`, `mixup`, `rfs_repeat` + `evaluate_detectors --per-group`;<br>(3) Ngắt epoch 1 rồi `--resume` giống ô cuối Colab | (1) `YOLODataset` giữ nguyên duplicate lines (`2.173` dòng `train.txt` từ `1.933` ảnh duy nhất);<br>(2) `cls_remap` ánh xạ `3/4` lớp COCO (`car, motorcycle, person`), `run_training` & `evaluate_detectors` (`classes=[0, 1]`, `--per-group`) **`completed`** không lỗi;<br>(3) `--resume` chỉ với `--data/--manifest/--output/--resume` phục hồi đủ cả `n` và `s` (`error: None`). |
| **Cổng test sự kiện** | `scripts/validate_event_test_manifest.py data/event-test/manifest.json` | `valid=true`, **`locked=false`**, `candidate_count=5`, `accepted_count=0`, `red_light=0`, `wrong_way=0`, `normal_video_count=0`. |
| **Ứng dụng Web & API cục bộ** | `FastAPI TestClient` + quét bí mật | `/api/health`, `/api/pilots` (`2`), `/api/config`, `/` (`200`), `/annotate.html` (`200`); `SECRET_SCAN_HITS: []` trên `195` tệp không gitignore. |
| **ZIP mã nguồn bàn giao** | Kiểm tra `output/archive/TrafficLab_Source_20261127.zip` | `4.096.036` byte (`130` member), `CRC_BAD: None`, `ws_diffs: []`. |

---

## 3. Danh mục vấn đề phát hiện (Xếp theo mức độ & thứ tự hành động)

### A. Lưu ý cho lượt chạy Google Colab `run35-v2` (Không chặn việc bấm `Run all`)

1. **[Vừa · Ngoại cảnh kiểm thử `Albumentations`] Ô `--aug-preset traffic-domain-v2` chưa chạy thực địa trên Windows do `.venv` không cài `albumentations`:**
   - **Chi tiết:** Mã nguồn `ultralytics.data.augment.Albumentations.__init__` trong `ultralytics==8.4.215` đã được kiểm tra trực tiếp là nhận `[A.to_dict(t) ...]` và khôi phục bằng `[A.from_dict(t) for t in transforms]`. Tuy nhiên `Albumentations.__init__` bắt mọi `Exception` bằng `LOGGER.info(f"{prefix}{e}")` chứ không làm dừng chương trình.
   - **Hành động khi chạy Colab:** Sau khi Cell 3 bắt đầu epoch 1, liếc nhanh dòng log bắt đầu bằng `albumentations:` để xác nhận đủ 7 phép biến đổi (`GaussianBlur`, `MotionBlur`, `ImageCompression`, `RandomBrightnessContrast`, `RandomGamma`, `CLAHE`, `ToGray`) đã nạp không lỗi.
2. **[Thấp/Vừa · `scripts/package_training.py:115-119, 197, 248`] Tài liệu/metadata đóng gói bên trong `trafficcam-colab-801010-v2.zip` còn sót nhãn `pilot` & `License unknown`:**
   - **Chi tiết:** `README.md` tạo tự động trong ZIP vẫn ghi `# TrafficCAM Colab diagnostic pilot` / `Read docs/history/COLAB_PILOT_20261119.md`, và `PACKAGE_RECEIPT.json:29` / `PACKAGE_REPORT.json` ghi chuỗi `"License unknown"` trong trường `scope` dù trường `licenses` bên dưới ghi chuẩn `{"unknown": 2257, "CC-BY-4.0": 150}`.
   - **Ảnh hưởng:** Không tác động tới `train_colab.py` hay `evaluate_detectors.py` (nhưng nên cập nhật `package_training.py` cho đợt đóng gói sau; **không cần** build/upload lại ZIP `1 GB` này trước khi chạy `run35-v2`).
3. **[Thấp · Biên độ `rfs_repeat` và logic `stamp` khi VM Colab mới hoàn toàn]:**
   - `--rfs-repeat trafficcam_mumbai_urse_highway:motorcycle:3` nâng phần `Mumbai` có xe máy từ `120` lên `360` lượt/epoch (`1.933 -> 2.173` dòng), tương đương `369` hộp xe máy Mumbai (~`2,4%` so với `14.970` hộp `BLR`), là mức thử nghiệm thận trọng có chủ đích của Pha 2.
   - Ở Cell 2 (`H02_Colab_801010_v2.ipynb:59`), nếu dùng thư mục `OUTPUT` (`run35-v2`) còn trống thì hoàn toàn bình thường; chỉ nếu tái sử dụng một `OUTPUT` đã có `experiment-plan.json` trên VM Colab mới (`stamp` chưa tồn tại) cùng một ZIP khác, Cell 2 sẽ giải nén trước rồi `train_colab.py` vẫn chặn an toàn ở preflight (`Experiment plan already exists`). Ghi chú `# ... sau >=5 epoch` ở Cell 3 dòng 81 hơi thận trọng hơn thực tế vì `last.pt` được lưu từ **epoch 1** trở đi.

---

### B. Lỗi kỹ thuật & Pipeline cần vá SAU Colab (Bắt buộc trước tích hợp `run35-v2` & chấm sự kiện)

1. **[Cao · H1 · `traffic_violation/pipeline.py:90` & `engine.py:342-343`] Lệch biên `track_buffer` off-by-one và làm tròn FPS lẻ gây trùng `track_id` & lặp cảnh báo:**
   - **Cơ chế đã tái hiện trực tiếp trong `.venv`:** `_job_tracker` đặt `track_buffer = max(1, round(fps * max_track_gap))` (`10` ở `10 FPS`). Trong `ultralytics==8.4.215` (`byte_tracker.py:303, 318, 507-510`, `OCSORT` kế thừa), `update()` ghép `lost_stracks` **trước** khi gọi `_remove_stale_lost(frame_id - track.end_frame > max_frames_lost)` ở cuối khung. Khi xe mất dấu `10` khung rồi xuất hiện lại ở khung `12` (`dt = 1,100s > max_track_gap = 1,0s`), `ViolationEngine` đã xóa `#ID` và bộ nhớ `emitted`, nhưng `BYTETracker`/`OCSORT` vẫn gán lại đúng `#ID = 1`, làm engine phát cảnh báo **lặp thứ 2 với cùng `track_id`**. FPS lẻ như `29,97 FPS` cũng bị `round(29,97) = 30` cộng thêm sai số vượt `1,0s`.
   - **Hướng sửa:** Đồng bộ `track_buffer` bảo thủ theo công thức sàn (`math.floor` / trừ biên `update()` `+1`) hoặc tách thời hạn lưu `emitted[(zone_id, kind)]` độc lập với bộ đếm mất dấu `max_track_gap`.
2. **[Cao · H2 · `traffic_violation/pipeline.py:173-185`] Chạy `model.track()` trước khi lọc `vehicle_classes` & đọc `raw_config` chưa chuẩn hóa *(Bắt buộc sửa trước khi đưa model 4 lớp `run35-v2` vào Web App)*:**
   - **Cơ chế:** `model.track(frame, ...)` không truyền tham số `classes=[...]`. Khi dùng trọng số 4 lớp `run35-v2` (`car, motorcycle, person, other_vehicle`) hoặc COCO 80 lớp, hộp `person`/`other_vehicle` cũng đi qua Kalman + `matching.iou_distance` (vốn không phân biệt lớp) và ghi đè `track.cls`. Lúc đó dòng `181` lọc rơi mất quan sát xe, làm đứt `observed_in_previous_update` và reset bộ đếm `wrong_way`. Đồng thời dòng `181` đọc `raw_config.get('vehicle_classes', ...)` thay vì `config.vehicle_classes` đã `strip()`, và `_draw` dòng `65` đọc `raw` thay vì `config`.
   - **Hướng sửa:** Ánh xạ `config.vehicle_classes` sang danh sách ID lớp của `model.names` và truyền `classes=[...]` trực tiếp vào `model.track(...)` (fallback lọc lại bằng `config.vehicle_classes` sau khi theo dõi).
3. **[Cao · H3 + M1 · `traffic_violation/app.py:111, 139-168, 183`] Chặn event loop trong `async def upload()` & mọi job upload hiển thị tên `"source.mp4"`:**
   - Ghi file tới `500 MB`, giải mã `video_info()` và `write_jpeg()` chạy đồng bộ trên event loop của FastAPI (`Starlette` cũng spool phần multipart >1 MB ra tệp tạm trước khi handler kiểm 500 MB), làm đứng `/api/health` và polling khi gặp video nặng; tệp `.avi`/`.mov`/`.mkv` bị lưu cứng tên `source.mp4`; `start_job()` không đọc `metadata['name']` nên trang Kết quả (`app.js:169`) hiện tất cả video tải lên thành `"source.mp4"`.

---

### C. Cổng Đề cương H02 & Bản thảo Báo cáo (Cần xử lý trước khi hoàn tất & bảo vệ)

1. **[Nghiêm trọng · `output/archive/H02_Ban_thao_bao_cao_20261125.docx` & `work/build_h02_draft.py`] Bản thảo báo cáo hiện tại đã lỗi thời 4 lớp và sai lệch Bảng 10 so với Đề cương gốc:**
   - **Lỗi thời:** Văn bản vẫn lấy `trafficcam-combined-review-v1` (`2.257` ảnh, `90,6/6,1/3,3`), `run30`, `SignalSmoother` đa số (trước R1), benchmark cũ `NS` (`8,534 FPS`), `265/265` test và câu `"sinh viên không còn bắt buộc phải tự gán nhãn"` (trái chính sách R6 hiện hành); chưa có `run35`, `Post-R1`, `OC-SORT`, `283/283` test hoặc Pha 2 `v2` (`2.407` ảnh).
   - **Quy kết sai mục tiêu Đề cương ở Bảng 10 (`T11R1–T11R4`):** Bảng 10 gán các con số `"≥ 2.000 ảnh, ≥ 20 video, chia 70/15/15"`, `"≥ 30 vượt đỏ + 30 ngược + 30 bình thường"` và `"≥ 10 FPS @ 640×640"` vào cột **"Mục tiêu đề cương"**, trong khi Đề cương chuẩn `H02.DTC235200800...docx` (Mục 6 `Table 2` `PI 1.2 / 1.4` và Mục 7) chỉ quy định `"thống nhất quy mô với GVHD sau thử nghiệm ban đầu"`, `"có cả hai loại sự kiện và tình huống không vi phạm"`, `"không yêu cầu thời gian thực"` (chỉ đặt mục tiêu phấn đấu `mAP@0,5 ≥ 0,80` và `F1 ≥ 0,80` theo từng loại sự kiện, `±1s`, `≥ 20` ca kiểm thử và `≥ 10` phút vận hành).
   - **Thiếu/Lệch trình bày:** Thiếu *Lời cảm ơn*, *Mục lục* tự động và nhóm bảng trong *Danh mục bảng biểu* (`4–6`, `7–10`) lệch một bậc so với body (`3–5`, `6–10`).
2. **[Nghiêm trọng · Cổng nghiệm thu chưa khóa] Thiếu tập test sự kiện độc lập đã khóa (`PI 1.4 / 3.1`), `Viaduct` đang khóa đúng quy định, và thiếu JSON lưu trữ `val --per-group` của `run35`:**
   - `data/event-test/manifest.json` giữ `locked=false`, `accepted=0` (5 clip ứng viên gồm NJIT bị dính chữ/hộp tác giả + 3 cảnh cắt cùng compilation IIHS). 8 clip `Event_Benchmark_PostR1_20261127` là **tập phát triển**, không thay thế tập test khóa độc lập.
   - Toàn bộ tài liệu `README.md:75`, `DETECTOR_COMPARISON.md:11-14`, `COLAB_RUN35_REVIEW_20261127.md:48-54` dẫn chỉ số `run35` theo nhóm nguồn (`NoidaSW 0,9625/0,9414`, `NT2 0,5485/0,6217`, `UCF 0,1446/0,2004`), nhưng trong `output/Colab_Run35_801010_20261127/` hiện chỉ có file `comparison.json` tổng hợp/theo lớp — chưa có bản lưu file JSON của lần đo `--per-group` trên đĩa. *(Ở Pha 2 `run35-v2`, Cell 4 notebook đã gắn sẵn `--per-group` nên sẽ tự lưu đầy đủ vào `comparison.json`.)*

---

### D. Vệ sinh GitHub, Tài liệu & Bảo mật (`Vừa / Thấp`)

1. **Git chưa có baseline commit (`0` commit, `195` tệp chưa track) & còn đường dẫn máy cá nhân (`D:\ĐATN-K22\...`):** xuất hiện trong `docs/history/TRAFFICCAM_DIAGNOSTIC_20261119.md:14-15`, `docs/history/TRAFFICCAM_SAMPLE_REVIEW_20261119.md:72,84-85`, `download-verification.json:4`, hai file `Detector_Eval_Run30_*/comparison.json`, và `Idiap_runtime_run30_s_20261125/audit.json:111`.
2. **Lệch nhỏ giữa các tài liệu Markdown:**
   - `README.md:77-81` liệt kê 4 cấu hình Post-R1 nhưng bỏ sót dòng kết quả `YOLOv8n_run35` (`5,848 FPS`, `red_light 1/0/2 = 0,500`, `wrong_way 0/1/2 = 0,000`).
   - `docs/LABELING_VIETNAM.md:3` vẫn còn tiêu đề 25/11 `"GVHD không yêu cầu sinh viên tự gán nhãn dữ liệu thủ công nữa"`, chưa đồng bộ theo R6; `docs/NEXT_ACTIONS_FOR_STUDENT.md:30-158` chưa thu gọn phần lịch sử cũ bằng `<details>` như dòng `18-23`; `docs/history/ROBOFLOW_IMPORT.md:35` và `docs/DATA_SELECTION_DECISION.md:15` còn đường dẫn Drive/cấu hình cũ chưa gắn thẻ lịch sử; `docs/history/COLAB_RUN35_REVIEW_20261127.md:91` vẫn liệt kê mục đồng bộ notebook (đã hoàn tất).
   - **Thống kê đối tượng phụ trong TrafficCAM (`train` vs toàn bộ `2.257` ảnh):** `COLAB_RUN35_REVIEW_20261127.md:75,101` và `RESEARCH_OPTIMIZATION_PLAN_20261126.md:28,34` ghi `2.461 Pedestrian` và `11.936` đối tượng (tổng cả `train+val+test`, gồm `747 e-Rickshaw`) như thể thuộc riêng `train`; thực tế riêng `1.783` ảnh `train` TrafficCAM góp `2.317` hộp `Pedestrian/Pesestrian` + `8.147` `other_vehicle` = `10.464` hộp phụ (cộng thêm `150` ảnh AAU cho ra tổng `v2` là `26.474 car / 17.986 motorcycle / 2.367 person / 8.329 other_vehicle = 55.156` hộp).
   - Các cập nhật lịch sử cũ `PROJECT_REVIEW_20261124/25.md:51` trỏ link tới `H02_Ban_thao_bao_cao_20261124.docx` không còn trên đĩa.
3. **Đóng gói `work/package_source_handoff.py` (`TrafficLab_Source_20261127.zip`):** chỉ gom 30/65 tệp `docs/*.md`, làm gãy các liên kết tương đối từ `README.md`/`QUALITY_REPORT.md` bên trong bản giải nén ZIP; regex quét bí mật chưa kiểm `ROBOFLOW_API_KEY`.
4. **Docker, cấu hình mặc định & Web UI (`M2–M4`, `L1–L4`):**
   - `Dockerfile:24` dùng `".[inference]"` (`ultralytics>=8.3,<9`) thay vì ghim `==8.4.215` và chưa thêm `USER` non-root; `.dockerignore` chưa liệt kê `.env*`; `Start-TrafficLab.cmd` chưa đọc `.env`; `requirements-windows.lock.txt` (`pillow==13.0.0`) lệch ràng buộc `pyproject.toml` (`Pillow>=10,<12`) và thiếu `python-docx`.
   - `configs/camera.example.json` giữ `signal_smoothing_window: 1` và `line_margin: 0.0`; UI chưa chỉnh trực tiếp `tracker_type`/`signal_smoothing_window` và `app.js` còn nội suy chưa `escapeHTML` vài trường ID nội bộ ở màn Kết quả; `app.py` thiếu security headers (`CSP`/`X-Content-Type-Options`); `annotate.js` chưa xóa `source` khi chọn lại option `"Chọn video…"`.
   - `PREFERRED_MODELS` (`app.py:27-32`) hiện vẫn ưu tiên `yolov8s_trafficcam_run30_best.pt` (từng đạt `0/3` `red_light` trên VHS `Post-R1` so với `2/3` của `n_run30` và `s_run35`, cần cân nhắc lại sau khi có `run35-v2`).

---

## 4. Lộ trình thực hiện khuyến nghị ngay sau bản rà soát này

1. **Bước 1 — Chạy Colab Pha 2 (`run35-v2` · Làm ngay):**
   - Đưa `output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip` lên **My Drive**, mở [output/H02_Colab_801010_v2.ipynb](../../output/H02_Colab_801010_v2.ipynb), chọn GPU **T4**, kiểm giữ `RUN_LOCKED_TEST_EVAL = False`, bấm **Run all**.
   - Theo dõi log `albumentations:` tại epoch đầu và thu đầy đủ `results.csv`, `comparison.json` (`--per-group`), `epoch-plots/`, `best.pt` về máy để đối chiếu thẳng với Baseline Pha 1 `run35-801010` trên cùng `val=242`. **Chưa** mở khóa `test` (`Viaduct`) cho tới khi kết quả `val` đạt kỳ vọng.
2. **Bước 2 — Vá bộ bug `pipeline.py` & `app.py` trước khi gắn trọng số `run35-v2`:**
   - Truyền `classes=[...]` theo `config.vehicle_classes` vào `model.track()` (`H2`).
   - Đồng bộ `track_buffer` trong `_job_tracker` tránh tái sử dụng `track_id` sau `max_track_gap` (`H1`) và chuyển `upload()` sang non-blocking + giữ tên video tải lên (`H3/M1`).
3. **Bước 3 — Chốt Test độc lập, Cập nhật Báo cáo Word & Commit Git sạch:**
   - Bổ sung và khóa `data/event-test/manifest.json` (`locked=true`, $\ge 2$ nguồn sạch độc lập), chấm `evaluate_events.py` trên bản code đã vá H1/H2.
   - Mở khóa `RUN_LOCKED_TEST_EVAL = True` đúng **1 lần duy nhất** trên `Viaduct` (`test=232`).
   - Xây lại bản thảo Word mới từ `work/build_h02_draft.py` (sửa toàn bộ Bảng 10 đúng văn bản Đề cương, cập nhật số liệu `run35`, `Post-R1`, `run35-v2`, `test` cuối, *Lời cảm ơn*, *Mục lục*), đồng bộ tài liệu/path sạch rồi tạo commit Git đầu tiên và bản bàn giao `TrafficLab_Source_*.zip` đầy đủ liên kết.

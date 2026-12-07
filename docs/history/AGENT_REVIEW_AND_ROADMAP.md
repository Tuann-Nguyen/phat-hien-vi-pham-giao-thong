# Báo cáo Rà soát Đa Agent & Phương hướng Giải pháp (25/11/2026)

Để bảo đảm khách quan trước khi đưa dự án lên GitHub và hoàn tất bảo vệ tốt nghiệp H02, hệ thống đã được rà soát độc lập bởi 3 vai trò chuyên trách dựa trên mã nguồn, tệp nhật ký `tracks.jsonl`, `research.sqlite3` / `jobs.sqlite` và hồ sơ thực nghiệm thực tế:
1. **QA & Dev Readiness Reviewer** (vệ sinh GitHub, đóng gói, điểm nghẽn production)
2. **Senior AI & Data Reviewer** (chất lượng dữ liệu, đối chứng `YOLOv8n` vs `YOLOv8s`, tracking/đèn HSV/benchmark)
3. **Thesis & Architecture Reviewer** (đối chiếu 10 PI Mục 6 & cấu trúc 3 chương Mục 8 đề cương H02)

---

## 1. Tổng hợp các phát hiện quan trọng nhất từ 3 Agent

### A. Phát hiện về AI, Dữ liệu & Thuật toán (Senior AI & Data Reviewer)
1. **Lệch phân bố & thiếu ảnh âm tính ở TrafficCAM:**
   - Gói `2.257` ảnh chia theo nhóm nguồn thành `90,6% / 6,1% / 3,3%` (`2.045 / 137 / 75`) vì 2 nhóm không thể tách (`BLR` `867` + `Mumbai Urse` `916` = `79%`); mọi phép chia 729 tổ hợp đều lệch tỷ lệ `70/15/15` tối thiểu `9,0` điểm phần trăm.
   - `BLR` chiếm `86,5%` hộp `motorcycle` tập train (`14.970 / 17.307`), còn `NoidaSW` (`val`, `137` ảnh) có hộp lớn hơn `train` `3,8–4,3×` và **0 ảnh âm tính** (`neg=0`). Hậu quả quan sát thực tế trên chuỗi `Idiap 600s`: `33/37` cảnh báo `wrong_way` là **người đi bộ bị nhận nhầm thành `motorcycle`**.
2. **Vì sao `YOLOv8s_run30` thua `YOLOv8n_run30` ở bài toán vượt đèn đỏ trên VHS (`0,000` vs `0,800` F1):**
   - Đối chiếu thẳng với `yolov8s.pt` gốc (COCO pretrained) cho thấy trọng số pretrained nhận ra xe vi phạm ở cả 3 clip `IIHS` (`0,509..0,757`), nhưng `YOLOv8s_run30` (dung lượng lớn, chọn checkpoint theo `val NoidaSW` ảnh rõ) bị **chuyên biệt hóa quá mức vào ảnh TrafficCAM** nên suy giảm độ tin cậy trên video nén mờ `640×360` kiểu US VHS: ở `scene-2` xe `track_id=17` mất phát hiện tại `f=23..26` ngay lúc qua vạch (`f=25..44` ROI đèn `~12,8 px` chuyển `unknown`); ở `scene-3` độ tin cậy tụt từ `0,743` (`f=36`) xuống `0,032` (`f=38 < track_low_thresh = 0,10`). Trong khi đó `YOLOv8n_run30` giữ độ nhạy rộng hơn trên ảnh mờ (`8,534 FPS` CPU, bắt đúng `scene-2` và `scene-3`).
3. **Khớp nối ByteTrack `track_buffer` và `max_track_gap`:**
   - Trên chuỗi `Idiap 600s` (`5 FPS`), `track_buffer = 30` khung tương ứng `6,0 giây`, dài hơn `max_track_gap = 1,0 giây` trong `engine.py`. Khi xe bị che khuất `2–3,6s` rồi xuất hiện lại cùng `track_id`, `ViolationEngine` đã xóa trạng thái theo dõi lẫn tập `emitted`, làm 4 `track_id` (`120`, `1956`, `2037`, `2322`) phát cảnh báo **trùng 2 lần** (`37` sự kiện từ `33` track ID). *(Lưu ý: hành vi hết hạn track sau `max_track_gap` đang được unit test `test_missing_tracks_still_expire` kiểm chứng để giới hạn RAM; nếu mở rộng chống lặp cần tách thành tùy chọn riêng.)*
4. **Giới hạn của 8 clip dev & cửa sổ ngắn `NJIT`:**
   - 8 clip trong `Event_Benchmark_NS` đã được dùng để chọn `SignalSmoother(window=5)`, `line_margin=0,01` và `confidence_threshold=None`, nên chỉ tính là **benchmark phát triển**, không dùng thay thế cho tập test khóa độc lập (`data/event-test/manifest.json` vẫn `locked=false`). Ngoài ra `njit-cam1-first-event-window` chỉ dài `13` khung (`0,800s`), trễ khởi tạo ByteTrack tới `f=9` chỉ còn `0,200s < min_duration = 0,6s`.

### B. Phát hiện về Đề cương H02 & Báo cáo (Thesis & Architecture Reviewer)
- Đã hoàn thiện phần mềm, mô hình `run30`, benchmark sự kiện nội bộ và bài thử `600s` với **10 ca khó có ảnh/log**.
- Hai mục còn mở trước hội đồng bảo vệ chính thức:
  1. Khóa `data/event-test/manifest.json` (`locked=true`) bằng **≥ 2 nguồn video sạch độc lập** (có đoạn trước vạch `≥ 3–5s` và clip bình thường đầy đủ) để chốt số đo `TP/FP/FN, Precision/Recall/F1` độc lập theo PI 1.4/3.1.
  2. Chuẩn hóa tốc độ demo & giải trình rõ tại sao `YOLOv8s_run30` được chọn theo chuẩn `val`/`diag`/xe máy Hà Nội trong khi `YOLOv8n_run30` ổn định hơn trên CPU laptop & video VHS mờ, đồng thời giải thích tường minh vì sao CPU chỉ đạt `3,5–8,5 FPS` (gồm cả H.264 transcoding) so với mục tiêu `10 FPS` trên cấu hình có GPU/tối ưu.

### C. Phát hiện về GitHub & Production (QA & Dev Readiness Reviewer)
- Kho lưu trữ cục bộ ban đầu chứa `~16 GB` dữ liệu/nhật ký chưa được `.gitignore` đầy đủ (`data/staging/` 3,2 GB, `output/` 2,86 GB gồm `.pt`/`.zip`/`.avi`/`.mp4`, `báo cáo tham khảo/` 6,41 MB) và chưa khởi tạo Git.
- Trong lần chuẩn hóa này đã xử lý ngay:
  - Tạo `.gitignore`, `.gitattributes`, `.env.example`, `Dockerfile`, `.dockerignore`.
  - Cập nhật `README.md`, `notebooks/train_colab.ipynb` (đồng bộ 30 epoch + `--patience 10`), `configs/camera.example.json`, `pyproject.toml`, `docs/figures/*`, sửa `TRAFFIC_DEVICE` / `TRAFFIC_MODELS_DIR` / `TRAFFIC_CONFIG_PATH` trong `pipeline.py`/`app.py`.
  - Sửa toàn bộ sai lệch hình/thông số trong `build_report_figures.py`, `build_h02_draft.py` (thêm đánh số `Bảng 1–10`, bảng yêu cầu PI 1.2/1.3/2.1/4.1, số liệu `0,15s` vs `0,6s`, kiểm toán `Idiap 37` cảnh báo), `DETECTOR_COMPARISON.md` và `QUALITY_REPORT.md`.

---

## 2. Phương hướng & Giải pháp cụ thể theo từng giai đoạn

| Ưu tiên | Hạng mục | Giải pháp kỹ thuật cụ thể |
|---|---|---|
| **P1 (Trước bảo vệ)** | **Khóa tập test sự kiện độc lập** | Thu thập/rá soát `≥ 2` nguồn camera ban ngày sạch (không chữ overlay tác giả, ngữ cảnh trước vạch ≥ 3–5s, có đủ cả `red_light`, `wrong_way` và `normal`), gán GT qua `/annotate.html`, chạy `validate_event_test_manifest.py` và khóa `locked = true` cùng GVHD. Làm thí nghiệm ablation video so sánh `conf=None` vs `conf=0,25` trên pha xanh→vàng→đỏ đầy đủ. |
| **P2 (Nâng cao chất lượng AI)** | **Bộ phân loại đèn học máy + Đa dạng hóa dữ liệu** | Thay ngưỡng HSV tĩnh ở `signals.py` bằng mô hình phân loại crop 4 lớp gọn nhẹ (`red/yellow/green/unknown`, MobileNetV3-Small hoặc YOLO-cls ONNX `32×32`) để xử lý đèn sẫm (`TE03`) và ROI `~12 px` (`IIHS`). Bổ sung ảnh nền âm tính/lớp `person` và augmentation mờ/nén/bóng tối khi tinh chỉnh lại `YOLOv8s`, giúp triệt hiện tượng gán nhầm người đi bộ thành `motorcycle`. |
| **P3 (Hoàn thiện Tracking & Luật)** | **Tách chống lặp khỏi hết hạn track & làn cong** | Trong `engine.py`, tách thời gian nhớ `emitted[(zone_id, kind)]` (bằng tối thiểu `track_buffer / fps` hoặc theo phiên video) khỏi bộ đếm hết hạn quỹ đạo `max_track_gap`, thêm `WrongWayConfig.max_gap` chịu đựng rớt 1–2 khung ngắn, và nâng cấp `allowed_direction` sang **polyline nhiều đoạn / ghép cặp cửa vào–ra** cho ngã tư có hướng rẽ. |
| **P4 (Tăng tốc & Production)** | **Xuất ONNX/OpenVINO & Tách Worker** | Xuất trọng số sang OpenVINO/ONNX (tăng tốc CPU) hoặc chạy GPU (`TRAFFIC_DEVICE=0`) với `Dockerfile` kết hợp Redis Queue + PostgreSQL + Cloudflare R2/Tunnel theo hướng dẫn tại [PRODUCTION_DEPLOYMENT.md](../PRODUCTION_DEPLOYMENT.md). |
| **P5 (Mở rộng sau H02)** | **Nhận dạng biển số (ALPR/OCR)** | Giữ ngoài phạm vi bắt buộc H02; triển khai theo kiến trúc kích hoạt muộn (*lazy crop*): chỉ chạy phát hiện biển số + PaddleOCR trên ảnh vùng phương tiện **sau khi** đã có sự kiện `red_light`/`wrong_way` hợp lệ. |

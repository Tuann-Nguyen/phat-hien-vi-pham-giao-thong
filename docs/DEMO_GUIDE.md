# Kịch bản Demo Bảo vệ Đồ án H02 (PI 4.2)

Thời lượng dự kiến: **5–8 phút** tại máy trình bày (một tiến trình FastAPI trên `http://127.0.0.1:8000`).

## 1. Chuẩn bị trước giờ trình bày

1. Kiểm tra đã có `.venv` và trọng số trong `models/`:
   - `yolov8s_trafficcam_run30_best.pt` (mặc định ưu tiên cảnh rõ nhiều xe máy)
   - `yolov8n_trafficcam_run30_best.pt` (khuyến nghị khi demo trực tiếp trên CPU laptop hoặc clip VHS mờ)
2. Khởi động ứng dụng:
   ```cmd
   .\Start-TrafficLab.cmd
   ```
3. Kiểm tra nhanh `GET http://127.0.0.1:8000/api/health` (hoặc mở trình duyệt [http://127.0.0.1:8000](http://127.0.0.1:8000)) xác nhận `status: "ok"`, `inference_installed: true` và có đủ hai trọng số `run30`.

## 2. Kịch bản trình bày trực tiếp

### Bước 1 — Chứng minh luồng quy tắc chuẩn không phụ thuộc mô hình (1 phút)
1. Bấm **Chạy minh họa mô phỏng**.
2. Giải thích rõ với hội đồng: lượt này dùng quỹ đạo tổng hợp dựng sẵn (`mode: "synthetic"`, có nhãn cảnh báo tường minh), giúp kiểm chứng độc lập hai quy tắc (`red_light`, `wrong_way`), chống lặp theo `track_id`, chặn khi đèn `unknown` và xuất ảnh/clip ±2 giây trước khi đánh giá AI.
3. Kiểm tra danh sách sự kiện trả về, bấm **Xác nhận** kèm ghi chú duyệt, rồi tải **CSV** để minh họa cột `job_status`, `decode_count_status`, `evidence_mode`.

### Bước 2 — Tải video thật & cấu hình hình học chuẩn hóa [0, 1] (2–3 phút)
1. Chuyển sang tải một đoạn video giao thông ban ngày ngắn (`5–15` giây, tốc độ khung hình cố định CFR — ví dụ một clip vượt đèn đỏ hoặc đi ngược chiều đã chuẩn bị ngoài Git).
2. Quan sát ảnh xem trước trên giao diện:
   - Vẽ **Polygon vùng làn** đi qua giao lộ.
   - Kẻ **Vạch dừng** và kiểm tra mũi tên **Hướng đi hợp lệ / hướng cắt vạch**.
   - Vẽ **ROI đầu đèn** đúng đầu đèn điều khiển làn đó và mở **ô phóng to vùng đèn đang chọn** để hội đồng thấy kích thước điểm ảnh thực tế của đèn.
3. Chọn trọng số (`yolov8n_trafficcam_run30_best.pt` cho CPU nhanh hoặc `yolov8s_trafficcam_run30_best.pt` cho ảnh rõ/nhiều xe máy), bấm **Lưu cấu hình** rồi **Chạy phân tích**.

### Bước 3 — Xem kết quả, rà soát sai số & giải thích hạn chế (2 phút)
1. Sau khi trạng thái chuyển `completed`, phát trực tiếp `annotated.mp4` (H.264) trong trình duyệt: chỉ rõ khung bao `car`/`motorcycle`, mã `#ID` ByteTrack, trạng thái đèn đọc theo từng khung (`SignalSmoother`) và điểm đại diện đáy giữa khung bao.
2. Mở ảnh chụp khoảnh khắc vi phạm và video clip ±2 giây của từng cảnh báo, thực hiện thao tác **Xác nhận / Bác bỏ** để chứng minh vai trò công cụ hỗ trợ con người.
3. Nếu trình bày ca khó (`TE03`, `IIHS`, `Idiap 600s`), nêu rõ nguyên tắc an toàn: khi bộ đọc đèn trả `unknown` (hoặc xe khuất bóng tối gầm cầu), hệ thống không tự ý phát cảnh báo `red_light` giả.
4. Giới thiệu nhanh trang [Gán nhãn sự kiện (/annotate.html)](http://127.0.0.1:8000/annotate.html) dùng để chuẩn hóa nhãn GT thời gian nguồn ±1 giây cho `evaluate_events.py`.

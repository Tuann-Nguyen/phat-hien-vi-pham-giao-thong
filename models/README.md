# Trọng số mô hình

Ứng dụng đọc trọng số `.pt` trong thư mục này, không tải tự động trong một tác vụ xử lý.

- Mô hình nền: chạy `python scripts/download_model.py --model yolov8n.pt` sau khi cài nhóm `inference`.
- Mô hình tinh chỉnh: tải `best.pt` từ Colab, đổi tên rõ ràng (ví dụ `vehicles-v1.pt`) và đặt ở đây. Tải lại trang để chọn mô hình.
- Chỉ mở trọng số từ nguồn tin cậy. Lưu nguồn, phiên bản, hash và lớp nhãn trong hồ sơ thực nghiệm.
- Mô hình nền là pretrained, không được báo cáo là kết quả huấn luyện của sinh viên. Mô phỏng không cần trọng số.

YOLO dùng tên lớp `car`, `motorcycle` trong cấu hình mặc định. Chuẩn hóa tên lớp của dataset trước khi huấn luyện hoặc chỉnh `vehicle_classes` tương ứng.

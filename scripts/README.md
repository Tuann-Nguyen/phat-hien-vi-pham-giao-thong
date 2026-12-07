# Các lệnh chính

Chạy bằng `.venv/Scripts/python.exe` tại gốc dự án; dùng `--help` để xem tham số. Các lệnh dưới đây không cần nhập token vào mã nguồn.

- Chạy lại hai demo với video và checkpoint cục bộ: `scripts/run_defense_demo.py --check-only`; bỏ `--check-only` để suy luận. `--models s` chỉ chạy mô hình ưu tiên; mỗi lượt tạo thư mục kết quả mới.
- Cài input demo vào menu sau khi đã có bộ chuẩn bị: `scripts/install_defense_demos.py`. Không tự tải media hoặc checkpoint, không thay bộ test khóa.
- Đóng gói source và kiểm chứng trong thư mục giải nén riêng: `scripts/package_source.py --verify`. Gói này không có video/trọng số, không tự chứng minh sẵn sàng bảo vệ.
- Huấn luyện và đóng gói dữ liệu: `train_colab.py`, `package_training.py`, `prepare_801010_split.py`, `prepare_801010_v2.py`, `validate_training_labels.py`.
- Đánh giá: `evaluate_detectors.py`, `evaluate_events.py`, `validate_event_test_manifest.py`. Validator manifest kiểm tra cấu trúc; xem trạng thái tranh luận OTA trong tài liệu trước khi diễn giải điểm cũ.
- Nhập/kiểm tra dữ liệu: `import_trafficcam.py`, `import_public_coco.py`, `import_roboflow.py`, `validate_dataset.py`, `audit_vntraffic_labels.py`.
- Chuẩn bị video/ảnh: `prepare_review_clip.py`, `extract_annotation_frames.py`, `screen_videos.py`, `prepare_fetv_pilot.py`, `prepare_vntraffic_pilot.py`.
- Tải mô hình và thử pipeline: `download_model.py`, `smoke_inference.py`, `run_real_pilot.py`, `create_demo.py`.

Các script acquisition/pilot đời đầu vẫn giữ để tái lập, không phải chuỗi lệnh bắt buộc chạy lại. Không chạy lại train hoặc test khóa chỉ vì thấy script trong thư mục. Lịch sử tìm nguồn và chẩn đoán một lần ở `work/`; kết quả cũ đã gom vào `output/archive/`.

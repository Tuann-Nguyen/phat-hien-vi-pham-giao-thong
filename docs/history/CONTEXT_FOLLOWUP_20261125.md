# Kiểm tra ngữ cảnh video và cấu hình huấn luyện

Ngày 25/11/2026. Giữ nguyên hai luật, so sánh thêm ngữ cảnh và vùng đọc đèn trên các camera đang dùng để phân tích lỗi.

## Ba lượt chạy có ngữ cảnh

| Lượt | Đầu vào | Khung đã xử lý và đọc lại | Sự kiện |
|---|---|---:|---:|
| NJIT với YOLOv8n pretrained | 10 giây đầu camera 1, 360 × 240, 15 FPS | 150 | 0 |
| NJIT với YOLOv8s pretrained | Cùng video và cấu hình với lượt n | 150 | 0 |
| IIHS với YOLOv8n pretrained | Toàn đoạn ngày 3, 640 × 360, 29,97 FPS, đầu đèn bên phải | 152 | 0 |

Mỗi lượt hoàn tất, video đầu ra giải mã đủ. Các camera và ROI đã dùng khi khảo sát nên giữ kết quả ở tập phát triển. [Audit, cấu hình và hash](../../output/archive/Context_followup_20261125_090333/audit.json) · [Mã tái lập](../../work/run_context_followup.py).

### Xe NJIT bị mất quan sát và đổi lớp

Đã xem các dự đoán chưa lọc lớp tại khung nguồn 77, 81 và 86, cùng imgsz=640 và confidence=0,1. Tại khung 77, YOLOv8n có hộp car cho xe mục tiêu với điểm 0,34; YOLOv8s ưu tiên truck và bus tại vị trí này. Khung 81 cả hai không có hộp rõ cho xe mục tiêu. Khung 86, n ưu tiên truck với điểm 0,40; s có cả truck 0,36 và car 0,31 gần xe.

Pipeline theo dõi và giữ các quan sát mang lớp car/motorcycle. Các lần mất hộp và đổi lớp làm chuỗi xe mục tiêu bị gián đoạn. Thêm thời gian trước/sau chưa giải quyết được vấn đề trong hai lượt này. Cần đánh giá trọng số được tinh chỉnh trên ảnh xe nhỏ và khác góc, cùng độ ổn định lớp theo quỹ đạo. [Hộp chưa lọc của từng mô hình](../../output/archive/Context_followup_20261125_090333/unfiltered-classes.json) · [Mã kiểm tra](../../work/probe_njit_classes.py).

### IIHS có một khung mất trạng thái ngay trước khi cắt

ROI đèn bên phải giúp nhiều khung trả đỏ. Trong toàn đoạn ngày, khung 36 trả unknown, khung 37 trở lại đỏ. Điểm đáy hộp xe đỏ đổi phía vạch khoảng khung 38–39. Vì thời gian từ khung 37 tới khung 39 chỉ khoảng 0,067 giây, điều kiện đỏ ổn định 0,2 giây chưa đạt. Do đó luật bỏ qua lần cắt này.

Điều kiện chặn unknown vẫn có ý nghĩa chống cảnh báo sai. Cần cải thiện chất lượng đọc vùng đèn và kiểm tra thêm pha khác đỏ trước khi chọn cấu hình cuối. Lượt này chưa chứng minh độ chính xác tổng thể của bộ đọc.

## Lượt Colab được cấu hình tối đa 30 epoch

Đã thêm tùy chọn --patience vào train_colab.py. Notebook chuyên cho lượt 30 epoch dùng patience=10 cho cả hai mô hình. Nếu chỉ số chọn mô hình không cải thiện trong 10 epoch, trainer có thể dừng trước mốc 30. Các lời gọi cũ bỏ tùy chọn này giữ cách truyền tham số trước đó.

Patience được lưu trong binding của thí nghiệm mới. Khi tiếp tục checkpoint, công cụ giữ cấu hình đã ghi và từ chối đổi patience giữa chừng. Checkpoint cũ không ghi patience vẫn tiếp tục bằng cách bỏ tùy chọn này.

Notebook chứa phiên bản script tương ứng và lưu nó thành scripts/train_colab_20261125.py trong PROJECT trên Drive khi chạy ô chuẩn bị. Cách này giúp notebook có cùng tùy chọn với script đã kiểm tra. Khi tiếp tục phiên ngắt, dùng chính phiên bản script này và đường dẫn thí nghiệm đã ghi.

- [Notebook cập nhật](../../output/archive/H02_Colab_30_epoch.ipynb)
- [Script huấn luyện](../../scripts/train_colab.py)
- [22 kiểm thử luồng huấn luyện và tiếp tục phiên](../../work/logs/tests-20261125-patience.log)

Chưa khởi chạy lượt Colab 30 epoch trong phần việc này.

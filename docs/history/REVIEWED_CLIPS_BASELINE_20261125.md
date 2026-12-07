# Chạy cơ sở trên ba bản trích đã duyệt

Ngày 25/11/2026. Đã bổ sung đoạn bình thường khung [300,360) của NJIT camera 1, tương ứng 20–24 giây tệp gốc. Xem đủ 60 khung cho thấy xe ở bên trái dải phân cách đi về phía camera, xe bên phải đi về phía xa. Không thấy quỹ đạo ngược chiều trong đoạn này. Bản trích FFV1 có đủ 60 khung và hash chuỗi điểm ảnh khớp nguồn.

Các nhãn được lưu trước lượt suy luận. Ba bản trích đã duyệt có tổng thời lượng 5,901 giây, gồm một nhãn vượt đỏ, một nhãn ngược chiều và một đoạn rỗng. Chúng phục vụ kiểm tra ban đầu và phân tích lỗi. Mẫu quá ít, thời lượng rất ngắn, nguồn có chữ chèn sẵn và cấu hình camera được chọn thủ công trên cùng cảnh. Các chỉ số dưới đây chỉ mô tả lượt chạy này.

## Kết quả YOLOv8n huấn luyện sẵn

| Bản trích | Khung đã xử lý và đọc lại | Nhãn chuẩn | Cảnh báo |
|---|---:|---:|---:|
| NJIT xe đi ngược | 13 | 1 wrong_way | 0 |
| IIHS xe đỏ | 31 | 1 red_light | 0 |
| NJIT bình thường | 60 | 0 | 0 |

Công cụ ghép trả TP=0, FP=0, FN=1 cho mỗi lớp sự kiện. Recall và F1 của mỗi lớp bằng 0 trong phép thử này, precision không có mẫu số nên là null. Đoạn bình thường không phát cảnh báo. [Audit, dự đoán và cấu hình tác vụ](../../output/archive/Reviewed_clips_baseline_20261125_081012/audit.json).

## Chẩn đoán

Ở NJIT, hộp ID 1 ở khung đầu trùng vùng xe mục tiêu còn đi vào ảnh. Các khung sau không giữ được quan sát của ID này trong lượt chạy. ID 2 gần vị trí chữ chèn hầu như đứng yên trong cả đoạn. Bộ quy tắc không có chuỗi quỹ đạo liên tục đủ điều kiện cho xe mục tiêu. Vì bản trích chỉ dài 0,867 giây và bắt đầu khi xe vào khung, cần xem thêm phần ngữ cảnh trước/sau khi khảo sát độ ổn định tracker.

Ở IIHS, mô hình theo dõi xe đỏ nhưng ROI đèn ban đầu trả vàng ở cả 31 khung, trong khi ảnh được gán pha đỏ. Khảo sát riêng đầu đèn bên phải với ROI chặt hơn trả đỏ ở 28 khung, unknown ở 3 khung. Các ngưỡng HSV giữ nguyên. Đây là hiệu chỉnh trên tập phát triển, cần kiểm tra cả pha vàng/xanh trước khi chọn cấu hình cuối. [Kết quả từng khung](../../output/archive/IIHS_temporal_20261125/signal-roi-comparison.csv) · [Mã so ROI](../../work/check_iihs_signal_rois.py).

## Video và nhãn

- [Đoạn bình thường](../../output/archive/NJIT_temporal_20261125/cam1-normal-window.avi)
- [Nhãn rỗng có hồ sơ duyệt](../../output/archive/NJIT_temporal_20261125/normal-review.json)
- [Khung 300–329 đã xem](../../output/archive/NJIT_temporal_20261125/normal-f300-329.jpg)
- [Khung 330–359 đã xem](../../output/archive/NJIT_temporal_20261125/normal-f330-359.jpg)
- [Kiểm kê đủ ba loại mẫu](../../output/reviewed-clip-coverage-20261125.json)
- [Video kết quả của đoạn bình thường](../../output/archive/Reviewed_clips_baseline_20261125_081012/njit-cam1-normal-window/annotated.mp4)

Tái lập tạo nhãn bình thường bằng work/prepare_reviewed_clips.py, chạy cơ sở bằng work/run_reviewed_clips.py. Mỗi lượt chạy cơ sở tạo thư mục mới và giữ hash trọng số. Lượt này dùng pretrained n, chưa dùng checkpoint Colab 3 epoch hoặc huấn luyện 30 epoch.

Bộ kiểm thử đạt 252/252 trong 23,879 giây. [Nhật ký](../../work/logs/tests-20261125-reviewed-baseline.log).

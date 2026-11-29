# Đối chiếu triển khai với đề cương H02

Nguồn yêu cầu là đề cương **H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A**, bản điều chỉnh giữ ngày 12/11/2026–21/01/2027 trong `output/`. Không lấy cấu trúc đồ án Bách khoa thay cho đề cương này. Mục 6, mục 8 và header của biểu mẫu là phần cố định.

Các đường dẫn dưới đây chỉ ra nơi lưu bằng chứng hoặc thành phần cần xây dựng, **không phải tuyên bố toàn bộ PI đã hoàn thành**. Kết quả kiểm thử phần mềm ở [QUALITY_REPORT.md](QUALITY_REPORT.md) cũng không thay cho kết quả mô hình trên dữ liệu thật.

| PI | Yêu cầu cụ thể của đề cương | Thành phần/bằng chứng cần có | Cách kiểm chứng |
|---|---|---|---|
| 1.1 | Phát biểu bài toán, phạm vi, đầu vào/đầu ra và tiêu chí thành công | Phạm vi trong [README.md](../README.md); sơ đồ luồng trong [STUDY_GUIDE.md](STUDY_GUIDE.md) và [H02_architecture_20261125.png](figures/H02_architecture_20261125.png); đặc tả cấu hình camera | Chỉ rõ xe máy/ô tô, video ghi sẵn, camera cố định ban ngày, hai loại sự kiện; phân biệt cảnh báo nghi vi phạm với kết luận của người duyệt |
| 1.2 | Dữ liệu được phép sử dụng; nhãn; thống kê; chia tập theo nguồn | [DATASETS.md](DATASETS.md), `data/sources.example.csv`, `scripts/validate_dataset.py`; bộ `trafficcam-801010-v1` (2.257 ảnh) và gói Pha 2 `trafficcam-801010-v2` (2.407 ảnh gồm 1.783 TrafficCAM 4 lớp + 150 AAU ban ngày ở `train`, giữ nguyên 242 `val` / 232 `test`) và lô bổ sung 30 ảnh `data/annotation/vn-batch01/` | Không có video/phiên ghi hình chung giữa các tập (`0%` rò rỉ); giữ tách biệt nhãn tác giả và lô 30 ảnh sinh viên; không tự mở rộng khối lượng tự gán khi chưa cần; có hai loại sự kiện và cảnh bình thường; clip mô phỏng đánh dấu riêng |
| 1.3 | Mô hình chuỗi phát hiện → theo dõi → suy luận; tín hiệu, vùng và chống lặp | `traffic_violation/engine.py`, `geometry.py`, `signals.py` (`SignalSmoother` fail-closed R1), cấu hình camera (`line_margin`, `max_unknown_gap`, `tracker_type`) | Kiểm thử cắt vạch đúng chiều với đúng đèn, đèn không xác định, xe qua trước pha đỏ, hai vùng có hướng khác nhau, gián đoạn theo dõi và chống lặp |
| 1.4 | Định nghĩa chỉ số và quy tắc kiểm chứng sự kiện | `scripts/evaluate_events.py`, `validate_event_test_manifest.py` (vá R2/R3); quy ước ghép một-một theo loại/vị trí/quỹ đạo và ±1 giây video nguồn; bảng TP/FP/FN | Khóa ngưỡng trước tập test; ID dự đoán không bắt buộc bằng ID nhãn; dự đoán lặp tính FP; báo cáo quy ước mẫu số 0 |
| 2.1 | Chọn hai mô hình nhẹ và bộ theo dõi, giải thích kiến trúc | Cấu hình hai mô hình YOLOv8n/YOLOv8s; so sánh bộ theo dõi ByteTrack (`ECCV 2022`) và OC-SORT (`CVPR 2023`) | Hai mô hình dùng cùng dữ liệu, tracker và quy tắc; công bố kích thước, phần cứng và lý do lựa chọn |
| 2.2 | Tinh chỉnh hai mô hình, quản lý thí nghiệm và khả năng tái lập | `scripts/train_colab.py`, `notebooks/train_colab.ipynb`, `output/H02_Colab_801010_v2.ipynb`, `scripts/package_training.py`, `models/README.md`; checkpoint; nhật ký; phiên bản thư viện; hạt giống | Chỉ tăng cường `train` (`Albumentations`, `mixup`, RFS); kiểm tra SHA-256 ZIP (`.extracted-zip.sha256`); chọn mô hình trên `val` (aggregate + `--per-group`); có thể tiếp tục phiên gián đoạn (`--resume`) |
| 3.1 | Đánh giá độc lập, hiệu năng toàn chuỗi và tối thiểu 10 ca sai/khó | Báo cáo mAP theo lớp; Precision/Recall/F1, TP/FP/FN theo sự kiện; FPS; hồ sơ phân tích lỗi | Video test độc lập, ghi số mẫu, độ phân giải, phần cứng, phần thời gian được đo; phân tích che khuất, mất ID, dừng sát vạch, đèn khó thấy |
| 3.2 | So sánh hai mô hình công bằng và luận giải | Bảng so sánh chất lượng, tốc độ, kích thước trọng số; khảo sát ngưỡng trên val | Không đổi tracker/quy tắc ngầm giữa hai mô hình; kết luận dựa trên phép đo; tránh chọn lại mô hình sau khi xem test |
| 4.1 | Ứng dụng web hoàn chỉnh, lưu sự kiện và minh chứng, có triển khai | `traffic_violation/app.py`, `pipeline.py`, `store.py`, `signals.py`, `static/`, `configs/camera.example.json` | Chạy quy trình tải/cấu hình/xử lý/xem/duyệt/xuất; dữ liệu duyệt lưu được và truy xuất lại; có ảnh và clip minh chứng; hướng dẫn chạy ngoài IDE |
| 4.2 | Ít nhất 20 ca kiểm thử; thử 10 phút video/tổng video; bàn giao | `tests/`, [QUALITY_REPORT.md](QUALITY_REPORT.md), hướng dẫn cài đặt, demo và danh mục dữ liệu | Phân biệt kiểm thử giả lập và video thật; ghi thời gian, FPS, bộ nhớ, lỗi; đóng gói mã/trọng số được phép chia sẻ và công bố hạn chế |

## Các mốc để tự kiểm soát

- **Tuần 1–2:** tìm được clip phù hợp và chạy thử chuỗi cơ sở. Nếu nguồn dữ liệu không đáp ứng đèn/vạch thì trao đổi với GVHD trước khi cam kết quy mô hoặc chỉ số.
- **Tuần 3–5:** chuẩn hóa nhãn, khóa test, tinh chỉnh hai mô hình và chọn cấu hình trên val.
- **Tuần 6–7:** tích hợp hai quy tắc, minh chứng và ứng dụng web.
- **Tuần 8–10:** đánh giá độc lập, kiểm thử, phân tích lỗi, hoàn thiện báo cáo và bàn giao.

## Cấu trúc báo cáo phải giữ

1. **Chương 1. Tổng quan và cơ sở lý thuyết:** bối cảnh, bài toán, các nền tảng AI/ML/DL cần thiết.
2. **Chương 2. Phương pháp, mô hình và thiết kế hệ thống:** dữ liệu, quy trình, thuật toán và kiến trúc giải pháp.
3. **Chương 3. Thực nghiệm, đánh giá và kết luận:** kết quả đã đo, so sánh, giới hạn và hướng phát triển.

Đây là bản tóm tắt để định hướng viết; nguyên văn mục 8 trong đề cương vẫn là căn cứ chính thức. Nội dung OCR, khôi phục biển số hoặc benchmark của tài liệu khác không được đưa vào như phần đã thực hiện của dự án.

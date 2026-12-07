# Lưu tiến độ và review sau lượt Colab — 25/11/2026

## Kết luận

Colab đã hiển thị `BOTH_MODELS_TRAINING_COMPLETE` cho lượt `run30-20261125T024123Z`. Đã xem trực tiếp log cuối và biểu đồ YOLOv8s ghi `30 recorded epoch(s), last epoch 30`. Chưa tải CSV/checkpoint về máy và chưa đối chiếu toàn bộ hồ sơ thí nghiệm. Dự án đã có thêm kết quả fine-tune, nhưng chưa đủ bằng chứng để nghiệm thu chất lượng phát hiện vi phạm.

Đây là bản ghi quan sát giao diện, không phải bản sao CSV hoặc báo cáo đánh giá độc lập. Việc lưu tài liệu này không đồng nghĩa đã sao lưu trọng số từ Drive.

## Bằng chứng đã quan sát

- Notebook: https://colab.research.google.com/drive/1dXAPQTo8l0xX0suSruKIazhfRyHyG5j3
- Ô chạy: `kykklSdSe628`; đầu ra: `/content/drive/MyDrive/traffic-thesis/experiments/run30-20261125T024123Z`.
- Cấu hình hiển thị: Tesla T4, tối đa 30 epoch/mô hình, patience=10, batch=8, imgsz=640.
- Log ghi Ultralytics 8.4.218, Python 3.13.16, torch 2.14.1+cu130; đây là phiên bản đọc từ log Colab, không phải môi trường local.
- Log ghi đã lưu `yolov8s/weights/best.pt` và `last.pt`, mỗi tệp hiển thị 22,5 MB. Chưa đọc bytes/hash trực tiếp.
- Marker hoàn tất cả hai mô hình xuất hiện. Số epoch thực tế của YOLOv8n vẫn cần đọc `results.csv`; không suy ra đủ 30 chỉ từ tham số hoặc marker.
- Biểu đồ YOLOv8s ghi đủ 30 epoch. Hai ảnh biểu đồ xuất hiện trong đầu ra.

Hồ sơ thí nghiệm được log trỏ tới:
`invocations/20261125T024123Z-3e7b1300f7144baea3429d21bc307fd9/experiment.json` dưới thư mục lượt chạy.

## Validation YOLOv8s đọc từ log cuối

Log ghi đang validation `yolov8s/weights/best.pt`:

| Lớp | Ảnh có lớp | Hộp | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|---:|---:|
| Tổng | 137 | 919 | 0,974 | 0,954 | 0,985 | 0,834 |
| car | 137 | 495 | 0,970 | 0,974 | 0,993 | 0,920 |
| motorcycle | 126 | 424 | 0,978 | 0,934 | 0,977 | 0,749 |

Số liệu đã được log làm tròn. Lượt pilot 3 epoch trước đó của s đạt mAP50=0,9557, mAP50–95=0,7975. Mức tăng quan sát khoảng 2,93 và 3,65 điểm phần trăm trên validation; cần đối chiếu manifest/hash và môi trường trước khi coi là so sánh thí nghiệm được kiểm soát. Chưa có số cuối của n trong phần log đã đọc, nên chưa chọn mô hình thắng.

Log báo inference 5,4 ms/ảnh cho s trên T4. Đây là thời gian thành phần detector trong validation, không phải FPS ứng dụng có ByteTrack, luật, ghi video và lưu bằng chứng.

## Điểm chưa ổn và ý nghĩa

1. Ở phần biểu đồ s đã nhìn thấy, train DFL giảm khoảng 0,88 xuống 0,80; validation DFL dao động và cải thiện ít, quanh 0,86 cuối lượt. mAP50 cao và tương đối phẳng. Đây là dấu hiệu cần kiểm tra lợi ích của các epoch sau; chưa đủ để kết luận overfitting từ một phần ảnh biểu đồ. Cần đọc đủ ba loss, CSV và epoch checkpoint được chọn.
2. Validation chỉ 137 ảnh thuộc nhóm NoidaSW; hộp xe ở đây lớn hơn đáng kể so với train. Điểm cao chưa chứng minh khả năng nhận xe nhỏ, đổi camera hoặc cảnh Việt Nam. [Thống kê dữ liệu](../DETECTOR_COMPARISON.md).
3. mAP nhận diện xe không thay cho F1 vi phạm. Bài thử phát triển trước đây còn bỏ sót do mất hộp/đổi lớp NJIT và trạng thái đèn unknown IIHS. Các lượt đó dùng pretrained; chưa được chạy lại bằng trọng số mới.
4. `clear_output` cùng cửa sổ 22 dòng làm tiến trình cũ biến mất trên màn hình. File `training-console.log` được cấu hình để giữ log đầy đủ trên Drive, nhưng chưa tải và đọc lại file này. Hiển thị ít log không chứng minh lượt chạy lỗi.
5. Công cụ điều khiển Chrome dừng khi không xác định chắc chắn URL. Ô audit đã được tạo; thao tác dán/chạy cuối không có xác nhận trả về, nên chưa ghi nhận được kết quả của ô này.

## Rà soát mức hoàn thành theo đề cương

| Phần | Trạng thái | Việc còn thiếu |
|---|---|---|
| Ứng dụng video ghi sẵn, lưu/duyệt/xuất minh chứng | Có triển khai và kiểm thử | Kiểm tra lại quy trình với trọng số được chọn |
| Hai luật vượt đỏ/ngược chiều | Có logic, kiểm thử và khảo sát video thật | Đo TP/FP/FN trên video độc lập; cải thiện ca mất dấu/đọc đèn |
| Fine-tune hai detector | Colab báo hoàn tất lượt mới | Thu CSV, hash checkpoint, xác minh epoch n và so sánh n/s |
| Chọn mô hình bàn giao | Chưa chốt | So sánh val, ca sai, tốc độ toàn chuỗi; tích hợp bản chọn |
| Dữ liệu test sự kiện | Manifest chưa khóa | Duyệt đủ ngữ cảnh, cả hai loại sự kiện và đoạn bình thường; phân nhóm nguồn |
| Đánh giá độc lập | Chưa hoàn thành | Detector test độc lập, event F1, phân tích ít nhất 10 ca sai/khó |
| Kiểm thử phần mềm | Lần chạy gần nhất 253/253 đạt | Kết quả phần mềm không thay cho điểm mô hình |
| Quyển báo cáo và gói bàn giao | Có bản thảo 24/11 | Cập nhật thực nghiệm, hình, giới hạn và tạo lại ZIP |

Giữ nguyên CLO/PI, header và cấu trúc ba chương của đề cương. OCR không phải phần bắt buộc. Không mở rộng lô 30 ảnh sinh viên gán nhãn khi chưa có nhu cầu được chứng minh.

## Thứ tự hoàn thiện tiếp

1. Sao lưu cả hai `best.pt`, `results.csv`, `args.yaml`, biểu đồ, `training-console.log` và hồ sơ `invocations` từ đúng run trên Drive. Ghi hash; đối chiếu số epoch và trạng thái từng mô hình. Không khởi chạy lại lượt đã hoàn tất.
2. So sánh n/s trên cùng validation và kiểm tra ảnh dự đoán sai, nhất là motorcycle/xe nhỏ. Chọn checkpoint bằng validation; chưa tăng epoch lúc này.
3. Đưa checkpoint vào ứng dụng rồi chạy lại các ca phát triển Medical Drive, NJIT, IIHS và Friant, giữ cấu hình/quy tắc để đối chiếu trước/sau.
4. Hoàn thiện tập video độc lập có nhãn thời gian/vị trí và đoạn bình thường. Khóa cấu hình trước đánh giá cuối; không biến các camera đã chỉnh ROI/ngưỡng thành test độc lập.
5. Đo detector và sự kiện riêng, FPS toàn chuỗi trên cùng máy, tổng hợp ca lỗi; cập nhật Chương 3, hướng dẫn demo và ZIP.

## Kiểm chứng local trong lượt lưu này

Đã kiểm tra danh mục `models/`: chỉ có n/s pretrained và n diagnostic 1 epoch; chưa có checkpoint run mới. Đã đối chiếu log suite trước đó: 253 test trong 21,946 giây. Lượt này chỉ cập nhật tài liệu, không thay mã và không chạy lại suite. Đã chạy lại công cụ kiểm tra manifest sự kiện; kết quả được ghi trong phần cập nhật QUALITY_REPORT.

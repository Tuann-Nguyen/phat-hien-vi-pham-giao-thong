# Rà soát H02 ngày 25 tháng 11 năm 2026

Ứng dụng đã có luồng thử nghiệm và minh chứng trên video thật. Dự án còn thiếu phần thực nghiệm độc lập, trọng số được chọn để bàn giao và quyển báo cáo hoàn chỉnh. Review ban đầu đọc mã, tệp local và chạy kiểm thử; cập nhật sau đó đã xem trực tiếp đầu ra Colab: hoàn tất hai mô hình, s ghi đủ 30 epoch, validation s mAP50=0,985/mAP50–95=0,834. CSV và checkpoint mới chưa được thu về máy. [Bản lưu sau huấn luyện và thứ tự hoàn thiện mới nhất](COLAB_RUN30_REVIEW_20261125.md).

## Các phát hiện theo mức ảnh hưởng

| Mức | Phát hiện | Bằng chứng và tác động |
|---|---|---|
| Cao | Tập sự kiện chưa có nhãn chuẩn được chốt | Manifest hợp lệ về cấu trúc, locked=false, 5 ứng viên, accepted_count=0, nhãn red_light=0, wrong_way=0 và normal_video_count=0. Chưa có cơ sở tính F1 thực tế. |
| Cao | Bộ đọc đèn còn bỏ sót và nhầm màu | Ở Friant, xe bạc cắt vạch cấu hình lúc 1,800–1,833 giây nhưng tín hiệu unknown. Jackson tháng 9 có hai mốc vàng trả đỏ. Cần đánh giá pha đèn trên validation và đo tác động đến cảnh báo. |
| Cao | Trọng số bàn giao cuối chưa được tích hợp và đánh giá | models hiện có YOLOv8n/YOLOv8s pretrained và n diagnostic 1 epoch. Trọng số diagnostic từng tạo 52.970 lượt hộp trong 180 khung ở lượt API. Chưa dùng làm mô hình cuối. |
| Vừa | Lượt Colab mới chưa được thu đủ hồ sơ | Colab báo hoàn tất cả hai; s có 30 epoch và log validation. CSV/checkpoint chưa tải, epoch n và hash cần đối chiếu. CSV local một epoch thuộc các lượt cũ. |
| Đã xử lý về cấu hình | Patience đã được triển khai | Script/notebook và ô chạy dùng patience=10, có kiểm thử giữ cấu hình khi resume. Chưa suy ra nguyên nhân dừng từng mô hình khi chưa đọc hồ sơ run. |
| Vừa | Test detector còn chưa độc lập | Validation pilot chỉ có một nhóm nguồn. 75 ảnh test đã được xem khi lựa chọn dữ liệu. mAP validation hiện có chưa trả lời chất lượng trên tập test cuối. |
| Vừa | ZIP bàn giao chưa cập nhật | Kiểm tra nội dung ZIP ngày 24/11 cho thấy thiếu plot_training.py, validate_event_test_manifest.py và test_event_test_manifest.py đang có trong workspace. |
| Vừa | Báo cáo Word còn ở mức bản thảo | Bản 24/11 có ba chương nhưng chưa có toàn bộ kết quả mới, đường học đủ 30 epoch và bảng đánh giá độc lập cuối. |

Theo quyết định của sinh viên, lượt TrafficCAM phục vụ học thuật được tiếp tục với ghi công nguồn. Xác minh quyền sử dụng không được dùng làm điều kiện chờ công việc này.

## Kết quả đã có

| Hạng mục | Mức bằng chứng |
|---|---|
| Luồng ứng dụng | Tải video, cấu hình, tiến độ, suy luận, ảnh/clip, duyệt, tra cứu và xuất. Kiểm thử API sử dụng kho tạm. |
| Quy tắc | Kiểm thử cắt vạch đúng chiều, đèn unknown, xe đã qua trước đỏ, hướng vùng, mất dấu và chống lặp. |
| Detector pilot | Hồ sơ Colab 3 epoch, 137 ảnh validation/919 hộp. mAP50 của n/s là 0,9631/0,9557, mAP50–95 là 0,7790/0,7975. |
| Ngược chiều trên video thật | Medical Drive phát một cảnh báo tại 14,6 giây, đúng xe được rà soát. Camera đã dùng để cấu hình, phục vụ phân tích. |
| Chạy dài | Idiap 600 giây ở 360 × 288, lấy 5 FPS, giải mã đầu ra đủ 3.000 khung. Chế độ nhận diện và theo dõi, hai luật tắt. |
| Video mới | Hai clip NJIT có lớp cảnh báo tác giả; ba đoạn IIHS ban ngày rất ngắn, trích chung compilation. Cả năm đang chờ nhãn và quyết định dùng. |

## Kiểm tra hôm nay

Chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v` đạt 252/252 trong 36,567 giây. Chạy Node với tests/test_annotation_draft.mjs đạt 5/5. Bộ kiểm thử phần mềm đạt chưa xác nhận F1 hay chất lượng ảnh nhãn.

Chạy validate_event_test_manifest.py với data/event-test/manifest.json trả valid=true và không có lỗi cấu trúc. Các bộ đếm nhãn vẫn bằng 0. [Kết quả manifest](../../work/event-test-review-20261125.json) · [Nhật ký kiểm thử](../../work/logs/tests-20261125-project-review.log).

## Thứ tự tiếp tục

1. Duyệt từng ứng viên video, ghi chính xác xe, thời điểm, điểm đáy hộp và căn cứ đèn/hướng. Giữ cả đoạn bình thường đã xem đủ.
2. Thu CSV, checkpoint, log và hồ sơ lượt Colab đã hoàn tất; xác minh epoch/hash, so sánh n/s và chọn mô hình bằng validation. Không khởi chạy lại lượt đã xong.
3. Tích hợp checkpoint được chọn, so sánh hai mô hình trên cùng tập độc lập và cùng quy tắc. Chốt mAP, TP/FP/FN, F1 và hiệu năng toàn chuỗi.
4. Cập nhật báo cáo ba chương, đồ thị, phân tích lỗi, kịch bản demo và tạo lại ZIP bàn giao.

## Tệp đối chiếu

- [Danh sách video mới](TEST_VIDEO_CANDIDATES_20261124.md)
- [Điều kiện và nhãn sự kiện](../H02_EVENT_ACCEPTANCE_STATUS.md)
- [Kết quả detector](../DETECTOR_COMPARISON.md)
- [Báo cáo kiểm thử](../QUALITY_REPORT.md)
- [Notebook 30 epoch](../../output/archive/H02_Colab_30_epoch.ipynb)
- Bản Word 24/11 không có trong workspace hiện tại; [bản lưu 25/11](../../output/archive/H02_Ban_thao_bao_cao_20261125.docx) còn được giữ để đối chiếu lịch sử.

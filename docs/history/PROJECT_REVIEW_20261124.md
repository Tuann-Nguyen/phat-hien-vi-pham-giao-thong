# Rà soát dự án H02 ngày 24/11/2026

## Kết luận

Ứng dụng đã có luồng chạy thử và lưu minh chứng. Phần thực nghiệm mới có kết quả detector trên validation và một ca ngược chiều đã xem trực tiếp. Để chốt đồ án còn cần tập kiểm thử độc lập cho hai sự kiện, lựa chọn trọng số cuối và hoàn thiện quyển báo cáo. Lượt 30 epoch đã chuẩn bị notebook; chưa khởi chạy trên Colab trong lần rà soát này.

Nguồn yêu cầu là đề cương H02 trong output, giữ mục 6, mục 8 và header. Theo quyết định của sinh viên ngày 24/11, dùng TrafficCAM cho mục đích đồ án, giữ ghi công và tập trung giải quyết nhãn cùng thực nghiệm.

## Các phát hiện cần xử lý

| Ưu tiên | Phát hiện | Ảnh hưởng và việc hoàn thiện |
|---|---|---|
| Cao | Chưa có phép đo TP/FP/FN và F1 trên tập sự kiện độc lập đủ cả hai loại và đoạn bình thường | PI 1.4, 3.1, 3.2 còn thiếu bằng chứng. Cần duyệt video nguồn, khóa nhãn và ngưỡng trước khi chấm. |
| Cao | Nhận màu đèn còn lỗi trên ảnh thật | TE03 cắt vạch khi đèn trả unknown. Hai mốc vàng của Jackson tháng 9 trả đỏ. Cần kiểm tra vùng đèn và ngưỡng trên các pha đã xác minh, sau đó đo cả nguy cơ bỏ sót và báo nhầm. |
| Cao | Chưa có mô hình cuối tích hợp và đo chất lượng qua ứng dụng | models có hai pretrained và checkpoint chẩn đoán 1 epoch. Lượt API với checkpoint chẩn đoán tạo 52.970 lượt hộp trong 180 khung. Cần lấy trọng số của lượt Colab được chọn và kiểm tra trên video ngoài tập train. |
| Vừa | Validation TrafficCAM chỉ có một nhóm nguồn; 75 ảnh test đã được xem khi chọn dữ liệu | mAP hiện có chỉ mô tả lượt validation. Tập test cuối phải được giữ độc lập với chọn ngưỡng và mô hình. |
| Vừa | Tên thư mục local30 dễ bị hiểu là đã chạy đủ 30 epoch | CSV chỉ ghi epoch 1, thời gian tích lũy 1.726,42 giây. Lượt Colab được xác minh trước đó có 3 epoch cho mỗi mô hình. |
| Vừa | ZIP bàn giao chưa đồng bộ với workspace | ZIP ngày 24/11 chưa chứa scripts/plot_training.py và ô biểu đồ mới trong notebook. Cần đóng gói lại sau khi chốt thay đổi. |
| Vừa | Quyển Word hiện là bản thảo ngắn | Có cấu trúc ba chương nhưng còn thiếu kết quả test cuối, đồ thị huấn luyện đầy đủ, mô tả thí nghiệm và hình minh họa được đánh số trong nội dung. |

## Những phần có bằng chứng hoạt động

| Thành phần | Kết quả đã đối chiếu |
|---|---|
| Ứng dụng | FastAPI, tải video, cấu hình vùng và đèn, chọn trọng số local, tiến độ, kết quả, duyệt và xuất. Kiểm thử API dùng kho tạm. |
| Hai luật | Engine có xét hướng cắt vạch, thời gian đỏ, unknown, chuyển vùng, mất dấu và chống lặp. |
| Huấn luyện pilot | Hai mô hình đã chạy 3 epoch trên T4. Validation 137 ảnh/919 hộp, mAP50 n/s là 0,9631/0,9557 và mAP50–95 là 0,7790/0,7975. Số liệu này được đối chiếu từ hồ sơ Colab đã lưu trước đó. |
| Ca ngược chiều thật | Medical Drive sinh một cảnh báo đúng xe quan sát tại 14,6 giây trong bản dẫn xuất. Camera đã dùng cấu hình, phục vụ phân tích lỗi và demo. |
| Ca vượt vạch Friant | Giữ ID xe bạc và thấy điểm đáy hộp cắt vạch cấu hình ở 1,800–1,833 giây. Trạng thái đèn unknown chặn cảnh báo. |
| Video dài | Idiap 600 giây ở 360 × 288, 5 FPS, đọc lại đủ 3.000 khung. YOLOv8n pretrained và ByteTrack mất 381,962 giây. Hai luật sự kiện được tắt. |
| Kiểm thử trong lần review | 248/248 Python trong 24,879 giây và 5/5 JavaScript đạt. Log Python ở work/logs/tests-20261124-project-review.log. |

## Trình tự hoàn thiện đề xuất

1. Chuẩn bị và duyệt tập video độc lập, ưu tiên pha đèn và vạch cùng hướng nhìn rõ, bổ sung ca ngược chiều cùng đoạn bình thường.
2. Chạy thí nghiệm 30 epoch cho hai mô hình trên cùng dữ liệu đã chọn, lưu CSV, checkpoint và đồ thị; chọn cấu hình bằng validation.
3. Đưa trọng số được chọn vào ứng dụng, kiểm tra lớp và chất lượng dự đoán. Chạy cùng tập test cho hai mô hình với cùng tracker và luật.
4. Chốt bảng mAP, TP/FP/FN, F1, FPS và các ca khó. Thử bài vận hành có bật luật trên các vùng camera hợp lệ.
5. Bổ sung hình, bảng và diễn giải vào ba chương, kiểm tra bản in và tạo lại ZIP bàn giao.

Review này đọc mã, đối chiếu audit và chạy kiểm thử. Chưa kiểm tra lại giao diện trên trình duyệt hoặc phiên GPU Colab trong lần này.

## Tệp đối chiếu

- [Kiểm thử và lỗi hiện có](../QUALITY_REPORT.md)
- [So sánh detector](../DETECTOR_COMPARISON.md)
- [Nguồn và nhãn sự kiện](../H02_EVENT_ACCEPTANCE_STATUS.md)
- [Medical Drive](MEDICAL_DIAGNOSTIC_20261124.md)
- [Friant](FRIANT_PIPELINE_20261124.md)
- [Bài thử mười phút](IDIAP_TRAFFIC_JUNCTION_20261123.md)
- Bản Word 24/11 không có trong workspace hiện tại; [bản lưu 25/11](../../output/archive/H02_Ban_thao_bao_cao_20261125.docx) còn được giữ để đối chiếu lịch sử.
- [Notebook 30 epoch đã chuẩn bị](../../output/archive/H02_Colab_30_epoch.ipynb)

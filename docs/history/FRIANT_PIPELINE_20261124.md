# Đối chiếu quỹ đạo và đèn của ca Friant

Ngày 24/11/2026. Đã chạy clip TE03 qua YOLOv8n huấn luyện sẵn, ByteTrack, bộ đọc HSV và hai luật của ứng dụng. Giữ hình học nháp đã được dùng khi rà soát camera, không điều chỉnh ngưỡng đọc màu trong lượt này. Đây là phép chạy chẩn đoán trên một camera đã dùng phát triển. [Căn cứ hướng nhìn và giới hạn hiện trường](VIDEO_REVIEW_20261124.md).

Tác vụ xử lý 251/251 khung 1280 × 720 ở 30 FPS trong 36,196 giây, đạt 6,935 FPS trên CPU. Đã giải mã lại đủ 251 khung video đầu ra. Hệ thống xuất 0 cảnh báo. [Audit và mã băm](../../output/archive/Friant_pipeline_20261124_143333/audit.json) · [Video dự đoán](../../output/archive/Friant_pipeline_20261124_143333/job/annotated.mp4).

## Đúng xe và điểm cắt vạch

Kiểm tra bằng mắt sáu khung 48, 50, 52, 54, 56, 58 cho thấy ID 12 bám xe sedan bạc. Hộp xanh là dự đoán, điểm đỏ là đáy giữa hộp và đường vàng là vạch cấu hình nháp. Điểm xe nằm trước đường ở khung 54, giây 1,800, tọa độ (0,6285; 0,6095). Đến khung 55, giây 1,833, điểm đã sang phía đối diện ở (0,6398; 0,6076). Giao điểm hai đoạn thẳng là (0,6305; 0,6091). Đây là thời điểm cắt đường theo hộp dự đoán; mốc nhãn thủ công vẫn cần tuân cùng quy ước khi chấm. [Ảnh đối chiếu](../../output/archive/Friant_pipeline_20261124_143333/crossing.jpg) · [Từng khung và phép giao đoạn](../../output/archive/Friant_pipeline_20261124_143333/crossing.json).

## Vì sao chưa có cảnh báo

Cả hai khung 54 và 55 có tín hiệu `unknown`. Toàn clip có 164 khung trả chưa xác định và 87 khung trả vàng, không có khung trả đỏ. Vì vậy điều kiện pha đỏ ổn định chưa được thỏa mãn. Ở ảnh đèn đã rà trước đó, bóng trên sáng đỏ sẫm nhưng số pixel đạt ngưỡng màu và độ sáng quá ít. [Chẩn đoán màu tại TE03](../H02_EVENT_ACCEPTANCE_STATUS.md#đối-chiếu-bộ-đọc-đèn-với-te03-ngày-22112026).

Lượt chạy đã kiểm chứng cả quỹ đạo và hành vi bỏ qua tín hiệu chưa xác định trên video thật. Chưa thể dùng số 0 cảnh báo để kết luận đoạn giao thông bình thường. Cần giải quyết độ rõ vùng đèn, đối chiếu đầu đèn với làn tại ngày quay và gán nhãn độc lập trước khi tính TP, FP, FN. Vùng đường của cấu hình hiện tại là hành lang khảo sát, chưa bao phủ mọi làn.

Tái lập bằng `.venv/Scripts/python.exe work/run_friant_diagnostic.py`. Mã `work/review_friant_crossing.py` tham chiếu riêng lượt chạy trong hồ sơ này. Bộ kiểm thử đạt 248/248 trong 24,946 giây. [Nhật ký kiểm thử](../../work/logs/tests-20261124-friant.log).

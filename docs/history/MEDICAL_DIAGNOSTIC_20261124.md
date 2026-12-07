# Cảnh báo đi ngược chiều trên video Medical Drive

## Ca xe xa và giới hạn quan sát

Đã tạo thêm clip của đối tượng tác giả `5234713e7e6637fe9efdd36c87279498` từ 70 ảnh gốc, kiểm tra từng thời điểm trình chiếu khớp mili giây nguồn. Trung vị hộp tác giả rộng 9,63 pixel và cao 7,70 pixel trên ảnh 320 × 180. Hai mô hình YOLOv8n và YOLOv8s huấn luyện sẵn xử lý cùng bản chuyển 10 FPS gồm 82 khung, ByteTrack và chế độ chỉ nhận diện, theo dõi. Cả hai đầu ra giải mã lại đủ 82 khung.

Tại 70 mốc có hộp tác giả trong vòng 60 ms, số mốc có hộp theo dõi chồng ít nhất IoU 0,5 là 17 với YOLOv8n và 19 với YOLOv8s. Đây là phép đối chiếu hộp dự đoán với hộp detector của tác giả cho một xe được chọn, chưa có nhãn thủ công đầy đủ để tính AP hoặc recall sự kiện. Vùng ngược chiều của ca gần chưa được áp lên vùng đường xa. Tốc độ quan sát 4,884 và 5,861 FPS ở hai lượt ngắn không đủ để xếp hạng tốc độ ổn định. [Kết quả từng khung và hash](../../output/archive/Medical_far_20261124_142350/audit.json) · [Video ca xa có dự đoán YOLOv8n](../../output/archive/Medical_far_20261124_142350/yolov8n/annotated.mp4) · [Mã tái lập](../../work/run_medical_far.py).

## Ca xe gần

Ngày 24/11/2026. Đã xem ảnh gốc và đối chiếu ID xe với nhãn tác giả trước khi chạy detector H02. Chọn vùng phía gần đảo vòng xuyến, x từ 0,33 đến 0,51 và y từ 0,40 đến 0,49. Hướng hợp lệ trong vùng là vectơ (1; 0,28). Ngưỡng thời gian 0,6 giây, dịch chuyển 0,03 và cosine −0,5 được giữ theo cấu hình hiện có. [Căn cứ hướng đường và ca quan sát](../H02_EVENT_ACCEPTANCE_STATUS.md).

Video ảnh gốc có khoảng cách thời gian không đều. Bản chạy được chuyển thành 10 FPS, 217 khung, dài 21,7 giây. Mốc cảnh báo là giây của bản dẫn xuất. Bảng thời gian UTC vẫn được giữ trong hồ sơ nguồn để truy về khung gốc. Kích thước ảnh 320 × 180, YOLOv8n huấn luyện sẵn, ByteTrack, CPU. Đây là cấu hình được xây dựng trên chính camera khảo sát.

Ứng dụng xử lý đủ 217 khung, đầu ra giải mã lại đủ 217 khung. Tổng thời gian tác vụ 33,970 giây, đạt 6,388 FPS tính cả ghi và chuyển mã video. Hệ thống lưu một cảnh báo đi ngược chiều tại 14,6 giây, ID dự đoán 17, vị trí đáy giữa (0,4466; 0,4656). Quãng dịch chuyển tích lũy 0,0303 trong 0,9 giây. Điểm tin cậy detector ở thời điểm này là 0,5925. [Audit gốc](../../output/archive/Medical_pipeline_20261124_141321/audit.json) · [Video toàn đoạn có dự đoán](../../output/archive/Medical_pipeline_20261124_141321/job/annotated.mp4) · [Clip quanh cảnh báo](../../output/archive/Medical_pipeline_20261124_141321/job/event-000001.mp4).

Đã xem sáu ảnh từ 13,5 đến 15,8 giây với hộp dự đoán màu đỏ và hộp tác giả màu vàng. Hai chuỗi hộp bám cùng xe tối màu, xe di chuyển sang trái ở phía gần đảo trong khi luồng hợp lệ đi sang phải. Trong cửa sổ đối chiếu có 21 khung giữ ID 17 và ba khung 14,8–15,0 không có quan sát của ID này. Ở 21 khung được ghép, sai lệch tối đa với thời điểm hộp tác giả gần nhất là 75 ms. [Ảnh đối chiếu](../../output/archive/Medical_pipeline_20261124_141321/track-review.jpg) · [Từng khung và hộp bao](../../output/archive/Medical_pipeline_20261124_141321/track-review.json).

Kết quả xác nhận chuỗi phát hiện, theo dõi, luật và xuất minh chứng hoạt động trên một ca thực đã quan sát. Thời điểm xác nhận thủ công trước đó ở 15,628 giây biểu thị xe đã đi ngược, chưa phải nhãn cho thời điểm kích hoạt sớm nhất. Do đó chưa chấm F1 bằng cách ghép hai thời điểm này. Cần nhãn độc lập theo cùng quy ước, rà hết đoạn bình thường và dành camera hoặc phiên riêng khi lập tập test.

Nguồn H. Lichtenberg / Starwit Technologies GmbH (2025), City of Carmel, Overhead Traffic Anomalies, CC BY-NC-SA 4.0. Các bản trích giữ ghi công và giấy phép này. [Trang dữ liệu tác giả](https://huggingface.co/datasets/ssweetigrid/overhead-traffic-anomalies).

Tái lập bằng `.venv/Scripts/python.exe work/run_medical_diagnostic.py`. Mỗi lượt tạo thư mục mới. Script đối chiếu `work/review_medical_prediction.py` tham chiếu riêng lượt chạy ngày 24/11 nêu trên. Bộ kiểm thử dự án đạt 248/248 trong 28,349 giây. [Nhật ký kiểm thử](../../work/logs/tests-20261124-medical.log).

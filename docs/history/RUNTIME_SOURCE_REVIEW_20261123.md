# Chuẩn bị bài thử vận hành 10 phút trên máy cá nhân

Cập nhật sau phép đo VnTraffic bên dưới. Đã hoàn thành lượt 10 phút trên một bản ghi Idiap liên tục ở 5 FPS, kiểm tra đủ 3.000 khung đầu ra. [Điều kiện đo và kết quả](IDIAP_TRAFFIC_JUNCTION_20261123.md).

Ngày 23/11/2026. Đã dùng toàn bộ bản gốc VnTraffic để kiểm tra phép đo thời gian, bộ nhớ và tính toàn vẹn đầu ra trước khi chạy video dài. Đối chiếu bản gốc với SHA-256 của manifest. Tác vụ chạy cục bộ trong kho riêng, dùng YOLOv8n pretrained, ByteTrack, CPU i5-8350U và chế độ chỉ nhận diện, theo dõi.

| Chỉ số | Kết quả |
|---|---:|
| Video nguồn | 1920 × 1080, 30 FPS, 17 giây |
| Khung nguồn xử lý / khung giải mã lại từ đầu ra | 510 / 510 |
| Thời gian xử lý, gồm ghi và chuyển mã | 83,452 giây |
| Tốc độ toàn tác vụ | 6,111 FPS |
| RSS lớn nhất quan sát của tiến trình xử lý và các tiến trình con | 1.063,8 MiB |
| Quan sát phương tiện qua các khung | 9.589 |

Lấy mẫu bộ nhớ mỗi 0,25 giây, cộng RSS theo tiến trình nên có thể đếm chung một số trang bộ nhớ và bỏ qua đỉnh ngắn hơn chu kỳ lấy mẫu. Thời gian tính từ lúc vào pipeline đến khi đóng tệp đầu ra, gồm chuyển mã H.264 qua FFmpeg dự phòng khi bộ ghi OpenH264 của OpenCV không khởi tạo được. Đã đọc lại toàn bộ MP4 và kiểm tra nhật ký có 510 mốc khung theo thứ tự và giây nguồn tương ứng. Hai luật sự kiện không được bật. Chưa đo độ ổn định của bộ nhớ trong 10 phút hoặc độ chính xác của cảnh báo. [Audit](../../output/archive/VnTraffic_runtime_20261123_110842/audit.json) · [Video kết quả](../../output/archive/VnTraffic_runtime_20261123_110842/jobs/vntraffic-original/annotated.mp4) · [Mã tái lập](../../work/measure_vntraffic_runtime.py) · [Nguồn VnTraffic](https://zenodo.org/records/18195750).

## Chọn video dài

Kho thực tế có hơn 600 giây nội dung. Riêng 200 clip FETV đã giải mã có tổng thời lượng danh nghĩa khoảng 1.471 giây nhưng gồm nhiều đoạn ngắn, nhiều nhóm camera và có cảnh tối; điều kiện sử dụng và quan hệ làn–hướng còn mở. Các tệp Zenodo bổ sung có đoạn trùng bản tổng hợp. Hai bản chạy Quang Trung dùng lại cùng 12 giây đầu vào. Vì vậy không cộng tất cả đầu ra, bản cắt và thời lượng giải mã khảo sát để tuyên bố đạt bài thử. [Kiểm kê đã giải mã](../../output/archive/Video_Audit_All_20261118/technical-report.json) · [Đối chiếu các đoạn trùng](EVENT_CANDIDATES_20261119.md).

FHWA công bố NGSIM Peachtree Street với hai cửa sổ quay 15 phút, tám camera, có cả video gốc và bản chồng mã phương tiện. Metadata của catalog ghi CC BY-SA 4.0. Một tệp gốc ban ngày từ một camera là ứng viên để tránh ghép lặp nhiều clip. Trong lần kiểm tra này API metadata của cổng giao thông và yêu cầu HEAD đến URL tải ZIP đều trả HTTP 403. Chưa có media từ nguồn này trên máy để xác nhận thời lượng giải mã, độ ổn định khung hình, độ rõ xe hoặc chạy tác vụ. Chưa tính thời lượng công bố vào kết quả H02. [Hồ sơ nguồn và điều kiện sử dụng](https://catalog.data.gov/dataset/next-generation-simulation-ngsim-program-peachtree-street-videos).

# Rà soát 5 video sinh viên bổ sung — 18/11/2026

Nguồn tệp: `data/video-youtube/`. Đã giữ nguyên tệp gốc, tính SHA256, giải mã và xem ảnh ghép sáu thời điểm mỗi video. Chưa xem đầy đủ mọi diễn biến để gán GT. Chưa xác minh quyền media hoặc source mapping; năm ID nhóm tạm không chứng minh năm nguồn độc lập.

Gói kết quả: `output/archive/Uploaded_Video_Review_20261118/` gồm `sources.csv`, `screening/technical-report.json`, `screening/review.csv` và năm ảnh ghép. Lệnh tái lập đã chạy: `.venv/Scripts/python.exe work/review_uploaded_videos.py`; script từ chối ghi đè gói đã tồn tại.

| Ảnh | Tên tệp rút gọn | Giải mã / khai báo; thời lượng danh nghĩa | Nhận xét và quyết định sơ bộ |
|---|---|---|---|
| `001.jpg` | `1795005248614_...mp4` | 1723/1723; 57,47 giây | Cảnh đường Việt Nam ban ngày, xe máy/ô tô khá rõ, góc gần mặt đường. Giữ ứng viên ảnh detector; cần xác minh camera ổn định, đèn đúng hướng và vạch dừng. Chưa gán sự kiện. |
| `002.jpg` | `2026-11-18 20-02-02.mp4` | 1632/1633; 54,40 giây theo số frame đọc được | **Ưu tiên rà soát tiếp:** cảnh giao lộ, có xe và tín hiệu xanh/đỏ ở các mẫu. Đầu tệp có OBS/desktop, phần sau có giao diện trình phát; phải xác định đoạn camera ổn định và phép crop theo đoạn nếu cần. Liên hệ đèn–hướng, cadence nguồn và quyền sử dụng chưa được xác minh. |
| `003.jpg` | `sysvideo-4k-8-megapixel--ip-camera-demo-traffic-car.mp4` | 1191/1194; 47,66 giây | Camera trên cao, có làn/mũi tên/dải phân cách, chủ yếu xe ô tô/buýt/tải. Giữ ứng viên khảo sát detector/hướng lưu thông; chưa thấy đủ đèn/vạch dừng hoặc sự kiện ở các mẫu. Tên “4k” không chứng minh độ phân giải thực hoặc chất lượng. |
| `004.jpg` | `...2kPLd9tCjpE...720p.mp4` | 653/653; 81,63 giây; 8 FPS khai báo | Xe ô tô/xe máy rõ, ban ngày, góc gần mặt đường. Ứng viên ảnh detector; chưa thấy đủ căn cứ vượt đỏ/ngược chiều. Không gọi là video Việt Nam khi chưa xác minh địa điểm. 8 FPS không tự loại video, cần kiểm tra tracking/cadence. |
| `005.jpg` | `...k-4mcQAixV4...1080p (1).mp4` | 749/749; 24,97 giây | Quay lại màn hình demo AI, đã có khung xe, vùng/vạch và giao diện của hệ thống khác. **Chỉ dùng tham khảo phương pháp**, không dùng làm video gốc train/test hay nhãn sự kiện của đồ án. Ưu tiên xin bản camera chưa overlay nếu có. |

## Kết quả kỹ thuật và giới hạn

- Cả năm tệp đọc được khung hình, có hash nguồn; ba tệp giải mã khớp số frame khai báo.
- Hai tệp lệch 1 và 3 frame được đánh dấu `needs_review`, chưa kết luận hỏng hoặc tự sửa metadata.
- Decoder không ghi nhận timestamp lùi/lặp dương hoặc sai lệch vượt ngưỡng frame/FPS trong lần chạy. Điều này chưa chứng minh CFR hoặc nguồn có chuyển động liên tục.
- Bản quay màn hình `002` có tỷ lệ cặp ảnh gần tĩnh khoảng 66,95%, chuỗi gần tĩnh dài nhất danh nghĩa khoảng 3,87 giây. Có cả desktop và xe dừng nên chỉ là cảnh báo để xem kỹ, **không kết luận feed snapshot**.
- Chưa có video được nhận vào train/val/test hoặc nhãn sự kiện đã xác minh. Phiếu review để trống cho lần xem toàn bộ và đối chiếu nguồn.

## Thông tin cần bổ sung

1. Nguồn của `2026-11-18 20-02-02.mp4` đã được sinh viên xác nhận bên dưới. Còn cần xác định đoạn thời gian tương ứng trên video YouTube và khả năng lấy bản camera không có giao diện màn hình.
2. Link gốc của `1795005248614_...mp4` và `sysvideo-...mp4`.
3. Hai URL suy từ tên tệp là `https://www.youtube.com/watch?v=2kPLd9tCjpE` và `https://www.youtube.com/watch?v=k-4mcQAixV4`; cần xác nhận đúng nguồn. Chưa độc lập kiểm tra kênh hoặc giấy phép.

Sau khi có nguồn: ưu tiên rà soát toàn bộ mẫu `002`, xác định đoạn ổn định và quan hệ đèn–hướng. Chỉ chuẩn hóa/crop có ghi phép biến đổi sau khi xác nhận; không dùng dự đoán AI sẵn trong video làm nhãn chuẩn.

## Cập nhật nguồn mẫu 002 từ sinh viên

- Sinh viên xác nhận tự quay màn hình laptop khi phát video YouTube: https://www.youtube.com/watch?v=4ZowYH_5ohE . Đây là **video phát lại**, không phải thu luồng camera trực tiếp.
- Đã đọc trang nguồn, tiêu đề: **CAMERA NGÃ TƯ QUANG TRUNG - NGUYỄN THỊ MINH KHAI chiều 11/01/2021 16h07-18h07**. Địa điểm/thời gian này là thông tin tiêu đề, chưa độc lập xác minh; không suy ra thành phố chỉ từ tên đường.
- Tên tệp `2026-11-18 20-02-02.mp4` không được dùng làm ngày ghi hình camera. Mốc 11/01/2021 16h07–18h07 là khoảng được tiêu đề nguồn mô tả, không phải thời lượng bản quay màn hình 54,40 giây.
- Đã cập nhật `sources.csv`. `screening/technical-report.json` và `screening/review.csv` là ảnh chụp trạng thái lần kiểm tra trước khi nhận link; tham khảo bản cập nhật này cho provenance hiện tại. Nhóm nguồn vẫn là tạm vì chưa xác định đầy đủ camera/phiên và mốc tương ứng của bản cắt.
- Quyền media, cadence, đèn–hướng và sự kiện vẫn cần rà soát. Xác định URL không tự phê duyệt video cho train/test.

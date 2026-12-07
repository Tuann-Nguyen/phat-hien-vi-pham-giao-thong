# Nhãn vượt đèn đỏ trên đoạn IIHS ngày 25 tháng 11 năm 2026

Đoạn ngày số 3 có xe con màu đỏ đi thẳng về phía cầu chui. Xe bạc ở làn bên cạnh tiến tới vạch rồi dừng. Hai đầu đèn nhìn về phía luồng xe này có bóng đỏ sáng trong các mốc trước và sau khi xe đỏ cắt vạch. Đã đối chiếu hướng đi và đèn trên hình ảnh, không dùng dự đoán của H02 để tạo nhãn.

## Thời điểm và vị trí

Xem liên tiếp các khung 35–41 ở độ phân giải gốc cho thấy điểm đáy giữa xe đỏ tiến qua đường trắng tại khoảng khung 38–40. Chọn khung 39 làm mốc đại diện, tương ứng 1,301 giây tính từ đầu đoạn ngày số 3. Điểm đáy giữa ước lượng (333,164) trên ảnh 640 × 360, tức (0,5203; 0,4556) sau chuẩn hóa.

Đường biên vạch được đọc thủ công gần các điểm (90,149) và (545,185) pixel. Hộp xe, điểm đáy và biên vạch trên ảnh nén đều có sai số. Giữ khoảng khung 38–40 trong hồ sơ nhãn thay vì diễn giải thời điểm đại diện như một phép đo chính xác tuyệt đối.

- [Chuỗi khung 35–41 phóng nguyên điểm ảnh](../../output/archive/IIHS_temporal_20261125/scene3-f35-41.jpg)
- [Vạch và xe trên lưới pixel](../../output/archive/IIHS_temporal_20261125/scene3-crossing-grid.jpg)
- [Hai đầu đèn tại khung 0, 20, 39, 50](../../output/archive/IIHS_temporal_20261125/scene3-signals.png)

## Bản trích đã duyệt trọn

Giữ riêng khung [20,51) của đoạn ngày số 3, gồm 31 khung ở 29,97 FPS. Đã xem toàn bộ 31 khung trên bảng ảnh và kiểm tra lại các khung quanh thời điểm cắt. Bản trích FFV1 đọc lại đủ 31 khung và có chuỗi điểm ảnh khớp với bản đoạn ngày số 3.

Nhãn red_light ở giây 0,634 của bản trích ứng với giây 1,301 của đoạn ngày số 3 và khoảng 12,579 giây của video tổng hợp. Ánh xạ chỉ số khung được giữ cùng mã băm để ghép đúng hệ thời gian khi chấm.

- [Video ngắn đã duyệt](../../output/archive/IIHS_temporal_20261125/scene3-red-car-window.avi)
- [Nhãn và ánh xạ thời gian](../../output/archive/IIHS_temporal_20261125/red-event-review.json)
- [Toàn bộ 31 khung](../../output/archive/IIHS_temporal_20261125/scene3-f20-50.jpg)
- [Mã tạo bản trích và kiểm tra điểm ảnh](../../work/label_iihs_red_event.py)

Hồ sơ do AI hỗ trợ rà soát, vị trí gán thủ công. reviewed_full_video=true áp dụng cho bản trích 31 khung. Toàn bộ video tổng hợp gồm các góc camera và điều kiện ánh sáng khác nhau, cần giữ từng cảnh tách biệt khi cấu hình. Tất cả bản trích từ video này giữ cùng nhóm nguồn IIHS-Redflex-compilation khi chia tập.

Đã có một nhãn đối chiếu ngắn cho vượt đỏ cùng một nhãn ngược chiều ở NJIT. Tập test cuối vẫn chưa khóa vì còn thiếu độ bao phủ, đoạn bình thường và quyết định dùng các nguồn đã qua xử lý. Chưa có F1 độc lập mới.

Nguồn IIHS, camera footage courtesy of Redflex Traffic Systems. [Trang công bố](https://mediaroom.iihs.org/b-roll?cat=81).

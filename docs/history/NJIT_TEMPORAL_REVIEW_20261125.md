# Duyệt thời gian của video NJIT ngày 25 tháng 11 năm 2026

Đã xem chuỗi ảnh camera 1 trong 4–8 giây và 13–17 giây, camera 2 trong 3–7 giây. Xe con màu xám ở cửa sổ đầu camera 1 đi từ gần camera về phía xa trên phần đường bên trái dải phân cách. Mũi tên hướng đường in trên video chỉ hướng hợp lệ về phía camera. Cửa sổ thứ hai có xe dạng thùng; chưa ghi nhãn car cho đối tượng này. Xe ở camera 2 nhỏ và bị các xe khác che trong một số mốc.

## Nhãn cho đoạn ngắn đầu tiên

Đã xem toàn bộ các khung 75–89 trên bảng ảnh gốc. Khung cảnh báo màu đỏ/xanh của tác giả bắt đầu xuất hiện tại khung 88 trong cửa sổ này. Trích riêng các khung [75,88), gồm 13 khung ở 15 FPS, thời lượng 0,867 giây, dùng FFV1. Đã đọc lại đủ 13 khung và đối chiếu hash toàn chuỗi điểm ảnh bằng với bản gốc. Chữ hướng đường và đồng hồ vốn có vẫn được giữ.

Điểm đáy giữa xe tại khung 77 được ước lượng bằng mắt khoảng (64,232) pixel. Tại khung 86, điểm khoảng (112,143). Khoảng cách thời gian là 9/15 = 0,6 giây. Quỹ đạo đi lên và sang phải trên phần đường có hướng hợp lệ đi xuống ảnh. Nhãn dùng mốc này để thể hiện chuyển động ngược đã duy trì đủ 0,6 giây từ mốc đầu quan sát trọn xe trong cửa sổ duyệt. Đây là điểm ảnh ước lượng thủ công, chưa phải vị trí tiếp xúc bánh xe đo đạc.

Nhãn có loại wrong_way, vị trí chuẩn hóa (0,3111; 0,5958), thời điểm 0,733 giây của bản trích. Theo ánh xạ original_frame = excerpt_frame + 75, thời điểm tương ứng trên tệp gốc là 5,733 giây. Công cụ đọc hồ sơ nhãn đã nhận đủ một sự kiện và một đoạn video.

- [Video trích giữ nguyên điểm ảnh](../../output/archive/NJIT_temporal_20261125/cam1-first-event-clean-window.avi)
- [Nhãn và metadata nguồn](../../output/archive/NJIT_temporal_20261125/first-event-review.json)
- [Toàn bộ 15 khung dùng đối chiếu biên cắt](../../output/archive/NJIT_temporal_20261125/cam1-f75-89.png)
- [Ảnh có lưới pixel để đọc điểm](../../output/archive/NJIT_temporal_20261125/cam1-anchors.jpg)
- [Mã tái lập và kiểm tra hash](../../work/label_njit_first_event.py)

## Phạm vi sử dụng

Dùng đoạn này kiểm tra cách lưu nhãn thời gian và vị trí, phục vụ so sánh định tính trên một chuyển động ngược rõ. Tệp gốc do NJIT công bố là bản demo đã qua xử lý. Lượt này chưa xác nhận lịch sử tạo media hoặc xem đủ tất cả khung của toàn bộ tệp 58 giây. Hồ sơ reviewed_full_video=true chỉ áp dụng cho bản trích 13 khung. Tập test chính vẫn chưa khóa, còn thiếu nhãn vượt đỏ và đoạn bình thường được duyệt.

Giữ bản trích và toàn bộ các bản cắt camera 1 trong cùng nhóm nguồn NJIT-NJDOT-wrong-way. Không dùng các khung của bản trích này để chọn ngưỡng nếu dành chúng cho phép chấm sau đó. [Nguồn nghiên cứu](https://web.njit.edu/~cliu/NJDOT/DEMOS.html).

Bộ kiểm thử chạy sau khi thêm mã trích đạt 252/252 trong 31,242 giây. [Nhật ký](../../work/logs/tests-20261125-njit-label.log).

# Đối chiếu nguồn Idiap Traffic Junction ngày 23/11/2026

J. Varadarajan và J.-M. Odobez công bố video nút giao cùng nhãn thời gian trong nghiên cứu *Topic Models for Scene Analysis and Abnormality Detection* (2009). Trang tác giả cho phép sử dụng cho nghiên cứu phi thương mại và yêu cầu trích dẫn. Bản tải về dài 356.934.064 byte. Mã SHA-256 của bản gốc và bản trích được ghi riêng để tái kiểm tra. [Trang tác giả](https://www.idiap.ch/~odobez/RESSOURCES/DataRelease-TrafficJunction.php) · [Thông tin bản trích](../../output/Idiap_source_20261123/provenance.json)

## Quan sát tại vạch dừng

Trong khoảng 02:52–03:32, tác giả gán nhãn A cho hành vi dừng quá vạch. Chuỗi ảnh cho thấy ô tô màu bạc dừng quá vạch trắng trước vùng kẻ dành cho người đi bộ. Các ảnh phóng to chưa cho phép xác định pha đèn điều khiển hướng của xe tại thời điểm xe cắt vạch. Cũng chưa có căn cứ xác định chiều lưu thông được phép cho bài toán đi ngược chiều. Giữ nhãn A theo nghĩa gốc và để trạng thái sự kiện H02 là **chưa xác định**. Loại khoảng này khỏi cả mẫu dương lẫn mẫu âm khi tính điểm sự kiện. [Nhãn gốc](https://www.idiap.ch/~odobez/RESSOURCES/TRAFFIC-JUNCTION-DATA/Annotations.txt) · [Chuỗi ảnh xe và vạch](../../output/Idiap_source_20261123/event-A.jpg) · [Đối chiếu vùng đèn](../../output/Idiap_source_20261123/signal-candidates.jpg)

## Rà soát bổ sung nhãn D (36:08–37:54)

Nhãn gốc D nghĩa là **ô tô đi vào khu vực dành cho người đi bộ**. Đã đối chiếu SHA-256 của video gốc, giải mã tuần tự 2.675 khung trong cửa sổ `[54200, 56875)` ở 25 FPS và xem 107 ảnh lấy mỗi giây. Ở 36:09–36:11, xe bạc đi vào khoảng lát cạnh công trình và dừng; 37:49–37:52 thấy xe rời khoảng này. Tại 37:00–37:08, các xe trên phần đường chính đi theo hai chiều; vị trí xe bạc nằm ngoài dòng xe đó. [Đầu cửa sổ](../../output/archive/Idiap_event_D_20261123/event-D-1.jpg) · [Xe trên đường chính](../../output/archive/Idiap_event_D_20261123/event-D-4.jpg) · [Cuối cửa sổ](../../output/archive/Idiap_event_D_20261123/event-D-7.jpg).

Giữ nguyên nghĩa nhãn D để minh họa ca ngoài phạm vi. Các ảnh không xác lập xe đi ngược chiều trên một làn có quy định rõ hoặc cắt vạch khi đèn tương ứng đỏ. Cửa sổ cũng chưa được duyệt toàn bộ để làm mẫu âm H02. Hai nhãn liên quan ô tô mà Idiap công bố (A và D) đều chưa dùng được làm nhãn sự kiện H02. [Audit khung và hash](../../output/archive/Idiap_event_D_20261123/audit.json) · [Mã tái lập](../../work/review_idiap_event_d.py).

## Phép thử vận hành

Dùng 600 giây đầu của cùng một camera cố định ban ngày, độ phân giải 360 × 288. Trong 15.000 khung liên tiếp ở 25 FPS, lấy mỗi khung thứ năm từ khung số 0. Bản trích có 3.000 khung ở 5 FPS, từ giây 0 đến 599,8. Đã đối chiếu mã băm toàn bộ chuỗi điểm ảnh giải mã với các khung được chọn từ bản gốc. [Ảnh mỗi phút](../../output/Idiap_source_20261123/source-minutes.jpg) · [Mã tạo bản trích và chạy phép đo](../../work/run_idiap_runtime.py)

Phép thử dùng trọng số YOLOv8n huấn luyện sẵn và ByteTrack trên CPU, bật hai lớp ô tô và xe máy. Hai luật vi phạm được tắt. Kết quả vận hành ở 5 FPS chỉ cung cấp một phần minh chứng PI 4.2. Đánh giá hai luật cần video có căn cứ về pha đèn hoặc chiều hợp lệ và nhãn sự kiện độc lập.

Tác vụ hoàn tất trong 381,962 giây, đạt 7,854 khung/giây tính cả ghi video và chuyển mã H.264 bằng FFmpeg dự phòng. Đã giải mã lại đủ 3.000 khung đầu ra và kiểm tra đủ 3.000 dòng nhật ký đúng thứ tự và thời gian. Có 2.906 lượt quan sát phương tiện trên 1.856 khung. Một xe có thể xuất hiện ở nhiều khung. Tổng RSS lớn nhất quan sát được của tiến trình và các tiến trình con là 460,8 MiB với chu kỳ lấy mẫu 0,25 giây. Phép đo có thể bỏ qua đỉnh ngắn hoặc tính lặp trang nhớ dùng chung. [Kết quả đo gốc](../../output/archive/Idiap_runtime_20261123_114243/audit.json) · [Video kết quả](../../output/archive/Idiap_runtime_20261123_114243/jobs/idiap-first-600s/annotated.mp4)

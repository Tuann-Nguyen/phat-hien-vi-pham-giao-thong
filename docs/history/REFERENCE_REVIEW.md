# Ghi chú tham khảo đồ án Bách khoa

## Nguồn và cách sử dụng

Tài liệu người dùng cung cấp: **Phát hiện phương tiện vi phạm giao thông sử dụng Deep Learning**, Bùi Thức Hậu (20192830) và Nguyễn Văn Như Cương (20192731), GVHD PGS.TS. Nguyễn Hữu Phát, Đại học Bách khoa Hà Nội, tháng 02/2024. Bản PDF trong Downloads có 79 trang, gồm trang bìa và lớp bao của Studocu. Danh tính và thời gian được ghi trên trang PDF 2.

Quy ước dưới đây dùng **số trang PDF tính từ 1**, kèm số trang in khi có, để tránh nhầm phần đầu tài liệu. Nội dung được diễn giải phục vụ đối chiếu kỹ thuật; không chép lời cảm ơn, kết quả, sơ đồ hoặc mã nguồn thành sản phẩm của dự án hiện tại. Quyền truy cập tài liệu không tự trao quyền phân phối lại dữ liệu hoặc mã của tác giả.

## Những phần hữu ích

| Vị trí đã đọc | Nội dung của tài liệu | Cách sử dụng trong dự án này |
|---|---|---|
| PDF 20, trang in 3 | Chuỗi phát hiện, theo dõi và nhiều khâu xử lý biển số | Tham khảo cách tách thành phần; chỉ giữ phát hiện/theo dõi cần cho đề cương |
| PDF 56–57, trang in 39–40 | YOLOv5 phát hiện phương tiện; DeepSORT liên kết đối tượng qua các khung hình | Giải thích lý do cần tracking; dự án hiện tại chọn tracker theo đề cương, không mặc nhiên dùng DeepSORT |
| PDF 58–59, trang in 41–42 | Xe có cùng ID chuyển từ vùng trước sang vùng sau khi đèn đỏ được xem là sự kiện; hình 3.4 và 3.5 minh họa | Tham khảo ý tưởng dùng lịch sử chuyển vùng thay vì xét một ảnh đơn lẻ; dự án phải cấu hình đèn đúng hướng, chiều cắt và trạng thái không xác định |
| PDF 66, trang in 49 | Điều kiện thử nghiệm giới hạn video ban ngày; do thiếu dữ liệu, video đầu vào được chọn ở pha đèn đỏ | Đây là giới hạn cần nhận biết: chưa chứng minh nhận diện pha đèn trong video đầy đủ hoặc xử lý các pha chuyển tiếp |
| PDF 69–70, trang in 52–53 | Có mô tả phần cứng và bảng thời lượng video/thời gian xử lý | Học cách công bố điều kiện đo và tách thời gian nguồn với thời gian tính toán; không lấy số đo đó làm tốc độ laptop hiện tại |
| PDF 76, trang in 59 | Tác giả nêu bỏ sót do mất ID và khó khăn khi có người điều phối giao thông | Bổ sung ca kiểm thử mất dấu, chống lặp và trạng thái cần người dùng xem lại |

Đã xem ảnh trang PDF 58, 59 và 66 để kiểm tra sơ đồ/vùng khảo sát và đối chiếu phần trích xuất văn bản. Các hình này phục vụ đọc nội bộ, không được đưa vào giao diện hay báo cáo như hình do sinh viên tự tạo.

## Những điểm không chuyển nguyên sang đề tài H02

**Phạm vi của hai đồ án khác nhau.** Tài liệu tham khảo dành nhiều khối lượng cho phát hiện biển số, căn chỉnh bốn góc, khôi phục ảnh và nhận dạng ký tự. Các khâu đó thể hiện rõ ở PDF 54–56 và 67–68. Đề cương hiện tại không yêu cầu các phần này; thêm chúng ngay sẽ làm tăng dữ liệu, mô hình và chi phí tính toán, trong khi hai loại sự kiện bắt buộc chưa được kiểm chứng.

**Đèn đỏ đã được giả định trong tập video không thay thế bộ đọc đèn thật.** Với dự án hiện tại, đèn phải gắn đúng hướng di chuyển. Nếu không nhìn rõ thì không suy luận chắc chắn từ màu bất kỳ trong ảnh. Cần thử xe qua trước pha đỏ, xe đứng sát vạch, đèn khác hướng và chuyển pha. Tham khảo ý tưởng vùng được phép; giới hạn thử nghiệm của tài liệu không được bỏ qua.

**Chưa thấy phần đi ngược chiều tương đương yêu cầu của đề cương trong các phần phương pháp và thực nghiệm đã đọc.** Dự án hiện tại phải tự xây dựng và đánh giá quy tắc hướng hợp lệ theo từng vùng, thời gian xác nhận, ngưỡng dịch chuyển và tình huống nhiễu.

**Các số liệu nhận dạng biển số không phải chỉ số phát hiện vi phạm.** Trong bảng thử nghiệm của tài liệu, kết quả còn gắn với chuỗi nhận dạng biển số. Không chuyển các tỷ lệ đó thành Precision/Recall/F1 sự kiện. Dự án hiện tại cần nhãn riêng ở cấp sự kiện và quy tắc đối sánh một-một.

**Phần cứng không tương đương.** PDF 69 nêu máy chủ có Xeon, RAM 48 GB và GTX 1080Ti. Dự án hiện tại dùng laptop văn phòng, dự kiến huấn luyện trên Colab, ưu tiên xử lý video ngoại tuyến. Phải đo lại trên môi trường thực tế, không cam kết tốc độ từ tài liệu này.

## Phần cần sinh viên tự tạo

1. Sơ đồ kiến trúc và luồng dữ liệu đúng mã đã triển khai.
2. Cấu hình camera và định nghĩa hai sự kiện phù hợp video thực tế.
3. Danh mục nguồn dữ liệu, quyền sử dụng, nhãn và manifest chia tập.
4. Nhật ký tinh chỉnh hai mô hình và bảng so sánh trên tập test độc lập.
5. Ảnh/clip minh chứng, phân tích tối thiểu 10 ca sai/khó và báo cáo kiểm thử.

Khi viết báo cáo, ghi tài liệu này ở danh mục tham khảo nếu dùng ý tưởng hoặc thảo luận kết quả của nó. Các giải thích thuật toán và API dùng trong mã cần đối chiếu tiếp với tài liệu gốc của thư viện/mô hình; một đồ án tham khảo không phải căn cứ duy nhất cho mọi khẳng định kỹ thuật.

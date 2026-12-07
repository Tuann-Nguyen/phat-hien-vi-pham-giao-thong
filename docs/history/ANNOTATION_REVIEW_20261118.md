# Rà soát ảnh gán nhãn Roboflow ngày 18/11/2026

Ảnh chụp giao diện đang hiển thị **11 annotation: 7 `car`, 4 `motobike`**, với đường viền polygon bám quanh xe. Đây là số nhãn hiện có trên giao diện, không phải tổng số xe đúng cần gán. Ở mức thu phóng khoảng 33%, chưa đủ căn cứ để ấn định tổng số đối tượng hoặc đánh giá chính xác từng khung. Ảnh chụp cũng không cho biết nhãn được tạo bằng AI hay thủ công; chưa kết luận cách bạn đã làm.

## Sửa ngay trên một ảnh này

1. **Đổi tên lớp `motobike` thành `motorcycle`.** Giữ đúng hai tên lớp `car` và `motorcycle`; áp dụng đổi tên cho các nhãn đang có, không tạo thêm một lớp gần giống rồi để cả hai cùng tồn tại.
2. **Ưu tiên khung chữ nhật bounding box cho các nhãn mới.** Bài toán hiện tại là phát hiện xe, chưa cần vẽ sát đường viền từng pixel. Mỗi xe một khung; ô tô khoanh sát phương tiện, xe máy khoanh thân xe, không cố ý mở rộng để ôm toàn bộ người lái. Xe bị che chỉ khoanh phần có thể xác định theo quy ước đã thống nhất, không đoán phần khuất.
3. **Chưa cần xóa các polygon đã vẽ để làm lại toàn bộ.** Giữ công sức hiện có. Sau khi nhận ZIP xuất, tôi sẽ kiểm tra định dạng và hình học; polygon hợp lệ có thể chuyển thành bounding box bao ngoài bằng tọa độ min/max. Bản chuyển vẫn cần rà soát trực quan, không tự chứng minh nhãn đúng.
4. **Bổ sung mọi xe thuộc hai lớp còn nhìn rõ trong ảnh**, kể cả xe không vi phạm. Nhóm xe máy giữa giao lộ, bên trái cột cầu, và nhóm xe đang chờ bên phải còn nhiều đối tượng cần xem lại và gán bổ sung. Phóng to rồi kiểm tra từng xe, không khoanh cả đoàn xe thành một nhãn.
5. **Không đổi xe tải hoặc xe buýt thành `car`.** Trong quy ước lô này, `car` dùng cho ô tô con/SUV/taxi; `motorcycle` dùng cho xe máy/xe tay ga. Đối tượng quá mờ hoặc không phân biệt được loại cần ghi lại để hỏi, không gán cho đủ số lượng.

Đây là nhãn xe để huấn luyện detector. Không thêm lớp `vuot_den_do`, `di_nguoc_chieu` hay `vi_pham` vào lô ảnh này; nhãn sự kiện cần diễn biến video và được xử lý riêng.

## Bước tiếp theo

**Chỉ hoàn thiện một ảnh trước.** Sau khi sửa tên lớp và bổ sung xe còn thiếu, gửi ảnh chụp đã phóng đủ lớn để thấy rõ khung, có thể chia thành vài vùng ảnh. Khi cần kiểm tra tệp, tôi sẽ yêu cầu ZIP có nhãn của ảnh đó; không gửi mã tải chứa API key.

Tôi sẽ kiểm tra lại tên lớp, đối tượng bị bỏ sót, khung bao, đối tượng trùng và quy ước xe bị che. **Sau khi một ảnh này được rà soát, mới tiếp tục bốn ảnh nữa để đủ lô năm ảnh đầu**, rồi kiểm tra trước khi gán hàng loạt.

Chưa tạo version có resize, crop, xoay, letterbox hoặc augmentation để nhập lần đầu. Đọc [quy ước gán nhãn](../LABELING_VIETNAM.md) và [quy trình nhập ZIP](ROBOFLOW_IMPORT.md) khi đến bước xuất. Kiểm tra một ảnh hoặc chuyển polygon sang box chưa có nghĩa dữ liệu đã đủ huấn luyện hay đồ án đã đạt chỉ số chất lượng.

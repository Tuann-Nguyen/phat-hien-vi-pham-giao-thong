# Khảo sát nguồn VNLP cho chức năng biển số bổ sung

Ngày 21/11/2026. VNLP có ảnh biển Việt Nam một dòng và hai dòng kèm chuỗi ký tự. Mẫu kiểm tra cho thấy có thể dùng nguồn này để thử cả định vị biển lẫn đọc ký tự. Theo hướng dẫn bên trong ZIP, phần lớn ảnh chụp tại một trung tâm đăng kiểm ở Việt Nam. Khả năng đọc biển trên góc cao, xa và có chuyển động trong video H02 cần được đo riêng. [Kho tác giả](https://github.com/fict-labs/VNLP)

## Kiểm tra trực tiếp

Đường tải trong README của tác giả dẫn tới một thư mục Drive công khai chứa `VNLP_detection.zip` (3.702.468.346 byte). Đã dùng HTTP Range đọc chỉ mục ZIP, hướng dẫn `detection/VNLP_readme` và một JPEG. Chỉ mục có 19.086 JPG trong `one_row`, 12.618 trong `two_rows` và 5.593 trong `two_rows_label_xe_may`. Tổng cộng có 37.297 mục JPG. Hai thư mục sau cộng lại đúng 18.211 ảnh hai dòng tác giả công bố. Chưa kiểm tra trùng ảnh hay trùng phương tiện trên toàn bộ gói. [Thư mục dữ liệu của tác giả](https://drive.google.com/drive/folders/19OnlE0gFXEMPyngxRZ980d4z0fGQ-C7T)

Mẫu là JPEG đầu tiên theo thứ tự chỉ mục trong thư mục `two_rows_label_xe_may`, kích thước 640 × 360. Tệp đạt kiểm tra CRC32 theo ZIP, SHA-256 là `0fa0c0dce683a21e17abafcda98c9fb5fe9db690ddc757ed86c18e2726dcf59e`. Tên ảnh chứa chuỗi ký tự chuẩn và bốn số tọa độ. Đọc trực quan vùng cắt được một chuỗi khớp nhãn sau khi bỏ dấu phân cách. Phép đối chiếu dùng mắt người, chưa đo độ chính xác OCR.

**Lưu ý khi chuyển đổi nhãn.** Hướng dẫn bên trong ZIP gọi bốn số cuối là tọa độ góc trái trên và chiều rộng, chiều cao. Với mẫu đã xem, bốn số là `382, 17, 523, 138`. Nếu coi 523 là chiều rộng thì cạnh phải ở x = 905, ngoài ảnh rộng 640 px. Nếu coi hai số cuối là tọa độ góc phải dưới thì vùng cắt 141 × 121 px bao đúng biển hai dòng. Trước khi chuyển sang YOLO, cần kiểm tra thêm mẫu ở cả ba thư mục, nhất là những ảnh mà cả hai cách giải thích đều cho hộp nằm trong ảnh. Chỉ áp dụng quy ước đã xác minh cho từng nhóm.

## Điều kiện dùng và quyết định

Trang nguồn cho phép tải và yêu cầu trích dẫn Trinh, Pham và Hoang (MAPR 2022), cùng Pham (*The Visual Computer*, 2023). README công khai và hướng dẫn trong ZIP đã đọc chưa nêu giấy phép tái phân phối cụ thể. Giữ trạng thái quyền phân phối là chưa xác minh. [Hướng dẫn trích dẫn](https://github.com/fict-labs/VNLP#4-citations)

VNLP là nguồn ứng viên cho phần nghiên cứu biển số bổ sung. Mẫu trực quan vừa kiểm tra phục vụ xác minh cấu trúc dữ liệu. Đánh giá trên H02 cần đo riêng tỷ lệ xe có thấy biển, khả năng định vị biển và tỷ lệ đọc đúng toàn chuỗi, đồng thời giữ liên kết với đúng xe của cảnh báo. Chưa huấn luyện, chưa đưa dữ liệu vào tập train/test chính thức.

# Rà soát nguồn camera và tính liên tục của video

Ngày kiểm tra: **18/11/2026**. Vai trò senior dev, phục vụ PI 1.1, 1.2 và 1.3 theo đề cương H02. Không thay đổi phạm vi camera cố định, ban ngày, ô tô con/xe máy và hai sự kiện nghi vượt đèn đỏ/nghi đi ngược chiều. Chưa sửa ứng dụng, mô hình hoặc đề cương trong lượt rà soát này.

## Kết luận chọn dữ liệu

Ba cổng camera Việt Nam là **nguồn ứng viên cần kiểm tra trực tiếp từng camera**, chưa phải ba bộ video liên tục sẵn dùng. Chưa thu được mẫu video mới đã xác minh từ ba cổng trong lượt kiểm tra này. Không tính URL, ảnh thumbnail, trang giới thiệu hoặc màn hình lỗi thành dữ liệu đã thu thập. Chưa có cơ sở xác nhận vạch, tín hiệu đúng hướng và FPS thực cho một clip mới từ các cổng này.

Ảnh camera cập nhật định kỳ có thể dùng cho một phần nhãn phương tiện sau khi kiểm tra quyền dùng và chất lượng ảnh. Chúng không tự đủ để dựng nhãn cắt vạch hoặc quỹ đạo ngược chiều. Quay màn hình ở 30 FPS không tạo thêm diễn biến nếu camera chỉ cấp ảnh mới sau nhiều giây.

## 1 Cổng thông tin giao thông TP HCM

Nguồn chính thức: [trang chủ](https://giaothong.hochiminhcity.gov.vn/) và [bản đồ camera](https://giaothong.hochiminhcity.gov.vn/Map.aspx).

- Công cụ đọc web nhận được trang chủ có mục Camera giao thông và liên kết bản đồ. Bản đồ phụ thuộc JavaScript; nội dung văn bản mà công cụ nhận được không cung cấp video có thể đánh giá.
- Thử HTTP trực tiếp bản đồ từ môi trường khảo sát bị read timeout. Đây là kết quả của đường truy cập/môi trường kiểm tra, **không chứng minh toàn bộ website luôn ngừng hoạt động**.
- Root đã kiểm tra giao diện trực tiếp khoảng **17:07 giờ Việt Nam ngày 18/11/2026**: ba mục Cầu vượt An Sương 3, Nguyễn Công Trứ – Calmette 1 và Phan Đăng Lưu – Phan Xích Long hiển thị `IMAGE NOT AVAILABLE`; ảnh có naturalWidth bằng 0. URL ảnh dùng CameraHandler.ashx trên cổng 8007, tham số cache-busting đổi sau khoảng 15,015 giây giữa hai lần quan sát. Điều này xác nhận hành vi yêu cầu ảnh ở giao diện trong phiên kiểm tra; không chứng minh đã nhận ảnh mới hoặc có luồng video liên tục.
- Chưa đo được FPS, độ trễ so với thời gian thực hoặc hình học vạch/đèn vì chưa có khung camera giải mã được. Chưa xác nhận điều kiện tải/lưu/tái phân phối media từ cổng.

**Quyết định:** giữ làm ứng viên ảnh Việt Nam. Chỉ chọn làm video sự kiện sau khi xem được mẫu có chuyển động liên tục, xác minh nút xem trực tiếp nếu có và kiểm tra điều kiện dùng. Không dựng MP4 từ ảnh lỗi hoặc hứa chắc lấy được clip hai vi phạm từ các vị trí tên nêu trên.

## 2 Camera 0511 Đà Nẵng

Nguồn đã đọc: [camera.0511.vn/camera.html](https://camera.0511.vn/camera.html).

- Trang trả HTTP 200 khi thử trực tiếp và tự mô tả là website demo/chạy thử nghiệm. HTML đã lưu tại `data/source_reviews/cameras/danang.html`.
- Phần Camera hiện có tám iframe YouTube, không phải bằng chứng tám feed CCTV trực tiếp được cung cấp. YouTube oEmbed của iframe đầu `G_G8A6JU_LI` trả tiêu đề **Camera PTZ Trang Phục biểu diễn Phương Trần Đà Nẵng**, tác giả hiển thị Phát Triển Đà Nẵng. Metadata này không mô tả camera giao lộ; chưa xem nội dung video hoặc xác minh đây là live stream. Iframe cuối được thử trả HTTP 200 nhưng không có title/author trong dữ liệu nhận được. Bằng chứng metadata tại `data/source_reviews/cameras/danang-oembed.json`; không tải video.
- Không thấy trên nội dung đã đọc một clip camera Tây Cầu Rồng có thể tải và đánh giá rõ đèn/vạch. Vì vậy chưa xác nhận phát biểu rằng nguồn hiện cung cấp được cảnh ngã tư hỗn hợp phù hợp đồ án.
- Điều khoản tại chính trang có nội dung giới hạn chỉnh sửa/phân phối/tái sử dụng. Không xem đây là giấy phép mở cho phép tự động lấy media rồi đưa lên project dữ liệu công khai.

**Quyết định:** chưa ưu tiên. Cần nguồn vận hành chính thức hoặc một camera hoạt động thực sự kèm điều kiện dùng rõ; không bắt đầu thu hàng loạt từ trang demo này. Không tải mẫu media mới.

## 3 Camera Hà Nội trên iHanoi

Link Huviron người dùng cung cấp là bài hướng dẫn của nhà cung cấp camera, không phải kho media hoặc tài liệu cấp quyền của thành phố. Nguồn chính thức phù hợp hơn là [hướng dẫn của Trung tâm Phục vụ hành chính công Hà Nội](https://ttpvhcc.hanoi.gov.vn/video/bi-quyet-di-chuyen-thong-minh-voi-camera-giao-thong-tren-ihanoi-2850250627195842357.htm), đăng 28/06/2025.

Nguồn chính thức xác nhận đường vào tính năng Giao thông → Camera giao thông và yêu cầu đăng nhập bằng VNeID hoặc tài khoản số điện thoại. Chưa đăng nhập, chưa truy cập một feed camera cụ thể và chưa tải ảnh/video. Không suy ra FPS, quyền trích xuất hoặc độ rõ đèn/vạch từ mô tả “trực tiếp”. Nguồn này vẫn cần người dùng tự mở ứng dụng để kiểm tra mẫu nếu lựa chọn; không gửi mật khẩu hoặc mã OTP cho agent.

**Quyết định:** ứng viên Việt Nam cần quan sát mẫu trong ứng dụng. Chưa xác định đủ dữ liệu cho sự kiện vượt đèn đỏ hoặc ngược chiều. Không tự động hóa xác thực hoặc truy cập camera không công khai.

## 4 AI City Challenge và NVIDIA TAR

[Trang truy cập AI City chính thức](https://www.aicitychallenge.org/ai-city-challenge-dataset-access/) hiện phân biệt track theo năm: ví dụ 2024 Track 3 là hành động lái xe tự nhiên, 2025 Track 3 là warehouse, còn 2024/2025 Track 4 là phát hiện đối tượng mắt cá. Không gộp nhãn “Track 3 và 4” thành một benchmark có sẵn đúng hai vi phạm. Cần đọc đặc tả từng năm, nguồn và định dạng nhãn trước khi chọn.

[NVIDIA PhysicalAI Traffic Anomaly Reasoning](https://huggingface.co/datasets/nvidia/PhysicalAI-Traffic-Anomaly-Reasoning) phục vụ QA/suy luận VLM, không phải gói nhãn detector hai lớp dùng trực tiếp. Card công bố training pseudo-labels, video phải lấy từ nguồn khác và giữ giấy phép riêng; tải toàn bộ nguồn được ước tính khoảng 150 GB. Giấy phép CC BY 4.0 của nhãn không cấp thêm quyền video gốc. Không tải gói lớn và không chọn làm nguồn chính cho pipeline nhẹ của H02.

## Cổng kiểm tra trước khi chấp nhận một clip

Các mục sau là khuyến nghị kỹ thuật để sàng lọc, không phải yêu cầu mới thay đề cương:

1. Mở được tệp video thật; ghi camera/phiên, ngày thu, URL, quyền dùng, thời lượng và checksum. Xác minh chuỗi khung thay đổi đều, không phải nhiều khung trùng của ảnh cập nhật chậm.
2. Camera và góc nhìn ổn định, cảnh ban ngày, xe đủ rõ khi đến vùng cần xét. Ưu tiên 720p/1080p nếu đọc rõ hơn, nhưng độ phân giải danh nghĩa không tự bảo đảm chất lượng xe hoặc tín hiệu.
3. Vượt đèn đỏ: thấy cùng lúc vạch dừng, xe qua vạch và **đèn điều khiển đúng hướng xe**. Chưa rõ hướng đèn thì không gán positive; clip có đèn đỏ ở hướng giao cắt không đủ căn cứ.
4. Ngược chiều: có bối cảnh/biển báo hoặc căn cứ xác định hướng hợp lệ của vùng; xe được quan sát liên tục đủ lâu trước/sau chuyển động. Chỉ nhìn vector khác đám đông chưa tự xác nhận hướng cấm.
5. Có cảnh bình thường, pha xanh/đỏ và các ca khó để đánh giá false positive. Các clip cùng camera/phiên hoặc bản cắt của cùng nguồn phải cùng nhóm split.
6. Quan sát ngắn 30–60 giây trước để kiểm tra cadence và khả năng đọc hình rồi mới quyết định thu dài. Đừng thu hàng giờ trước khi biết có thấy đèn/vạch hay không. Không dàn dựng hành vi vi phạm trên đường.

## Giới hạn của lượt khảo sát

Senior dev không có browser khả dụng trong phiên child (`cua.listBrowsers()` trả danh sách rỗng); phần quan sát giao diện HCM nêu rõ là do root cung cấp. Các kiểm tra còn lại dùng trang nguồn/HTML công khai, không bypass đăng nhập hoặc truy cập luồng nội bộ. Chưa có video mới được chấp nhận, chưa đo độ trễ/FPS thực tế và chưa có nhãn sự kiện mới từ ba cổng camera.

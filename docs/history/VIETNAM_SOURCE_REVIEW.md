# Rà soát nguồn Việt Nam độc lập VnTraffic

Ngày kiểm tra: **18/11/2026**. Chỉ khảo sát trang tác giả, nhóm nghiên cứu và nhà xuất bản; chưa tải gói dữ liệu mới. Chưa xác nhận được một clip nhỏ có quyền sử dụng rõ, camera cố định và đồng thời đủ đèn/vạch/nhãn sự kiện để dùng ngay cho đánh giá hai loại vi phạm.

## 1. UIT-VinaDeveS22 — ứng viên ảnh detector

Nguồn gốc: [UIT-Together](https://uit-together.github.io/datasets/) dẫn đến [GitHub được nhóm chỉ định](https://github.com/nguyenvd-uit/uit-together-dataset/blob/main/UIT-VinaDeveS22.md). Link GitHub này trả **404** khi kiểm tra; chưa tìm được liên kết tải video gốc nhỏ đang hoạt động từ trang tác giả.

[Bài gốc của Truc Trinh và Khang Nguyen](https://ctujs.ctu.edu.vn/index.php/ctujs/article/download/461/612), mục 3, trang PDF 5, mô tả **1.364 ảnh CCTV từ 6 video Việt Nam**, có `car` và `motorcycle` trong bảy lớp. Bài nêu train/validation lấy khác khung hình từ cùng video, còn test lấy cảnh/video khác. Vì đề cương hiện tại yêu cầu tách cả ba tập theo nguồn, không nhập nguyên split gốc mà coi đã đạt điều kiện.

**Quyền sử dụng:** [trang bài báo](https://ctujs.ctu.edu.vn/index.php/ctujs/article/view/461) ghi CC BY-NC 4.0 cho **bài báo**. Chưa xác nhận giấy phép riêng bao phủ ảnh/video và quyền tải lại lên Roboflow. Không suy ra quyền media từ giấy phép bài báo.

**Kết luận:** ưu tiên xin/xác minh ảnh gốc, nguồn camera và quyền dùng cho detector. Chưa có bằng chứng để dùng làm ground truth vượt đèn đỏ/ngược chiều. Cần kiểm tra hình ảnh và nguồn độc lập với VnTraffic trước khi chọn val/test; địa chỉ repository khác không tự chứng minh nội dung không trùng.

## 2. VN2V-Weather — ứng viên camera đường bộ, đang yêu cầu đăng nhập

[Dataset card do nhóm Vehicle Research công bố](https://huggingface.co/datasets/vehicle-research/multi-weather_traffic_data) mô tả dữ liệu TP.HCM tháng 5/2026, hai góc camera trên cầu đi bộ nhìn xe đến/đi. Có phiên `morning_norain`, khung bao và ID xe; công bố CC BY-NC 4.0 cho nghiên cứu phi thương mại. Trang yêu cầu người dùng đăng nhập và chấp nhận chia sẻ thông tin tài khoản để truy cập. Tổng gói hiện hiển thị **27,3 GB**; không tải toàn bộ.

**Chưa biết:** có tệp video nhỏ tải riêng hay chỉ chuỗi ảnh; đèn/vạch có nhìn rõ không; có sự kiện mục tiêu không; cảnh có trùng với nguồn khác không. Chưa xem mẫu media nên chưa xác nhận camera thực sự ổn định.

**Cách dùng phù hợp nếu được cấp quyền:** lấy mẫu nhỏ phiên sáng không mưa, kiểm tra `car`/`motorbike`, chuẩn hóa tên lớp và rà soát nhãn. Hai camera cùng quan sát một cửa sổ giao thông phải được giữ cùng nhóm nguồn, không chia một góc vào train và góc kia vào test. Đây là suy luận thiết kế split cho dự án, không phải split đã được kiểm chứng của dataset.

**Kết luận:** nguồn độc lập ứng viên để đa dạng detector; chưa phải dữ liệu có nhãn hai loại vi phạm. Nếu cần truy cập, người dùng tự xem điều kiện và đăng nhập; không gửi mật khẩu/token và không tự động chấp nhận điều khoản thay người dùng.

## Những nguồn đã loại khỏi lựa chọn tải ngay

- **[UIT-ADrone](https://uit-together.github.io/datasets/UIT-ADrone/):** trang tác giả mô tả 51 video drone TP.HCM, có chuyển động camera lớn và nhóm bất thường bao gồm ngược chiều. [Thư mục Drive do tác giả dẫn](https://drive.google.com/drive/folders/1ygWcuOZ7kEwS-rC35gWv6f6qeNx0BHyg?usp=share_link) mở được trang nhưng công cụ đọc không liệt kê tệp. Chưa xác minh giấy phép media hoặc clip nhỏ; góc drone có chuyển động không mặc nhiên đáp ứng camera cố định. Chưa lấy dữ liệu.
- **[Dữ liệu CCTV Đà Nẵng trong bài CMC 2026](https://www.techscience.com/cmc/v88n1/67301/html):** bài công bố ảnh xe và trạng thái đèn; mục Availability yêu cầu liên hệ tác giả để dùng nghiên cứu phi thương mại theo truy cập kiểm soát. Không có gói video nhỏ công khai được xác nhận. Ảnh trạng thái đèn vẫn chưa cung cấp sự kiện/quỹ đạo theo thời gian.
- Camera cổng giao thông hoặc video phát sóng có thể xem công khai **không tự cấp quyền tái phân phối**, đưa lên project Roboflow công khai hoặc công bố lại trong gói đồ án. Chưa chọn nguồn loại này làm lô mới.

## Quyết định tiếp theo

1. Tiếp tục hoàn thiện một ảnh VnTraffic đang gán để thống nhất quy ước, không chờ nguồn mới rồi bỏ dở nhãn hiện có.
2. Với UIT-VinaDeveS22, cần link tải từ tác giả hoặc xác nhận điều kiện dùng; chưa sử dụng bản tải lại không rõ nguồn làm cơ sở quyền phân phối.
3. Với VN2V-Weather, chỉ lấy mẫu nhỏ sau khi người dùng tự chấp nhận điều kiện nếu chọn nguồn này. Không cần tải 27,3 GB để kiểm tra sự phù hợp.
4. Trước khi nhận một nguồn vào val/test, lưu URL/phiên bản/quyền sử dụng, cảnh và phiên ghi hình; kiểm tra trùng hình/nguồn với train. Nếu chỉ có ảnh độc lập thì dùng đánh giá **detector**, không dùng để tính Precision/Recall/F1 **sự kiện**.
5. Muốn đánh giá sự kiện vẫn cần clip diễn biến liên tục, nhãn người quan sát độc lập, thời điểm video nguồn và quy tắc vùng/đèn tương ứng. Không khẳng định có vi phạm từ tên dataset hoặc từ việc thấy nhiều xe máy.

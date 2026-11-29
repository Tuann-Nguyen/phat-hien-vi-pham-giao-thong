# Rà soát dữ liệu Việt Nam cho đề cương H02

Ngày kiểm tra: 18/11/2026. Vai trò senior data. Phạm vi giữ theo đề cương: video ghi sẵn, camera cố định, ban ngày, ô tô con và xe máy; hai sự kiện nghi đi ngược chiều và nghi vượt đèn đỏ. Chưa sửa ứng dụng, mô hình hay đề cương trong lượt này.

## Kết luận lựa chọn

| Nguồn | Bằng chứng truy cập hiện tại | Quyết định cho dự án |
|---|---|---|
| LeNguyenGiaBao vehicle_detection | Có kho mã công khai và mẫu nhỏ tải được; chưa tìm được gói 2.586 ảnh/nhãn đầy đủ hoặc giấy phép media | Giữ mẫu để khảo sát chất lượng xe ban ngày; chưa nhận làm tập train/test chính |
| UIT VinaDeveS22 | Bài gốc và trang nhóm nghiên cứu đọc được; link dữ liệu chính thức trả 404 | Dùng làm tham khảo về thiết kế dữ liệu; chờ link và điều kiện media, chưa tính là đã thu thập |
| nhthau CCTV giao thông Đà Nẵng | Metadata công khai: private false, gated auto, license other; liệt kê 960 MP4 | Nguồn đáng xem mẫu sau khi người dùng được cấp quyền; chưa có media để đánh giá độ rõ |

Đã có một mẫu Việt Nam mới để xem, nhưng chưa có video mới nào được phê duyệt là đủ căn cứ cho cả hai loại sự kiện. Số lượng ảnh detector hoặc số tệp MP4 không chứng minh đã có dữ liệu vi phạm chất lượng.

## LeNguyenGiaBao vehicle_detection

[Kho tác giả](https://github.com/LeNguyenGiaBao/vehicle_detection) công bố 2.586 ảnh, 16.753 đối tượng, bốn lớp motorcycle/car/bus/truck, ảnh 800 × 450. Đây là **số liệu tác giả nêu**, chưa phải số ảnh đã tải về dự án. Danh sách root không cho thấy gói đầy đủ hoặc một tệp LICENSE. GitHub API trả 403 do giới hạn truy cập trong lượt kiểm tra; không suy ra kho bị đóng.

Điểm quan trọng cho tracking: README nói dữ liệu live cập nhật khoảng 15 giây. [get_data.py](https://raw.githubusercontent.com/LeNguyenGiaBao/vehicle_detection/master/get_data.py) thu ảnh theo chu kỳ; [utils.py](https://raw.githubusercontent.com/LeNguyenGiaBao/vehicle_detection/master/utils/utils.py) lấy ImageHandler. Không thể biến các snapshot cách nhau 15 giây thành bằng chứng video liên tục bằng cách ghép thành MP4 hoặc đặt FPS cao. Kho có danh sách tám tên/ID camera trong [cameras.py](https://raw.githubusercontent.com/LeNguyenGiaBao/vehicle_detection/master/cameras.py); chưa có ánh xạ nguồn cho từng ảnh của bộ công bố.

### Mẫu thực sự đã tải và xem

Lưu tại `data/raw/lenguyengiabao_vehicle_detection_review/`, chỉ dùng xem xét cục bộ:

- [cam_10_6s.mp4 trên nguồn](https://raw.githubusercontent.com/LeNguyenGiaBao/vehicle_detection/master/data/cam_10_6s.mp4): 2.366.356 byte; SHA256 `7bfe28eaa37a81976a9499ff060458034a09d6ffac1711fe62ac723e68e77cff`.
- Đọc metadata thực tế: 1280 × 720, 10 FPS, 54 khung hình, 5,4 giây danh nghĩa. Đây là thời lượng suy ra khung/FPS, chưa xác minh timestamp gốc hoặc toàn bộ lịch sử tạo clip.
- Xem bốn khung ở khoảng 0; 1,35; 2,70; 4,05 giây: ngã tư ban ngày, góc camera trông ổn định, nhiều xe máy và ô tô có kích thước khá rõ; chuyển động xe liên tục giữa các mẫu. Ảnh kiểm tra: `sample-contact.png` trong cùng thư mục. Chưa xác nhận đèn điều khiển đúng hướng; không kết luận có xe vi phạm. Chỉ bốn ảnh mẫu không bảo đảm toàn bộ clip ổn định hoặc nhãn đúng.
- `152.jpg`: một ảnh mẫu, không phải bộ 2.586 ảnh. SHA256 `a06e4c1fa80f2359036d6aad80666c2084879ae8a826a359a3cc4441884ebd6b`.
- Tệp `_final.csv` tải được có các dòng timestamp, ID camera và bốn giá trị đếm. Chưa thấy khung bao hay nhãn sự kiện trong tệp này; không nhập nó như ground truth YOLO hoặc vi phạm.

`cam_10` chưa được ánh xạ chắc chắn sang tên/ID camera nguồn. Chưa tìm được giấy phép áp dụng cho media, nhãn và quyền đưa ảnh lên Roboflow. Vì vậy chưa tạo batch nhãn mới từ mẫu này và chưa gán split train/val/test. `source.json` ghi các giới hạn; không công bố lại media trong gói dữ liệu.

**Có thể dùng khi điều kiện được xác minh:** bổ sung ảnh xe Việt Nam cho detector; lấy một số ảnh rõ để sinh viên tự gán. **Chưa phù hợp để chọn ngay:** test vượt đèn đỏ vì chưa thấy đúng tín hiệu/vạch/hướng; test ngược chiều vì chưa xác minh hướng cho phép và nhãn sự kiện. Hai lớp cần giữ theo đề cương là car/motorcycle; bus/truck không đổi thành car.

## UIT VinaDeveS22

[Trang nhóm UIT Together](https://uit-together.github.io/datasets/) mô tả sáu nguồn video, có ngã tư/đường một và hai chiều, nhiều điều kiện sáng/thời tiết. [Link dữ liệu do trang nhóm dẫn](https://github.com/nguyenvd-uit/uit-together-dataset/blob/main/UIT-VinaDeveS22.md) trả 404 ngày kiểm tra.

[Bài gốc DOI 10.22144/ctu.jen.2022.042](https://ctujs.ctu.edu.vn/index.php/ctujs/article/download/461/612/3091), trang PDF 5, xác nhận 1.364 ảnh và bảy lớp; train 653, val 173, test 538. Train/val lấy các khung khác nhau từ cùng video, test khác video/cảnh. Vì đề cương yêu cầu tách theo nguồn, không sử dụng nguyên split đó mà nhận đã tránh rò rỉ nguồn.

Giấy phép bài báo không tự xác nhận quyền media dataset. Chưa tải ảnh/nhãn/video từ bộ này trong lượt khảo sát. Đây là bộ **ảnh detector**, không có bằng chứng từ các trang đã đọc về nhãn thời điểm vượt đèn đỏ hoặc ngược chiều. Cần link tác giả hoạt động, quyền media và mã camera/phiên trước khi nhận làm dữ liệu dự án. Không hứa đủ clip sự kiện chỉ từ mô tả sáu video gốc.

## CCTV giao thông Đà Nẵng của nhthau

Thông tin người dùng gửi nói private cần được cập nhật theo bằng chứng hiện tại. [API metadata công khai](https://huggingface.co/api/datasets/nhthau/CCTV-giao-thong-da-nang) trả HTTP 200, ghi:

- `private: false`, `gated: auto`, `disabled: false`;
- `license: other`, tag `area-violation-detection`;
- revision `c93bf74715ea87411f83bc09852a9c162692184b`, lastModified `2026-09-23T02:21:48.000Z`;
- danh sách 962 tệp, trong đó 960 đường dẫn MP4. Danh sách tên chứa các tiền tố video và các nhóm `interrupted_2026-09-17`, `recovered_from_start`; không nhận các tiền tố này là camera độc lập khi chưa đọc mapping.

Đọc README trực tiếp trả HTTP 401 với yêu cầu truy cập; **không tải MP4, không đăng nhập, không chấp thuận điều kiện thay người dùng**. Metadata lưu `data/raw/nhthau_cctv_danang_review/public_metadata.json`. Public metadata không đồng nghĩa media mở tự do. `gated auto` cũng không đồng nghĩa private hay bị khóa vĩnh viễn.

Chưa xem được mẫu nên chưa biết video có đủ đèn đúng hướng, vạch, độ nét xe, ban ngày, chuyển động camera hay các sự kiện đúng phạm vi. Tên area violation có thể chỉ bài toán vùng cấm, không tự suy ra nhãn red_light/wrong_way. Nếu người dùng chọn nguồn này, cần tự xem điều kiện cấp quyền rồi cung cấp mẫu nhỏ đã được phép dùng và thông tin giấy phép. Không cần gửi token hoặc tải 960 clip để quyết định chất lượng.

## Cách chốt dữ liệu trước mô hình

1. Giữ nguồn VnTraffic hiện có cho 30 ảnh tự gán ban đầu, nằm trong yêu cầu 10–100 ảnh của GVHD. Hoàn thiện một ảnh để thống nhất cách khoanh trước khi làm tiếp. Nhãn sinh viên và nhãn tác giả tách rõ; không tính nhãn AI/tác giả là tự gán thủ công.
2. Chọn **video liên tục** đủ rõ, giữ timestamp gốc/chuẩn hóa có ghi chép. Không ghép snapshot cập nhật chậm thành video để chấm vi phạm.
3. Với vượt đèn đỏ phải nhìn thấy tín hiệu đúng hướng, vạch dừng và thời điểm xe cắt vạch; với ngược chiều phải xác minh hướng được phép theo vùng và diễn biến đủ dài. Chưa rõ thì không đưa vào test dương tính.
4. Lập nhóm camera/phiên gốc trước chia tập. Clip cắt, phục hồi, reupload hoặc cùng khung của một nguồn không tách sang các tập khác nhau. Không dùng 5,4 giây mẫu mới làm bằng chứng đã có bộ test độc lập.
5. Chỉ bắt đầu fine tune khi có nhãn/split và điều kiện sử dụng đã rà soát. Không thay CLO/PI, cấu trúc báo cáo hoặc phạm vi hai sự kiện để khớp dữ liệu dễ tải.

Không có thí nghiệm huấn luyện, số đo mAP/F1 hoặc ứng dụng mới được thực hiện trong lượt rà soát này. Mẫu mới chưa được cộng vào thống kê đã phê duyệt của báo cáo tuần 1 cũ; nếu dùng trong báo cáo sau cần kiểm kê phiên bản mới và nêu rõ trạng thái review.

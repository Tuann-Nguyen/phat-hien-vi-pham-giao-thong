# Video mới để chuẩn bị kiểm thử H02

Đã tải media thật từ hai nguồn nghiên cứu, giải mã đầy đủ và xem các khung mẫu. Giữ các tệp này ở nhóm ứng viên, trước khi chạy mô hình hoặc điều chỉnh ngưỡng trên chúng. Khi lập nhãn chuẩn cần xem từng diễn biến và ghi mốc giây cùng vị trí xe theo quy ước H02.

| Video mở trực tiếp | Nội dung đã thấy | Phần cần đối chiếu |
|---|---|---|
| [NJIT camera 1](../../data/raw/njit-wrong-way/wrong_way_cam1.mp4) | Đường chia hai chiều bằng dải phân cách, ban ngày, 58,27 giây, 874 khung ở 15 FPS. Có chữ hướng đường và vùng cảnh báo tác giả. | Tác giả ghi các cửa sổ 5–7 và 14–16 giây. Cần xác định loại xe và chuyển động trong từng cửa sổ. |
| [NJIT camera 2](../../data/raw/njit-wrong-way/wrong_way_cam2.mp4) | Camera cố định nhìn đường cong chia hai chiều, ban ngày, 58,67 giây, 880 khung ở 15 FPS. Có lớp kết quả cảnh báo. | Tác giả ghi cửa sổ 4–5 giây. Xe nhỏ ở xa, cần kiểm tra hướng và khả năng đọc điểm đáy hộp. |
| [IIHS đoạn ngày 1](../../output/IIHS_review_20261124/daylight-scene-1.mp4) | Giao lộ có vạch sang đường và xe cắt ngang, 109 khung, khoảng 3,64 giây. | Đèn điều khiển hướng xe, thời điểm xe vào vùng và phần quỹ đạo có trong đoạn. |
| [IIHS đoạn ngày 2](../../output/IIHS_review_20261124/daylight-scene-2.mp4) | Camera nhìn dọc làn xe đang chờ, đầu đèn ở phía trên bên phải, 101 khung, khoảng 3,37 giây. | Xác định xe mục tiêu, đèn đúng hướng, vạch dừng và thời điểm cắt. |
| [IIHS đoạn ngày 3](../../output/IIHS_review_20261124/daylight-scene-3.mp4) | Giao lộ gần cầu chui, tín hiệu và xe cùng xuất hiện, 152 khung, khoảng 5,07 giây. | Phân biệt xe cắt khi đỏ với xe đã vào giao lộ trước đó, cùng các chuyển động rẽ. |

## Hồ sơ nguồn

NJIT công bố các clip trong mục Wrong-Way Vehicle Detection và bảng thời gian kết quả. Bảng này là đầu ra nghiên cứu của tác giả. Nhãn sự kiện của H02 cần được đối chiếu lại trên hình ảnh. Hai clip có khung và chữ cảnh báo được vẽ sẵn, có thể ảnh hưởng detector. Khi dùng để đo chất lượng phải công bố điều kiện này và tìm bản camera gốc nếu có. [Trang NJIT](https://web.njit.edu/~cliu/NJDOT/DEMOS.html) · [Mốc tác giả](https://web.njit.edu/~cliu/NJDOT/wrong-way/wrong-way.txt) · [Hash và nguồn tải](../../data/raw/njit-wrong-way/source.json) · [Audit giải mã](../../output/archive/NJIT_review_20261124/audit.json).

IIHS cung cấp video với ghi công Redflex Traffic Systems. Đã tải bản tổng hợp 2.865.180 byte, giải mã đủ 621 khung ở 29,97 FPS, khoảng 20,72 giây. Video đổi camera và gồm cả cảnh ngày/đêm. Ba đoạn ngày được trích theo chỉ số khung [128,237), [237,338), [338,490), giữ bản tổng hợp gốc và bảng đổi thời gian. Giữ cả ba cùng nhóm nguồn IIHS-Redflex-compilation khi chia tập để tránh đếm các bản cắt thành nguồn độc lập. [Trang IIHS](https://mediaroom.iihs.org/b-roll?cat=81) · [Tệp gốc](../../data/raw/iihs-red-light/redlight-crashes.mp4) · [Ảnh toàn đoạn](../../output/IIHS_review_20261124/sheet-00.jpg) · [Mốc cắt và hash](../../output/IIHS_review_20261124/daylight-manifest.json).

## Các nguồn đã kiểm tra thêm

Nghiên cứu RunningRedlight có liên kết bộ video giao lộ Việt Nam, nhưng thư mục Drive của tác giả trả trang đăng nhập trong lượt kiểm tra. Chưa có media từ nguồn này trên máy. FETV hiện có thêm danh mục 100 clip dùng cho đánh giá trên GitHub; danh mục ghi mục tiêu lớp nhưng không cung cấp nhãn loại cho từng clip. Thư mục Drive công khai vẫn chỉ hiện ZIP video ở lượt đọc. Chưa lấy được toàn bộ tệp nhãn tác giả. [RunningRedlight](https://github.com/namnv78/RunningRedlight) · [Danh mục FETV](https://github.com/MoyoG/FETV/blob/main/eval_subset_50.json).

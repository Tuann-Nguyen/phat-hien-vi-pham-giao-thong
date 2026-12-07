# Rà soát hướng xe ở dải phân cách FETV 001

Ngày 21/11/2026. Phục vụ PI 1.2 và 1.3. Cảnh ban ngày cho thấy hai hành lang có dải phân cách rõ. Bốn đoạn dưới đây dùng làm minh họa hình học và các tình huống khó cho Chương 2–3. Chưa đủ căn cứ xác nhận thời điểm, vị trí và làn của một sự kiện ngược chiều cụ thể.

Đã xem ba ảnh mẫu cho mỗi clip trong 41 clip của nhóm `FETV-source-001`, rồi chọn bốn clip để giải mã tuần tự và xem 64 ảnh cách nhau khoảng 0,48 giây. Các đoạn cùng góc được giữ chung một nhóm nguồn. Tất cả bốn tệp khớp SHA-256 với danh mục. Căn cứ hiện có về quyền media là `MEDIA_TERMS_UNCONFIRMED`. [Nguồn FETV](https://github.com/MoyoG/FETV).

| Clip | Frame giải mã/khai báo | Mốc xem lại | Quan sát |
|---|---:|---|---|
| [001_006](../../output/archive/FETV_001_Direction_20261121/001_006.jpg) | 113/113 | 0–14 và 14–35 | Xe tối phía phải ảnh tiến về giao lộ. Xe vàng phía trái ảnh đi từ giao lộ xuống gần camera. Hai quỹ đạo nằm ở hai phía dải phân cách. |
| [001_017](../../output/archive/FETV_001_Direction_20261121/001_017.jpg) | 134/134 | 35–63 | Hai ô tô chuyển động theo hai hướng ảnh ở hai hành lang riêng. Xe lớn vào trước đó có thể che khuất phương tiện nhỏ ở phía trái. |
| [001_035](../../output/archive/FETV_001_Direction_20261121/001_035.jpg) | 107/107 | 35–77 | Hai ô tô nối tiếp đi xuống phía trái. Frame 106 có sai lệch timestamp hơn một chu kỳ khung, ghi riêng trong audit. |
| [001_038](../../output/archive/FETV_001_Direction_20261121/001_038.jpg) | 62/62 | 0–35 | Nhiều xe chạy từ phía phải về giao lộ. Gần đầu đảo, xe đổi hướng theo góc đường, nên cần giữ phạm vi làn trước giao lộ khi suy hướng. |

Các mốc là chỉ số frame bắt đầu từ 0. Giây trên ảnh là `frame / fps` danh nghĩa tính từ đầu tệp. Chênh lệch frame 106 của `001_035` khoảng 0,068536 giây, nên giữ clip ở mức khảo sát và xác minh cadence trước khi dùng để định thời sự kiện. Việc đọc đủ 416 frame và xem ảnh cách quãng chưa đủ để gán nhãn đoạn bình thường.

Đã đối chiếu lại thư mục tải công khai của FETV và ZIP cục bộ. Thư mục liệt kê `FETV_public_clips.zip`, ZIP chứa 200 MP4. Tệp JSON toàn bộ nhãn tác giả chưa có trong các tệp truy cập được. Ví dụ công khai của tác giả đánh dấu `002_014.mp4` là `wrong_way` với xe máy màu đỏ, có thể ưu tiên cho rà soát. Đồng hồ `HH:MM:SS` và vị trí theo lưới 3×3 của FETV chưa thay thế mốc giây tương đối và vị trí chuẩn hóa của H02. [Mô tả nhãn](https://github.com/MoyoG/FETV#annotation-format) · [Báo cáo về tệp nhãn](https://github.com/MoyoG/FETV/issues/1).

Tái lập từ thư mục dự án bằng `.venv/Scripts/python.exe -B work/review_fetv_001.py` với thư mục đích mới. [Hash, cadence và frame đã lấy mẫu](../../output/archive/FETV_001_Direction_20261121/decode-audit.json).

## Đối chiếu ví dụ tác giả ở camera 002

**Cập nhật 24/11/2026.** Đã kiểm tra SHA-256 hai tệp và tái lập bộ lọc tạo pilot. So mã băm điểm ảnh trước bước nén cho thấy 69 khung pilot lần lượt ứng với khung gốc 0–68, không lặp; khung gốc 69 không xuất hiện. Sai lệch lớn nhất giữa thời điểm giải mã của hai khung tương ứng khoảng 0,0167 giây. Khi đưa điểm đáy giữa xe từ tọa độ chuẩn hóa pilot về video gốc, dùng `x_gốc = (420 + 1080 × x_pilot) / 1920` và `y_gốc = y_pilot`. Ví dụ, tâm ảnh pilot ứng với (0,5; 0,5) trên ảnh gốc, còn mép trái pilot ứng với x = 0,21875. Phép đối chiếu này phục vụ phân tích cùng một xe giữa hai tệp; chiều hợp lệ của nhánh đường vẫn cần minh chứng độc lập. [Bảng từng khung](../../output/archive/FETV_002_014_Review/frame-alignment.json) · [Mã tái lập](../../work/align_fetv_pilot.py).

Clip gốc `002_014.mp4` (1920 × 1080) đọc đủ 70 khung, từ 0 đến 4,600 giây theo timestamp giải mã. Khoảng cách hai khung liên tiếp dao động từ 0,050 đến 0,083 giây. Trên chuỗi ảnh, xe máy đỏ đi từ phía trên bên phải xuống phía trái qua giao lộ. Tác giả FETV công bố nhãn `wrong_way` cho xe này. [Ảnh từ video gốc](../../output/archive/FETV_002_014_Review/sequence.jpg) · [Ví dụ nhãn của tác giả](https://github.com/MoyoG/FETV#annotation-format).

Bản pilot cắt vùng vuông từ x=420 của ảnh gốc, thu về 960 × 960 và chuyển sang 15 fps, cho 69 khung. Vì vậy vùng kiểm tra hướng phải được vẽ trên bản pilot. Ở khung 40 (2,67 giây), xe còn ngoài vùng. Khung 50 (3,33 giây) cho thấy xe cắt biên trên. Ở khung 55, 60 và 65 (3,67–4,33 giây), xe đi xuyên vùng về phía trái và xuống dưới, ngược với vectơ cấu hình (1; −0,55). Khung 68 cho thấy xe chạm biên trái. Thời gian giữa khung 55 và 65 là 0,67 giây, dài hơn ngưỡng cấu hình 0,60 giây. Quan sát này xác nhận vùng bao phủ một phần quỹ đạo. Việc xác định vì sao hai pilot không báo còn cần chuỗi phát hiện và ID theo từng khung. [Ảnh chồng biên vùng thực tế](../../output/archive/FETV_002_014_Review/pilot-zone.jpg) · [Mã chuẩn bị pilot](../../scripts/prepare_fetv_pilot.py).

Giữ clip ở nhóm nguồn `FETV-002` để phân tích tình huống khó. Các mốc trên mô tả xe qua vùng thử nghiệm. Căn cứ độc lập về chiều lưu thông tại nhánh đường và khoảng thời gian vi phạm theo H02 vẫn cần xác minh trước khi tính chỉ số sự kiện.

### Kết quả đối chiếu nhật ký theo dõi

Đã ghép mã công việc với tên mô hình trong cơ sở dữ liệu và đọc đủ 69 bản ghi mỗi lượt. Đối chiếu điểm giữa cạnh đáy hộp với đa giác trong cấu hình cho kết quả sau.

| Trọng số pretrained | Quan sát lớp xe máy có ID | Diễn giải |
|---|---|---|
| [YOLOv8n](../../runtime/jobs/59d8b2dcdc9441dbbdf2fda51b03f26e/tracks.jsonl) | Chỉ khung 0, ID 1 | Luật không nhận được quỹ đạo xe máy khi xe đỏ đi qua vùng. |
| [YOLOv8s](../../runtime/jobs/a1ca918276384fbcb4d3d157b42485e4/tracks.jsonl) | Khung 0, ID 1. Khung 50–58, ID 84 | Chín quan sát liên tiếp trong vùng, điểm neo từ (0,43; 0,39) đến (0,23; 0,49), tương ứng hướng xe trên ảnh. Hai đầu cách nhau 8/15 = 0,533 giây, thiếu một khoảng khung so với ngưỡng 0,600 giây. Từ khung 59 tới hết clip không còn quan sát xe máy có ID. |

Nhật ký chỉ lưu các quan sát sau bước theo dõi và lọc lớp. Vì vậy chưa tách được vai trò của detector, phân lớp và tracker trong các khung thiếu. Giữ nguyên ngưỡng để tránh hiệu chỉnh luật theo một clip đã xem.

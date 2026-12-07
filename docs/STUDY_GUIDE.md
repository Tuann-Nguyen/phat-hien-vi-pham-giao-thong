# Hướng dẫn học và giải thích đồ án

Tài liệu này giúp Nguyễn Đắc Tuấn hiểu, chạy thử và tự giải thích hệ thống theo đề cương H02. Để ôn tập nhanh toàn bộ công thức, số liệu chốt `run35-v2`, kịch bản diễn luyện 7 phút và 20 câu hỏi phản biện hội đồng, xem thêm [Cẩm nang Ôn tập & Diễn luyện Bảo vệ](DEFENSE_REHEARSAL_GUIDE.md). Đề tài tập trung vào **vượt đèn đỏ và đi ngược chiều**, từ video ghi sẵn, camera cố định, ban ngày. Kết quả tự động là sự kiện nghi vi phạm để người dùng xem lại. Nhận dạng biển số, đo tốc độ, xử phạt và triển khai trực tiếp camera nằm ngoài yêu cầu bắt buộc.

## Luồng xử lý cần hiểu trước

```text
Video và cấu hình camera
  → đọc từng khung hình và thời điểm trong video nguồn
  → phát hiện xe: khung bao, loại xe, độ tin cậy
  → theo dõi xe: gán mã ID và tạo quỹ đạo
  → đọc trạng thái đèn tại vùng ảnh đã cấu hình
  → kiểm tra quy tắc vạch dừng / hướng hợp lệ theo từng vùng
  → lưu sự kiện và minh chứng
  → người dùng xác nhận hoặc bác bỏ
```

Ba khâu đầu ra khác nhau:

| Khái niệm | Trả lời câu hỏi | Ví dụ |
|---|---|---|
| Phát hiện đối tượng | Trong ảnh này có xe ở đâu? | Xe máy có khung bao `(x1, y1, x2, y2)` |
| Theo dõi đối tượng | Đây có phải xe vừa xuất hiện ở khung trước? | ID 12 tiếp tục di chuyển qua các khung |
| Suy luận sự kiện | Quỹ đạo đó có thỏa quy tắc đã định không? | ID 12 cắt vạch đúng hướng khi đèn liên quan đỏ |

YOLO không tự hiểu đầy đủ luật giao thông. Bộ theo dõi không bảo đảm ID không bao giờ đổi. Bộ quy tắc phải xử lý dữ liệu thiếu và trường hợp không xác định.

## Lộ trình học qua sản phẩm

### Bài 1 — Quan sát một clip

Chọn clip ngắn, dừng tại vài khung hình. Chỉ ra vùng đường, hướng hợp lệ, vạch dừng và đèn tương ứng. Nếu không nhìn rõ đèn hoặc vạch thì clip chưa thích hợp để kiểm chứng vượt đèn đỏ tự động.

**Bài tập:** giải thích vì sao đèn đỏ ở hướng giao cắt không được dùng để kết luận xe đang đi ở hướng của bạn vi phạm.

### Bài 2 — Từ khung bao đến quỹ đạo

Đọc `traffic_violation/geometry.py` và `traffic_violation/engine.py`. Tọa độ cấu hình được chuẩn hóa trong `[0, 1]`, nên điểm `(0.5, 0.8)` là giữa chiều rộng và ở 80% chiều cao ảnh. Điểm đại diện đáy giữa khung bao là một xấp xỉ vị trí xe trên mặt đường, không phải vị trí bánh trước đo chính xác.

**Bài tập:** với hai khung bao liên tiếp, tính đáy giữa và vector dịch chuyển. Nêu tình huống che khuất làm điểm đại diện thay đổi dù xe không di chuyển tương ứng.

### Bài 3 — Hai quy tắc sự kiện

**Vượt đèn đỏ:** cần có lịch sử xe ở phía trước vạch, cắt đoạn vạch đúng hướng, đèn điều khiển hướng đó đang đỏ và đủ thông tin để xét. Xe đã qua vạch trước pha đỏ không bị gán ngược thành vi phạm. Đèn `unknown` là chưa đủ căn cứ, không đồng nghĩa với xanh hay đỏ.

**Đi ngược chiều:** đối chiếu vector dịch chuyển với hướng hợp lệ của vùng đang xét. Chuyển động ngược hướng phải đủ thời gian và đủ độ dịch chuyển để hạn chế rung khung bao khi xe dừng. Hai vùng đường trong cùng ảnh có thể có hai hướng hợp lệ đối nhau.

**Bài tập:** vẽ ba quỹ đạo: đúng chiều, đứng yên có nhiễu, đi ngược chiều. Dự đoán bộ quy tắc nên trả về gì trước khi chạy kiểm thử.

### Bài 4 — Dữ liệu và nhãn

Ảnh có nhãn `car` hoặc `motorcycle` giúp huấn luyện bộ phát hiện. Muốn đánh giá vi phạm cần thêm diễn biến video, xe liên quan, loại sự kiện và thời điểm. Một bộ ảnh đẹp không thay thế được tập video kiểm chứng.

Đọc [hướng dẫn nguồn dữ liệu](DATASETS.md). Khi chọn nguồn, kiểm tra quyền sử dụng, tên lớp, chất lượng nhãn và góc camera. Chia tập theo video nguồn hoặc phiên ghi hình trước khi tăng cường ảnh. Hai clip cắt từ cùng video không được phân tán sang train và test.

**Bài tập:** một video dài được cắt thành 10 clip. Hãy giải thích tại sao chọn ngẫu nhiên 7 clip train và 3 clip test có thể làm kết quả quá lạc quan.

### Bài 5 — Huấn luyện trên Colab

Sử dụng trọng số có sẵn rồi tinh chỉnh hai mô hình nhẹ trên cùng cách chia dữ liệu. Lưu phiên bản thư viện, cấu hình, hạt giống, lịch sử huấn luyện và checkpoint. Chọn mô hình và ngưỡng trên tập kiểm định, sau đó khóa cấu hình để đánh giá tập kiểm thử.

Huấn luyện trên Colab và chạy ứng dụng trên laptop là hai công việc khác nhau. Không suy ra tốc độ laptop từ tốc độ GPU Colab. Phiên tính toán có thể gián đoạn nên cần lưu trạng thái để tiếp tục.

**Bài tập:** chỉ ra các tệp cần giữ để hôm sau tiếp tục huấn luyện và để người khác tái lập thí nghiệm.

### Bài 6 — Đo kết quả đúng đối tượng

| Phép đo | Đo điều gì? | Không được suy ra |
|---|---|---|
| mAP@0.5 | Chất lượng khung bao và phân lớp xe | Hệ thống xác định vi phạm đúng 80% |
| Precision sự kiện | Trong các cảnh báo, bao nhiêu cảnh báo đúng? | Không bỏ sót vi phạm |
| Recall sự kiện | Trong các sự kiện có nhãn, phát hiện được bao nhiêu? | Không có cảnh báo sai |
| F1 sự kiện | Kết hợp Precision và Recall | Đã đủ tốt cho mọi góc camera |
| FPS toàn chuỗi | Số khung hình xử lý trên giây tính toán | FPS gốc của video hoặc kết quả trên máy khác |

`Precision = TP / (TP + FP)`, `Recall = TP / (TP + FN)`, `F1 = 2PR / (P + R)` khi mẫu số khác 0. Với trường hợp mẫu số bằng 0, phải công bố quy ước; không tự tạo điểm hoàn hảo. Dự đoán lặp của cùng một sự kiện không được tính thành nhiều TP.

**Thời gian video nguồn** xác định thời điểm xe cắt vạch. Ví dụ video 25 FPS, khung số 100 tương ứng khoảng 4 giây kể từ đầu video khi chỉ số bắt đầu từ 0 và dữ liệu có FPS cố định. **Thời gian tính toán** là thời gian máy mất để xử lý. Máy chạy chậm không được làm thời điểm sự kiện bị trễ theo đồng hồ máy.

Mã ID gán nhãn và ID dự đoán là hai không gian độc lập. Ghép sự kiện cần xét xe/vị trí hoặc quỹ đạo, loại và thời điểm; không chỉ so hai số ID.

### Bài 7 — Giải thích bản chạy web

Tự thực hiện một quy trình: chọn video → cấu hình → xử lý → xem minh chứng → duyệt → xuất kết quả. Sau đó giải thích mỗi thao tác đọc/ghi dữ liệu nào. Thử một tệp hỏng và một cấu hình sai để hiểu phản hồi lỗi.

Nếu đang dùng dữ liệu giả lập hoặc thông tin theo dõi tạo sẵn, gọi đúng là **kiểm thử logic/tích hợp**. Chỉ gọi là kiểm chứng nhận diện trên video thật khi đã chạy bộ phát hiện thật trên dữ liệu có nhãn độc lập.

## Câu hỏi tự luyện trước khi gặp GVHD

1. Tại sao đề tài cần ByteTrack thay vì chỉ chạy YOLO từng ảnh?
2. Khi ID đổi giữa chừng, những loại lỗi nào có thể xuất hiện?
3. Điều kiện nào khiến kết quả là không xác định?
4. Một cảnh có hai chiều xe đi, cấu hình hướng thế nào?
5. Vì sao một xe quay đầu không nhất thiết là ví dụ thích hợp cho phạm vi đi ngược chiều đã chọn?
6. Điểm đại diện đáy giữa có hạn chế gì khi camera nhìn xiên?
7. Chọn ngưỡng tin cậy từ tập test có vấn đề gì?
8. Hai mô hình được so sánh công bằng như thế nào?
9. Vì sao vẫn cần người dùng xem đoạn video trước và sau cảnh báo?
10. Mục tiêu mAP/F1 0,80 trong đề cương khác gì kết quả đã đo?

Sau mỗi câu, tự trả lời bằng lời của mình và chỉ ra một cấu hình, tệp mã hoặc kết quả chạy minh họa. Agent hướng dẫn sẽ góp ý phần thiếu, đưa ví dụ nhỏ và yêu cầu bạn giải thích lại; không viết thành tích hoặc kết quả chưa có để học thuộc.

## Cách ghi nhật ký thực hiện

Mỗi buổi chỉ cần ghi: câu hỏi cần giải quyết; dữ liệu/cấu hình đã dùng; lệnh đã chạy; quan sát; lỗi hoặc hạn chế; việc tiếp theo. Tách kết quả đo, dự đoán của bản thân và ý tưởng chưa kiểm chứng. Nhật ký này giúp viết ba chương báo cáo đúng cấu trúc H02 mà không phải dựng lại lịch sử vào cuối kỳ.

## Các tệp để đọc cùng mã nguồn

| Muốn hiểu | Bắt đầu từ |
|---|---|
| API nhận yêu cầu từ giao diện | `traffic_violation/app.py` |
| Đọc video, chạy mô hình và tạo minh chứng | `traffic_violation/pipeline.py` |
| Điều kiện phát sinh hai loại sự kiện | `traffic_violation/engine.py`, `geometry.py` |
| Đọc màu đèn trong vùng ảnh | `traffic_violation/signals.py` |
| Lưu tác vụ, sự kiện và trạng thái người duyệt | `traffic_violation/store.py` |
| Cấu hình tọa độ, vùng và hướng | `configs/camera.example.json` |
| Minh họa bằng dữ liệu giả lập | `scripts/create_demo.py` |
| Tách nguồn dữ liệu, tinh chỉnh và đánh giá | `scripts/validate_dataset.py`, `scripts/train_colab.py`, `scripts/evaluate_events.py` |

Các đường dẫn là bản đồ đọc dự án; tình trạng chạy thật xem README và báo cáo QA. Bản minh họa giả lập giúp học luồng xử lý trước khi có video thực, không phải sản phẩm nhận diện đã được huấn luyện. Notebook `notebooks/train_colab.ipynb` là nơi bắt đầu quy trình huấn luyện; cần dữ liệu được chuẩn bị và quyền sử dụng phù hợp trước khi chạy.

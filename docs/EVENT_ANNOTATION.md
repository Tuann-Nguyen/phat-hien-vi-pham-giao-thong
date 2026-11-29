# Gán nhãn sự kiện video và kiểm chứng độc lập

Mở http://127.0.0.1:8000/annotate.html khi ứng dụng đang chạy. Trang không nạp dự đoán của mô hình. Nhãn Roboflow nhận diện xe và nhãn sự kiện này phục vụ hai phép đo khác nhau.

1. Chọn clip nguồn trong danh mục hoặc mở video trên máy. Video local chỉ được trình duyệt đọc, không gửi tới Roboflow hay dịch vụ khác.
2. Giữ đúng `video_id` của lần xử lý. Với video upload, lấy ID ở `/api/jobs/<job_id>`; với pilot, dùng ID có sẵn. Các đoạn cắt/chuẩn hóa phải có cùng hệ thời gian với dự đoán; không dùng giây của video gốc chưa cắt để chấm đoạn cắt.
3. Xem toàn bộ video, cả diễn biến trước/sau; không chỉ tìm các sự kiện phần mềm đã cảnh báo. Cần ghi cả sự kiện mô hình bỏ sót.
4. Dừng tại thời điểm cần ghi, có thể dịch ±0,1 giây. Bấm đáy giữa xe trên ảnh để có vị trí chuẩn hóa. Chọn loại, ghi căn cứ và mức xác minh. Thiếu căn cứ thì giữ `uncertain`.
5. Tải bản nháp để giữ nguồn, người gán, thời lượng, trạng thái xem toàn bộ và các ca chưa rõ. Không đóng trang trước khi tải. Để làm tiếp: mở lại đúng video trước, chờ đọc thời lượng rồi chọn tệp trong mục **Khôi phục bản nháp**. Phiên hiện tại phải chưa có nhãn; ứng dụng không ghi đè phiên đang làm. Pilot đối chiếu ID/hash video, tệp local đối chiếu tên/kích thước/ngày sửa và thời lượng. Đối chiếu local này chưa phải xác minh nội dung bằng SHA256.
6. Sau rà soát toàn bộ, điền tên người gán, đánh dấu xem hết và xuất JSON chuẩn. Tất cả nhãn phải verified; không âm thầm bỏ uncertain để làm đẹp điểm. Danh sách rỗng chỉ là nhãn âm tính hợp lệ khi thật sự đã xem đủ và xác nhận không có sự kiện. Lưu cả bản nháp kèm JSON để kiểm toán.

## Quy ước cần khóa trước khi chấm

- Vượt đèn đỏ: điểm đáy giữa xe cắt vạch đúng chiều khi tín hiệu đúng hướng đã đỏ; không đủ căn cứ nếu chỉ thấy đèn của hướng khác. Đây là quy ước kỹ thuật của đồ án, cần GVHD thống nhất, không phải kết luận xử phạt.
- Đi ngược chiều: phải xác định được hướng được phép từ bối cảnh/biển báo, vùng đường và diễn biến xe. Với engine hiện tại, thời điểm sự kiện là khi chuyển động ngược đủ khoảng quan sát cấu hình (mặc định 0,6 giây) và đủ độ dịch chuyển. Ghi vị trí xe tại thời điểm đó; lưu khoảng bắt đầu chuyển động và căn cứ trong ghi chú. Thống nhất quy ước trên val trước khi khóa test.
- Vị trí là đáy giữa khung bao xe trong ảnh, tọa độ [0,1]. ID tracker không phải danh tính nhãn; công cụ chấm ghép một-một theo video, loại, thời điểm và vị trí.
- Ngưỡng mặc định ±1 giây và khoảng cách chuẩn hóa 0,1 phải được công bố. Chọn trên validation, không đổi sau khi xem kết quả test.
- Video chưa rõ nhãn phải giải quyết với GVHD/người rà soát, hoặc loại cả video khỏi test theo tiêu chí đã ghi. Cần thêm người rà soát độc lập nếu có thể.

## Chạy công cụ đánh giá

Ở trang Kết quả, chọn lần xử lý hoàn tất và bấm **Xuất dự đoán JSON**. Mọi dự đoán được giữ, kể cả đã bác bỏ khi xem lại, để không làm mất false positive.

```powershell
.venv\Scripts\python.exe scripts/evaluate_events.py --pred predicted-events.json --gt ground-truth-events.json --output event-metrics.json
```

Hai tệp JSON là mảng các phần tử `video_id, kind, timestamp, position`. Giữ bản nháp và danh mục toàn bộ video test, kể cả video không có sự kiện. Không gộp pilot đã xem/chỉnh cấu hình vào test độc lập. Không dùng `--allow-synthetic` để báo cáo kết quả thật. Chưa có tập nhãn hoàn chỉnh thì chưa có F1 thực tế.

### Chấm cùng hồ sơ duyệt video

Trước khi chạy mô hình, có thể kiểm kê các bản nháp đã duyệt toàn bộ:

```powershell
.venv\Scripts\python.exe scripts/evaluate_events.py --coverage-only --review-draft clip-A-draft.json clip-B-draft.json
```

Kết quả ghi số mẫu còn thiếu so với mốc kế hoạch 30 cho mỗi nhóm, không tính F1. Quy mô để nghiệm thu cần thống nhất với GVHD theo PI 1.2 của đề cương hiện hành. Mỗi clip đã duyệt có danh sách sự kiện rỗng tính tối đa một đoạn ứng viên bình thường; vẫn phải xác nhận quan sát được cả hai hành vi và loại các clip trùng nguồn hoặc chồng thời gian. Số giây cộng từ hồ sơ không thay cho bài thử vận hành liên tục.

Để thống kê cả video đã duyệt có 0 sự kiện, dùng bản nháp xuất từ trang gán nhãn làm đầu vào trực tiếp. Ví dụ dưới đây minh họa hai bản nháp của hai video khác nhau.

```powershell
.venv\Scripts\python.exe scripts/evaluate_events.py --pred predicted-events.json --review-draft clip-A-draft.json clip-B-draft.json --output event-metrics.json
```

Trường `reviewed_videos` ghi người duyệt, thời lượng và số nhãn của từng video. Clip đã xem hết có danh sách nhãn rỗng vẫn xuất hiện trong bảng này; mọi cảnh báo trên clip đó được tính FP. Công cụ dừng nếu còn nhãn chưa rõ, video chưa được duyệt hết, trùng mã video, hoặc dự đoán nằm ngoài nguồn/thời lượng đã duyệt. Người lập báo cáo cần đối chiếu cả danh sách tác vụ đã xử lý thành công: tệp dự đoán rỗng tự nó không chứng minh mô hình đã chạy. Chỉ đưa vào tập cuối khi cả hai hành vi đều quan sát được trong phạm vi gán nhãn và nguồn độc lập với quá trình phát triển.

## Trạng thái hiện tại

Video Hà Nội trong danh mục chỉ kiểm tra detector/tracker; chưa xác nhận có đủ hai vi phạm. Nguồn này trùng nguồn lô ảnh train và không phải test độc lập. FETV là pilot đã xem, chưa có nhãn sự kiện được xác minh độc lập. Bài thử vận hành 10 phút trên Idiap đã hoàn thành. Tập đánh giá độc lập hai loại sự kiện vẫn đang chuẩn bị.

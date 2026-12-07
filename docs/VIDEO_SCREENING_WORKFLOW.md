# Triển khai Plan 1: sàng lọc dữ liệu trước huấn luyện

Ngày thực hiện: 18/11/2026. Phục vụ PI 1.2 (nguồn và chất lượng dữ liệu), PI 1.3 (thời gian/điều kiện suy luận), PI 4.2 (khả năng đọc video). Giữ phạm vi H02: camera cố định, ban ngày, car/motorcycle, hai sự kiện nghi vượt đỏ và nghi ngược chiều.

## Kết quả đã thực hiện

- `scripts/screen_videos.py`: kiểm tra lại SHA256, giải mã toàn bộ khung hình, đối chiếu số khung khai báo, ghi timestamp decoder và sai lệch so với chỉ số frame/FPS; tạo ảnh ghép sáu thời điểm và phiếu rà soát nguồn.
- Đã chạy trên **205/205 video** trong danh mục tuần 1. **205 khớp hash và giải mã đủ số khung khai báo; 0 lỗi kỹ thuật được ghi nhận trong lần chạy**. Kết quả mới ở `output/archive/Video_Audit_All_20261118/technical-report.json`.
- Thư mục này có **205 ảnh ghép** và `review.csv` để rà soát; bản khảo sát nhanh 11 video/11 nhóm nằm ở `output/archive/Video_Review_20261118/`.
- Đây là kiểm tra kỹ thuật mới, bổ sung cho kiểm kê tuần 1 trước đây chỉ đọc khung đầu. Báo cáo tuần 1 đã bàn giao vẫn là bản chốt tại thời điểm đó.
- Chưa có video được công cụ phê duyệt cho sự kiện; chưa khóa split, chưa huấn luyện và chưa đo mAP/F1 thực.

## Quan sát trực quan trên 11 mẫu đại diện

Đã xem sáu khung mẫu/clip trong gói `Video_Review_20261118`. Không gọi đây là xem đầy đủ diễn biến hoặc nhãn GT.

| Ảnh ghép | Video | Quan sát và ưu tiên tiếp theo |
|---|---|---|
| `001.jpg` | VnTraffic 17 giây | Xe máy/ô tô ban ngày, phù hợp tiếp tục lô nhãn xe đã chuẩn bị. Chưa xác minh tín hiệu đúng hướng và hướng hợp lệ cho sự kiện. |
| `002.jpg` | FETV `001_000` | Ban ngày, mắt cá, có bối cảnh vạch/làn. Chưa xác minh tín hiệu–hướng; chỉ giữ ứng viên. |
| `003.jpg` | FETV `002_000` | Ban ngày, méo mắt cá, có xe thay đổi vị trí; chưa đủ căn cứ nhãn ngược chiều hoặc vượt đỏ. |
| `004.jpg` | FETV `004_000` | Các khung chọn chủ yếu đường trống; không suy thành clip âm tính khi chưa xem toàn bộ. |
| `005.jpg`, `006.jpg` | FETV `005_000`, `006_000` | Ban ngày, có xe/vạch, giữ ứng viên kiểm tra hướng và quyền media. |
| `007.jpg`, `008.jpg` | FETV `009_000`, `010_000` | Cảnh tối/đen trắng, không đưa hai mẫu này vào tập ban ngày. Không suy rộng toàn nhóm nguồn chỉ từ hai clip. |
| `009.jpg` | FETV `016_000` | Ban ngày, thấy xe và đường; cần xem đầy đủ chuyển động, hướng hợp lệ và tín hiệu. |
| `010.jpg` | FETV `019_000` | Ban ngày nhưng có vùng chói; cần kiểm tra độ rõ đèn/xe tại vùng quyết định. |
| `011.jpg` | `rlr_occasions.mp4` | Trộn cảnh ngày–đêm, thay bối cảnh, có giao diện YouTube. Không dùng nguyên tệp như một phiên camera cố định ban ngày. Giữ cùng nhóm với `video3.mp4` theo ghi nhận trùng nội dung trước đó. |

## Tái lập trên danh mục hoặc video mới

Từ thư mục dự án, dùng một thư mục kết quả **chưa tồn tại**:

```powershell
.\.venv\Scripts\python.exe scripts/screen_videos.py --inventory output/archive/Tuan1_DuLieu/Danh_muc_video.csv --output output/archive/Video_Audit_All_20261118
```

Lệnh trên đã chạy; muốn chạy lại, đổi tên thư mục đích. Thêm `--representatives` để chỉ lấy clip không bị đánh dấu EXCLUDED đầu tiên của mỗi nhóm nguồn khai báo. Đây là cách giảm công rà soát ban đầu, không phải chọn mẫu đại diện thống kê.

Danh mục mới cần các cột `file_path,source_group,sha256,source_url,license`. Đường dẫn tương đối với `--root` (mặc định thư mục dự án); tệp gốc được giữ nguyên. Dùng CSV riêng cho mẫu mới, không ghi đè danh mục tuần 1. Có thể giữ các cột ghi chú khác như trong danh mục cũ.

## Cách hoàn thiện phiếu review.csv

1. Mở video gốc theo `file_path`, xem toàn bộ và kiểm tra vùng quyết định ở độ phân giải gốc. Ảnh ghép chỉ để tìm nhanh cảnh.
2. Ghi người rà soát/ngày, `watched_full_clip=yes` sau khi đã xem hết, bằng chứng quyền dùng và căn cứ camera/phiên. Phân biệt giấy phép metadata với quyền media thực tế.
3. Ghi `yes/no/uncertain` cho ban ngày/camera cố định, chuyển động liên tục, xe đủ rõ, đèn đúng hướng và vạch, cảnh bình thường. Cột hướng hợp lệ phải ghi căn cứ biển/làn/bối cảnh, không chỉ ghi vector của đám đông.
4. Đánh giá **riêng** `red_light_suitability` và `wrong_way_suitability` bằng `candidate/reject/uncertain`, kèm lý do. Chọn `decision=needs_review` khi còn thiếu quyền, source mapping hoặc điều kiện quan sát. Phiếu này không được script tự nhập thành nhãn chuẩn hoặc quyết định train.
5. Ghi trùng nội dung/bản cắt cùng nguồn vào `overlap_notes`; cùng nguồn/phiên giữ cùng split. Không ngẫu nhiên chia các ảnh của clip 17 giây vào ba tập.
6. Sau khi nguồn qua sàng lọc, gán nhãn sự kiện riêng theo [EVENT_ANNOTATION.md](EVENT_ANNOTATION.md). Người gán xem cả sự kiện bị bỏ sót và cảnh bình thường, không chỉ danh sách dự đoán.

## Giới hạn các phép đo

- Decode đủ số khung không chứng minh nguồn chuyển động liên tục hoặc CFR. Decoder không trả timestamp hữu ích thì không thể kết luận tính đều của thời gian.
- Timestamp được đối chiếu với frame/FPS chỉ là chẩn đoán. Chuyển CFR khi cần phải giữ bản gốc và quy trình; không nội suy để che việc nguồn chỉ cập nhật snapshot chậm.
- Tỷ lệ `near_static_pair_fraction` đo sai khác ảnh xám thu nhỏ 160×90 dưới 0,5 mức sáng. Xe đứng đèn đỏ có thể cho ảnh gần tĩnh; đồng hồ/overlay chạy có thể che nguồn snapshot. Không dùng ngưỡng này để tự nhận hoặc loại video.
- Số nhóm nguồn kế thừa danh mục, chưa chứng minh số camera/phiên độc lập. Kiểm kê 205 tệp chưa xác nhận số video đủ điều kiện hay số sự kiện có nhãn. Mốc quy hoạch và yêu cầu trong đề cương hiện hành được đối chiếu ở [kế hoạch dữ liệu](PUBLIC_DATA_COMPLETION_PLAN.md).

## Thứ tự tiếp tục

1. Sinh viên hoàn thiện **một ảnh Roboflow** theo `ANNOTATION_REVIEW_20261118.md`, gửi ZIP nhãn để kiểm tra rồi mới làm tiếp 4 ảnh và tổng 30–50 ảnh. Nhãn tác giả/AI giữ riêng.
2. Bổ sung **một mẫu Việt Nam 30–60 giây** từ nguồn được phép, kèm camera/link/ngày/cách thu; theo `VIDEO_CAPTURE_GUIDE.md`. Chưa cần thu nhiều giờ hoặc tải hàng trăm clip gated.
3. Rà soát các ứng viên ban ngày đã có và xác minh quyền media; chốt nguồn theo từng loại sự kiện. Dataset ảnh không có nguồn video/phiên rõ không tự đáp ứng yêu cầu ≥2.000 ảnh từ ≥20 video.
4. Cuối tuần 2 (25/11) đối chiếu lượng dữ liệu/sự kiện thực với GVHD; đến 02/12 khóa test khi đủ điều kiện. Thiếu dữ liệu phải ghi rõ và trao đổi, không tự giảm yêu cầu.
5. Chỉ sau bước dữ liệu: fine-tune n/s cùng split, chọn ngưỡng trên val, đo pipeline trên phần cứng thật. Cân nhắc tối ưu tốc độ và quy tắc dựa trên lỗi quan sát được.

**Điều chỉnh đề xuất review trước:** không giữ pha đỏ suy diễn qua `unknown` để phát vượt đỏ. Không mặc định bộ ảnh Roboflow đủ nguồn độc lập, hoặc vài clip mới đủ 30+30 sự kiện. Các con số đó là yêu cầu cần kiểm chứng, không phải kết quả của đợt triển khai này.

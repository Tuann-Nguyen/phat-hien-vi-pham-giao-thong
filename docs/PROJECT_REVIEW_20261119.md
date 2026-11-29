# Review dự án H02 — 19/11/2026

## Cập nhật sau khi giao agent thực hiện

- **Mới nhất:** rủi ro kết thúc sớm đã được tái hiện (39/40 vẫn completed) và sửa bằng đối chiếu chính xác cùng decode_audit. CSV bổ sung trạng thái nguồn để dự đoán tác vụ lỗi không bị xuất thiếu ngữ cảnh; JSON đánh giá chặn job lỗi. **195/195 test đạt trong 48,218 giây**. Những dòng ghi rủi ro còn mở bên dưới là mốc trước sửa.
- TrafficCAM vẫn candidate sau rà soát thêm lịch sử/tài liệu tác giả; xem [TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md](TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md), có câu hỏi tác giả soạn sẵn/chưa gửi. Không có nguồn chính mới accepted.

- Đã sửa và kiểm thử rủi ro mất quan sát trong quy tắc ngược chiều và ràng buộc resume; luồng phục hồi tiếp tục được cả hai baseline. QA độc lập đã review lại sau sửa. Rủi ro video kết thúc sớm còn mở.
- Full suite mới nhất **192/192 đạt trong 39,525 giây**. Phần đánh giá ban đầu bên dưới ghi mốc 158 test; đó là lịch sử trước tích hợp.
- TrafficCAM đã có một cặp ảnh/nhãn thật và splits cục bộ, chưa accepted. Chi tiết: [DATA_SOURCE_ACTION_20261119.md](DATA_SOURCE_ACTION_20261119.md).
- **Đã giải thích chênh VnTraffic:** frame+bbox trùng hoàn toàn 16.036/16.036; 8.770 khác biệt chỉ do đánh lại ID. 205 entry gồm 120 rỗng, 85 có dữ liệu. Phần mô tả nguyên nhân chưa rõ bên dưới là nhận định trước phép so bổ sung, không còn là kết luận hiện tại. Vẫn không có car/motorcycle để nhập detector trực tiếp.

**Kết luận:** nền ứng dụng đã có và kiểm thử phần mềm đạt; dữ liệu được nhận và bằng chứng thực nghiệm chưa đủ để nghiệm thu đồ án. Khả thi về kỹ thuật, nhưng tiến độ phụ thuộc việc khóa dữ liệu đúng phạm vi trước huấn luyện. Chưa có cơ sở gán tỷ lệ hoàn thành toàn đồ án.

## Tiến độ và chất lượng

| Hạng mục | Bằng chứng hiện có | Phần phải hoàn thiện |
|---|---|---|
| Phạm vi, phương pháp — PI 1.1/1.3/2.1 | Chuỗi detector–tracking–quy tắc; cấu hình vùng/đèn/vạch; đối chiếu đề cương | Kiểm chứng giả thiết trên camera thực, giải thích lựa chọn mô hình |
| Dữ liệu — PI 1.2 | Kiểm kê 205 video, audit giải mã; công cụ nguồn/hash/split; AAU staging | Chưa đủ ≥2.000 ảnh/≥20 video được nhận; chưa có test ≥30 sự kiện mỗi loại và ≥30 đoạn bình thường |
| Huấn luyện/đánh giá — PI 1.4/2.2/3.1/3.2 | Có script train, đánh giá detector và ghép sự kiện | Chưa fine-tune hai detector; chưa mAP/P/R/F1 test độc lập, so sánh, 10 ca khó |
| Sản phẩm — PI 4.1/4.2 | Có upload/cấu hình/job/minh chứng/duyệt/xuất; pilot pretrained; **158/158 test đạt, 33,033 giây** | Chưa thử đủ 10 phút video thật có hồ sơ thời gian/bộ nhớ/lỗi; chưa đạt bằng chứng chất lượng sự kiện |

Ngày 19/11 bắt đầu tuần 2 trong lịch 12/11/2026–21/01/2027. Nền web đi trước mốc tích hợp tuần 6–7, nhưng không bù cho khoảng thiếu dữ liệu và thực nghiệm. Pilot CPU Hà Nội trước đây đạt 5,64 FPS; đây không phải phép đo lại hoặc benchmark test độc lập, chưa chứng minh mục tiêu ≥10 FPS.

Một subagent `general` đã rà soát tĩnh độc lập theo vai trò QA/tutor, không sửa mã hoặc chạy test. Coordinator thực hiện audit dữ liệu và chạy test trong lượt này. Những lần gọi agent trước bị hết quota không được tính là review hoàn tất.

## Báo cáo dữ liệu ngắn

| Nguồn | Thực tế đã có / kiểm tra | Quyết định hiện tại |
|---|---|---|
| AAU RainSnow | 22 ảnh mẫu; 9 ảnh daylight staging, 46 car + 1 motorcycle; JSON toàn bộ chỉ 18 motorbike bbox kích thước dương trước duyệt trực quan | Bổ trợ, không làm bộ chính |
| VnTraffic | Một video 17 giây, 510 frame khai báo; nhãn JSON/TXT cùng 16.036 bbox; JSON 205 track và 501 chỉ số frame (0–500) | Tracking chưa phải nhãn detector hai lớp; giữ lô 30 ảnh thực hành |
| FETV | 200 video từ 9 nhóm theo kiểm kê tuần 1; chưa có JSON sự kiện trong gói cục bộ | Cần duyệt clip, quyền media và đèn đúng hướng; chưa nhận làm GT |
| TrafficEvaluation | 4 video, một nhóm nguồn theo kiểm kê | Ứng viên rà soát đèn/vạch; chưa có GT được duyệt |
| FishEye8K | Đã kiểm tra định nghĩa Bike gộp bicycle/motorcycle/scooter; chưa tải bộ chính | Không ánh xạ Bike trực tiếp sang motorcycle |
| Video bổ sung | 5 MP4 và clip Quang Trung đã chuẩn bị để review | Chưa xác nhận GT/quyền/cadence/đèn–hướng đầy đủ |

**Phát hiện mới VnTraffic:** tất cả 205 track JSON chỉ có `frames`/`boxes`; cột 8 trong TXT đều `-1`, không cung cấp ánh xạ car/motorcycle. So chính xác `(frame, ID, x, y, w, h)` cho thấy 8.770 bản ghi chỉ có ở JSON và 8.770 chỉ có ở TXT. Chưa xác định nguyên nhân là khác ID, thời điểm hay tọa độ; không kết luận toàn bộ bbox sai. Dưới giả thiết xywh pixel và frame bắt đầu 0, chưa ghi nhận lỗi hình học hoặc frame vượt video. Chín frame cuối không có chỉ số nhãn trong JSON; không tự coi chúng là ảnh âm tính.

Bằng chứng mới: `output/VnTraffic_Label_Audit_20261119.json`, gồm hash video/nhãn và thống kê. Lệnh tái lập (dùng đường dẫn output mới để tránh ghi đè):

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/audit_vntraffic_labels.py --source data/raw/vntraffic --output output/VnTraffic_Label_Audit_20261119_v2.json
```

Audit chỉ đọc metadata video và so nhãn, không giải mã toàn bộ hoặc phê duyệt lớp/sự kiện. Nhãn tác giả không tính là sinh viên tự tạo.

## Rủi ro từ review mã — cần tái hiện trước khi sửa

1. `traffic_violation/engine.py`: thời gian đi ngược chiều có thể tiếp tục qua khoảng thiếu quan sát ngắn hơn `max_track_gap`; cần kiểm tra chính sách liên tục/mất dấu.
2. `traffic_violation/pipeline.py:194–195`: chỉ chặn khi đọc dưới 95% số frame khai báo; nguồn mất phần cuối nhỏ hơn ngưỡng có thể vẫn `completed`. Cần ghi nhận phần xử lý thực và phân biệt lỗi giải mã với metadata lệch.
3. `scripts/train_colab.py:35–38`: hồ sơ `experiment.json` có thể ghi đè; resume chưa đối chiếu dữ liệu hiện tại với checkpoint. Cần xử lý trước phiên huấn luyện chính thức.

Đây là rủi ro rà soát tĩnh, chưa phải ba lỗi đã chạy tái hiện. Cảnh báo Starlette/HTTPX và OpenH264 vẫn xuất hiện khi test; fallback H264 đạt trong bộ tự động. Chưa chạy browser smoke mới.

## Ưu tiên hoàn thiện

1. **Dữ liệu detector:** tiếp tục tìm bộ có nhãn car/motorcycle tách biệt và mapping video/phiên rõ; kiểm tra mẫu cùng nhãn trước tải lớn. VnTraffic/AAU không tự giải quyết khoảng thiếu bộ chính.
2. **GT sự kiện song song:** duyệt nguồn hiện có theo từng tình huống đèn–vạch/hướng; giữ uncertain khi thiếu căn cứ. Lập danh sách accepted riêng cho đỏ/ngược chiều/bình thường, khóa nhóm nguồn trước train; không tăng việc tự gán của sinh viên để bù dữ liệu chưa chọn được.
3. **Trước GPU:** tái hiện rủi ro resume và đảm bảo hồ sơ dữ liệu/checkpoint nhất quán; chỉ huấn luyện sau cổng dữ liệu.
4. **Cuối tuần 2:** nếu chưa chốt được nguồn đạt phạm vi/quy mô, báo GVHD bằng bảng thiếu cụ thể và xin hướng xử lý; không tự giảm chỉ tiêu đề cương. Khi dữ liệu đạt, train hai detector cùng split, chọn bằng val và đánh giá test độc lập.
5. **Báo cáo:** viết Chương 1 và phần thiết kế/quy trình dữ liệu Chương 2 từ bằng chứng hiện có; Chương 3 chỉ ghi số đo thật. Giữ nguyên CLO/PI, mục 8 và header biểu mẫu.

# Bộ diễn tập H02 — 01/12/2026

Máy hiện tại là máy bảo vệ theo xác nhận của sinh viên. Dùng checkpoint **yolov8s_trafficcam_run35_v2_best.pt**. Sáu cảnh phát triển đã nằm trong menu video thật; cảnh Ninghai được giữ riêng trong hồ sơ nguồn mới. Các thời điểm dưới đây là **giây của clip**, không phải giờ CCTV hay thời gian nguồn toàn bản tổng hợp.

[Mở danh sách phát 7 kết quả](watch-results.m3u) bằng VLC trên máy hiện tại.

## Xem kết quả đã chạy

- [North Miami — vượt đỏ 4,7047 giây](../Defense_Pair_20261130/red-01-north-miami/red-01-north-miami-s-v1/annotated.mp4): xe xám bên cạnh hai xe dừng; s phát đúng xe, n bỏ sót.
- [West Miami — vượt đỏ 4,8048 giây](west-roi-v2/defense-west-miami-s/annotated.mp4): xe bạc; ROI v2 sửa vị trí đầu đèn. Lượt v1 không cảnh báo do lấy nhầm tán cây vẫn được giữ.
- [Aventura — vượt đỏ 4,63797 giây](runs/defense-aventura-s/annotated.mp4): xe đỏ sẫm; s có cảnh báo, n bỏ sót.
- [Sarasota — vượt đỏ 5,2052 giây](runs/defense-sarasota-s/annotated.mp4): SUV xám; n cũng phát tại 5,27193 giây.
- [M4 — ngược chiều 3,52 giây](../Defense_Pair_20261130/wrong-01-m4/wrong-01-m4-s-v1/annotated.mp4): xe đỏ chạy về camera đối dòng xe tải vàng trên cùng phần đường; n phát tại 2,28 giây.
- [Đường phân cách SO-TAD 50 — ngược chiều 0,60 giây](divided-zone-v2/defense-divided-road-s/annotated.mp4): SUV tối màu đi về camera. Vùng v2 loại phần đường đối diện hợp lệ; giữ kết quả v1 để phân tích cảnh báo sai. n phát tại 0,68 giây. Nguồn 640×480, có va chạm, không phải HD.
- [Ninghai — ngược chiều 2,002 giây](clear-source-runs/ninghai-wrong-s/annotated.mp4): SUV trắng sát dải phân cách đi về camera, sedan trắng trên cùng phần đường đi xa. Nguồn 1280×720; n bỏ sót. [Video đầu vào](../../data/event-review-clear-20261201/ninghai-wrong.mp4), [cấu hình](../../data/event-review-clear-20261201/ninghai-wrong.config.json), [nhãn tạm trước suy luận](../../data/event-review-clear-20261201/ninghai-wrong.review.json).

Bốn cảnh vượt đỏ thuộc **một bản tổng hợp ATS 2015**; ba cảnh ngược chiều thuộc ba nhóm vụ việc. Không dùng số cảnh này tính độ chính xác, F1 hoặc khẳng định áp dụng tốt tại Việt Nam. Nhãn Ninghai là quan sát AI chưa được người độc lập phân xử; timestamp nhãn tạm 1,001 giây là mốc quan sát chuyển động, trong khi H02 cảnh báo sau tích lũy track tại 2,002 giây. Không sửa nhãn sau chạy để khớp dự đoán.

## Diễn tập trên máy bảo vệ

Đã thực hiện qua trình duyệt với runtime riêng `runtime/defense-rehearsal-20261201`, localhost cổng 8012: chọn preset North Miami → chạy s → phát đồng bộ gốc/kết quả → mở ảnh/clip → xác nhận kèm ghi chú → tải JSON/CSV. Khởi động lại server, kết quả và trạng thái duyệt vẫn còn. Tiếp tục tải M4 bằng nút upload → dán/lưu cấu hình → phân tích → mở kết quả → xác nhận. Hai job xử lý đủ 225 và 205 khung, lần lượt đúng car #38 và #4.

[Biên nhận API](ui-rehearsal-api-receipt.json), [CSV tải qua giao diện](ui-evidence/events.csv), [JSON tải qua giao diện](ui-evidence/predicted-events.json), snapshot DOM sau khởi động lại và sau duyệt M4 ở `ui-evidence/`. Ảnh trình duyệt đã lưu tại `../playwright/`; ảnh cuối M4 chưa chụp được do lỗi công cụ cấp quyền, không coi đó là lỗi chạy ứng dụng. Không có thử nghiệm trên máy thứ hai vì sinh viên dùng chính máy hiện tại.

Để trình bày: mở `Start-TrafficLab.cmd`, chọn s-v2 và preset North Miami/M4; dùng kết quả đã chuẩn bị khi cần tránh thời gian chờ CPU. Với Ninghai, tải input ở liên kết trên và nhập đúng cấu hình tương ứng. Giữ watermark/nguồn CCTV, không dùng bản có polygon/cảnh báo tác giả làm đầu vào thô. Đầu ra H02 chỉ là **nghi vi phạm**, cần người duyệt.

## Kiểm thử nguồn mới và phần còn thiếu

- [Nhóm Kingsport/M25](../../data/event-review-20261201/manifest.json) được ghi hash nhãn/cấu hình trước suy luận: hai clip nghi sự kiện và hai đoạn bình thường 3 giây, cùng hai nhóm nguồn. Cả n/s đều không phát sự kiện trong tám lượt; giữ nguyên các ca bỏ sót. Hai đoạn bình thường tổng 6 giây quá ngắn để kết luận tỷ lệ báo sai thấp.
- [Bộ nguồn sạch mở rộng v2](../../data/event-review-v2-20261201/manifest.json) (2.418 khung ban đầu + 3.600 khung hiệu chỉnh vạch Canmore, 4 nhóm nguồn độc lập, giữ hash `pre-inference-freeze.json`):
  - **Boynton Beach (`boynton-red`, 1280×720, 147 khung):** cả `s-v2` (`car #12`, `1,2346s`, conf `0,872`) và `n-v2` (`car #10`, `1,2346s`, conf `0,891`) đều cảnh báo đúng xe SUV đỏ đậm vượt đèn đỏ, `0/147` khung đèn `unknown` thô, bỏ qua hai xe con đang dừng.
  - **Aurora 0010 (`aurora-red-0010`, 720×480, 330 khung):** sương mờ nén làm độ bão hòa đèn đỏ dưới ngưỡng HSV (`S < 90`), khiến `326/330` khung thô trả `unknown` và cả `s/n` đều xuất `0` cảnh báo (giữ đúng thiết kế an toàn fail-closed).
  - **Ninghai (`ninghai-wrong`, 1280×720, 141 khung):** `s-v2` cảnh báo xe SUV trắng đi ngược chiều ở `2,002s`; `n-v2` bỏ sót.
  - **Chu kỳ bình thường dài Canmore (`canmore-normal-60s`, 1280×720, 1.800 khung = 60,0s, `Zenodo 14041920 CC-BY-4.0`, đủ pha xanh→vàng→đỏ→xanh):** đèn đọc sạch (`99,3%` khung có màu, chỉ `13` khung thô `unknown` lúc chuyển pha). Ở cấu hình v1 (`stop_line` đặt sát bóng đầu xe đang đỗ), cả `s` (`18,667s`) và `n` (`19,100s`) phát `1` cảnh báo sai do dao động hộp `~0,002` (~1,6 pixel); sau khi đưa vạch ra sát mép giao lộ thực tế ([cấu hình hiệu chỉnh curb v2](canmore-stopcurb-v2/camera.json), [tổng hợp](canmore-stopcurb-v2/run-summary.json)), cả `s-v2` (`455,0s`) và `n-v2` (`262,1s`) đều đạt **`0 / 1.800` cảnh báo sai** qua trọn chu kỳ 60 giây.
- Cả ba manifest review **đều đang giữ `locked=false`, `human_adjudication=pending`**, chưa phải test độc lập đã ký phân xử; xem ảnh tổng hợp [event-v2-review-20261201.jpg](../../docs/figures/event-v2-review-20261201.jpg).

[Biên bản tổng hợp](completion-audit.json) lưu mọi run/audit và kiểm tra hash sau chạy; không thay checkpoint, ngưỡng luật hoặc engine. Bộ kiểm thử phần mềm cập nhật đạt **289/289 Python, 5/5 JavaScript**. Việc còn lại duy nhất để chốt F1 độc lập 100% là con người xem ảnh/clip theo [bảng kiểm phân xử nhanh](../../docs/ADJUDICATION_CHECKLIST_20261201.md), đổi `human_adjudication` sang `verified` và khóa manifest bằng `--strict-adjudication`.

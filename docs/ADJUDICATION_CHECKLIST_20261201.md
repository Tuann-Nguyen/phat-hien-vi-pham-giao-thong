# Bảng kiểm Phân xử Nhãn Sự kiện Nhanh (Cập nhật hoàn tất 07/12/2026)

Tài liệu này lưu kết quả rà soát và ký xác nhận trực tiếp của sinh viên **Nguyễn Đắc Tuấn** ngày **07/12/2026** qua `/annotate.html` và ảnh lưới tọa độ gốc nhằm chốt **PI 1.2 / 3.1 / 3.2** trên bộ kiểm chứng nguồn sạch v2 ([event-v2-review-20261201.jpg](figures/event-v2-review-20261201.jpg), [manifest khóa v2](../data/event-test-v2/manifest.json)).

> **Nguyên tắc đã tuân thủ:** Chỉ sau khi con người xem trực tiếp video/khung gốc mới lập nhãn `verified` tách riêng tại `data/event-test-v2/ground_truth/` (giữ nguyên hash tiền suy luận trong `data/event-review-v2-20261201/pre-inference-freeze.json`). Trong quá trình đối chiếu khung gốc, `aurora-red-0010` được phát hiện có xe bán tải trắng dừng hợp lệ (`f=290..329`) và xe SUV tối màu rẽ phải khi đèn đỏ (`~7,1s`) không đủ căn cứ biển cấm rẽ phải, nên đã chuyển `rejected` khỏi positive GT chính thức và giữ lại làm ca phân tích giới hạn tín hiệu mờ `S < 90`.

## 1. Bảng kết quả phân xử đã ký (07/12/2026)

| Mã clip | Bộ nguồn & tệp xem | Kết luận phân xử bằng mắt | Trạng thái khóa | Kết quả chạy `n/s-v2` & xử lý trong `event-test-v2` |
|---|---|---|---|---|
| `ota-monon-wrong-way` | `event-test` · [window.jpg](../output/OTA_Monon_review/window.jpg) · [sidecar](../data/event-test/ota-monon-adjudication-20261129.json) | Giữ `disputed` (`320×180` không loại trừ xe lùi ra đường chính). | `disputed` (khóa cũ v1) | Giữ `disputed`; `--strict-adjudication` chặn manifest v1 và không dùng F1 phụ thuộc ca này. |
| `canmore-normal-60s` | `event-test-v2` · `data/event-review-v2-20261201/canmore-normal-60s.mp4` (`60,0s`, `CC-BY-4.0`) | Sinh viên xem đủ 60s xác nhận không có sự kiện vi phạm (`events: []`); xe dừng đúng khi đèn đỏ, đi hợp lệ khi đèn xanh. | `verified` (`accepted`, normal) | **Đánh giá mù v1:** `1` FP (`18,667s`/`19,1s`) do vạch chạm bóng xe đỗ. **Độ nhạy vạch `canmore-stopcurb-v2`:** **`0/1.800` FP** trên cả `n` và `s`. |
| `boynton-red` | `event-test-v2` · `data/event-review-v2-20261201/boynton-red.mp4` (`1280×720`, `4,905s`) | SUV đỏ đậm cắt vạch dừng trắng tại khung `f=34` (`1,134s`, `[0,50; 0,64]`) khi đèn đỏ sáng rõ và hai xe bên cạnh đứng yên. | `verified` (`accepted`, `red_light`) | Cả **`s-v2` (`car #12`, `1,2346s`, `0,872`) và `n-v2` (`car #10`, `1,2346s`, `0,891`)** đều đạt **`TP=1`**. |
| `ninghai-wrong` | `event-test-v2` · `data/event-review-v2-20261201/ninghai-wrong.mp4` (`1280×720`, `4,705s`) | SUV trắng sát dải phân cách chạy tiến về camera ngược dòng xe đi xa (`f=42`, `1,401s`, `[0,567; 0,522]`). | `verified` (`accepted`, `wrong_way`) | **`s-v2`** đạt **`TP=1`** (`2,002s`); **`n-v2`** bỏ sót (`FN=1`). |
| `aurora-red-0010` | `event-review-v2` · `data/event-review-v2-20261201/aurora-red-0010.mp4` (`720×480`, `11,0s`) | Rà khung gốc `f=126..329`: xe trắng dừng trước vạch (`f=290..329`), SUV tối rẽ phải (~`7,1s`) thiếu căn cứ cấm rẽ phải; đèn mờ `S<90` (`326/330` khung `unknown`). | `rejected` trong `event-test-v2` | Loại khỏi positive GT chính thức; giữ trong phân tích sai số tín hiệu `fail-closed`. |
| `kingsport-red` & `m25-wrong` | `event-review-20261201` (`320×240` & `640×480`) | Sinh viên chọn giữ riêng trong phần phân tích lỗi (không đưa vào tập khóa `event-test-v2`). | Không gộp `test_locked_v2` | Cả `n/s` đạt `0` cảnh báo (dao động `unknown` 1 khung ngay vạch & nhiễu bước `0,0001`). |

## 2. Xác nhận cổng nghiêm ngặt & kết quả đánh giá v2 (07/12/2026)

1. Lệnh kiểm tra cổng `validate_event_test_manifest.py data/event-test-v2/manifest.json --strict-adjudication` trả về **`"valid": true`, `"locked": true`, `"adjudicated_clean": true`**, `accepted_count=3`, `source_groups=3`, `normal_video_count=1`, `errors=[]` (exit code `0`).
2. Kết quả chấm bằng `scripts/evaluate_events.py` lưu tại [event_test_v2_summary.json](../output/Event_Test_v2_20261207/event_test_v2_summary.json):
   - **Lượt chạy mù tiền suy luận (cấu hình v1 chưa chỉnh vạch Canmore, `2.088` khung):** `s-v2` (`4,003 FPS` CPU) đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`) và ngược chiều `TP=1/FP=0/FN=0` (`F1=1,0000`); `n-v2` (`7,645 FPS` CPU) đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`) và ngược chiều `TP=0/FP=0/FN=1` (`F1=0,0000`).
   - **Đối chứng độ nhạy vạch Canmore (`canmore-stopcurb-v2`, đặt vạch ra mép ngã tư thực tế):** `s-v2` đạt `F1=1,0000` cả vượt đỏ (`0/1.800` FP) lẫn ngược chiều; `n-v2` đạt vượt đỏ `F1=1,0000` và ngược chiều `F1=0,0000`. Ghi rõ đây là tập khóa quy mô nhỏ (`3` clip 720p, mỗi lớp `1` sự kiện dương tính + `60s` bình thường).

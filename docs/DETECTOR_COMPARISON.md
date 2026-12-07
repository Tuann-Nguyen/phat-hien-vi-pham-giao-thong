# So sánh hai detector theo đề cương H02

## Đối chiếu hai cảnh demo mới ngày 30/11/2026

Chạy n/s `run35-v2` với cùng video, ByteTrack và cấu hình camera lưu trước suy luận; không đổi ngưỡng sau khi xem dự đoán. Đây là **phát triển/demo, không phải test độc lập hoặc F1 mới**. Hồ sơ `output/Defense_Pair_20261130/run-summary.json`, `visual-review.json` và ảnh sự kiện:

- North Miami (225 khung, 720p): s phát một `red_light` đúng xe xám `car #38` tại **4,7047 giây**, CPU **3,199 FPS**; n không phát sự kiện, **7,795 FPS**. Đèn raw 219 khung red, 6 unknown; unknown không bị ép đỏ. Tracks n không có chuỗi xe mục tiêu quanh vạch. Khảo sát detector n riêng trên năm khung cho nhãn xe dao động car/other_vehicle; chưa khẳng định nguyên nhân duy nhất, không đổi lớp để làm đẹp kết quả.
- M4 (205 khung, 854×480): s phát một `wrong_way` đúng xe đỏ `car #4` tại **3,52 giây**, **4,525 FPS**; n đúng xe đỏ `car #5` tại **2,28 giây**, **7,465 FPS**. Thời điểm cảnh báo khác nhau do chuỗi quan sát, không mặc định cảnh báo sớm hơn là chính xác hơn. Không có cảnh báo cho xe đi đúng chiều ở phần đường đối diện trong các lượt này.

Tổng bốn lượt xử lý/giải mã đầu ra khớp 860/860 khung. Ảnh minh chứng đã đối chiếu bằng mắt; không có nhãn thời gian độc lập để chấm chỉ số. Cặp này ủng hộ ưu tiên bản s khi demo cả hai hành vi, không chứng minh mô hình tốt trên mọi camera hoặc có tốc độ thời gian thực. Giữ điểm detector và đính chính event-test phía dưới tách biệt.

> **Đính chính sau phản hồi sinh viên ngày 29/11/2026:** ca `ota-monon-wrong-way` đang bị tranh luận vì SUV có thể đang lùi/đi ra đường chính; ảnh 320×180 và hướng dịch chuyển tâm hộp chưa đủ xác nhận hướng đầu xe hoặc phân biệt thao tác lùi. Rút kết luận “bắt đúng SUV ngược chiều”. Các TP/Recall/F1 `wrong_way` của tập event-test bên dưới phụ thuộc ca dương tính này nên **chưa được dùng làm kết quả đã xác nhận hoặc chứng minh sẵn sàng bảo vệ**. Giữ số cũ để truy vết, không âm thầm đổi nhãn/test hay tính lại điểm đẹp hơn. Chỉ số detector Viaduct không bị đính chính này tác động. Hồ sơ tranh luận: `data/event-test/ota-monon-adjudication-20261129.json`.

Phục vụ PI 2.2, 3.1 và 3.2. Hai detector (`YOLOv8n` và `YOLOv8s`) đã được tinh chỉnh và đối chiếu xuyên suốt qua **Baseline `run30`**, **Pha 1 `run35-801010`**, và **Pha 2 tối ưu `run35-v2` (`trafficcam-801010-v2`)**, hoàn tất cả đánh giá duy nhất trên tập **`test` độc lập (`Viaduct`, 232 ảnh / 3.855 hộp)** và tập **`event-test` đã khóa** ngày 29/11/2026.

## Kết quả validation & test độc lập dùng cho Chương 3

### Đánh giá duy nhất trên tập `test` bị khóa (`Viaduct`, 232 ảnh / 3.855 hộp · 29/11/2026)

Chạy bằng `scripts/evaluate_detectors.py --split test --device cpu --per-group` sau khi đóng băng toàn bộ trọng số Pha 1 (`run35`) và Pha 2 (`run35-v2`):

| Mô hình | Precision | Recall | mAP@0,50 | mAP@0,50:0,95 | `car` mAP@0,50 | `motorcycle` mAP@0,50 | CPU inference |
|---|---:|---:|---:|---:|---:|---:|---:|
| `YOLOv8n_run35` (Pha 1, 2 lớp) | 0,6844 | 0,4383 | 0,5091 | 0,3277 | 0,5807 | 0,4374 | 78,7 ms/ảnh |
| `YOLOv8s_run35` (Pha 1, 2 lớp) | 0,7366 | 0,5046 | 0,5670 | 0,3695 | 0,5721 | 0,5619 | 194,6 ms/ảnh |
| `YOLOv8n_run35-v2` (Pha 2, 4 lớp) | 0,7514 | 0,4741 | **0,5558** *(+4,67 đpt)* | 0,3486 | 0,6094 | **0,5021** *(+6,47 đpt)* | **74,4 ms/ảnh** |
| **`YOLOv8s_run35-v2`** (Pha 2, 4 lớp) | **0,7698** | **0,5316** | **0,6126** *(+4,56 đpt)* | **0,4169** *(+4,74 đpt)* | **0,6477** | **0,5775** | 193,1 ms/ảnh |

- **Kết luận khái quát hóa ngoài phân phối:** Gói Pha 2 (`4` lớp + `150` ảnh `AAU` + `AdamW` + `mixup` + `Albumentations`) cải thiện đồng loạt mọi chỉ số trên camera dưới gầm cầu vượt `Viaduct` chưa từng thấy khi huấn luyện, trong khi `YOLOv8s_run35-v2` dẫn `YOLOv8n_run35-v2` +5,68 điểm `mAP@0,50` với đánh đổi ~2,6× thời gian suy luận đơn ảnh CPU. Hồ sơ: [Pha 1 Viaduct JSON](../output/Detector_Eval_Test_Viaduct_20261129/phase1_run35/20261129T151246Z-4264a433/comparison.json) · [Pha 2 Viaduct JSON](../output/Detector_Eval_Test_Viaduct_20261129/phase2_run35v2/20261129T151742Z-07d7f969/comparison.json).

### Đánh giá sự kiện độc lập trên tập khóa `data/event-test/manifest.json` (`4` clip / `825` khung / `3` nguồn · 29/11/2026)

| Cấu hình (`ByteTrack`) | FPS CPU (tổng) | Vượt đỏ (TP/FP/FN -> F1) | Ngược chiều (TP/FP/FN -> F1) | Bình thường (326 khung) | Kiểm chứng trực quan ảnh snapshot |
|---|---:|---:|---:|---:|---|
| `YOLOv8n_run35-v2` | **6,799** (121,3s) | 1 / 0 / 0 → 1,000 | 1 / 0 / 0 → 1,000 | `0 FP` | Bắt chuẩn `OTA wrong-way #1` (`5,20s`); riêng `video6` sót xe máy xa khiến `car #5` cắt ngang khớp nhầm GT (`proxy match`). |
| `YOLOv8s_run35-v2` | 3,268 (252,4s) | 0 / 1 / 1 → 0,000 | 1 / 1 / 0 → 0,667 | `0 FP` | Bắt chuẩn `OTA wrong-way #4` (`4,30s`, lệch `0,20s`/`0,014`); ở `video6` bắt đúng **`motorcycle #37 (0,932)`** nhưng bị ID switch `#16→#37` sau `car #9` nên cắt trễ (`0,652` lệch `0,117 > 0,10`) và mũi `car #9` chạm biên trên vùng (`1 FP`). |

- **Kiểm chứng vận hành 600 giây đủ luật (`Idiap` 3.000 khung CPU):** `YOLOv8s_run35-v2` hoàn tất **`3.000/3.000` khung** (`1.293,624s` = `2,319 FPS`, RSS `544,1 MiB`), `20.480` quan sát (`0` rò rỉ lớp phụ), `0` cảnh báo `red_light` khi đèn `unknown`, và **`repeated_track_events = {}` (`0` lặp ID so với `4` ở `run30`)**. Hồ sơ: [event_test_summary.json](../output/Event_Test_Run35_v2_20261129/event_test_summary.json) · [Idiap v2 audit.json](../output/Idiap_runtime_run35_v2_s_20261129/audit.json).

### Cập nhật Pha 2 (`run35-v2` · tối ưu 4 lớp train + `AAU 150` + `RFS 3×` + `AdamW lr0=0,0004` · 29/11/2026)

Giữ nguyên **100% từng byte** `val=242` (`721 car + 795 motorcycle`, `0` ảnh nền) và khóa `test=232` (`Viaduct`), mở rộng `train` lên `1.933` ảnh (`2.173` dòng sau `RFS 3×` cho xe máy `Mumbai`) với `4` lớp (`car, motorcycle, person, other_vehicle`) và `Albumentations (traffic-domain-v2)`. Hồ sơ xác thực tại [COLAB_RUN35_V2_REVIEW_20261129.md](history/COLAB_RUN35_V2_REVIEW_20261129.md):

| Mô hình (`run35-v2`) | Best / Stop ep | Precision | Recall | mAP@0,50 | mAP@0,50:0,95 | `motorcycle` mAP50 / R | `NoidaSW` (137) | `NT2` (30) | `UCF` (75) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **YOLOv8n_run35-v2** (`be7f04ec…`) | 3 / 15 | 0,8487 | 0,6864 | **0,7943** *(+6,35 đpt)* | 0,5635 | 0,7457 / 0,5628 | 0,9652 | 0,5329 | **0,3445** *(2,38×)* |
| **YOLOv8s_run35-v2** (`40cde1dc…`) | **8** / 20 | **0,9167** | **0,7538** | **0,8699** *(+10,63 đpt)* | **0,6579** | **0,8540 / 0,7286** | **0,9883** | **0,6586** | **0,4567** *(2,28×)* |

- **Điểm cải thiện nổi bật so với Pha 1 `run35-801010`:** `YOLOv8s_run35-v2` vượt chuẩn phấn đấu `mAP@0,50 ≥ 0,80` (`0,8699`), kéo Recall xe máy tăng **+17,41 đpt** (`0,5545 → 0,7286`), giảm xe máy bị bỏ sót xuống nền **`125 → 50` (-60,0%)**, tách gọn xe ba bánh `Auto` / tải / buýt sang `other_vehicle` và người đi bộ sang `person` (giảm FP nền vào `car+motorcycle` `-41,0%` ở `n` và `-16,5%` ở `s`), chặn triệt để đà nổ `val/cls_loss` (`0,8966` ở ep 7, `1,0390` ở ep 20).

#### Đối chiếu sự kiện Post-R1 & Post-H1/H2 (`run35-v2` sau cài vào `models/` · 29/11/2026)

Chạy trên đúng 8 clip phát triển (`1.177` khung hình, đã vá `H2` lọc `classes=[0, 1]` trong `model.track()` và `H1` `track_buffer`; [benchmark_summary.json](../output/Event_Benchmark_Run35_v2_20261129/benchmark_summary.json)):

| Mô hình & Tracker | FPS CPU | Đỏ (TP/FP/FN) | F1 Đỏ | Ngược (TP/FP/FN) | F1 Ngược | Quan sát `tracks.jsonl` & ảnh minh chứng |
|---|---:|---:|---:|---:|---:|---|
| `YOLOv8n_run35-v2` + ByteTrack | **7,961** | 1 / 0 / 2 | 0,500 | 0 / 1 / 2 | 0,000 | Bắt `IIHS scene-3` đúng lớp `car` (`1,335s #16`, `0,581`); bắt `Medical Drive #15` tại `14,3s` (sớm hơn neo GT `15,628s ± 1,0s`); `0 FP` trên 3 clip bình thường. |
| `YOLOv8s_run35-v2` + ByteTrack | 3,818 | 1 / 0 / 2 | 0,500 | 0 / 1 / 2 | 0,000 | Sửa nhầm lớp ở `scene-3` thành **`car #5`** (`0,764`); theo dõi `scene-1` `8` khung liên tục (`f=12..19`); bắt thật `Medical Drive #27` (`0,870`) tại **`14,4s`** (ngoài cửa sổ `±1s` của neo `15,628s`). Mất `scene-2` vì `f=16, 19..22` VHS mờ bị phân vào `other_vehicle` trước lọc `H2`. |
| `YOLOv8s_run35-v2` + OC-SORT | 3,807 | 1 / 0 / 2 | 0,500 | 0 / 1 / 2 | 0,000 | Cùng kết quả với `ByteTrack` do `scene-3` `car #5` đạt `0,764` không cần vòng 2. |
| `YOLOv8s_run35-v2` + ByteTrack (`conf=0,25`) | 3,893 | 1 / 0 / 2 | 0,500 | 0 / 1 / 2 | 0,000 | Kết quả sự kiện y hệt; `0 FP` trên 3 clip bình thường. |

### Cập nhật Pha 1 (`run35-801010` · split sạch `79,0% / 10,7% / 10,3%` · 27/11/2026)

Trên bộ tách nhóm nguồn `trafficcam-801010-v1` (`1.783 train` `BLR + Mumbai` / `242 val` `NoidaSW + NT2 + UCF` / `232 test` `Viaduct` khóa kín), cả `YOLOv8n` và `YOLOv8s` được huấn luyện trên Tesla T4 (`AdamW(lr0=0,001667, wd=0,0005)`, `batch=8`, `patience=10`, dừng sớm ở epoch 12–13; checkpoint tốt nhất ở epoch 2 và 3). Hồ sơ xác thực tại [COLAB_RUN35_REVIEW_20261127.md](history/COLAB_RUN35_REVIEW_20261127.md):

| Mô hình (`run35-801010`) | Best epoch | Precision | Recall | mAP@0,50 | mAP@0,50:0,95 | `NoidaSW` (137 ảnh) | `NT2` (30 ảnh) | `UCF` (75 ảnh) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **YOLOv8n_run35** (`c5b78d04…`) | 2 / 12 | 0,8353 | 0,6533 | 0,7308 | 0,5314 | 0,9625 | 0,5485 | 0,1446 |
| **YOLOv8s_run35** (`0b7add76…`) | 3 / 13 | **0,8658** | **0,6649** | **0,7636** | **0,5758** | 0,9414 | **0,6217** | **0,2004** |

*(Ghi chú chẩn đoán: `YOLOv8s_run35` có `motorcycle Recall = 0,5545`, `val/cls_loss` tăng vọt +101% sau epoch 3 và phát sinh `18.136` hộp nền sai do xe `Auto`/người đi bộ chưa có lớp phụ và `BLR` giữ `99,19%` xe máy tập `train`. Vì vậy, đồ án giữ nguyên từng byte `val=242` và `test=232` để triển khai gói Pha 2 `run35-v2` trong [H02_Colab_801010_v2.ipynb](../output/H02_Colab_801010_v2.ipynb) trước khi chấm `test`.)*

#### Đối chiếu sự kiện Post-R1 (`run30` vs `run35`, `ByteTrack` vs `OC-SORT` · 28/11/2026)

Sau khi vá fail-closed `SignalSmoother` (`R1`), dung sai biên số thực `max_track_gap` và bổ sung tùy chọn `tracker_type`, cả 4 bộ trọng số hiện có cùng phép thử đối chứng `OC-SORT` được chạy lại trên đúng 8 clip phát triển (`1.177` khung hình, [benchmark_summary.json](../output/Event_Benchmark_PostR1_20261127/benchmark_summary.json)):

| Mô hình & Tracker | FPS CPU (tổng) | Vượt đèn đỏ (TP/FP/FN) | P / R / F1 (Đỏ) | Ngược chiều (TP/FP/FN) | P / R / F1 (Ngược) | Nhận xét chẩn đoán xác minh ảnh |
|---|---:|---:|---:|---:|---:|---|
| `YOLOv8n_run30` + ByteTrack | **6,211** (189,49s) | **2 / 0 / 1** | **1,000 / 0,667 / 0,800** | **1 / 0 / 1** | **1,000 / 0,500 / 0,667** | Bảo toàn toàn bộ TP `IIHS scene-2/3` và `Medical Drive` sau vá R1; `0 FP`. |
| `YOLOv8s_run30` + ByteTrack | 3,835 (306,93s) | 0 / 0 / 3 | — / 0,000 / 0,000 | **1 / 0 / 1** | **1,000 / 0,500 / 0,667** | Mất phát hiện trên VHS `IIHS scene-2/3` do quá khớp `TrafficCAM` `run30`. |
| `YOLOv8n_run35` + ByteTrack | 5,848 (201,28s) | 1 / 0 / 2 | 1,000 / 0,333 / 0,500 | 0 / 1 / 2 | 0,000 / 0,000 / 0,000 | Bắt đúng xe tối `Medical Drive #39` nhưng kích hoạt sớm tại `14,3s` (lệch `1,328s > 1,0s` so với mốc neo muộn `15,628s`); mất `IIHS scene-2`. |
| **`YOLOv8s_run35` + ByteTrack** | 2,657 (442,95s) | **2 / 0 / 1** | **1,000 / 0,667 / 0,800** | **1 / 0 / 1** | **1,000 / 0,500 / 0,667** | Khôi phục cả `IIHS scene-2` (`0,734s #8`) lẫn `IIHS scene-3` (`1,335s #11`), `0 FP` cả 8 clip; lưu ý xe đỏ gầm cầu `scene-3` vẫn bị phân loại nhầm nhãn lớp `motorcycle #11`. |
| `YOLOv8s_run35` + **OC-SORT** | 3,280 (358,80s) | 1 / 0 / 2 | 1,000 / 0,333 / 0,500 | **1 / 0 / 1** | **1,000 / 0,500 / 0,667** | Dùng cùng trọng số `YOLOv8s_run35` nhưng bỏ sót `IIHS scene-3` dưới bóng gầm cầu do cấu hình `ocsort.yaml` mặc định tắt vòng ghép độ tin cậy thấp (`use_byte: False`). |

> **Kết luận thuật toán cho Chương 3:** `ByteTrack` hai giai đoạn (`track_low_thresh = 0,10` khi `confidence_threshold = None`) vượt trội hơn `OC-SORT` một ngưỡng (`0,800` so với `0,500` F1 vượt đỏ) trên đoạn che khuất/bóng tối; đồng thời lỗi phân lớp `motorcycle #11` của `YOLOv8s_run35` trên ô tô đỏ dưới gầm cầu khẳng định tính cấp thiết của gói Pha 2 `run35-v2`.

### Cập nhật sau lượt Colab 25/11/2026 (đã thu đủ hồ sơ `run30-20261125T024123Z`)

Đã tải đủ 34 tệp từ Drive về [output/Colab_Run30_20261125](../output/archive/Colab_Run30_20261125) và đối chiếu khớp SHA-256 của cả hai `best.pt` với `*-binding-completed.json`. Cả `YOLOv8n` và `YOLOv8s` đều chạy đủ **30/30 epoch** trên Tesla T4 (`patience=10`, `batch=8`, `imgsz=640`, `seed=42`, checkpoint tốt nhất tại **epoch 20** cho cả hai mô hình).

#### 1. So sánh trên tập Validation (137 ảnh NoidaSW / 919 hộp, `evaluate_detectors.py` CPU)

| Mô hình | Precision | Recall | mAP@0,50 | mAP@0,50:0,95 | Car mAP50-95 | Motorcycle mAP50-95 | T4 inference | CPU val inference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **YOLOv8n_run30** (`60dcc082…`) | 0,912 | 0,925 | 0,966 | 0,791 | 0,888 | 0,695 | 4,7 ms/ảnh | 75,2 ms/ảnh |
| **YOLOv8s_run30** (`0ac98a6b…`) | **0,974** | **0,954** | **0,985** | **0,836** | **0,921** | **0,750** | 5,4 ms/ảnh | 185,9 ms/ảnh |

#### 2. So sánh trên tập Diagnostic-Test (75 ảnh UCF / 333 hộp, góc máy chưa thấy khi train)

| Mô hình | Precision | Recall | mAP@0,50 | mAP@0,50:0,95 | Car mAP50-95 | Motorcycle mAP50-95 |
|---|---:|---:|---:|---:|---:|---:|
| **YOLOv8n_run30** | 0,184 | 0,190 | 0,078 | 0,032 | 0,045 | 0,019 |
| **YOLOv8s_run30** | **0,397** | **0,352** | **0,326** | **0,175** | **0,114** | **0,237** |

*(Lưu ý: 75 ảnh UCF đã được xem khi chọn dữ liệu nên chỉ dùng làm đối chiếu diagnostic khác góc máy, không gọi là test độc lập cuối. Kết quả cho thấy `YOLOv8s` khái quát sang góc máy mới tốt hơn rõ rệt — gấp ~4,2 lần mAP50 và ~5,5 lần mAP50-95 so với `YOLOv8n`.)*

#### 3. Tốc độ toàn chuỗi CPU trên 2 đoạn Quang Trung (360 khung, 1280×720, ByteTrack + ghi H.264)

| Trọng số | Dung lượng | Đoạn A (s) | Đoạn B (s) | FPS gộp | Lượt quan sát (car / motorcycle) |
|---|---:|---:|---:|---:|---|
| **YOLOv8n_run30** | 6,18 MiB | 32,093 | 21,874 | **6,671 FPS** | 3.432 (1.495 / 1.937) |
| **YOLOv8s_run30** | 21,45 MiB | 48,426 | 42,536 | 3,958 FPS | **4.334** (1.374 / **2.960**) |

**Lựa chọn mô hình bàn giao:** chọn **`YOLOv8s_run30` (`models/yolov8s_trafficcam_run30_best.pt`)** làm mô hình ưu tiên về chất lượng phát hiện (vượt trội trên `val` ở cả hai lớp, khái quát tốt hơn trên góc máy lạ và phát hiện nhiều hơn **+52,8%** lượt xe máy trên video Việt Nam thực tế), trong khi giữ `YOLOv8n_run30` (`models/yolov8n_trafficcam_run30_best.pt`) làm phương án nhẹ hơn ~1,69× khi chạy CPU. Hồ sơ chi tiết: [Val comparison](../output/archive/Detector_Eval_Run30_Val_20261125/20261125T045819Z-4bbd565c/comparison.json) · [DiagTest comparison](../output/archive/Detector_Eval_Run30_DiagTest_20261125/20261125T050109Z-4c131305/comparison.json).

#### 4. Khảo sát độ nhạy ngưỡng `confidence_threshold` trên Validation (137 ảnh / 919 hộp, IoU ≥ 0,50, PI 3.2)

| Mô hình | `conf` | TP | FP | FN | Precision | Recall | F1 (tổng) | F1 (`car`) | F1 (`motorcycle`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YOLOv8n_run30 | 0,15 | 869 | 162 | 50 | 0,8429 | 0,9456 | 0,8913 | 0,8821 | 0,9035 |
| YOLOv8n_run30 | 0,25 | 856 | 112 | 63 | 0,8843 | 0,9314 | 0,9073 | 0,9118 | 0,9013 |
| YOLOv8n_run30 | 0,35 | 843 | 82 | 76 | 0,9114 | 0,9173 | 0,9143 | 0,9253 | 0,9000 |
| YOLOv8n_run30 | 0,50 | 816 | 48 | 103 | 0,9444 | 0,8879 | 0,9153 | 0,9430 | 0,8784 |
| YOLOv8s_run30 | 0,15 | 887 | 57 | 32 | 0,9396 | 0,9652 | 0,9522 | 0,9589 | 0,9441 |
| **YOLOv8s_run30** | **0,25** | **877** | **39** | **42** | **0,9574** | **0,9543** | **0,9559** | **0,9651** | **0,9447** |
| YOLOv8s_run30 | 0,35 | 869 | 32 | 50 | 0,9645 | 0,9456 | 0,9549 | 0,9649 | 0,9429 |
| YOLOv8s_run30 | 0,50 | 857 | 16 | 62 | 0,9817 | 0,9325 | 0,9565 | 0,9715 | 0,9381 |

Ở `conf = 0,25`, `YOLOv8s_run30` đạt cân bằng tốt nhất với **F1 xe máy đạt đỉnh `0,9447`** và F1 tổng `0,9559` (chỉ có 39 FP và 42 FN trên 919 hộp). Trong toàn bộ khoảng `0,15–0,50`, `YOLOv8s_run30` giữ F1 ổn định trên `0,952`, ổn định hơn nhiều so với `YOLOv8n_run30`. [Dữ liệu JSON](../output/archive/Val_Conf_Ablation_20261125/val_conf_ablation.json) · [Biểu đồ](../output/archive/Val_Conf_Ablation_20261125/val_conf_ablation.png).

#### 5. Hiệu chỉnh ByteTrack hai giai đoạn, làm mượt đèn và Benchmark sự kiện 8 clip (`Event_Benchmark_NS_20261125_130849`)

- **Phát hiện khi nối sang ByteTrack:** Khi truyền tường minh `conf=0,25` vào `model.track(tracker='bytetrack.yaml')`, Ultralytics loại bỏ các khung bao có độ tin cậy `[0,10; 0,25)` trước khi đưa vào ByteTrack, làm vô hiệu hóa bước ghép nối giai đoạn 2 (`track_low_thresh=0,10`) trên xe mờ/bóng tối (ví dụ `IIHS scene 3` khung 37 đạt `conf=0,161`, `Medical Drive` đạt `0,246`). Vì vậy, cấu hình mặc định trong `engine.py`/`pipeline.py` đặt `confidence_threshold = None` (không truyền `conf=`, để Ultralytics dùng ngưỡng nội bộ `0,10` nuôi cả hai giai đoạn ByteTrack), bổ sung `SignalSmoother(window=5)` trong `signals.py` và trễ vạch dừng `RedLightConfig.line_margin = 0,01`. Ngưỡng `conf=0,25` vẫn có giá trị tham chiếu cho đánh giá detector ảnh đơn ở Mục 4 và có thể bật tường minh trong JSON từng camera nếu cần.
- **Kết quả benchmark 8 clip đa nguồn (1.177 khung hình tổng hợp, cùng polygon/ROI cố định trước chấm, `work/run_event_benchmark_ns.py`, dùng `max_unknown_gap = 0,15s` và `min_duration = 0,6s`):**

| Mô hình | FPS CPU tổng hợp | Vượt đèn đỏ (TP/FP/FN) | Precision / Recall / F1 (Đỏ) | Đi ngược chiều (TP/FP/FN) | Precision / Recall / F1 (Ngược) |
|---|---:|---:|---:|---:|---:|
| **YOLOv8n_run30** (`60dcc082…`) | **8,534 FPS** (137,921s) | **2 / 0 / 1** | **1,000 / 0,667 / 0,800** | 1 / 0 / 1 | 1,000 / 0,500 / 0,667 |
| **YOLOv8s_run30** (`0ac98a6b…`) | 4,445 FPS (264,763s) | 0 / 0 / 3 | — / 0,000 / 0,000 | 1 / 0 / 1 | 1,000 / 0,500 / 0,667 |

- **Phân tích nguyên nhân từ `tracks.jsonl` và ảnh snapshot (`0 FP` trên cả 8 clip):**
  - **Nhóm bình thường / không vượt đỏ hợp lệ (3 clip):** `njit-cam1-normal-window`, `njit-cam2-normal-tail`, và `jackson-video1-red-cycle` đều trả `0` cảnh báo sai (`FP = 0`) trên cả hai mô hình.
  - **`iihs-redflex-scene-1` (`FN = 1` ở cả hai mô hình):** clip có 1 nhãn GT vượt đèn đỏ đã xác nhận; xe SUV đen chỉ được phát hiện 1 khung lúc `f=15` (`n: 0,406`, `s: 0,663`) rồi mất phát hiện ở `f=16..18`, không đủ tối thiểu 2 khung để ByteTrack khởi tạo track.
  - **`YOLOv8n_run30`:** bắt đúng `iihs-redflex-scene-2` (`0,734s`, `#16`), `iihs-redflex-scene-3` (`1,335s`, `#9`) và `medical-diagnostic` (`15,700s`, `#39`).
  - **`YOLOv8s_run30`:** bắt đúng `medical-diagnostic` (`16,500s`, `#49`, `0 FP`), nhưng trên hai clip VHS `640×360` mờ của `IIHS` bị rớt phát hiện đúng lúc vượt vạch — ở `scene-2`, xe mục tiêu `track_id=17` mất phát hiện tại `f=23..26` rồi khi hiện lại ở `f=27` vùng đèn ROI nhỏ (`~12,8×12,2 px`) đã chuyển `unknown` (`f=25..44`); còn ở `scene-3`, độ tin cậy tụt từ `0,743` (`f=36`) xuống `0,161` (`f=37`) và `0,032` (`f=38 < track_low_thresh = 0,10`), làm `YOLOv8s_run30` đứt track trước vạch dừng (`109` so với `192` quan sát của `n`). Điều này chứng tỏ mAP cao trên ảnh rõ (`NoidaSW`) không tự động bảo đảm thắng trên video VHS nén mờ — chuyên biệt hóa miền (domain specialization) trên ảnh TrafficCAM có thể làm giảm khả năng khái quát ở video mờ kiểu US VHS so với ngay cả COCO pretrained.
  - **`njit-cam1-first-event-window` (`FN = 1` ở cả hai mô hình):** đoạn trích chỉ dài 13 khung (`0,800s` ở `15 FPS`), mất phát hiện ở `f=4..6` và ByteTrack trễ kích hoạt đến `f=9` (`0,600s`), nên thời lượng track liên tục còn lại chỉ `0,200s < min_duration = 0,6s`.
  - Lựa chọn triển khai: giữ `YOLOv8s_run30` làm mặc định ở giao diện web cho dữ liệu phân giải chuẩn và bài toán nhiều xe máy, đồng thời khuyến nghị dùng `YOLOv8n_run30` (nhanh hơn `~1,92×`) khi chạy CPU hoặc video VHS mờ phân giải thấp. Hồ sơ: [Benchmark JSON](../output/archive/Event_Benchmark_NS_20261125_130849/benchmark_summary.json).

#### 6. Kiểm chứng vận hành liên tục 600 giây bật đủ luật (`Idiap_runtime_run30_s_20261125`)

- Chạy `output/Idiap_source_20261123/first-600s-5fps.avi` (`3.000` khung hình, `360×288`, `5 FPS = 600,0 giây` nguồn) với `yolov8s_trafficcam_run30_best.pt`, `detection_only=False`, bật đủ `zones`, `stop_line`, `SignalSmoother(window=5)`, `max_unknown_gap=0,5`, `line_margin=0,01`, `confidence_threshold=None` và chuyển mã H.264:
  - Hoàn tất **`3.000 / 3.000` khung hình** (`frame_delta=0`, thời lượng cuối `599,8s`) trong **`849,001 giây` (`3,534 FPS` CPU)**, đỉnh RSS tiến trình **`532,6 MiB`**, tổng **`16.305` quan sát track** (so với baseline `yolov8n.pt` `detection_only=True`: `381,962s`, `7,854 FPS`, `460,8 MiB`, `2.906` quan sát).
  - Toàn bộ 3.000 khung tại ROI góc phố trả `unknown_signal_frames = {"ped-corner": 3000}` và **sinh `0` sự kiện `red_light`** (xác minh bất biến an toàn khi đèn chưa đọc được).
  - Có **37 cảnh báo `wrong_way`** trong vùng giao lộ thử nghiệm: kiểm tra thực tế từ `jobs.sqlite` và ảnh snapshot xác nhận đây không phải kết quả chính xác để tính F1 vì (a) `33/37` cảnh báo gán nhãn nhầm người đi bộ thành `motorcycle` do tập train TrafficCAM có `0` ảnh nền âm tính và không có lớp `person`; (b) đường Idiap có hai chiều xe thực tế (`car #401` chạy hợp pháp ngược vector chung); và (c) 4 `track_id` (`120`, `1956`, `2037`, `2322`) phát lặp 2 lần do ByteTrack giữ ID qua `track_buffer = 30` khung (`6,0s` ở `5 FPS`) dài hơn ngưỡng xóa trạng thái `max_track_gap = 1,0s` của `engine.py`. Hồ sơ: [Audit 600s](../output/archive/Idiap_runtime_run30_s_20261125/audit.json).

### Lịch sử pilot và kiểm kê trước lượt mới

**Kiểm kê ngày 24/11/2026.** Hai tệp trong `models/` là trọng số pretrained. Hai lượt diagnostic cục bộ có mỗi mô hình một dòng kết quả epoch. Thư mục mang tên `trafficcam-local30-20261121-083433` chỉ có một dòng kết quả của YOLOv8n. Tên thư mục mô tả kế hoạch chạy; bằng chứng hiện có ghi nhận một epoch tại đây. Lượt Colab ba epoch bên dưới là thí nghiệm riêng. Các ảnh UCF trong phần test 75 ảnh của gói pilot đã được xem khi lựa chọn dữ liệu. Do đó, đến lần kiểm kê này, chưa có phép đo detector trên tập test độc lập. [Nhật ký lượt local30](../output/archive/trafficcam-local30-20261121-083433/yolov8n/results.csv) · [Nhật ký diagnostic n](../output/archive/TrafficCAM_Diagnostic_20261119/yolov8n/results.csv) · [Nhật ký diagnostic s](../output/archive/TrafficCAM_Diagnostic_20261119/yolov8s/results.csv) · [Hồ sơ chia tập](history/TRAFFICCAM_SPLIT_DECISION_20261119.md).

Cả hai mô hình bắt đầu từ checkpoint pretrained tương ứng, tinh chỉnh 3 epoch trên Tesla T4 với gói TrafficCAM. Gói có 2.045 ảnh train, 137 ảnh validation và 75 ảnh diagnostic-test. Phép so sánh bên dưới dùng **137 ảnh validation với 919 khung bao** lớp `car` và `motorcycle`.

| Mô hình | mAP@0.50 | mAP@0.50:0.95 |
|---|---:|---:|
| YOLOv8n | 96,31% | 77,90% |
| YOLOv8s | 95,57% | 79,75% |

YOLOv8n dẫn 0,74 điểm phần trăm tại IoU 0,50. Khi lấy trung bình trên các ngưỡng IoU từ 0,50 đến 0,95, YOLOv8s dẫn 1,85 điểm phần trăm. Kết quả cho thấy thứ hạng thay đổi theo tiêu chí đánh giá khung bao. Kết luận chọn mô hình còn cần AP theo lớp, độ trễ toàn chuỗi trên cùng máy và kết quả test độc lập. [Kết quả, notebook và truy vết checkpoint](history/COLAB_PILOT_20261119.md).

### Tốc độ ứng dụng trên hai đoạn Quang Trung

Trên CPU Intel Core i5-8350U, mỗi mô hình pretrained xử lý cùng hai đoạn A và B, mỗi đoạn 6 giây, 180 khung, 1280 × 720. Đã đối chiếu hash đầu vào và phiên bản thư viện giữa hai lượt. Cả hai dùng kích thước suy luận 640, ByteTrack và chế độ chỉ phát hiện và theo dõi. Thời gian tính từ lúc tác vụ bắt đầu xử lý đến khi hoàn tất video H.264, bao gồm ghi nhật ký và chuyển mã. Đọc lại đủ 180 khung ở cả bốn video đầu ra.

| Trọng số gốc | Dung lượng (MiB) | Đoạn A (giây) | Đoạn B (giây) | FPS gộp trên 360 khung |
|---|---:|---:|---:|---:|
| YOLOv8n | 6,25 | 32,500 | 19,675 | 6,900 |
| YOLOv8s | 21,54 | 52,679 | 41,950 | 3,804 |

FPS gộp bằng tổng số khung chia tổng thời gian hai tác vụ. YOLOv8n xử lý nhanh gấp khoảng 1,81 lần trong các lượt đo này. Hai đoạn thuộc cùng một bản ghi, mỗi cấu hình chạy một lượt trên mỗi đoạn ở các thời điểm khác nhau. Số đo mô tả tốc độ quan sát được với trọng số pretrained. Chưa đo độ biến thiên giữa các lượt, tốc độ của trọng số fine-tune khi bật luật sự kiện hoặc độ chính xác trên các clip này. [Nhật ký YOLOv8n](../output/archive/QuangTrung_tracking_20261121_082627/audit.json) · [Nhật ký YOLOv8s](../output/archive/QuangTrung_tracking_20261121_095955/audit.json).

Tái lập từ thư mục gốc bằng `.venv/Scripts/python.exe work/quangtrung_tracking_pilot.py --model yolov8s.pt`. Chọn `--model yolov8n.pt` để chạy cùng quy trình cho bản n. Mỗi lượt ghi vào thư mục mới. [Mô tả hai đoạn video](history/QUANGTRUNG_TRACKING_PILOT.md).

### Phạm vi của kết quả validation

Đối chiếu trực tiếp các tệp nhãn YOLO trong gói đã dùng trên Colab ngày 21/11/2026. Mỗi dòng nhãn đóng góp một hộp. Chiều cao tương đối bằng chiều cao hộp chia cho chiều cao ảnh gốc. Trung vị được tính trên từng hộp của từng lớp, trước khi thay đổi kích thước ảnh. Chỉ đọc nhãn train và validation trong phép đối chiếu này. Manifest trong ZIP có SHA-256 `08d4a8588a70c34c9d4e2e4cd45bdda996af0677fba64d752b78a1c112f67e47`, khớp bản đã dùng để rà soát nhóm nguồn.

| Tập và lớp | Số ảnh có lớp / tổng ảnh | Số hộp | Trung vị chiều cao hộp so với ảnh |
|---|---:|---:|---:|
| Train · ô tô | 2.041 / 2.045 | 25.248 | 2,96% |
| Train · xe máy | 1.249 / 2.045 | 17.307 | 2,64% |
| Validation · ô tô | 137 / 137 | 495 | 11,38% |
| Validation · xe máy | 126 / 137 | 424 | 11,26% |

Tổng 495 + 424 khớp 919 hộp đã đánh giá. Toàn bộ 137 ảnh validation thuộc nhóm giao lộ NoidaSW. Theo trung vị chiều cao tương đối, hộp ô tô ở tập này lớn gấp khoảng 3,8 lần và hộp xe máy lớn gấp khoảng 4,3 lần so với train. So sánh mAP giữa hai mô hình trên cùng cảnh vẫn có giá trị. Để kết luận về xe ở xa hoặc đổi góc camera, cần đối chiếu kết quả theo kích thước và nguồn trong tập độc lập. Chênh lệch kích thước quan sát được chưa chứng minh nguyên nhân của điểm mAP.

Mức độ tập trung dữ liệu cũng khác nhau giữa hai lớp. Riêng nhóm BLR đóng góp 14.970 trong số 17.307 hộp xe máy ở tập train (86,5%). Nhóm Mumbai Urse có 916 ảnh train nhưng chỉ 120 ảnh có nhãn xe máy, tổng cộng 123 hộp. Những con số này mô tả gói nhãn tác giả đã chuyển đổi và giúp lựa chọn cảnh để đánh giá khả năng khái quát. [Quyết định nhóm nguồn và phạm vi của phép chia](history/TRAFFICCAM_SPLIT_DECISION_20261119.md).

## Chuỗi công việc

1. Gán và kiểm tra ảnh, chuẩn hóa hai lớp `0=car`, `1=motorcycle`.
2. Chia nguồn/phiên ghi hình độc lập thành train/val/test. Cần nhãn của cả hai lớp trên tập đánh giá và cả cảnh âm tính hợp lệ; không tạo nhãn giả để đủ số lượng.
3. Chạy notebook huấn luyện YOLOv8n/s cùng dữ liệu và lưu checkpoint/nhật ký vào Drive.
4. So sánh trên **val**; chốt cấu hình trước khi xem test. Kiểm tra ca sai và lựa chọn dựa trên bằng chứng.
5. Đánh giá cuối trên **test** bằng cùng tham số; lưu cả kết quả tốt và kém. Đánh giá sự kiện vi phạm là bước riêng trên video liên tục có nhãn độc lập.

## Lệnh chuẩn bị cho lúc đã đủ dữ liệu

```powershell
.venv\Scripts\python.exe scripts/evaluate_detectors.py --weights models/n-best.pt --weights models/s-best.pt --data data/datasets/manual-v1/data.yaml --manifest data/datasets/manual-v1/sources.csv --output runtime/detector-evaluations --split val --device cpu
```

Các đường dẫn là ví dụ, chưa phải khẳng định n-best.pt/s-best.pt đã tồn tại. Trên Colab có GPU được cấp dùng `--device 0`. Sau khi khóa thực nghiệm, dùng `--split test` cho đánh giá cuối và giữ nguyên các tham số còn lại; không dùng test để dò ngưỡng.

## Báo cáo ghi lại

Mỗi lần tạo thư mục thí nghiệm riêng và `comparison.json`, kể cả khi tiền kiểm lỗi. Tệp chứa hash trọng số/manifest/YAML, ảnh và nhãn, cấu hình chung, phần cứng, phiên bản thư viện, số ảnh, số khung bao từng lớp, mAP50/mAP50-95, Precision/Recall detector và thời gian do Ultralytics đo. Bản snapshot trỏ danh sách ảnh đã kiểm và không chép lệnh download từ YAML vào lần chạy.

Hai model dùng imgsz640, cùng batch/conf/iou/device, seed42, không augmentation khi đánh giá. Script từ chối trọng số trùng hệt nhau hoặc schema lớp không hỗ trợ (hỗ trợ cả schema 2 lớp `[car, motorcycle]` lẫn schema huấn luyện 4 lớp Pha 2 `[car, motorcycle, person, other_vehicle]` bằng cách truyền `classes=[0, 1]` khi chấm trên `val/test` 2 lớp, kèm tùy chọn `--per-group` xuất phân rã theo `source_group`); không tự tải tên model thiếu từ mạng. Nếu một mô hình lỗi, báo cáo ghi failed và không tạo số đo thay thế.

Precision/Recall trong báo cáo là cách Ultralytics tổng hợp detector, không phải Precision/Recall sự kiện và không nhất thiết tại đúng ngưỡng confidence của ứng dụng. `speed_ms_per_image` chỉ đo các giai đoạn validation detector; thời gian tường có thêm tải model/kiểm tra tệp. Không quy đổi thành FPS xử lý video đầy đủ gồm tracking, đèn, quy tắc, lưu ảnh/clip và web.

Các ô F1 sự kiện, test detector và tốc độ toàn chuỗi của hai trọng số fine-tune chờ phép đo tương ứng. [Ultralytics validation](https://docs.ultralytics.com/modes/val/).

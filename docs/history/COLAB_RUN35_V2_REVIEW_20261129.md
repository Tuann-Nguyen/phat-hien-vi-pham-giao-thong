# Rà soát & Kiểm toán Kết quả Huấn luyện Colab Pha 2 `run35-v2` (29/11/2026)

> **Nguồn kiểm toán trực tiếp:** [run35-v2-results.zip](../../output/archive/run35-v2-results.zip) (`565.402.294` byte, SHA-256 `d53cfd040f33f14df7043c8b07e7e636c18c990e5b37d324ce7b6593bc0eb5d9`, `CRC testzip: None`, giải nén tại `output/Colab_Run35_v2_20261129/run35-v2/`), [experiment-plan.json](../../output/Colab_Run35_v2_20261129/run35-v2/experiment-plan.json), [comparison.json](../../output/Colab_Run35_v2_20261129/run35-v2/detector-val/20261129T132813Z-1af6cefb/comparison.json) và bản đối chứng Pha 1 [COLAB_RUN35_REVIEW_20261127.md](COLAB_RUN35_REVIEW_20261127.md).  
> **Tuân thủ phạm vi:** Giữ nguyên Mục 6 CLO/PI, cấu trúc 3 chương của đề cương `output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx`, giữ nguyên lô 30 ảnh `data/annotation/vn-batch01/`, và **chưa chạm tập `test` (`Viaduct`, 232 ảnh)**.

---

## 1. Kết luận nhanh (Verdict & Cổng quyết định)

| Cổng đánh giá | Kết luận | Căn cứ xác thực trực tiếp |
|---|---|---|
| **Hợp lệ làm kết quả Pha 2 (`run35-v2`)?** | **ĐẠT TOÀN PHẦN** | `0/2.407` sai lệch SHA-256 giữa dữ liệu giải nén trên Colab và `trafficcam-colab-801010-v2.zip`; `474/474` cặp ảnh/nhãn `val+test` khớp **100%** Pha 1 `v1`; không resume gián đoạn; hash trọng số cuối khớp tuyệt đối `*-binding-completed.json`; `detector-test/` **không tồn tại** (`test` vẫn khóa). |
| **Vượt chuẩn Baseline Pha 1 `run35-801010` trên `val=242`?** | **VƯỢT RÕ RỆT MỌI TIÊU CHÍ** | `YOLOv8s_run35-v2` tăng `mAP50` tổng **`0,7636 → 0,8699` (+10,63 đpt)** (vượt mốc phấn đấu `≥ 0,80`), `motorcycle` Recall **`0,5545 → 0,7286` (+17,41 đpt)**, `UCF` **`0,2004 → 0,4567` (gấp 2,28×)**, `NoidaSW` **`0,9414 → 0,9883`**, không nổ `val/cls_loss`; `YOLOv8n_run35-v2` đạt `mAP50 = 0,7943` (+6,35 đpt, vượt cả `s` Pha 1). |
| **Cài ngay `run35-v2` vào `models/` Web App lúc này?** | **CHƯA GO (Vá H2 + H1 trước)** | Trọng số `run35-v2` có **4 lớp** (`car, motorcycle, person, other_vehicle`), trong khi [pipeline.py](../../traffic_violation/pipeline.py#L173-L185) vẫn chạy `model.track()` **không truyền `classes=[...]`** (có thể để `person`/`other_vehicle` lọt vào ByteTrack/OC-SORT) và dòng `90` còn lỗi biên `track_buffer`. Phải vá **H2 + H1** và test trước khi đặt vào `models/`. |
| **Chạy `--split test` (`Viaduct`, 232 ảnh) ngay lúc này?** | **KHOAN (Chốt dev clip + khóa `event-test` trước)** | Vì chỉ được mở khóa `Viaduct` **đúng 1 lần cuối cùng**, nên vá **H2 + H1**, kiểm chứng `run35-v2` trên **8 clip phát triển Post-R1 + thử nghiệm 600s** để chốt chắc cặp mô hình/ngưỡng (`conf`) trên video thật trước khi bật `RUN_LOCKED_TEST_EVAL = True` một lần duy nhất. |

---

## 2. Kiểm toán Toàn vẹn Lưu trữ, Dữ liệu, Tham số & Nguyên nhân 2 Thư mục `detector-val`

1. **Toàn vẹn ZIP & môi trường Colab (`experiment.json`, `invocations/20261129T124037Z-e4082d20fb9b4e2aa4e3c88eab826d9b`):**
   - `output/archive/run35-v2-results.zip`: `565.402.294` byte, SHA-256 `d53cfd040f33f14df7043c8b07e7e636c18c990e5b37d324ce7b6593bc0eb5d9`, `testzip() == None` (`96` tệp).
   - Máy huấn luyện: `Tesla T4`, `Linux-6.6.159+`, Python `3.13.16`, `ultralytics 8.4.215`, `torch 2.14.1+cu130`, chạy liền mạch một phiên (`resume_link: null`, `status: "completed"`): bắt đầu `12:40:37Z`, xong `yolov8n` lúc `12:58:20Z` (`15` epoch, `1.001,9s`), xong `yolov8s` lúc `13:22:14Z` (`20` epoch, `1.389,8s`).
   - Dữ liệu trên Colab: đối chiếu toàn bộ `2.407` ảnh + `2.407` nhãn trong `experiment.json` với `output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip` cho **`0` sai lệch**. Toàn bộ `474` cặp ảnh/nhãn của `val` (`242`) + `test` (`232`) khớp **100% từng byte** với Pha 1 `run35-801010`.
   - Kiểm chứng `--rfs-repeat` & `Albumentations`: `train.txt` dài **`2.173` dòng** (`1.933` ảnh duy nhất, khớp đúng 3× lặp `Mumbai motorcycle`), biểu đồ `yolov8s/labels.jpg` ghi nhận phân bố thực tế trong tập nạp: `26.201 car`, `15.356 motorcycle`, `2.369 person`, `8.624 other_vehicle`. Hình `train_batch0..2.jpg` xác nhận trực quan đủ 4 lớp (`0..3`), xoay `degrees=5.0`, `mixup=0.1` và `ToGray` từ `Albumentations` (`trafficcam-combined-review-v1_000756` trên `train_batch1.jpg`).
2. **Toàn vẹn trọng số (`weights/*.pt` & `*-binding-completed.json`):**
   - `yolov8n/weights/best.pt`: `6.481.066` byte, SHA-256 `be7f04ec0634d7096bf654cf9d11acc55187275fcb805c8ff576196ca456d09d` (khớp tuyệt đối `yolov8n-binding-completed.json`; `last.pt`: `47feb1ab2e559a0919ff81856b087651d1b6977f9414a70d4f5b4dfa579815b4`). Lớp lưu trong checkpoint: `{0: 'car', 1: 'motorcycle', 2: 'person', 3: 'other_vehicle'}`.
   - `yolov8s/weights/best.pt`: `22.495.722` byte, SHA-256 `40cde1dc8f7f1257e2c38f882e53e863cd514d549e66e9327e83da05fd91c5ee` (khớp tuyệt đối `yolov8s-binding-completed.json`; `last.pt`: `e18f972edb41deee1b9225e9756e03529515b085b8379ef687b0e34793bd8df7`). Lớp lưu trong checkpoint: `{0: 'car', 1: 'motorcycle', 2: 'person', 3: 'other_vehicle'}`.
   - Tham số khóa thực tế trong `ckpt['train_args']` của cả hai: `epochs=35, patience=12, batch=8, optimizer=AdamW, lr0=0.0004, weight_decay=0.005, warmup_epochs=2.0, cos_lr=True, close_mosaic=8, mixup=0.1, degrees=5.0, scale=0.6, seed=42, deterministic=True`.
   - *(Ghi chú hai thư mục `detector-val/`)* Trong gói có hai lượt chấm `val`: `20261129T132431Z-990ac699` (`13:24:31Z`) và `20261129T132813Z-1af6cefb` (`13:28:13Z`), phát sinh do sự cố parser `eval_proc.stdout` ở ô validation trước khi vá notebook/recovery (`QUALITY_REPORT.md`). Đối chiếu toàn bộ `aggregate`, `per_class` và `per_source_group` giữa hai tệp `comparison.json` cho kết quả **trùng khớp tuyệt đối**. Không có thư mục `detector-test/`.

---

## 3. So sánh Định lượng Pha 2 (`run35-v2`) vs Baseline Pha 1 (`run35-801010`) trên `val = 242`

*(Phạm vi chấm chuẩn cố định theo thỏa thuận `val = 242` ảnh, `721` hộp `car` + `795` hộp `motorcycle`, `0` ảnh nền âm tính; `evaluate_detectors.py` tự động lọc `classes=[0, 1]` khi đánh giá checkpoint 4 lớp.)*

### A. Kết quả Tổng hợp & Từng lớp (Tesla T4, `imgsz=640`)

| Phiên bản / Mô hình | Best (Stop) | Precision | Recall | mAP50 | mAP50-95 | `car` mAP50 / R | `motorcycle` mAP50 / R | T4 Inf |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`YOLOv8n_run35` (Pha 1)** | 2 (12) | 0,8353 | 0,6533 | 0,7308 | 0,5314 | 0,8278 / 0,7494 | 0,6337 / 0,5572 | 4,03 ms |
| **`YOLOv8n_run35-v2` (Pha 2)** | **3** (15) | **0,8487** | **0,6864** | **0,7943** *(+6,35 đpt)* | **0,5635** *(+3,21 đpt)* | **0,8429 / 0,8100** | **0,7457** *(+11,20 đpt)* / 0,5628 | 4,03 ms |
| **`YOLOv8s_run35` (Pha 1)** | 3 (13) | 0,8658 | 0,6649 | 0,7636 | 0,5758 | 0,8419 / 0,7753 | 0,6853 / 0,5545 | 8,82 ms |
| **`YOLOv8s_run35-v2` (Pha 2)** | **8** (20) | **0,9167** *(+5,09 đpt)* | **0,7538** *(+8,89 đpt)* | **0,8699** *(+10,63 đpt)* | **0,6579** *(+8,21 đpt)* | **0,8858 / 0,7791** | **0,8540** *(+16,87 đpt)* / **0,7286** *(+17,41 đpt)* | 8,82 ms |

- **Điểm nổi bật:** `YOLOv8n_run35-v2` (`0,7943`) đã **vượt qua cả `YOLOv8s` Pha 1 (`0,7636`)**, còn **`YOLOv8s_run35-v2` đạt `mAP50 = 0,8699` và `motorcycle mAP50 = 0,8540`** (tăng Recall xe máy **+17,41 đpt**, Precision +6,13 đpt), vượt xa ngưỡng phấn đấu `mAP@0,5 ≥ 0,80` của đề cương trên tập kiểm định đa camera. Đường cong `BoxF1_curve.png` của `YOLOv8s_run35-v2` đạt đỉnh **`F1 = 0,83` tại `conf = 0,443`** và giữ dải phẳng cao (`F1 ≥ 0,81`) suốt từ `0,20` đến `0,60`.

### B. Phân rã theo 3 Nhóm nguồn trong `val` (`per_source_group`, 3 camera chưa từng thấy khi train)

| Nhóm nguồn (`val`, 242 ảnh) | Ảnh / Hộp | `YOLOv8n`: `v1` $\to$ `v2` (`mAP50`) | `YOLOv8s`: `v1` $\to$ `v2` (`mAP50`) | Chi tiết `YOLOv8s_run35-v2` (`car` / `motorcycle` mAP50) |
|---|---:|---|---|---|
| **`NoidaSW`** (`zebra_junction`) | 137 / 919 | `0,9625 → 0,9652` (+0,27 đpt) | `0,9414 →` **`0,9883`** (+4,69 đpt) | `car = 0,9929` (R `0,9616`), `moto = 0,9838` (R **`0,9507`**, P `0,9734`) |
| **`NT2 / NT4_O3`** (`planted_median`) | 30 / 264 | `0,5485 → 0,5329` (-1,56 đpt) | `0,6217 →` **`0,6586`** (+3,69 đpt) | `car = 0,6328` (R `0,5961`), `moto = 0,6845` (R `0,5533`, P `0,8499`) |
| **`UCF`** (`rural_junction`) | 75 / 333 | `0,1446 →` **`0,3445`** (**2,38×**) | `0,2004 →` **`0,4567`** (**2,28×**) | `car = 0,3225` (R `0,3053`), `moto =` **`0,5909`** (R **`0,6134`**, P `0,6594`) |

---

## 4. Kiểm chứng Chuẩn đoán: Động lực Hội tụ, Ma trận Nhầm lẫn & Phần Tồn đọng ở `UCF`

1. **Đã chặn thành công hiện tượng nổ `val/cls_loss` sau warmup:**
   - Ở Pha 1 (`AdamW lr0 = 0,001667`), `val/cls_loss` chạm đáy sớm ở ep 2–3 (`1,1373` / `1,0598`) rồi bùng phát **+54,4% (`n`) và +101,1% (`s`)** khi dừng sớm ở ep 12–13.
   - Ở Pha 2 (`AdamW lr0 = 0,0004, weight_decay = 0,005, warmup = 2,0`), `val/cls_loss` của `yolov8n` đạt đáy tại **ep 7 (`1,1342`)** (ep 15 kết thúc ở `1,2552`, chỉ +10,7% so với đáy), còn **`yolov8s` hạ sâu xuống đáy ep 7 (`0,8966`) / ep 8 (`0,8981`, best fitness `mAP50=0,8687, mAP50-95=0,6569`)** và giữ ổn định đến ep 20 (`1,0390`, chỉ +15,9% so với đáy). Vì dừng sớm ở ep 15 và ep 20 nên giai đoạn `close_mosaic = 8` (ep 28–35) chưa kích hoạt.
2. **Ma trận nhầm lẫn & kiểm tra trực quan (`confusion_matrix.png`, `val_batch0..2_pred.jpg`):**
   - Tách lớp phụ `person` và `other_vehicle` phát huy tác dụng đúng giả thuyết thiết kế: trên `val_batch0..2_pred.jpg` (`NoidaSW`), hầu hết xe ba bánh `Auto-rickshaw` và xe tải/buýt trước đây gây nhầm sang `car`/`motorcycle` nay được tách thành **`other_vehicle` (0,8–1,0)**.
   - Lượng dự đoán sai từ nền vào 2 lớp mục tiêu (`background → car + motorcycle`) giảm mạnh: **`yolov8n` giảm `23.496 → 13.869` (-41,0%; riêng FP `motorcycle` giảm `12.936 → 5.261`, tức -59,3%)**; **`yolov8s` giảm `18.136 → 15.150` (-16,5%; riêng FP `motorcycle` giảm `6.326 → 4.496`, tức -28,9%)**, trong khi `5.765` hộp nền không nhãn (chủ yếu `Auto`/tải/buýt) được tách sang `other_vehicle` và `881` sang `person`.
   - Số xe máy bị bỏ sót hoàn toàn xuống nền (`motorcycle → background`) ở `yolov8s` giảm **`125 → 50` (-60,0%)**, còn ở `yolov8n` giảm **`143 → 69` (-51,7%)**.
   - *(Lưu ý trực quan khi xem ảnh `val_batch0/1_pred.jpg`):* xuất hiện vài khung lớn `other_vehicle 0,3` (ngay ngưỡng hiển thị thấp `0,25–0,3` của ảnh plot Ultralytics), không ảnh hưởng 2 lớp mục tiêu nếu bộ pipeline lọc `classes=[0, 1]` ngay trong `model.track()`.
3. **Vì sao `UCF car` mới đạt `0,3225` (`YOLOv8s_v2`)?**
   - Kiểm chứng trực tiếp `75` ảnh `UCF` và `30` ảnh `NT2` bằng `YOLOv8s_run35-v2` tại `conf=0,25, IoU>=0,45` cho thấy:
     - Trên `UCF` (`95` GT `car`, `238` GT `motorcycle`): chỉ **`4/95` GT `car`** và **`13/238` GT `motorcycle`** bị gán nhầm sang `other_vehicle` (trên `NT2` là `1/131` và `0/133`), **chứng tỏ lớp `other_vehicle` KHÔNG phải nguyên nhân chính làm tụt `car` UCF**.
     - Nguyên nhân chính là **`72/95` hộp `car` ở `UCF` bị bỏ sót (`miss`)** vì camera `UCF` đặt thấp góc ngang dưới bóng cây đậm, trong khi `train` hiện mới có góc trên cao (`BLR`, `Mumbai`) cộng `150` ảnh `AAU` Bắc Âu. Dẫu vậy, tổng `UCF` đã tăng **2,28× (`0,2004 → 0,4567`, xe máy `0,5909`)** và trên camera gần bối cảnh giao lộ đô thị (`NoidaSW`) đạt **`0,9883`** mà không rò rỉ dữ liệu.

---

## 5. Khuyến nghị Hành động Tiếp theo (Theo đúng thứ tự bắt buộc)

1. **Bước 1 — Vá ngay 3 bug ứng dụng `H2`, `H1`, `H3/M1` trước khi cài `run35-v2` vào `models/`:**
   - **Bắt buộc (`H2`, [pipeline.py:173-185](../../traffic_violation/pipeline.py#L173-L185)):** Ánh xạ `config.vehicle_classes` sang ID lớp từ `model.names` và truyền **`classes=[...]` trực tiếp vào `model.track()`** (cộng dùng `config.vehicle_classes` đã `strip()`), chặn tuyệt đối `person`/`other_vehicle` lọt vào ByteTrack/OC-SORT khi dùng checkpoint 4 lớp `run35-v2`.
   - **Bắt buộc (`H1`, [pipeline.py:90](../../traffic_violation/pipeline.py#L90)):** Đồng bộ lại công thức `track_buffer` (dùng biên an toàn theo `math.floor` / bù `+1` khung của `_remove_stale_lost`) để không tái sử dụng `track_id` sau khi `ViolationEngine` đã xóa trạng thái `max_track_gap`.
   - **Web App (`H3/M1`, [app.py:140-183](../../traffic_violation/app.py#L140-L183)):** Đưa I/O upload video nặng ra khỏi event loop bất đồng bộ và hiển thị đúng tên gốc thay vì `"source.mp4"`.
2. **Bước 2 — Đưa `run35-v2` vào `models/` và chạy nghiệm thu trên 8 clip phát triển Post-R1 + thử nghiệm `Idiap 600s`:**
   - Kiểm tra xem `YOLOv8s_run35-v2` (và `YOLOv8n_run35-v2`) đã khắc phục các lỗi ở `IIHS scene-1` / `scene-3` và giảm FP `Idiap 600s` (do `person` và `other_vehicle` được tách riêng) ở dải ngưỡng `confidence_threshold` phù hợp (`F1` tối ưu quanh `0,25–0,44`, chú ý tương tác ByteTrack giai đoạn 2 `[0,10; conf)`).
   - **Chỉ quyết định có cần Pha 3 (`MIO-TCD` / `YOLO11`) hay không sau bước này.** Với mức `val mAP50 = 0,8699` (đã vượt `0,80`), nếu 8 clip phát triển + `600s` ổn định tốt, **không nhất thiết train thêm tốn thời gian**, mà nên chốt mô hình ngay.
3. **Bước 3 — Khóa `event-test`, mở khóa `Viaduct` (`test=232`) đúng 1 lần & cập nhật Báo cáo Word + Git:**
   - Bổ sung và khóa `data/event-test/manifest.json` (`locked=true`, $\ge 2$ nguồn sạch độc lập ban ngày), chạy `evaluate_events.py` trên bản code đã vá `H1/H2`.
   - Sau khi đã chốt hoàn toàn mô hình & ngưỡng, đặt `RUN_LOCKED_TEST_EVAL = True` trong [H02_Colab_801010_v2.ipynb](../../output/H02_Colab_801010_v2.ipynb) chạy **1 lần duy nhất** trên `Viaduct` (`test=232`) để lấy bảng số cuối Chương 3.
   - Dựng lại bản thảo Word mới từ `work/build_h02_draft.py` (sửa quy kết Bảng 10 theo Đề cương gốc, cập nhật số liệu `run35`, `run35-v2`, `Post-R1`, `event-test` & `test` cuối) rồi dọn path cục bộ / commit Git đầu tiên.

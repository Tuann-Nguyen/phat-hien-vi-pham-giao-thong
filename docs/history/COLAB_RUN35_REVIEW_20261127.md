# Rà soát & Chẩn đoán Kết quả Huấn luyện Colab `run35-801010` (27/11/2026)

> **Tài liệu gốc được kiểm toán:** [download-verification.json](../../output/Colab_Run35_801010_20261127/download-verification.json), [experiment-plan.json](../../output/Colab_Run35_801010_20261127/run35-801010/experiment-plan.json), [comparison.json](../../output/Colab_Run35_801010_20261127/run35-801010/detector-val/20261127T093727Z-e14a1d85/comparison.json), nhật ký & biểu đồ trong `output/Colab_Run35_801010_20261127/run35-801010/`.
> **Tuân thủ phạm vi:** Giữ nguyên Mục 6 CLO/PI, cấu trúc 3 chương của đề cương `H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A`, giữ nguyên lô 30 ảnh `data/annotation/vn-batch01/`, và **chưa chạm tập `test` (`Viaduct`, 232 ảnh)**.

---

## 1. Kết luận nhanh (Verdict)

| Hạng mục quyết định | Kết luận | Lý do ngắn gọn |
|---|---|---|
| **Hợp lệ làm Baseline Pha 1 (`80/10/10`)?** | **ĐẠT** | Toàn vẹn mã hóa, tách nhóm nguồn không rò rỉ, phục hồi resume `yolov8s` tại epoch 7 khớp hoàn toàn lịch LR và tham số thực tế; `test` còn nguyên vẹn (`locked_test_evaluated_by_this_recovery: false`). |
| **Chạy `--split test` (`Viaduct`) ngay lúc này?** | **KHÔNG (Cấm mở khóa)** | Mô hình dừng sớm ở epoch 12–13 (tốt nhất ở epoch 2–3), `val/cls_loss` tăng vọt +54% đến +101%, `UCF` chỉ đạt `mAP50 = 0,145 / 0,200` và phát sinh `18k–23k` hộp nền sai trên `val`. Mở `test` lúc này sẽ làm hỏng tính độc lập của lần chấm cuối. |
| **Cài trọng số `run35` thay mặc định `models/` hiện tại?** | **KHÔNG (Lưu trữ Baseline)** | Giữ `models/yolov8s_trafficcam_run30_best.pt` làm mặc định tạm thời trong lúc giữ nguyên `output/Colab_Run35_801010_20261127/` làm mốc Pha 1; chỉ thay mặc định sau khi **Pha 2 (`run35-v2`)** vượt mốc `run35` trên `val=242` và được kiểm thử lại trên clip phát triển sau vá `R1`. |
| **Bước tiếp theo ưu tiên?** | **Pha 2 (`run35-v2`)** | Giữ nguyên từng byte của `val=242` và `test=232`; chỉnh tập `train` + siêu tham số huấn luyện + cập nhật cờ cấu hình/báo cáo theo nhóm trong `scripts/` rồi huấn luyện lại trên Colab trước khi động tới `test`. |

---

## 2. Kiểm toán Toàn vẹn Hồ sơ, Resume & Tham số (`n` vs `s`)

1. **Khớp hash đầu vào và trọng số cuối (`comparison.json`, `download-verification.json`, `*-binding-completed.json`):**
   - Cả hai mô hình dùng chung gói `trafficcam-801010-v1` (`1.783 train / 242 val / 232 test`), SHA-256 `data.yaml` = `b2b57beb...`, `sources.csv` = `57cdaa15...`, `audited-data.yaml` = `f93e2f7c...`.
   - `yolov8n/weights/best.pt`: `6.478.442` byte, SHA-256 `c5b78d04f00d12ac71376c3a1c394c2edc417be97b76f86501877df352824e09` (hoàn tất `2026-11-26T04:56:09Z`).
   - `yolov8s/weights/best.pt`: `22.492.010` byte, SHA-256 `0b7add7629e87a0337ee261e81f015fa9f92acfee815c4eda96b4f8be0868fe9` (hoàn tất `2026-11-27T09:37:20Z`).
   - *Giải thích chênh lệch hash ở file phụ `best.pt.provenance.json` (`2d8684ce...` cho `n`, `a43edf97...` cho `s`):* Theo [scripts/train_colab.py](../../scripts/train_colab.py#L173-L183), sidecar ghi hash trong callback khi đang huấn luyện (trọng số còn trạng thái optimizer), còn khi `train()` kết thúc, Ultralytics cắt bỏ optimizer state nên `_record_completion()` ghi hash cuối của tệp đã gọn hóa. Hai mã hash đều hợp lệ theo đúng thời điểm ghi.
2. **Tính toàn vẹn Resume của `yolov8s`:**
   - Phiên đầu (`20261126T044542Z-...`) hoàn thành `yolov8n` (`12` epoch) và dừng sau epoch 6 của `yolov8s` (`experiment.json`).
   - Hai lần thử chạy mới không dùng `--resume` (`20261127T085529Z`, `20261127T090153Z`) đã bị cơ chế an toàn từ chối đúng thiết kế. Lần `20261127T092925Z-...` resume từ `yolov8s/weights/last.pt`: trong [yolov8s/results.csv](../../output/Colab_Run35_801010_20261127/run35-801010/yolov8s/results.csv), cột `time` tiếp tục từ epoch 7 (`47,6969s -> 395,191s`) và lịch `lr/pg0` ở cả hai mô hình khớp từng chữ số từ epoch 1 đến epoch 12 (`0,000553175 -> 0,00165127` tại epoch 3 `-> 0,00129642` tại epoch 12).
   - *Ghi chú lưu trữ nhỏ:* thư mục `invocations/<resume-id>/` không nằm trong gói tải về cục bộ `Colab_Run35_801010_20261127`, nhưng `yolov8s-binding-completed.json` và `resume-console-20261127T092925Z.log` đã xác nhận hoàn tất hợp lệ.
3. **Đồng nhất tham số thực tế dù `args.yaml` nhìn khác nhau:**
   - `yolov8n/args.yaml` ghi `optimizer: auto, lr0: 0.01, warmup_bias_lr: 0.1` (giá trị trước khi chạy), còn `yolov8s/args.yaml` ghi `optimizer: AdamW, lr0: 0.001667, warmup_bias_lr: 0.0` (do `--resume` đọc lại từ checkpoint).
   - Xác minh trực tiếp trong cả hai tệp `best.pt.provenance.json` (`train_args`): **cả `n` và `s` đều chạy với cùng bộ tham số thực tế** (`optimizer: AdamW`, `lr0: 0.001667`, `weight_decay: 0.0005`, `warmup_epochs: 3.0`, `warmup_bias_lr: 0.0`, `epochs: 35`, `patience: 10`, `batch: 8`, `imgsz: 640`, `close_mosaic: 5`, `cos_lr: true`, `workers: 2`, `seed: 42`).
4. **Tập `test` khóa (`Viaduct`, 232 ảnh) an toàn tuyệt đối:** [output/H02_Colab_801010_30_epoch.ipynb](../../output/archive/H02_Colab_801010_30_epoch.ipynb#L143) đặt `RUN_LOCKED_TEST_EVAL = False`; `comparison.json` và `download-verification.json` xác nhận chỉ đánh giá `split: "val"` (`242` ảnh).

---

## 3. Kết quả đo trên `val` (`242` ảnh / `1.516` hộp) & Phân rã theo nhóm nguồn

### A. Kết quả tổng hợp & từng lớp (`comparison.json`, Tesla T4)

| Mô hình | Epochs (Best) | Precision | Recall | mAP50 | mAP50-95 | `car` mAP50 / R | `motorcycle` mAP50 / R | Inf (T4) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`YOLOv8n_run35`** | 12 (**2**) | 0,8353 | 0,6533 | 0,7308 | 0,5314 | 0,8278 / 0,7494 | 0,6337 / **0,5572** | 4,03 ms |
| **`YOLOv8s_run35`** | 13 (**3**) | **0,8658** | **0,6649** | **0,7636** | **0,5758** | **0,8419** / **0,7753** | **0,6853** / **0,5545** | 8,82 ms |

*(Phạm vi hộp chuẩn trên `val`: `721` hộp `car`, `795` hộp `motorcycle`, `0` ảnh nền âm tính.)*

### B. Phân rã theo 3 nhóm nguồn trong `val` (chạy đối chiếu cục bộ CPU, không chạm `test`)

| Nhóm nguồn (`val`, 242 ảnh) | Ảnh / Hộp | `YOLOv8n_run35` P / R / mAP50 / mAP50-95 | `YOLOv8s_run35` P / R / mAP50 / mAP50-95 | So sánh bối cảnh với `run30` (split cũ 90,6/6,1/3,3) |
|---|---:|---|---|---|
| **`NoidaSW`** (`zebra_junction`) | 137 / 919 | 0,9287 / 0,9003 / **0,9625** / 0,7396 | 0,9348 / 0,8851 / **0,9414** / 0,7611 | Trên cùng 137 ảnh này, `run30` đạt `0,966 (n)` và `0,985 (s)`. **`n` gần như giữ nguyên (-0,36 đpt)**, `s` giảm **-4,37 đpt** khi mất `Viaduct`+`NT2` khỏi `train`. |
| **`NT2 / NT4_O3`** (`planted_median`) | 30 / 264 | 0,7737 / 0,4961 / **0,5485** / 0,3509 | 0,8119 / 0,5530 / **0,6217** / 0,3910 | Nhóm đường có dải phân cách cây xanh; trước đây nằm trong `train` của `run30`, nay chuyển ra `val` để kiểm tra chéo camera. |
| **`UCF`** (`rural_junction`) | 75 / 333 | 0,2518 / 0,2256 / **0,1446** / 0,0504 | 0,2838 / 0,3144 / **0,2004** / 0,0877 | Camera góc ngang tầm thấp + bóng đổ mạnh; ở `run30` (diagnostic-test) `n` đạt `0,078`, `s` đạt `0,326`. |

### C. Số liệu Ma trận nhầm lẫn quan sát trực tiếp (`confusion_matrix.png`)

- **`YOLOv8n_run35`:** đúng `631/721 car`, `629/795 motorcycle`; bỏ sót xuống nền **`68 car` (`9,4%`)** và **`143 motorcycle` (`18,0%`)**; phát sinh **`10.560` FP `car` + `12.936` FP `motorcycle` = `23.496` hộp nền sai**.
- **`YOLOv8s_run35`:** đúng `669/721 car`, `645/795 motorcycle`; bỏ sót xuống nền **`36 car` (`5,0%`)** và **`125 motorcycle` (`15,7%`)**; phát sinh **`11.810` FP `car` + `6.326` FP `motorcycle` = `18.136` hộp nền sai**.

> **Ý nghĩa cho báo cáo hội đồng:** Điểm `val` từ `0,966/0,985` (`run30`) xuống `0,731/0,764` (`run35`) **không phải do lỗi kỹ thuật Colab hay mất dữ liệu**, mà vì bộ `80/10/10` mới đã loại bỏ sự trùng/nhiễu đa góc máy dễ tính trong `train` (từ 4 nhóm xuống 2 nhóm `BLR + Mumbai`) và buộc `val` đo cả 3 camera hoàn toàn chưa thấy (`NoidaSW + NT2 + UCF`).

---

## 4. Chẩn đoán Khoa học: Vì sao Peak ở Epoch 2–3, `val/cls_loss` Nổ Đôi & Xe máy Recall Thấp (`55,5%`)

Diễn biến đường cong huấn luyện (`results.csv`): `train/box_loss`, `train/cls_loss`, `train/dfl_loss` giảm đều đặn ở cả hai mô hình, nhưng **`val/cls_loss` chạm đáy ngay khi kết thúc warmup rồi tăng liên tục** (`n`: `1,1373` tại ep 2 $\to$ `1,7562` tại ep 12, **+54,4%**; `s`: `1,0598` tại ep 3 $\to$ `2,1314` tại ep 11 / `2,0431` tại ep 13, **+101,1%**), dẫn tới dừng sớm (`patience=10`) ở epoch 12 và 13. Bốn cơ chế phối hợp gây ra hiện tượng này:

1. **Học thuộc lòng 2 góc máy cố định (`BLR` giữ `99,19%` xe máy train) và mất tiên nghiệm COCO:**
   - Tập `train` (`1.783` ảnh) chỉ có đúng **2 góc máy cố định**: `BLR` (hầm chui vạch sọc xanh-trắng, xe máy tí hon nhìn từ trên cao chiếm **`14.970 / 15.093 = 99,19%`** tổng số hộp xe máy train) và `Mumbai Urse` (cao tốc trên cao `916` ảnh, tỷ lệ `car:moto = 7.931:123 = 64,48:1`).
   - Biểu đồ `yolov8s/labels.jpg` cho thấy tâm hộp tập trung chặt quanh điểm tụ `(x≈0,50, y≈0,35)` với kích thước nhỏ (`w≈0,01–0,03, h≈0,01–0,05`). Khi bước qua epoch 3, mô hình (đặc biệt `yolov8s` 11,17M tham số so với `n` 3,16M) ghi đè đặc trưng tổng quát của COCO sang texture hầm `BLR`, làm rơi mạnh khả năng nhận xe góc thấp/cạnh ngang như `UCF`.
2. **`optimizer=auto` tự chọn `AdamW` LR cao (`0,001667`) + `cos_lr=True` trên ~28 bước cập nhật/epoch:**
   - Với `batch=8, nbs=64`, tổng số bước quy đổi là `980 <= 10.000`, nên Ultralytics bỏ qua `lr0=0,01` và ép **`AdamW(lr0=0,001667, weight_decay=0,0005)`**.
   - Trong `3` epoch đầu (`warmup_epochs=3.0`), `lr` tăng từ `0 -> 0,001651` đúng tại **epoch 3**, sau đó `cos_lr` giữ LR cao `> 0,0014` suốt đến epoch 10. Bước cập nhật thích nghi lớn của `AdamW` với `weight_decay` nhỏ (`0,0005`) nhanh chóng phá vỡ phân phối trọng số COCO ban đầu sau epoch 2–3.
3. **`11.936` đối tượng gây nhiễu không được gán nhãn (`3.968 Auto`, `2.461 Pedestrian/Pesestrian`, `Bus/Truck/LCV`) + `0` ảnh âm tính:**
   - `TaskAlignedAssigner` kết hợp `BCEWithLogitsLoss` (`nc=2`) gán mục tiêu `0` lên mọi hộp xe ba bánh `Auto`, người đi bộ, xe buýt, xe tải ngay trên mặt đường mà không có tập ảnh nền âm tính rỗng để cân bằng nền.
   - Trên `yolov8s/val_batch0_pred.jpg` đến `val_batch2_pred.jpg`, các xe ba bánh `Auto` trên ảnh `NoidaSW` liên tục bị dự đoán nhầm thành `motorcycle` (`0,3–0,8`) và `car` (`0,3–0,4`), giải thích trực tiếp lượng FP nền khổng lồ và đà tăng tuyến tính của `val/cls_loss` theo độ lớn logit.
4. **Ngưỡng kích thước hộp nhỏ ở `imgsz=640`:**
   - Các hộp xe máy từ xa ở `BLR`/`NT2`/`UCF` nằm sát bước lưới mịn nhất `P3/8 = 8 px` của YOLOv8; ở `BoxPR_curve.png`, độ chính xác xe máy giữ khá ổn tới vùng `R ≈ 0,55` rồi gãy gập, kéo `motorcycle` recall về `0,557` (`n`) và `0,554` (`s`).

---

## 5. Rà soát Mã nguồn & Script Trước Khi Chạy Pha 2 (`run35-v2`)

Audit thực tế trên mã nguồn xác nhận các khoảng trống cần xử lý trước khi tạo `trafficcam-801010-v2`:

1. **[Cao · `scripts/train_colab.py:234-295, 353-366`] Thiếu cờ CLI tinh chỉnh:** Hiện chỉ nhận `--epochs`, `--batch`, `--device`, `--patience`, `--workers`, `--close-mosaic`, `--cos-lr`, `--resume`; chưa nhận `--optimizer`, `--lr0`, `--weight-decay`, `--warmup-epochs`, `--mixup`, `--degrees`, `--scale`, `--imgsz`, hay danh sách lặp RFS trong `train.txt`.
2. **[Cao · `scripts/evaluate_detectors.py:129-154, 242-258`] Cần 2 nâng cấp:**
   - *(a) Báo cáo theo từng `source_group`:* hiện gộp 3 nhóm `val` thành 1 số duy nhất (`NoidaSW` chiếm `60,6%` số hộp), dễ che khuất sụt giảm ở `UCF`/`NT2`.
   - *(b) Hỗ trợ kiểm định `[0, 1]` khi `train` dùng lớp phụ `nc=4`:* dòng `244-249` đang khóa cứng `set(names) == {0, 1}`, cần bổ sung tùy chọn chỉ chấm `classes=[0, 1]` (`car`, `motorcycle`) khi `names[:2] == ['car', 'motorcycle']` để `val=242` giữ nguyên 2 lớp y hệt baseline.
3. **[Vừa · `scripts/package_training.py:192`] Lệch notebook đóng gói:** Hàm `package_training` đang đóng gói `notebooks/train_colab.ipynb` thay vì đồng bộ bản khóa `output/archive/H02_Colab_801010_30_epoch.ipynb` (`RUN_LOCKED_TEST_EVAL = False`).
4. **[An toàn đã xác minh · `traffic_violation/pipeline.py:177-178`]:** Ứng dụng đã lọc `if name in raw_config.get('vehicle_classes', ['car','motorcycle'])`, nên nếu huấn luyện Pha 2 với 4 lớp (`car`, `motorcycle`, `person`, `other_vehicle`) thì pipeline H02 tự động bỏ qua 2 lớp phụ mà không gây báo nhầm người đi bộ hay xe ba bánh.

---

## 6. Phương án Pha 2 (`run35-v2`) & Lộ trình Thực hiện Đề xuất

**Nguyên tắc bất biến:** Giữ nguyên byte-per-byte `val=242` và `test=232` (cùng ảnh, cùng 2 lớp nhãn), giữ nguyên lô 30 ảnh `data/annotation/vn-batch01/`, **0 công sức gán nhãn thủ công thêm**.

### Bước 1 — Gói `trafficcam-801010-v2` (mức ưu tiên tối đa không cần gán nhãn mới)
- **Tận dụng ngay nhãn gốc đã có trong `originals/annotations/*.json` của `train` (`BLR + Mumbai`):** mở rộng `train` lên 4 lớp: `0: car`, `1: motorcycle`, `2: person` (`Pedestrian`/`Pesestrian` — hưởng trực tiếp `cls_remap=True` từ COCO), `3: other_vehicle` (`Auto`, `Bus`, `Truck`, `LCV`, `e-Rickshaw`, `Tractor`) để chặn nguồn FP `18k–23k`. *(Kiểm tra nhanh mức phủ `Pedestrian` trên `Mumbai` trước khi gán `nc=4`.)*
- **Bổ sung `~100–150` ảnh nền âm tính ban ngày (`.txt` rỗng, chỉ trong `train`):** trích từ ảnh đường ban ngày sạch không có ô tô/xe máy đã có sẵn nguồn hợp lệ (ví dụ phần nền ban ngày đã rà soát ở nguồn công khai như `AAU RainSnow` hoặc `MIO-TCD` background đã kiểm tra bằng mắt).
- **Lặp cân bằng miền (RFS) trong `train.txt`:** lặp `3×–4×` các ảnh `Mumbai` có `motorcycle` (`120` ảnh / `123` hộp) trong file danh sách huấn luyện `train.txt` (giữ `sources.csv` mỗi ảnh duy nhất 1 dòng).
- **Mở rộng góc máy `train`-only (nếu vòng `v2` thuần TrafficCAM vẫn chưa đủ nâng `UCF`):** `model-data-auditor` đề xuất lấy mẫu có kiểm soát `1.500–3.000` ảnh đa góc nhìn `Car` / `Motorcycle` / nền âm tính từ **`MIO-TCD Localization`** (`CC BY-NC-SA 4.0`) vào `train` mà không đụng tới `val`/`test`.

### Bước 2 — Cấu hình Huấn luyện Pha 2 (đã xác minh trực tiếp trên `ultralytics==8.4.215`)
- **`optimizer: AdamW` (tường minh), `lr0: 0.0004`, `weight_decay: 0.005`, `warmup_epochs: 2.0`, `cos_lr: true`, `lrf: 0.01`, `epochs: 35`, `patience: 12`, `close_mosaic: 8`, `batch: 8`, `imgsz: 640`, `seed: 42`** *(có thể so sánh thêm 1 biến thể `SGD(lr0=0.0025)` hoặc `YOLO11n/s` trên cùng `val=242` nếu cần)*.
- **Tăng cường chống ghi nhớ bối cảnh:** `mixup: 0.10`, `degrees: 5.0`, `scale: 0.6`, `translate: 0.1`, `fliplr: 0.5`, kết hợp danh sách `Albumentations` truyền tường minh qua `augmentations=` (`GaussianBlur(3..5)`, `MotionBlur(3..5)`, `ImageCompression(35..85)`, `RandomBrightnessContrast`, `RandomGamma`, `CLAHE`, `ToGray`).
- **Lưu ý kỹ thuật đã kiểm chứng:** không đặt `freeze=10` (làm hỏng thích nghi hộp nhỏ `7–20 px`), không trông chờ `dropout` (chỉ có tác dụng cho tác vụ `classify` trong Ultralytics `default.yaml:49`), giữ `cls_pw: 0.0`, và chưa bật `copy_paste` gốc (vì tự bỏ qua nếu nhãn dùng bbox chứ không dùng polygon).

### Bước 3 — Cổng nghiệm thu trước khi chạm `test` (`Viaduct`)
1. Huấn luyện `run35-v2` trên Colab (giữ `RUN_LOCKED_TEST_EVAL = False`), đo trên cùng `val=242` kèm phân rã `NoidaSW`, `NT2`, `UCF`.
2. **Ngưỡng thăng hạng `run35-v2` vào `models/`:** thắng rõ `run35-801010` trên tổng `val` (`mAP50 > 0,764`), tăng mạnh `motorcycle` recall (`>> 0,555`), cải thiện rõ rệt `UCF` (`mAP50 >> 0,200`), giảm mạnh FP trên xe ba bánh `Auto` và không bị nổ `val/cls_loss` sau epoch 3.
3. Đo lại 8 clip phát triển + bài thử `Idiap 600s` qua code đã vá `R1`, khóa `data/event-test/manifest.json` (`locked=true`, $\ge 2$ nguồn độc lập ban ngày), **sau đó mới bật `RUN_LOCKED_TEST_EVAL = True` chạy đúng 1 lần trên `Viaduct` (`test=232`)** để chốt Chương 3.

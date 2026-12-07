# Kiểm toán Dữ liệu, Mô hình Thay thế & Săn lỗi Mã nguồn (Pre-Colab Audit · 25/11/2026)

Thực hiện bởi vai trò mới [model-data-auditor](../../team/skills/model-data-auditor/SKILL.md) (hai phiên đọc-kiểm toán độc lập trực tiếp trên mã nguồn, manifest và cấu hình Ultralytics `8.4.215` trước khi chạy lại Colab `trafficcam-801010-v1`).

---

## 1. Vì sao chọn `TrafficCAM` thay vì các nguồn khác? Có nguồn nào bổ sung tốt hơn?

| Bộ dữ liệu đã khảo sát | Quy mô & chứng cứ thực tế | Pháp lý / Nguồn | Lý do chọn hoặc loại làm bộ chính H02 |
|---|---|---|---|
| **TrafficCAM** *(đang dùng)* | `2.257` ảnh ban ngày (`43.807` hộp: `25.838 car`, `17.969 motorcycle`), `6` cụm camera/ngày | `unknown` (chấp nhận dùng học thuật nội bộ 24/11; `0` EXIF) | Bộ **duy nhất đã thu thập** đạt quy mô `≥ 2.000` ảnh từ camera giao thông trên cao ban ngày, tách riêng `MotorBike` khỏi `Bike` (xe đạp) và chuyển được từ polygon LabelMe. |
| **VnTraffic** *(đĩa cục bộ)* | `1` video (`17s`, `510` khung `1080p`), `16.036` bbox (`85` track JSON khác rỗng) | `CC-BY-4.0` | **100% (`16.036/16.036`) cột lớp MOT là `-1`**, không có nhãn lớp `car`/`motorcycle`, chỉ có 1 góc máy Hà Nội. |
| **AAU RainSnow** *(đĩa cục bộ)* | `2.198` ảnh RGB: `9.601 car` nhưng chỉ có **`18` `motorbike` dương tính** (`23` sentinel rỗng) | `CC BY 4.0` | Thiếu trầm trọng xe máy và phần lớn là cảnh đêm/mưa (ngoài phạm vi ban ngày H02); chỉ phù hợp làm nguồn phụ `car`/âm tính. |
| **FETV / Idiap / TrafficEvaluation** | FETV `200` MP4; Idiap `600s`; TrafficEvaluation `4` MP4 | Hỗn hợp / Nghiên cứu phi thương mại | Không có nhãn bbox phát hiện xe; FETV dùng ống kính fisheye + có cảnh đêm; Idiap chỉ 1 góc máy đi bộ/xe trộn lẫn. |
| **FishEye8K / DAVE / AVDL** | Tham khảo tài liệu gốc | Công khai | FishEye8K gộp xe đạp + xe máy vào `Bike`; DAVE là dashcam xe di chuyển (trái camera cố định H02); AVDL không có bbox. |
| **Nguồn VN (`UIT-VinaDeveS22`, `nhthau`, `LeNguyenGiaBao`)** | Tham khảo & tải mẫu | Link UIT `404`; `nhthau` gated (`license: other`); `LeNguyenGiaBao` thiếu LICENSE | Chưa thể tích hợp hợp lệ hoặc chia tách nguồn sạch. |
| **Roboflow (`mxhuy0606`, `uninova`, `xsiyy`)** | Chỉ có ảnh minh họa nhỏ cục bộ | `CC BY 4.0` | Không có manifest nhóm camera/phiên quay để chống rò rỉ train/val/test, một số bộ bị kéo dãn `640×640`. |

**Nguồn tốt nhất để vá điểm mù của TrafficCAM (nếu muốn nâng chất lượng ở pha sau):**
- **`MIO-TCD Localization`** (`137.743` ảnh camera giao thông trên cao, `CC BY-NC-SA 4.0`): tách bạch `Car`, `Motorcycle`, `Bicycle`, `Pedestrian`, `Bus`, `Pickup truck`, `Work van`, `Truck`, và bổ sung ngữ cảnh đường phố Bắc Mỹ. Vì tên tệp đánh số liên tiếp `00000000.jpg` không có manifest camera, **chỉ nên dùng bổ sung cho `train` (hoặc lấy mẫu âm tính/người đi bộ)**, không tự chia sang `val`/`test`.

---

## 2. Chẩn đoán mất cân bằng nghiêm trọng trong `trafficcam-801010-v1`

Số liệu đo trực tiếp trên toàn bộ `2.257` ảnh & `.txt` thuộc `data/staging/trafficcam-801010-v1/`:

| Cụm nguồn (`source_group`) | Split mới | Số ảnh | Âm tính (`neg`) | `car` (% hộp) | `motorcycle` (% hộp) | Tỷ lệ `car:moto` | Chiều cao hộp trung vị (`car` / `moto`) | Độ phân giải ảnh gốc | Nhãn bị loại (`excluded_classes` trong JSON gốc) |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| `BLR` (hầm sọc xanh-trắng) | `train` | `867` | `0` | `15.412` (50,7%) | **`14.970` (49,3%)** | `1,03` | **`2,02% / 2,33%`** | `1920×1080` (867) | `Auto 3.455`, **`Pedestrian 2.210 + Pesestrian 88`**, `Bus 1.464`, `LCV 1.074`, `Truck 777` |
| `Mumbai Urse` (cao tốc) | `train` | `916` | `0` | `7.931` (98,5%) | **`123` (1,5%)** | **`64,48`** | `4,69% / 5,28%` | `1056×864` (682), **`352×288` (234)** | `Truck 762`, `Bus 377`, `LCV 189`, `Pedestrian 19` |
| `NoidaSW` (ngã tư vạch vàng) | `val` | `137` | `0` | `495` (53,9%) | `424` (46,1%) | `1,17` | **`11,38% / 11,27%`** | `1920×1080` (137) | `Auto 203`, `Pedestrian 30`, `Bus 3`, `LCV 2`, `Truck 1` |
| `UCF` (`03-03-2021`) | `val` | `75` | `0` | `95` (28,5%) | `238` (71,5%) | `0,40` | `3,02% / 7,39%` | `1920×1080` (75) | `Pedestrian 62`, `Auto 30`, `Truck 26`, `LCV 12` |
| `NT2 / NT4_O3` (`05-06-2019`) | `val` | `30` | `0` | `131` (49,6%) | `133` (50,4%) | `0,98` | `3,36% / 5,91%` | `1920×1088` (30) | `Auto 14`, `Pedestrian 11`, `Tractor 10`, `Truck 5`, `Bus 4`, `LCV 3` |
| `Viaduct nd_o2` (`04-03-2019`) | `test` | `232` | `0` | `1.774` (46,0%) | `2.081` (54,0%) | `0,85` | `5,23% / 5,45%` | `1920×1088` (191), `1280×720` (41) | `e-Rickshaw 702`, `Auto 266`, `Pedestrian 41`, `Bus 19`, `Truck 13`, `LCV 10` |

**4 hệ quả kỹ thuật rút ra trực tiếp:**
1. **Lệch bối cảnh cực đoan (`99,185%` xe máy tập train nằm ở 1 camera `BLR`):** Tổng hộp train trông cân bằng (`23.343` car : `15.093` moto), nhưng **14.970 / 15.093** xe máy chỉ đến từ 1 camera hầm sọc `BLR`, còn `Mumbai Urse` (`51,4%` số ảnh train) chỉ có **123 xe máy** (`car:moto = 64,48`). Tập train thực chất chỉ có **2 bối cảnh camera**.
2. **Xe quá nhỏ so với `imgsz=640`:** Ở ảnh `1920×1080` thu nhỏ về letterbox `640×360`, chiều cao trung vị `2,02%–2,33%` của `BLR` chỉ còn **`~7,3–8,4 px`** — chạm ngưỡng stride mịn nhất `P3/8 = 8 px` của YOLOv8; trong khi đó `51,4%` ảnh train (`Mumbai`) xuất thân từ `352×288` phóng ngược lên, khiến mô hình lớn (`YOLOv8s`) dễ học thuộc chi tiết sắc nét của `BLR` và rớt tự tin trên clip VHS nén mờ (`Event_Benchmark_NS`: `0/3` vượt đỏ).
3. **`0` ảnh âm tính + `11.936` đối tượng bị gạt làm nền trống:** Tổng cộng **`2.461` người đi bộ** (`Pedestrian/Pesestrian`), `3.968` `Auto`, `1.867` `Bus`, `1.584` `Truck`, `1.290` `LCV` đang có sẵn polygon trong `originals/annotations/*.json` nhưng bị bỏ ra khỏi nhãn YOLO (chuyển thành nền im lặng), đồng thời `MotorBike` lại giữ cả người ngồi trên xe. Hậu quả đã đo được trên chuỗi `Idiap 600s`: **33/37 (`89,2%`) cảnh báo ngược chiều là người đi bộ bị nhận nhầm thành `motorcycle`**.
4. **Cách cải thiện hiệu quả trước hoặc sau Colab:** Thêm `~200–400` ảnh nền âm tính sạch vào `train` (hoặc tạo nhánh thí nghiệm thêm lớp phụ `person`/`heavy_vehicle`/`three_wheeler` từ chính `originals/annotations/*.json` rồi vẫn lọc chỉ lấy `car`/`motorcycle` trong `pipeline.py:153`); tăng `imgsz=960` nếu chấp nhận chậm CPU, hoặc thêm augmentation mờ/nén JPEG (`GaussianBlur`/`ImageCompression`) + `mixup=0,05..0,1`. Lưu ý `cls_pw` trong YOLO không chữa được lệch bối cảnh `BLR`.

---

## 3. Đánh giá phương pháp & các lựa chọn thay thế (tuân thủ đề cương H02)

| Thành phần | Lựa chọn hiện tại | So sánh với phương án thay thế trong Ultralytics `8.4.215` / hệ thống | Khuyến nghị cho H02 |
|---|---|---|---|
| **Detector** | **`YOLOv8n`** (`3,16M`, `8,9 GFLOPs`) & **`YOLOv8s`** (`11,17M`, `28,8 GFLOPs`) | • **`YOLO11n`** (`2,62M`, `6,6 GFLOPs`) & **`YOLO11s`** (`9,46M`, `21,7 GFLOPs`, có sẵn `yolo11.yaml`): giảm ~20–25% FLOPs, giữ mức tham số nhẹ (nhưng vẫn dùng `P3/8` nên vẫn cần sửa dữ liệu/ảnh mờ).<br>• **`YOLOv8m`** (`25,90M`, `79,3 GFLOPs`): quá nặng cho CPU i5-8350U (~1,5 FPS) và dễ overfit hơn trên 2 cảnh train.<br>• **`RT-DETR-l`**: quá nặng cho CPU và `cls_remap` trong `tasks.py:426` không ánh xạ cho `RTDETRDecoder`. | **Giữ `YOLOv8n` + `YOLOv8s`** làm 2 baseline chuẩn đề cương (hoặc nếu muốn cải tiến, chạy song song thêm `YOLO11n/s` trên cùng tập `val` rồi mới thay thế có kiểm chứng). |
| **Tracker** | **`ByteTrack`** (`bytetrack.yaml`, 2 ngưỡng `0,25`/`0,10`, `track_buffer=30`) | • **`BoT-SORT`** (`botsort.yaml`): mặc định bật `gmc_method: sparseOptFlow` gây tốn CPU vô ích trên **camera cố định H02**; `with_reid: False` mặc định (bật `True` tốn thêm tài nguyên). | **Giữ `ByteTrack`**, tắt không dùng GMC; **bắt buộc sửa đồng bộ `track_buffer` theo `fps * max_track_gap`** để hết cảnh báo lặp trên video 5–15 FPS. |
| **Bộ đọc đèn** | **HSV ROI + `SignalSmoother`** | • **CNN phân loại crop 4 lớp (`red/yellow/green/unknown`):** chịu đèn nhỏ `~12 px` (`IIHS scene-2`) và đèn sẫm (`TE03`) tốt hơn HSV, nhưng thiếu bộ crop đa dạng đã kiểm chứng và rủi ro nhầm `green/unknown -> red`. | **Giữ HSV + `SignalSmoother`** ở mức baseline; tối ưu vùng `S<90` tâm đèn LED trắng/làm mượt bất đối xứng; phát triển CNN phân loại đèn thành pha nâng cấp tiếp theo. |

---

## 4. Danh mục Lỗi & Nút thắt đã phát hiện (Săn lỗi theo từng dòng mã)

### A. Cần xử lý NGAY trước khi bấm "Run All" trên Google Colab
1. **[Critical · I/O Bottleneck] Giải nén & đọc `2.257` ảnh qua Google Drive FUSE + re-hash 65 vòng (`H02_Colab_801010_30_epoch.ipynb:36-47`, `scripts/train_colab.py:27-55,119-141,304`):** `train_colab.py` gắn `on_model_save -> _save_links -> _dataset()` khiến mỗi epoch đều quét SHA-256 toàn bộ `2.257` ảnh + nhãn **2 lần** trên Drive FUSE (~146.000 lượt đọc file trong 30+30 epoch). **Cách sửa:** giải nén `dataset/` sang SSD cục bộ `/content/trafficcam-801010/`, chỉ giữ `--output` ở Drive; chỉ hash dataset trước/giữa/sau lượt chạy.
2. **[High · Siêu tham số] `close_mosaic=10` trên `epochs=30` (`args.yaml:5,27`, `trainer.py:512`):** Tắt mosaic ở epoch 20 làm cả `n` và `s` trong `Run30` đạt đỉnh đúng epoch 20 rồi thoái hóa ở epoch 21–30 (`patience=10` không kích hoạt kịp trước epoch 30). **Cách sửa:** đặt `close_mosaic=5` (hoặc `0`), bật `cos_lr=True` hoặc tăng `epochs=40`, đặt `workers=2` (thay cho mặc định `8` / `16` val worker gây nghẽn Colab 2-vCPU).
3. **[High · Quy trình đánh giá] Ô `Run All` chạy luôn `--split test` (`H02_Colab_801010_30_epoch.ipynb:82-93`):** Tách `--split test` (`Viaduct`) khỏi `Run All` thành ô chạy tay chỉ thực hiện sau khi đã chốt lựa chọn trên `--split val`.
4. **[High · Recovery & Drift] Đường dẫn `OUTPUT` cứng + kẹt resume nếu chết ở epoch 0 + lệch notebook trong ZIP (`H02_Colab_801010_30_epoch.ipynb:21,47`, `train_colab.py:209-215,253`, `package_training.py:192`):** Thêm hậu tố ngày/lần chạy cho `OUTPUT`, kiểm tra ghim `ultralytics==8.4.215`, và đồng bộ `notebooks/train_colab.ipynb` với notebook mới.

### B. Các lỗi nghiêm trọng trong Ứng dụng, Engine & Validation Scripts (đã xác minh tái hiện)
5. **[Critical] `pipeline.py:154` → `engine.py:50,203`:** Kẹp từng tọa độ `xyxyn` về `[0, 1]` khiến hộp nằm ngoài mép (`x1, x2 <= 0`) bị gộp thành `x1 == x2 == 0.0` và làm sập toàn bộ tác vụ video (`ValueError: bbox must have positive width and height`). **Sửa:** kiểm tra `x1 < x2 and y1 < y2` sau khi clip rồi mới tạo `TrackObservation`.
6. **[Critical] `engine.py:367-389`:** Khi bật `line_margin > 0`, xe đi qua `side = 0` lúc đèn xanh rồi vào `side > line_margin` lúc đèn mới bật đỏ vẫn bị bắt nhầm `red_light` (do `previous_side` bị đóng băng trong dải `[-line_margin, +line_margin]`). Ở mức mặc định `line_margin = 0.0`, rung ±1 px quanh vạch lúc xe dừng khi đèn đỏ có thể phát cảnh báo giả.
7. **[Critical] `app.js:119`:** `init()` tải `/api/config` rồi gọi ngay `showPilot(pilots[0])` (`vntraffic-hanoi`, `detection_only: true`), làm vô hiệu hóa nút vẽ và khiến video người dùng tải lên sau đó chạy mà **tắt hết phát hiện vi phạm** nếu không sửa lại cấu hình.
8. **[Critical] `scripts/validate_event_test_manifest.py:56-144`:** Chỉ kiểm tra có đủ tên khóa JSON, chưa kiểm tra giá trị `daylight is True`, `fixed_camera is True`, trùng `video_id`/`sha256`, hoặc cấu trúc sự kiện bên trong `ground_truth_path`.
9. **[High] `pipeline.py:145,160-163` vs `engine.py:320-321`:** `bytetrack.yaml` cố định `track_buffer = 30` khung (bằng `3,0s` ở 10 FPS hoặc `6,0s` ở 5 FPS) lệch với `max_track_gap = 1,0s` -> xóa mất bộ nhớ `emitted` rồi phát cảnh báo trùng ID (đã tái hiện `4` ID trùng trên Idiap `600s`).
10. **[High] `pipeline.py:65` & `app.js:9,60`:** Cấu hình `{"name": "cam", "detection_only": true}` thiếu `"zones"`/`"signals"` vẫn hợp lệ ở `engine.py:109` nhưng văng `KeyError`/`TypeError` khi chạy hoặc mở UI.
11. **[High] `app.py:249`:** `start_pilot` vẫn dùng `ROOT / 'models' / model_name` thay vì `_models_dir() / model_name`.
12. **[High] `app.py:217-224` & `app.js:119`:** Thiếu 1 tệp video/config trong `data/real-pilots/manifest.json` khiến `GET /api/pilots` trả `404` và làm hỏng toàn bộ `Promise.all(...)` khởi tạo trang web.
13. **[Medium/Low đáng lưu ý khác]:** `CAP_PROP_POS_MSEC` từ chối sai video CFR có `start_time > 0.1s` (`pipeline.py:136`); `cw` clip writer thiếu fallback `mp4v` (`pipeline.py:185`); `validate_dataset.py:42` bỏ qua check khi `sha256` rỗng và chưa kiểm tra `source_group` (`validate_dataset.py:27`); `package_training.py:161` chưa `.lower()` SHA-256 khi `verify_zip`; `_check_wrong` reset bộ đếm khi đứng 1 khung (`engine.py:394`); `annotate.js:15` làm tròn 4 chữ số có thể vượt `video.duration`; `Store.connect()` chạy `PRAGMA journal_mode=WAL` lặp trên mọi query (`store.py:24`).

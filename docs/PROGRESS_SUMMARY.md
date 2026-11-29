# Cập nhật tiến độ — 28/11/2026

**Đo lại Benchmark sự kiện Post-R1, hỗ trợ `OC-SORT` & chuẩn hóa kho GitHub (28/11/2026):**
- **Vá `max_track_gap` biên IEEE-754 & bổ sung `tracker_type` (`traffic_violation/engine.py`, `pipeline.py`):** thêm dung sai `1e-9` cho kiểm tra hết hạn track và cho phép cấu hình `tracker_type: "bytetrack" | "ocsort"` trong `CameraConfig` / `_job_tracker` (giữ mặc định `"bytetrack"`). Bổ sung 2 kiểm thử mới trong `tests/test_engine.py` và `tests/test_audit_regressions.py`.
- **Benchmark sự kiện 8 clip Post-R1 (`output/Event_Benchmark_PostR1_20261127/benchmark_summary.json`):** chạy lại đầy đủ sau vá fail-closed R1 với 5 cấu hình (`1.177` khung/cấu hình, đã đo lại sạch `yolov8n_run35` tránh nhiễu thời gian ngủ máy):
  - `YOLOv8n_run30` (`ByteTrack`): `6,211 FPS` CPU, **`0 FP`**, `red_light` `TP=2/FP=0/FN=1` (**`F1=0,800`**), `wrong_way` `1/0/1` (`F1=0,667`).
  - `YOLOv8s_run30` (`ByteTrack`): `3,835 FPS` CPU, `0 FP`, `red_light` `0/0/3` (`F1=0,000`), `wrong_way` `1/0/1` (`F1=0,667`).
  - `YOLOv8n_run35` (`ByteTrack`): `5,848 FPS` CPU, `red_light` `1/0/2` (`F1=0,500`, mất `IIHS scene-2`), trên `Medical Drive` bắt đúng xe tối `#39` tại `14,300s` (sớm hơn `1,328s` so với mốc neo muộn `15,628s`, nên bị chấm `0/1/2` ở ngưỡng `±1,0s`).
  - **`YOLOv8s_run35` (`ByteTrack`)**: `2,657 FPS` CPU, **`0 FP`**, **`red_light` `2/0/1` (`F1=0,800`)**, `wrong_way` `1/0/1` (`F1=0,667`) — khôi phục cả hai ca `IIHS scene-2/3`, nhưng ảnh snapshot xác nhận vẫn gán nhầm nhãn lớp `motorcycle #11` trên xe con đỏ gầm cầu `scene-3`.
  - `YOLOv8s_run35` (**`OC-SORT`**, `use_byte=False`): `3,280 FPS` CPU, `0 FP`, `red_light` `1/0/2` (`F1=0,500`, bỏ sót `IIHS scene-3`), `wrong_way` `1/0/1` (`F1=0,667`) — kiểm chứng lợi thế vòng ghép thứ 2 của `ByteTrack` dưới bóng tối.
- **Chuẩn hóa GitHub & tài liệu:** cập nhật `.gitignore` (gói gọn chỉ `194` tệp / `8,37 MB` có cấu trúc, giữ khóa/trọng số/dữ liệu nặng ngoài Git), đồng bộ `README.md`, `docs/DETECTOR_COMPARISON.md`, `docs/OUTLINE_TRACEABILITY.md`, `docs/NEXT_ACTIONS_FOR_STUDENT.md` (vá nốt mâu thuẫn R6 và dẫn đúng Colab Pha 2 `run35-v2`) và sao lưu biểu đồ `run35` vào `docs/figures/`.

**Chuẩn bị xong bộ dữ liệu, mã nguồn & gói Colab Pha 2 (`run35-v2` · tối 27/11/2026):**
- **Tạo tập `data/staging/trafficcam-801010-v2` (`scripts/prepare_801010_v2.py`):** giữ nguyên tuyệt đối từng byte ảnh và nhãn của `val=242` (`721 car, 795 motorcycle` qua `NoidaSW / NT2 / UCF`) và `test=232` (`Viaduct nd_o2`, tiếp tục khóa). Trên riêng `train`: (1) nâng cấp `1.783` ảnh TrafficCAM lên **4 lớp** (`0: car`, `1: motorcycle`, `2: person`, `3: other_vehicle` từ `Auto/Bus/Truck/LCV/e-Rickshaw/Tractor`), kiểm chứng khớp từng dòng hộp `0/1` với `v1` (`train_excluded_remaining={}`); (2) bổ sung **150 ảnh ban ngày đã rà soát trực quan từ `AAU RainSnow` (`CC-BY-4.0`)** ở 6 chuỗi sạch (`Hasserisvej-1/2/3`, `Hjorringvej-2`, `Ostre-1/3` — đã loại `Hadsundvej-1/2` sau khi soi contact sheet thấy bãi xe bên phải không gán nhãn), đóng góp `16` ảnh nền rỗng hoàn toàn, `38` ảnh không có `car/motorcycle`, `17` xe máy ngoài miền `BLR` và `636 car + 50 person + 182 other_vehicle`. Tổng gói: **2.407 ảnh** (`train=1.933 / 80,31%`, `val=242 / 10,05%`, `test=232 / 9,64%`), `9` nhóm nguồn, `0` rò rỉ.
- **Nâng cấp script huấn luyện, chấm & đóng gói:**
  - `scripts/validate_training_labels.py` & `scripts/package_training.py`: hỗ trợ chuẩn cả schema 2 lớp lẫn 4 lớp (`car, motorcycle, person, other_vehicle`) và từ chối index không liên tiếp.
  - `scripts/train_colab.py`: giữ mặc định cũ nguyên vẹn, bổ sung tùy chọn Pha 2 (`--imgsz`, `--optimizer`, `--lr0`, `--weight-decay`, `--warmup-epochs`, `--mixup`, `--degrees`, `--scale`, `--aug-preset traffic-domain-v2` dùng `A.to_dict`, `--rfs-repeat GROUP:CLASS:FACTOR` lặp chỉ trong `train.txt` không sửa `sources.csv`) kèm khóa kiểm tra resume đồng nhất.
  - `scripts/evaluate_detectors.py`: hỗ trợ mô hình 4 lớp với `classes=[0, 1]` để chấm công bằng trên `val=242` / `test=232` (2 lớp) và bổ sung cờ `--per-group` xuất chỉ số từng `source_group` trong `comparison.json`.
  - Đồng bộ `notebooks/train_colab.ipynb` với `output/H02_Colab_801010_v2.ipynb` (đã cài `albumentations>=1.4.18,<2.1`, giữ `RUN_LOCKED_TEST_EVAL = False`, `--rfs-repeat trafficcam_mumbai_urse_highway:motorcycle:3`, `AdamW(lr0=0.0004, wd=0.005)`, `patience=12`, `close_mosaic=8`, `mixup=0.10`, `degrees=5.0`, `scale=0.6`, `--per-group`).
- **Đóng gói & xác thực ZIP Colab Pha 2 (`output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip`):** `1.030.858.794` byte (`1.234.346.478` byte giải nén), SHA-256 `5a3ac3c58394beebf0f48f467542548931db8e4faa2a57eeb9400c825411dba9` (`4.865` member, `2.407` ảnh/nhãn, CRC, inventory readback & đối chiếu byte mã nguồn đạt `ZIP_CODE_PARITY_DIFFS: []`). Bổ sung bộ kiểm thử `tests/test_phase2_pipeline.py`.

**Thu & kiểm toán kết quả Colab `run35-801010` (`80/10/10` Phase-1 Baseline · 27/11/2026):**
- **Xác thực hồ sơ (`output/Colab_Run35_801010_20261127/`):** đã thu đủ `yolov8n` (dừng sớm epoch 12, tốt nhất **epoch 2**, SHA-256 `c5b78d04...`) và `yolov8s` (resume sạch sau epoch 6, dừng sớm epoch 13, tốt nhất **epoch 3**, SHA-256 `0b7add76...`, khớp `lr/pg0` từng epoch 1–12 và tham số thực `AdamW(lr0=0,001667)`). Tập `test` (`Viaduct`, 232 ảnh) còn nguyên vẹn (`locked_test_evaluated_by_this_recovery=false`).
- **Kết quả `val` (`242` ảnh = `NoidaSW 137 + UCF 75 + NT2 30` / `1.516` hộp):** `YOLOv8n_run35` đạt `P=0,8353, R=0,6533, mAP50=0,7308, mAP50-95=0,5314` (`motorcycle` `R=0,5572`); `YOLOv8s_run35` đạt `P=0,8658, R=0,6649, mAP50=0,7636, mAP50-95=0,5758` (`motorcycle` `R=0,5545`). Đo phân rã theo nhóm nguồn trên CPU: `NoidaSW` (`0,9625` / `0,9414`), `NT2/NT4_O3` (`0,5485` / `0,6217`), `UCF` (`0,1446` / `0,2004`). `confusion_matrix.png` ghi nhận `23.496` FP nền (`n`) và `18.136` FP nền (`s`, chủ yếu nhầm xe `Auto` chưa gán nhãn) cùng `val/cls_loss` tăng vọt sau epoch 2–3 (`+54%` ở `n`, `+101%` ở `s`).
- **Quyết định & bước kế tiếp:** công nhận `run35-801010` là **Baseline sạch `80/10/10` Pha 1**, **không** chạy `--split test` và **chưa** thay trọng số mặc định `models/`; triển khai Pha 2 (`run35-v2`) với lớp phụ `person`/`other_vehicle`, ảnh âm tính sạch, RFS `Mumbai`, `AdamW(lr0=0,0004, wd=0,005)`, `mixup` + `Albumentations` và báo cáo `val` theo nhóm nguồn ([báo cáo rà soát & chẩn đoán chi tiết](COLAB_RUN35_REVIEW_20261127.md)).

**Hoàn thiện vá lỗi `R1–R6` (Option 1), tạo agent `research-optimizer` & đồng bộ Colab trước `run35` (27/11/2026):**
- **Vá R1 (`signals.py`, `pipeline.py`, `engine.py`):** chuyển `SignalSmoother` sang làm mượt bất đối xứng fail-closed (`update_detailed` trả cả `raw_states` lẫn `smoothed_states`, xóa lịch sử đỏ ngay khi gặp `green`/`yellow`, trả `unknown` tại khung mất tín hiệu, kiểm tra đồng thời `raw` và `smoothed` ở `_check_red`, bổ sung `signals_raw` vào `tracks.jsonl` và hoàn thiện điều kiện `side >= -EPSILON` khi `not effective_red`). Lưu ý số liệu `Event_Benchmark_NS_20261125_130849` bên dưới là kết quả cũ trước R1, cần đo lại sau khi sửa R1 / thu `run35`.
- **Vá R2 & R3 (`scripts/validate_event_test_manifest.py`, `tests/test_event_test_manifest.py`):** chặn trùng `file_path`/`sha256`/bản nhãn giữa các `video_id`, chuẩn hóa chữ hoa-thường/khoảng trắng `source_group` và `camera_group`, đối chiếu với video pilot phát triển, kiểm tra decode thực qua `video_info()` và ràng buộc `duration_seconds` + `timestamp` + `review["source"]` trên video `accepted`.
- **Vá R4, R5 & R6:** bổ sung kiểm tra `.extracted-zip.sha256` và `package_training.py --verify` vào ô giải nén của cả hai notebook Colab; chuẩn hóa `Dockerfile` (`TRAFFIC_HOST`, bỏ mặc định `--proxy-headers`) và cảnh báo `-p 127.0.0.1:8000:8000` trong `PRODUCTION_DEPLOYMENT.md`/`README.md`; thống nhất giữ lô 30 ảnh `data/annotation/vn-batch01/` ở phần trạng thái hiện hành (`AGENTS.md`, `README.md`, `DATA_SELECTION_DECISION.md`, `OUTLINE_TRACEABILITY.md`, `QUALITY_REPORT.md`).
- **Tạo agent nghiên cứu & lộ trình tối ưu (`team/skills/research-optimizer/SKILL.md`, `docs/RESEARCH_OPTIMIZATION_PLAN_20261126.md`):** phân tích và xếp hạng các phương án xử lý lệch bối cảnh/lớp (`99,19%` BLR), `0` ảnh âm tính và vật thể nhỏ cho Pha 2 (`run35-v2`) mà không tăng gánh nặng gán nhãn thủ công cho sinh viên.
- **Tái đóng gói ZIP Colab `80/10/10` (`output/TrafficCAM_Colab_801010_20261125/trafficcam-colab-801010.zip`):** `973.794.276` byte, SHA-256 `ef257301ecafed8b05aab21930724d95f89b9fdb0fbece46a93f18e8a9594eee` (`4.564` member, `2.257` ảnh/nhãn, CRC & inventory readback đạt).

**Chuẩn bị bộ chia ~80/10/10 sạch cho hội đồng (tối 25/11/2026):**
- **Tạo gói tách nhóm nguồn `data/staging/trafficcam-801010-v1` (`scripts/prepare_801010_split.py`):** giữ nguyên 2.257 ảnh / 43.807 hộp với **0% rò rỉ `source_group`/`source_video`**, phân bổ lại theo đúng đề xuất `ratio_feasibility.json`: **`Train` = 1.783 (`79,00%`, BLR + Mumbai)**, **`Val` = 242 (`10,72%`, NoidaSW + NT2 + UCF)**, **`Test` = 232 (`10,28%`, Viaduct nd_o2)**.
- **Đóng gói Colab ZIP `80/10/10` ban đầu & nâng cấp thành bản 27/11 ở mục trên:** notebook 1-nhấp `output/H02_Colab_801010_30_epoch.ipynb` (đọc ảnh từ SSD `/content/`, ghim `ultralytics==8.4.215`, `epochs=35`, `close_mosaic=5`, `cos_lr`, `workers=2`, khóa `--split test` và thêm check `.extracted-zip.sha256`). Giữ nguyên bản `trafficcam-combined-review-v1` (90,6/6,1/3,3) và kết quả `run30` cũ để tách bạch hai lần thực nghiệm.

**Làm rõ phạm vi từ GVHD & hoàn thiện thực nghiệm (chiều-tối 25/11/2026):**
- **Không yêu cầu sinh viên tự gán nhãn dữ liệu nữa:** GVHD đã thống nhất không bắt buộc sinh viên tự gán nhãn thủ công (lô 30 ảnh `data/annotation/vn-batch01/` chuyển sang trạng thái tùy chọn/lưu trữ tham khảo, không còn là điều kiện chặn). Toàn bộ dữ liệu huấn luyện và kiểm định dùng bộ công khai có nhãn tác giả kèm ghi công nguồn đầy đủ; trọng tâm chuyển sang hoàn thiện chất lượng suy luận video/sự kiện, đánh giá độc lập (PI 3.1/3.2) và quyển báo cáo.
- **Hoàn thiện engine & theo dõi hai giai đoạn (`engine.py`, `signals.py`, `pipeline.py`):** bổ sung bộ làm mượt đèn `SignalSmoother` theo cửa sổ trượt (`signal_smoothing_window`), trễ vạch dừng `RedLightConfig.line_margin`, giữ `max_unknown_gap`, đặt mặc định `yolov8s_trafficcam_run30_best.pt` trên API/UI (`/api/health` trả `default_model`) và đổi mặc định `CameraConfig.confidence_threshold` về `None` để tránh cắt mất hộp tin cậy `[0,10; 0,25)` nuôi giai đoạn 2 của ByteTrack.
- **Benchmark sự kiện 8 clip đa nguồn (`output/Event_Benchmark_NS_20261125_130849/benchmark_summary.json`):** `YOLOv8n_run30` đạt **`8,534 FPS` CPU**, **`0 FP`** trên cả 8 clip, vượt đèn đỏ `TP=2, FP=0, FN=1` (`Precision=1,000, Recall=0,667, F1=0,800` — bắt đúng `IIHS scene 2` lúc `0,734s` và `scene 3` lúc `1,335s`), đi ngược chiều `TP=1, FP=0, FN=1` (`F1=0,667` — `Medical Drive` lúc `15,700s`). `YOLOv8s_run30` đạt **`4,445 FPS` CPU**, **`0 FP`**, đi ngược chiều `F1=0,667` (`16,500s`), vượt đèn đỏ `TP=0, FP=0, FN=3` do đứt/nhảy track trên clip VHS 640×360 mờ.
- **Thử nghiệm vận hành 10 phút / 600 giây bật đủ luật (`output/Idiap_runtime_run30_s_20261125/audit.json`):** chạy `first-600s-5fps.avi` (3.000 khung hình) bằng `yolov8s_trafficcam_run30_best.pt` với đầy đủ vùng/vạch/đèn hoàn tất **`3.000/3.000` khung** trong **`849,001s` (`3,534 FPS` CPU)**, RSS đỉnh **`532,6 MiB`**, `16.305` quan sát, `unknown_signal_frames = 3.000` -> `0` báo nhầm đèn đỏ và `37` cảnh báo `wrong_way`.
- **Kiểm thử, kiểm toán Phương án 1 & đóng gói bàn giao (cập nhật 26/11/2026):** sau khi hoàn tất rà soát `model-data-auditor` (`docs/MODEL_DATA_BUG_AUDIT_20261125.md`) và sửa các lỗi Priority 1–2 (`engine.py`, `pipeline.py`, `store.py`, `app.py`, `app.js`, `annotate.js`, `scripts/*`, notebook Colab), toàn bộ suite đạt `274/274` unit test Python (`9` test hồi quy mới trong `tests/test_audit_regressions.py`), `5/5` test JS, `validate_event_test_manifest.py` hợp lệ (`locked=false`, 5 ứng viên chờ xác nhận chính thức ngoài công cụ); cập nhật quyển báo cáo Word `output/H02_Ban_thao_bao_cao_20261125.docx` và gói mã nguồn `output/TrafficLab_Source_20261125.zip`.

**Hoàn tất thu hồ sơ Colab `run30`, so sánh n/s, chạy video trọng số mới và cập nhật báo cáo:**
- **Thu đủ hồ sơ Colab (`run30-20261125T024123Z`):** đã tải đủ 34 tệp về `output/Colab_Run30_20261125/`, xác minh khớp SHA-256 cho cả `yolov8n/weights/best.pt` (`60dcc082...`) và `yolov8s/weights/best.pt` (`0ac98a6b...`), cài đặt vào `models/yolov8n_trafficcam_run30_best.pt` và `models/yolov8s_trafficcam_run30_best.pt`. Cả hai mô hình đều chạy đủ 30/30 epoch (tốt nhất tại epoch 20).
- **So sánh n/s (`evaluate_detectors.py` CPU):** trên `val` (137 ảnh NoidaSW), `YOLOv8s` đạt `mAP50=0,985 / mAP50-95=0,836` (vượt `YOLOv8n` `0,966 / 0,791`, đặc biệt xe máy `0,750` so với `0,695`). Trên `diagnostic-test` (75 ảnh UCF góc máy lạ), `YOLOv8s` đạt `mAP50=0,326 / mAP50-95=0,175` so với `0,078 / 0,032` của `YOLOv8n`. Trên 360 khung Quang Trung (CPU), `YOLOv8n` đạt `6,671 FPS` còn `YOLOv8s` đạt `3,958 FPS` nhưng phát hiện nhiều hơn `+52,8%` lượt xe máy (`2.960` so với `1.937`). Chọn `YOLOv8s_run30` làm trọng số ưu tiên về chất lượng. [Bảng so sánh chi tiết](DETECTOR_COMPARISON.md).
- **Chạy video với trọng số mới (`New_weights_followup_20261125_120154`):** trên Medical Drive (217 khung), cả `n` và `s` đều phát 1 cảnh báo đi ngược chiều (`15,7s` và `16,5s`). Trên NJIT bình thường (60 khung), cả hai đều `FP=0`. Trên NJIT ngược chiều, IIHS vượt đỏ và Friant TE03 vẫn `0` cảnh báo do đứt chuỗi theo dõi / trạng thái đèn `unknown` ngay trước vạch.
- **Kiểm thử & hồ sơ:** `253/253` test phần mềm đạt trong `29,998s` (`work/tests-20261125-final.log`); `validate_event_test_manifest.py` hợp lệ (`locked=false`, 5 ứng viên chờ duyệt đầy đủ). Đã cập nhật bản thảo Word `output/H02_Ban_thao_bao_cao_20261125.docx` và gói mã nguồn `output/TrafficLab_Source_20261125.zip`.

**Sau lượt Colab:** đã quan sát marker `BOTH_MODELS_TRAINING_COMPLETE` tại `run30-20261125T024123Z`; biểu đồ YOLOv8s ghi đủ 30 epoch. Log validation best.pt của s: Precision=0,974, Recall=0,954, mAP50=0,985, mAP50–95=0,834 trên 137 ảnh/919 hộp. Chưa tải CSV/checkpoint, chưa xác minh số epoch n, chưa tích hợp trọng số mới vào ứng dụng. Manifest sự kiện kiểm tra lại: hợp lệ nhưng chưa khóa, 5 ứng viên/0 accepted/0 nhãn test. Tiếp theo thu hồ sơ run, so sánh n/s và chạy lại video phát triển trước đánh giá độc lập. [Bản lưu tiến độ và review sau huấn luyện](COLAB_RUN30_REVIEW_20261125.md).

Đã thử thêm ngữ cảnh NJIT 10 giây với cả n/s và toàn cảnh ngày IIHS với đầu đèn bên phải. Cả ba lượt hoàn tất nhưng chưa phát cảnh báo mục tiêu. Đã xác định thêm hiện tượng nhận xe thành truck/bus và khung unknown ngay trước lúc cắt vạch. Notebook 30 epoch đã có patience=10 và phiên bản script đồng bộ, có kiểm tra giữ tham số khi resume. [Chẩn đoán và cấu hình](CONTEXT_FOLLOWUP_20261125.md).

Đã thêm đoạn bình thường NJIT dài 4 giây và chạy cơ sở YOLOv8n qua H02 trên ba bản trích có nhãn. Đọc lại đủ 104 khung. Lượt này bỏ sót hai sự kiện, không có cảnh báo nhầm trên đoạn bình thường. Đã khoanh vùng mất chuỗi quan sát xe NJIT và đọc sai màu đèn IIHS. ROI đầu đèn bên phải chặt hơn đọc đỏ 28/31 khung trong khảo sát riêng. Đây là số đo trên bộ phát triển ngắn, chưa là điểm test cuối. [Kết quả và chẩn đoán](REVIEWED_CLIPS_BASELINE_20261125.md).

Đã có thêm một nhãn đối chiếu vượt đèn đỏ cho xe đỏ trong đoạn IIHS ngày số 3. Xem đủ 31 khung bản trích, kiểm tra hai đầu đèn và ảnh trước/sau điểm cắt. Mốc 0,634 giây bản trích tương ứng 1,301 giây đoạn ngày. Cùng nhãn NJIT trước đó, hiện có ví dụ gán thời gian/vị trí cho cả hai hành vi; tập test cuối vẫn cần đoạn bình thường và thêm mẫu. [Hồ sơ vượt đỏ](IIHS_TEMPORAL_REVIEW_20261125.md).

Đã duyệt từng khung của một đoạn ngắn NJIT camera 1 và lưu một nhãn đối chiếu đi ngược chiều. Bản trích gồm 13 khung giữ nguyên điểm ảnh, kết thúc trước lớp khung cảnh báo tác giả xuất hiện. Nhãn tại 0,733 giây bản trích ứng với 5,733 giây nguồn. Hồ sơ chỉ xác nhận đoạn ngắn đã xem, toàn bộ clip và tập test chính vẫn cần rà soát. Bộ kiểm thử đạt 252/252. [Nhãn, ảnh và giới hạn](NJIT_TEMPORAL_REVIEW_20261125.md).

## Ngày 24/11/2026

Đã tìm và tải thêm hai video đi ngược chiều ban ngày từ NJIT, tổng 1.754 khung, cùng video camera vượt đèn đỏ IIHS dài 20,72 giây. Đã tách ba cảnh ngày của IIHS thành clip riêng và giữ ánh xạ về nguồn. Có năm clip ứng viên mở trực tiếp trên máy; cần gán nhãn thời điểm/vị trí và liên hệ đèn–làn trước khi chấm. Các video NJIT có lớp cảnh báo tác giả. [Video, ảnh và điều kiện sử dụng khi đo](TEST_VIDEO_CANDIDATES_20261124.md).

Bước chốt video test đã sàng lọc thêm năm cửa sổ OTA chưa dùng. Ảnh gốc ở giữa cả năm cửa sổ đều là cảnh đêm, nên loại theo phạm vi ban ngày của đề cương. Đã lưu ID, giây UTC, frame và hash ảnh; chưa thêm nhãn test mới. Bộ kiểm thử đạt 248/248 trong 23,772 giây. [Ảnh và danh mục loại](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-năm-cửa-sổ-ota-còn-lại-ngày-24112026).

Đã kiểm tra lại lịch sử huấn luyện khi rà soát biểu đồ epoch. Lượt cục bộ có cấu hình 30 epoch trên CPU nhưng `results.csv` chỉ ghi epoch 1, thời gian tích lũy 1.726,42 giây. Lượt Colab 3 epoch đã xác minh trước đó thuộc thí nghiệm riêng. Chưa có log đủ 30 epoch được xác nhận. Đã bổ sung công cụ vẽ loss và mAP từ CSV, thêm ô hiển thị biểu đồ vào notebook cục bộ. [Biểu đồ lượt local30 hiện có](../output/Training_Plots_20261124/local30-yolov8n/training-curves.png) · [Mã vẽ](../scripts/plot_training.py).

Đã chạy trọn chuỗi H02 trên clip Friant TE03. ID 12 bám xe sedan bạc và điểm đáy hộp cắt vạch nháp ở khoảng 1,800–1,833 giây. Bộ đọc đèn trả chưa xác định tại thời điểm này nên luật bỏ qua, tác vụ hoàn tất với 0 cảnh báo. Đã đọc lại đủ 251 khung đầu ra, đạt 6,935 FPS trên CPU. Bộ kiểm thử đạt 248/248. [Ảnh, quỹ đạo và nguyên nhân chưa phát cảnh báo](FRIANT_PIPELINE_20261124.md).

Đã tải thêm video Jackson 62 giây, khớp checksum tác giả và giải mã đủ 1.861 khung. Bộ đọc đèn giữ đúng ROI và ngưỡng cũ: 4/4 mốc đỏ trả đỏ, 3/3 mốc vàng trả chưa xác định, 7/8 mốc xanh trả xanh. Đây là khảo sát pha đèn ở một bản ghi khác cùng camera, góp thêm tình huống lỗi cho Chương 3. [Video và số đo](SIGNAL_PHASE_COMPARISON_20261122.md#bổ-sung-bản-ghi-jackson-ngày-24112026).

Đã chạy thêm hai mô hình huấn luyện sẵn trên ca xe xa Medical Drive. Hộp xe theo tác giả có trung vị chỉ khoảng 9,6 × 7,7 pixel. Tại 70 mốc đối chiếu, YOLOv8n và YOLOv8s giữ hộp theo dõi chồng IoU ít nhất 0,5 ở 17 và 19 mốc. Phép khảo sát này giúp chỉ ra giới hạn khi xe quá nhỏ; hộp tác giả cần được rà soát thủ công trước khi dùng làm nhãn đánh giá. Bộ kiểm thử đạt 248/248 trong 26,257 giây. [Chi tiết ca xa](MEDICAL_DIAGNOSTIC_20261124.md#ca-xe-xa-và-giới-hạn-quan-sát).

H02 đã tạo một cảnh báo đi ngược chiều trên video thật Medical Drive, tại giây 14,6 của đoạn dẫn xuất. Đã kiểm tra đúng xe tối màu qua sáu ảnh đối chiếu hộp dự đoán với ID của tác giả. Tác vụ xử lý đủ 217/217 khung, có ảnh và clip trước/sau cảnh báo, đạt 6,388 FPS trên CPU. Camera này đã được dùng để cấu hình vùng nên phục vụ phân tích Chương 3. Tập test độc lập cho hai hành vi vẫn cần hoàn thiện. [Kết quả chạy và giới hạn](MEDICAL_DIAGNOSTIC_20261124.md).

Đã đối chiếu đủ 69 khung của clip thử FETV 002_014 với video gốc và xác định phép quy đổi vị trí xe sau khi cắt ảnh. Có thể tra ngược một cảnh báo về đúng khung nguồn để rà soát. Ví dụ xe máy đỏ vẫn ở tập phân tích do hướng hợp lệ của nhánh đường chưa được xác minh độc lập. [Bảng đối chiếu và cách quy đổi](FETV_001_DIRECTION_20261121.md#đối-chiếu-ví-dụ-tác-giả-ở-camera-002).

## Ngày 23/11/2026

Đã sàng lọc ba nguồn thay thế cho tập sự kiện: pNEUMA Vision, inD và CityFlowV2. URL Zenodo của pNEUMA Vision đọc được 256 byte đầu (HTTP 206), nhưng bộ chỉ có ảnh lấy mỗi 10 khung và chưa có lịch pha đèn đi kèm, nên chưa tải gói 4,73 GB. Chưa có nhãn sự kiện mới. [Bảng sàng lọc và căn cứ](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-nguồn-thay-thế-trước-khi-tải-lớn).

Đã đối chiếu nhãn D của Idiap với 107 ảnh lấy theo giây trong cửa sổ 36:08–37:54: xe đi vào khu vực dành cho người đi bộ, chưa đủ căn cứ làm mẫu dương hoặc âm H02. Đã xác định giấy phép video NGSIM Lankershim từ danh mục riêng (CC BY-SA 4.0); URL tải ZIP vẫn trả HTTP 403. [Minh chứng Idiap](IDIAP_TRAFFIC_JUNCTION_20261123.md) · [Hồ sơ nguồn NGSIM](H02_EVENT_ACCEPTANCE_STATUS.md).

Đã thêm `--coverage-only` để kiểm kê nhãn đã duyệt theo mốc 30 vượt đỏ, 30 ngược chiều và 30 đoạn bình thường trước khi chạy mô hình. Hồ sơ ứng viên chưa duyệt bị từ chối khi chạy thử. Đã xác định danh mục video Lankershim của FHWA, nhưng hai điểm truy cập trả HTTP 403; chưa có mẫu test mới. [Hướng dẫn kiểm kê](EVENT_ANNOTATION.md#chấm-cùng-hồ-sơ-duyệt-video) · [Nguồn](H02_EVENT_ACCEPTANCE_STATUS.md).

Công cụ đánh giá đã đọc được hồ sơ duyệt toàn bộ video do giao diện gán nhãn xuất ra. Nhờ đó báo cáo giữ được cả các video đã duyệt có 0 sự kiện và đếm cảnh báo phát sinh trên các video này là báo nhầm. Hàng đợi ca chưa rõ của dự án đã được thử trực tiếp và bị từ chối khi dùng làm nhãn chuẩn. Đã chạy đạt 247 kiểm thử phần mềm. [Quy trình chấm](EVENT_ANNOTATION.md#chấm-cùng-hồ-sơ-duyệt-video).

Đã chọn hai nguồn để kiểm chứng quy tắc giao thông. Utah có video và nhật ký pha đèn theo nút giao; Lankershim có sơ đồ hướng làn do FHWA công bố. Việc tải mẫu Utah hiện gặp HTTP 403. Chưa có sự kiện mới đủ căn cứ để đưa vào phép đo F1. [Kết quả rà soát nguồn](H02_EVENT_ACCEPTANCE_STATUS.md).

Hệ thống đã xử lý liên tục 10 phút video giao thông thật của Idiap trên CPU với YOLOv8n huấn luyện sẵn và ByteTrack. Ở đầu vào 360 × 288 và 5 khung/giây, tác vụ mất 6 phút 22 giây. Đã đọc lại đủ 3.000 khung đầu ra và đối chiếu từng mốc thời gian. Để đánh giá độ chính xác của hai cảnh báo, nhóm còn cần mẫu vượt đèn đỏ, đi ngược chiều và lưu thông bình thường có căn cứ độc lập. Nhãn dừng quá vạch của Idiap chưa đủ để kết luận vượt đèn đỏ. [Kết quả, ảnh và hồ sơ nguồn](IDIAP_TRAFFIC_JUNCTION_20261123.md).

Đã sàng lọc 51 clip FETV ở ba nhóm 005, 016, 019. Ba đoạn xem kỹ của nhóm 019 cùng camera và nằm trong khoảng hơn ba phút theo đồng hồ trên ảnh, giữ chung nhóm nguồn. Chưa bổ sung sự kiện đủ căn cứ đánh giá. [Quyết định và ảnh đối chiếu](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-bổ-sung-ba-nhóm-fetv-ngày-23112026).

Đã chạy bản gốc VnTraffic 1080p qua pipeline YOLOv8n/ByteTrack trên CPU, kiểm tra đủ 510 khung đầu ra, đạt 6,111 FPS và RSS lớn nhất quan sát 1.063,8 MiB. Đã đối chiếu nguồn cho bài thử dài; lượt này đo trên 17 giây. [Kết quả và tình trạng bài thử 10 phút](RUNTIME_SOURCE_REVIEW_20261123.md).

## Ngày 22/11/2026

Đã bổ sung ảnh phóng vùng đèn đang chọn trên khung đầu video, kèm kích thước vùng ảnh và tên vùng đường gắn với đèn trong cấu hình. Khi đổi nguồn, giao diện xóa ảnh xem trước cũ. Kiểm tra trên Chrome với bản ghi Friant đã thử tải video, chuyển giữa hai đèn, lưu cấu hình và quay về video thử chỉ theo dõi. Ảnh phóng là công cụ kiểm tra bằng mắt. Người dùng vẫn cần xác minh đầu đèn thực tế điều khiển đúng làn. [Ảnh giao diện đã kiểm tra](../work/signal-preview-verified.png) · [Nhật ký 246 kiểm thử](../work/tests-signal-preview-20261122.log).

Thử chuyển tọa độ đầu đèn sang đoạn Friant quay ở thời điểm khác: trên video4, cấu hình video6 lấy nhầm nền nhưng vẫn trả đỏ 13/18 mốc. Kiểm tra khớp ảnh đã chặn cả 13 mốc đó, đồng thời từ chối cả cấu hình video3 gần đúng đầu đèn. Đã ghi nhận giới hạn tái sử dụng tọa độ khi khung hình thay đổi. [Kết quả kiểm tra chéo giữa các clip](SIGNAL_POSITION_PILOT_20261122.md#chuyển-cấu-hình-sang-đoạn-quay-khác-ở-friant).

Đã thử hai cách dùng vị trí bóng sáng. Chia đều hộp đèn chặn hai mốc vàng bị nhầm đỏ nhưng làm mất thêm năm mốc đỏ. Đặt tâm từng bóng theo camera khớp 78/78 mốc ngoài các khung đặt tâm, nhưng vẫn trả đỏ ở một khung chuyển pha mà người xem chưa thể xác định. Tiếp tục giữ ở mức thử nghiệm và cần kiểm tra phiên độc lập. [Kết quả, dữ liệu và cách tái lập](SIGNAL_POSITION_PILOT_20261122.md).

Đã đối chiếu bộ đọc đèn trên 79 mốc của Quang Trung và Jackson. Tại Jackson có hai mốc trong cùng một pha vàng được trả về đỏ. Tại Quang Trung, ba mốc vàng trong bảng chính đều trả chưa xác định. Đã lưu bảng màu và ảnh theo từng mốc để so sánh ở Chương 3. [Phân tích màu đèn](SIGNAL_PHASE_COMPARISON_20261122.md). QA đã sửa hai lỗi về nối quỹ đạo qua pha đèn và chuẩn hóa ID đèn; [246/246 kiểm thử đạt](QUALITY_REPORT.md).

Đã chạy bộ đọc đèn H02 trên 91 khung của TE03 với cấu hình nháp hiện có. Tất cả trả về `unknown`. Đã lưu ảnh đèn, số đo từng khung và lý do giữ clip ở nhóm ca khó. [Phân tích tín hiệu TE03](H02_EVENT_ACCEPTANCE_STATUS.md#đối-chiếu-bộ-đọc-đèn-với-te03-ngày-22112026). Kiểm thử phần mềm đạt [244/244](../work/tests-20261122-te03.log).

## Ngày 21/11/2026

**Minh họa hai luật H02.** Đã dựng hai hình từ khung video, cấu hình vùng thực tế và nhật ký theo dõi. [TE03 ở 1,60–1,90 giây](../output/H02_event_figures/TE03.png) cho thấy xe con màu bạc tiến tới vạch nháp. [FETV ở 3,33–4,00 giây](../output/H02_event_figures/FETV_ID84.png) cho thấy xe máy vẫn hiện trong ảnh khi ByteTrack mất ID 84. Cả hai phục vụ phân tích tình huống khó. [Điều kiện chấp nhận từng clip để đánh giá](H02_EVENT_ACCEPTANCE_STATUS.md).

**Thử định vị biển trên ô tô.** Đã xem 54 khung của camera 10 và đánh dấu sáu vùng biển trước trên hai xe. Kiểm tra độc lập xác nhận sáu ảnh cắt khớp pixel video gốc. Trên sáu khung đã chọn, YOLOv8n pretrained khoanh ô tô, sau đó OpenCV tìm thành phần sáng có dạng ngang ở nửa dưới từng hộp xe. Hộp tham chiếu chỉ dùng đối chiếu sau dự đoán. Ở khung 53, một vùng đề xuất chồng lên hộp tham chiếu xe đỏ với IoU 0,680. Ở các khung 27, 32, 37, 45 và 49, IoU cao nhất bằng 0. Mỗi khung chỉ đánh dấu một biển mục tiêu, các xe khác chưa được gán nhãn đầy đủ. Kết quả này mô tả lượt khảo sát có chọn mẫu, chưa cho phép tính độ chính xác chung hoặc xác nhận chuỗi ký tự. [Ảnh và hộp nháp](../output/Plate_source_review/cam10_followup/README.md) · [Tọa độ mọi vùng đề xuất](../output/Plate_source_review/cam10_proposals/proposals.json) · [Mã chạy thử](../work/cam10_plate_proposals.py) · [Kiểm tra nguồn VNLP](VNLP_SOURCE_REVIEW.md).

Đã chạy bổ sung YOLOv8s pretrained trên hai clip Quang Trung để so với YOLOv8n. Cùng 360 khung, tốc độ gộp trên CPU i5-8350U đạt 6,900 FPS (n) và 3,804 FPS (s) trong chế độ phát hiện và theo dõi. Tổng thời lượng nguồn của phép so sánh là 12 giây. [Bảng thời gian và điều kiện đo](DETECTOR_COMPARISON.md#tốc-độ-ứng-dụng-trên-hai-đoạn-quang-trung). Bộ kiểm thử sau thay đổi công cụ chạy đạt [244/244 trong 23,199 giây](../work/tests-20261121-tracking-compare.log).

Đã đối chiếu nhãn train/validation của gói Colab. Tập validation chỉ gồm nhóm NoidaSW, có 495 hộp ô tô và 424 hộp xe máy. Trung vị chiều cao hộp tương đối của mỗi lớp ở validation lớn gấp khoảng 3,8 và 4,3 lần so với train. Đã đưa giới hạn này vào phần diễn giải mAP của Chương 3. [Phân tích detector](DETECTOR_COMPARISON.md#phạm-vi-của-kết-quả-validation) · [Bảng đếm theo nguồn và lớp](../output/TrafficCAM_Split_Review_20261119/pilot_label_heights_by_group.csv). Kiểm tra lại phần mềm đạt 244/244 trong 27,079 giây. [Nhật ký](../work/tests-20261121-chapter3.log).

Đã tải bốn video bổ sung từ Zenodo, kiểm tra checksum và giải mã 9.194 frame. `video4.mp4` và `video6.mp4` trùng các đoạn của TE04, nên giữ cùng nhóm và không cộng thêm mẫu test. Đã thu hẹp cửa sổ xem lại TE03 tới 1,7–1,9 s và ghi 10 ca khó có minh chứng cho Chương 3. [Kết quả đối chiếu video](EVENT_CANDIDATES_20261119.md#kiểm-tra-bổ-sung-ngày-21112026) · [Mười tình huống khó](QUALITY_REPORT.md#mười-tình-huống-khó-trên-video-cho-chương-3) · [Đối chiếu detector](DETECTOR_COMPARISON.md).

Đã rà soát 41 mẫu clip FETV nhóm 001, giải mã lại 4 clip chọn lọc và ghi mốc cho các trường hợp hai hướng đi qua hai phía dải phân cách. Đã tải và giải mã thêm hai video từ nguồn nghiên cứu đi ngược chiều, tổng 10.997 frame. Một tệp có timestamp lùi và cả hai đang chờ căn cứ về quyền media và hướng hợp lệ. Chưa bổ sung GT. Kiểm thử phần mềm ngày 21/11 đạt **244/244**. [FETV 001](FETV_001_DIRECTION_20261121.md) · [Nguồn bổ sung](WRONG_WAY_SOURCE_REVIEW_20261121.md) · [QA](QUALITY_REPORT.md).

Đã xác minh trên Colab lượt pilot 3 epoch của YOLOv8n và YOLOv8s trên Tesla T4, đối chiếu SHA-256 hai trọng số với báo cáo Drive. Trên cùng 137 ảnh validation/919 bbox, mAP@0.50 lần lượt là **0,9631 / 0,9557** và mAP@0.50:0.95 là **0,7790 / 0,7975**. Đây là kết quả detector cho Chương 3. Test độc lập và F1 sự kiện vẫn chờ dữ liệu đủ căn cứ. [Nhật ký và đường dẫn báo cáo](COLAB_PILOT_20261119.md#colab-run-and-verification--updated-21-november-2026).

Đã chạy YOLOv8n pretrained và ByteTrack trên CPU cho hai đoạn Quang Trung, mỗi đoạn 6 giây. Mỗi video kết quả đọc lại đủ 180/180 frame. Tốc độ xử lý đạt 5,538 FPS (A) và 9,149 FPS (B). Hai đoạn cùng bản ghi, chỉ chạy phát hiện/theo dõi; chưa dùng để đánh giá độ chính xác hoặc nghiệm thu 10 phút. [Kết quả và video](QUANGTRUNG_TRACKING_PILOT.md).

Nhánh FETV tiếp theo đã đối chiếu năm bảng ảnh nhóm 004 và rà soát xe rẽ phải trong clip `004_008`. Không đọc được hướng cho phép của làn sau khi rẽ: giữ đoạn này làm ví dụ khó, không đưa vào GT. [Bằng chứng theo frame](FETV_DIRECTION_FOLLOWUP.md). QA bổ sung bốn ca kiểm thử chuyển vùng; toàn bộ 243 kiểm thử đạt.

Đã kiểm tra hình ảnh của 6 clip thuộc nhóm FETV 006 và trích chuỗi frame chi tiết ở 2 clip. `006_035` có xe đi về hai hướng ở hai phía đảo: dùng làm ví dụ cần cấu hình vùng riêng, chưa xác minh sự kiện đi ngược chiều hay đoạn âm tính. [Bằng chứng theo frame và quyết định sử dụng](FETV_MEDIAN_20261120.md).

## Đã đóng gói Colab và rà soát split/video sự kiện

- Đã tạo ZIP chạy Colab **973.793.922 byte (~929 MiB)**: `output/TrafficCAM_Colab_Pilot_20261119/trafficcam-colab-pilot.zip`. Có đủ 2.257 ảnh/nhãn, scripts, notebook, YAML tương đối, manifest và minh chứng chuyển đổi. Hash/CRC/inventory 4.560 file được kiểm tra lại. [Hướng dẫn tái lập và kết quả pilot](COLAB_PILOT_20261119.md).
- Agent split kiểm tra clock/scene và 15 cặp tương đồng, phát hiện nguồn full/first có thể cách nhau vài giây dù ID khác. Không đủ bằng chứng tách phiên độc lập để đạt 70/15/15. Giữ 2.257 ảnh/ratio 90,6/6,1/3,3 làm diagnostic exception, không hạ mục tiêu đề cương. Tính toàn bộ 729 cách gán 6 nhóm cho thấy gần nhất 79,00/10,72/10,28%, chưa kích hoạt. Chi tiết [TRAFFICCAM_SPLIT_DECISION_20261119.md](TRAFFICCAM_SPLIT_DECISION_20261119.md).
- Nhánh event đã decode **15.910 frame** của 5 video, xem 25 sheet theo giây và các crop. Có 4 cửa sổ review cụ thể; TE03/video3.mp4 là ứng viên cấu hình hình học, **0 GT event verified**. Hai video tối không ưu tiên, compilation có cảnh trùng TE03; QuangTrung vẫn uncertain. Draft hình học không dùng trực tiếp chạy sự kiện. [EVENT_CANDIDATES_20261119.md](EVENT_CANDIDATES_20261119.md).
- **239/239 test phần mềm đạt trong 24,111 giây**. Chuẩn bị ZIP là đầu ra mới, không phải train chính thức hoặc bằng chứng mAP/F1. Sinh viên có thể upload ZIP lên Drive và chạy pilot theo hướng dẫn; không cần tự chuẩn bị thêm dữ liệu.

## Đã vượt mốc số lượng: 2.257 ảnh có nhãn YOLO

- Tải đủ **2.024 cặp frame0 JPG/JSON** từ ba partition first-frame, không lấy ảnh không nhãn để đếm. Body **1.600.541.540 byte**, 2.020 hash JPG unique; **1.993 hash mới** so Fully_annotate. Đầu vào ở `data/raw/trafficcam-firstframes-v1/`.
- Agent QA mở 57 overlay sheets phủ toàn bộ ảnh mới và các ảnh đại diện, kiểm tra 34.080 shape; chọn **980 ảnh mới** sau lọc. Giữ đủ 1.277 ảnh đã chọn trước, loại trùng và ghép thành **2.257 ảnh / 43.807 bbox (25.838 car + 17.969 motorcycle)** tại `data/staging/trafficcam-combined-review-v1/`.
- **Số lượng ảnh đã vượt 2.000 thêm 257 ảnh**, không còn khoảng thiếu số ảnh. Kiểm tra labels, manifest/YAML, mọi dòng bbox, hash ảnh/nhãn gốc và nguồn split đều đạt. **231/231 test phần mềm đạt trong 23,678 giây**. Chưa train bộ ghép.
- Split hiện tại **2.045 train / 137 val / 75 diagnostic-test**, khoảng **90,6% / 6,1% / 3,3%**, chưa gần mục tiêu 70/15/15. Giữ để truy vết diagnostic; trước huấn luyện chính thức cần chốt lại split theo nhóm nguồn hoặc bổ sung nguồn đánh giá, không random ảnh cùng phiên để đạt tỷ lệ.
- 1.029 thư mục publisher / 6 grouping units không đồng nghĩa số video gốc độc lập được xác minh. Mốc ≥20 video, final test và GT hai sự kiện còn riêng. Không tăng lô 30 ảnh sinh viên tự gán. Chi tiết [TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md](TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md).
- Nhánh alias đã kiểm tra Motor Bike/Moterbike/Bike thực: đề xuất có thể phục hồi 28 ảnh thêm, nhưng **chưa tích hợp vào gói 2.257 ảnh**; Bike không ánh xạ chung vì có bicycle và loại xe khác. Xem [TRAFFICCAM_ALIAS_REVIEW_20261119.md](TRAFFICCAM_ALIAS_REVIEW_20261119.md).

## Đã thu toàn bộ 2.340 cặp; gói YOLO tăng lên 1.277 ảnh

- Tải đủ bản Fully_annotate chính chủ: **2.340 JPG/JSON / 78 thư mục**, giữ ZIP gốc **2.020.305.572 byte** tại `data/raw/trafficcam-full-v1/`. CRC, giải mã ảnh, dimensions và hash đạt. Có 2.338 JPG unique, **2.032 JPG unique mới** so với toàn bộ raw trước, hai ảnh lặp trong archive.
- Agent QA xem đủ 78 contact sheets và đại diện 8 cảnh, kiểm tra 65.791 shape. Gói thực `data/staging/trafficcam-full-review-v1/`: **1.277 ảnh / 31.963 bbox (17.172 car + 14.791 motorcycle)**. Split **1.086 train / 116 val / 75 diagnostic-test**, giữ nguồn và nhãn tác giả.
- Loại 1.063 frame (8 imagePath không khớp, 136 bbox không hợp lệ, 919 thêm do coverage/taxonomy). Chuyển bbox có opt-in extent-only: 176 bbox mục tiêu từ polygon topology lỗi nhưng extent hợp lệ, không clip/sửa tọa độ; 153 bản ghi nhãn lặp chính xác được loại có ghi vết. Theo dõi mọi shape trong transformations.json, không sửa geometry vùng giám sát.
- Cả validator labels/manifest và kiểm tra độc lập bbox/hash/split đạt. **226/226 test phần mềm đạt trong 25,337 giây**. Chưa huấn luyện gói 1.277 ảnh; số đo diagnostic trước chỉ thuộc gói 7 ảnh.
- Còn **723 ảnh** so mốc 2.000 đã chọn. 49 thư mục selected / 5 nhóm cảnh không tự chứng minh 49 video gốc độc lập; vẫn cần đối chiếu yêu cầu ≥20 video, không phải 20 camera. Chưa có GT vi phạm mới. Tiếp theo bổ sung nguồn/partition có nhãn phù hợp, không cộng ảnh raw bị giữ lại để báo đủ.
- Báo cáo [TRAFFICCAM_FULL_REVIEW_20261119.md](TRAFFICCAM_FULL_REVIEW_20261119.md); số ảnh 1.277 là bản giao cuối, thay các bản trung gian superseded trong output.

## Mở rộng từ 7 lên 137 ảnh đã chuyển nhãn

- Hoàn thành **300 cặp JPG/JSON từ 30 thư mục video**, 10 frame trải đều/thư mục, 300 hash JPG khác nhau. Đã phục hồi 252 cặp lưu trước và tải tiếp 48, không ghi đè nguồn. Body toàn lượt **251.194.941 byte**; 285 ảnh mới so với các gói raw cũ, 15 trùng mẫu trước.
- Agent QA rà soát 300 thumbnail overlay và mẫu rõ theo 8 cảnh, kiểm tra toàn bộ **6.825 polygon**. Giữ **137 ảnh / 2.273 bbox (1.338 car + 935 motorcycle)** tại `data/staging/trafficcam-expanded-review-v1/`. Chia **90 train / 32 val / 15 diagnostic-test** theo nhóm nguồn, giữ lịch sử split cũ.
- Loại 163 frame: 58 hình học lỗi, 4 thêm do nhãn trùng, 101 thêm do coverage/taxonomy chưa rõ. Không sửa hoặc tự bỏ đối tượng trong ảnh để giữ ảnh. Nhãn tác giả/ảnh gốc giữ nguyên; batch review là của agent, không gọi là kiểm chứng người gán độc lập.
- Kiểm tra labels và manifest/YAML đạt. **217/217 test phần mềm đạt trong 19,512 giây**. Chưa chạy train trên bộ 137 ảnh; kết quả train 1 epoch trước là của gói 7 ảnh.
- Gói có 17 thư mục và 5 nhóm cảnh; **H02 yêu cầu ≥20 video, không phải 20 góc camera**. Còn thiếu 1.863 ảnh so với mốc 2.000, số video gốc độc lập cần đối chiếu. Chi tiết [TRAFFICCAM_EXPANDED_REVIEW_20261119.md](TRAFFICCAM_EXPANDED_REVIEW_20261119.md).

## Đã chạy chẩn đoán huấn luyện thật hai mô hình

- Đã tải thêm **15 cặp TrafficCAM đa cảnh**, không lỗi, body **13.933.236 byte**. Công cụ nay có chọn luân phiên prefix, trải thư mục, loại video đã tải và dừng sau hai lỗi kết nối liên tiếp; prefix không tự chứng minh camera độc lập.
- QA mở 15 cặp overlay/embedded, kiểm tra 426 polygon. Loại 8 frame: 2 polygon tự giao, 1 frame có 50 cặp nhãn trùng chính xác, 5 frame coverage chưa phù hợp. Giữ **7 ảnh/84 bbox (43 car, 41 motorcycle)** thuộc 4 nhóm cảnh: **3 train / 2 val / 2 diagnostic-test**. Gói `data/staging/trafficcam-diverse-review-v1/`, khác gói train-only trước.
- **YOLOv8n và YOLOv8s đã fine-tune thật 1 epoch trên CPU**, batch 2, imgsz 640, seed 42, dùng pretrained local. Cả hai completed, có best/last/epoch0 và hồ sơ tại `output/TrafficCAM_Diagnostic_20261119/`. Đây là diagnostic trên 3 ảnh train, chưa phải phiên huấn luyện chính thức theo quy mô H02.
- Script đánh giá detector đã chạy thật trên **val 2 ảnh/15 bbox**, cùng tham số và split: mAP@0.5 n=0,419744; s=0,228539. Chỉ là kiểm tra quy trình trên gói rất nhỏ, không suy ra mô hình tốt hơn hay đạt mục tiêu. Test 2 ảnh chưa được chấm và không phải final H02 test. Không có chỉ số sự kiện.
- QA độc lập kiểm tra 28 đích SHA-256 và đọc 6 checkpoint CPU, đúng hai lớp. Best/last được Ultralytics finalize strip optimizer nên sidecar lúc save có hash cũ; completion receipt khớp bytes sau finalize. **211/211 test phần mềm đạt trong 21,619 giây** ở lượt coordinator.
- Chi tiết: [TRAFFICCAM_DIVERSE_REVIEW_20261119.md](TRAFFICCAM_DIVERSE_REVIEW_20261119.md), [TRAFFICCAM_DIAGNOSTIC_20261119.md](TRAFFICCAM_DIAGNOSTIC_20261119.md). Bước tiếp theo là mở rộng dữ liệu theo nhóm đã rà soát, kiểm tra coverage/duplicate trước tăng số ảnh, đồng thời xây GT video sự kiện; chưa đạt ≥2.000 ảnh/≥20 video hoặc GT 30+30+30.

## Gói TrafficCAM thực — cập nhật mới nhất

- Theo làm rõ của sinh viên: phục vụ đồ án học thuật nội bộ; không gửi thư hoặc chờ phản hồi tác giả để tiếp tục chuẩn bị dữ liệu. Điều kiện chưa biết ghi `unknown`, giữ nguồn/attribution; không tự nhận đã có giấy phép.
- Ba agent đã thực hiện acquisition, converter và QA mẫu. Đã mở rộng tải chọn lọc theo video và thêm `scripts/import_trafficcam.py` chuyển LabelMe polygon → YOLO, giữ nhãn tác giả và nguồn gốc.
- Acquisition dự kiến 78 cặp; thực nhận **6 cặp từ 6 thư mục** rồi lỗi mạng, **72 cặp chưa tải được**. Body thực đọc **6.221.274 byte** trong trần 200 MB; kết quả partial ở `data/raw/trafficcam-multivideo-review-v1/`. Không cộng 78 thư mục thành dữ liệu đã tải.
- QA mở đủ 6 overlay, kiểm tra 295 polygon: 1 LMV tự giao, loại cả frame; **5 ảnh / 109 car + 94 motorcycle = 203 bbox** được đưa vào `data/staging/trafficcam-six-review-v1/`. Cùng góc camera nên gom một nhóm train, val/test trống; chưa đủ gói chạy huấn luyện. Mapping LMV→car là quy ước tạm cho đúng các ảnh đã rà soát, không phải toàn dataset.
- **207/207 test đạt trong 20,519 giây** ở lượt coordinator. Kiểm tra labels thực đạt, kiểm tra dataset chủ động từ chối val/test trống. Chưa train hoặc có mAP/F1 mới.
- Chi tiết [TRAFFICCAM_SAMPLE_REVIEW_20261119.md](TRAFFICCAM_SAMPLE_REVIEW_20261119.md). Bước tiếp theo: khi mạng hoạt động, ưu tiên mẫu từ các nhóm cảnh/thành phố chưa có thay vì tải lại sáu ảnh cùng đường; tạo val/test theo nguồn trước lượt train ngắn. Giữ lô tự gán 30 ảnh.

## Sửa lỗi kết thúc video — trạng thái mới nhất

- Đã tái hiện và sửa trường hợp đọc 39/40 frame vẫn báo hoàn tất. Pipeline lưu decode_audit, yêu cầu số khung hợp lệ và khớp chính xác, giữ số frame/thời lượng đã xử lý khi thất bại; chênh metadata phải được kiểm tra, không tự gọi là tệp hỏng.
- QA độc lập phát hiện CSV thiếu ngữ cảnh của job lỗi; đã thêm trạng thái job/đối chiếu số khung và test hồi quy. JSON đánh giá vẫn chặn job chưa hoàn tất.
- **195/195 test đạt trong 48,218 giây**. Chưa đo AI hoặc browser smoke mới.
- TrafficCAM sau kiểm tra lịch sử publisher vẫn chưa đủ license/class guide/mapping nguồn. [Hồ sơ acceptance và thư hỏi tác giả chưa gửi](TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md). Chưa train; điểm nghẽn chính vẫn là bộ dữ liệu được nhận và GT sự kiện.

## Kết quả các agent thực hiện — cập nhật mới nhất

- Agent engine đã tái hiện và sửa việc tính khoảng thiếu quan sát vào thời gian/độ dịch chuyển ngược chiều; giữ chống lặp và hồi quy đèn đỏ. Kiểm chứng bằng quỹ đạo tổng hợp, chưa phải F1 thực.
- Agent training đã ràng buộc resume với hash ảnh/nhãn/YAML/manifest/checkpoint, giữ hồ sơ từng lần gọi, bổ sung kế hoạch hai mô hình và tiếp tục mô hình còn thiếu sau khi phục hồi. QA độc lập đã phát hiện rồi kiểm tra lại lỗi luồng phục hồi; chưa chạy GPU thật.
- Agent data đã nhận có giới hạn một cặp JPG+JSON TrafficCAM và splits, khoảng 3,14 MB response body; mẫu daylight 1920×1080 có 16 MotorBike + 20 LMV. Chưa nhận vào train vì thiếu xác minh license, LMV→car, coverage và nhóm nguồn. Xem [DATA_SOURCE_ACTION_20261119.md](DATA_SOURCE_ACTION_20261119.md).
- Đã làm rõ chênh VnTraffic: **16.036 frame+bbox trùng hoàn toàn**, 8.770 khác biệt do đánh lại ID; JSON có 85 track có dữ liệu và 120 entry rỗng. Vẫn thiếu lớp car/motorcycle, không chuyển thẳng nhãn train.
- Coordinator chạy toàn bộ: **192/192 test đạt trong 39,525 giây**. Chưa fine-tune, chưa mAP/F1 độc lập. Rủi ro video kết thúc sớm trong pipeline vẫn cần tái hiện/xử lý.

## Review và kiểm tra nhãn mới nhất

- Đã có review tĩnh độc lập của một subagent QA/tutor và kiểm tra trực tiếp bởi coordinator. Báo cáo ngắn: [PROJECT_REVIEW_20261119.md](PROJECT_REVIEW_20261119.md).
- Thêm `scripts/audit_vntraffic_labels.py`; audit thực cho thấy VnTraffic JSON chỉ có frames/boxes, TXT không có lớp car/motorcycle xác định. Cùng 16.036 bbox nhưng 8.770 bản ghi mỗi phía không khớp chính xác frame/ID/bbox; cần làm rõ trước chuyển đổi. Chưa tạo nhãn train từ dữ liệu này.
- **158/158 kiểm thử đạt trong 33,033 giây** ngày 19/11. Chưa có fine-tune, GT sự kiện được duyệt hoặc mAP/F1 test độc lập. Vẫn ưu tiên chọn dữ liệu trước phát triển tính năng.

Các mục 18/11 bên dưới là lịch sử, không thay cho trạng thái mới nhất ở trên.

**Hướng triển khai:** Plan 1, ưu tiên dữ liệu trước huấn luyện.

**Ưu tiên được sinh viên làm rõ:** dùng dữ liệu công khai có nhãn tác giả làm phần chính để hoàn thành H02. Dữ liệu Việt Nam và lô 30 ảnh tự gán là bổ sung thực hành. Không giao sinh viên tự gán hàng nghìn ảnh. Kế hoạch: [PUBLIC_DATA_COMPLETION_PLAN.md](PUBLIC_DATA_COMPLETION_PLAN.md).

## Cập nhật mới nhất: nhận nhãn tác giả

- Đã tải JSON nhãn và 22 ảnh mẫu AAU RainSnow từ bản phát hành Aalborg University; chuyển 9 mẫu ban ngày sang YOLO (46 bbox car, 1 motorcycle) để kiểm tra quy trình. Đây là staging, chưa phải bộ train chính.
- Đã thêm công cụ tải mẫu và nhập COCO có kiểm tra nguồn/camera/hash, giữ provenance tác giả. Phát hiện FishEye8K gộp bicycle/motorcycle trong Bike; AAU thực tế quá ít nhãn xe máy nên không chọn nguyên bộ làm dữ liệu chính.
- **155/155 kiểm thử đạt trong 36,813 giây**. Chưa đạt quy mô 2.000 ảnh/20 video và GT sự kiện, chưa fine-tune. Chi tiết: [PUBLIC_DATA_ACQUISITION_20261118.md](PUBLIC_DATA_ACQUISITION_20261118.md).

- Đã thêm `scripts/screen_videos.py` để kiểm tra hash, giải mã toàn bộ video, ghi chẩn đoán thời gian, tạo ảnh ghép và phiếu rà soát.
- Đã kiểm tra **205 video**: tất cả khớp hash và giải mã đủ số khung khai báo, không ghi nhận lỗi kỹ thuật. Kết quả: `output/Video_Audit_All_20261118/`.
- Đã xem ảnh ghép của 11 mẫu đại diện. Hai mẫu FETV `009_000`, `010_000` có cảnh tối/đen trắng; `rlr_occasions.mp4` trộn cảnh ngày–đêm và giao diện YouTube.
- Kiểm thử: **149/149 ca đạt**, trong **23,879 giây**.
- Chưa có video được duyệt cho đánh giá sự kiện; chưa khóa train/val/test, chưa fine-tune hoặc có mAP/F1 thực. Giải mã thành công không chứng minh video đủ điều kiện gán nhãn vi phạm.

**Bước tiếp theo:** kiểm tra ZIP nhãn một ảnh Roboflow; nhận mẫu camera Việt Nam 30–60 giây kèm nguồn; xác minh quyền dùng, đèn–vạch/hướng và nhãn sự kiện trước khi chia tập, huấn luyện.

Chi tiết: [VIDEO_SCREENING_WORKFLOW.md](VIDEO_SCREENING_WORKFLOW.md) và [QUALITY_REPORT.md](QUALITY_REPORT.md).

## Bổ sung 5 video mới

- Đã kiểm tra 5 tệp trong `data/video-youtube/`, tạo hồ sơ tại `output/Uploaded_Video_Review_20261118/`. Ba tệp khớp số frame; hai tệp lệch 1 và 3 frame, cần kiểm tra tiếp.
- Ưu tiên mẫu `2026-11-18 20-02-02.mp4` để xác minh nguồn, cadence và đèn–hướng. Video AI Demo đã có overlay chỉ giữ tham khảo.
- Cần link gốc của ba tệp chưa rõ nguồn; chưa đưa video mới vào train/test hoặc gán GT sự kiện. Xem [UPLOADED_VIDEO_REVIEW_20261118.md](UPLOADED_VIDEO_REVIEW_20261118.md).
- Chạy lại bộ kiểm thử: **149/149 đạt trong 14,389 giây**.

**Nguồn mẫu quay màn hình đã rõ:** sinh viên quay video YouTube phát lại `https://www.youtube.com/watch?v=4ZowYH_5ohE`. Trang nguồn ghi ngã tư Quang Trung – Nguyễn Thị Minh Khai, chiều 11/01/2021 16h07–18h07. Đây là thông tin tiêu đề, chưa xác minh độc lập; ngày tên tệp bản quay màn hình không phải ngày camera ghi hình. Đã cập nhật manifest nguồn; tiếp tục kiểm tra cadence và đèn–hướng.

## Bước chuẩn bị tiếp theo đã thực hiện

- Thêm `scripts/prepare_review_clip.py`, tách đoạn 15–45 giây bản quay thành clip H264 30 giây/900 frame, giữ hình học và lưu ánh xạ thời gian/hash tại `data/review-clips/quangtrung-4ZowYH_5ohE-v1/`.
- Đã xem 30 mẫu cách nhau một giây và ảnh cụm đèn. Chưa xác minh quan hệ đèn–hướng/GT, chưa đưa clip vào train/test.
- Đã rà soát tài liệu gốc FishEye8K và UA-DETRAC cho hướng dùng nhãn tác giả; đây là nguồn ứng viên, chưa tải hoặc nhận vào bộ train.
- Kiểm thử mới nhất: **150/150 đạt trong 17,323 giây**; chưa có kết quả fine-tune hoặc mAP/F1 thật.

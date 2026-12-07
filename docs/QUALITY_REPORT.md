## Khóa tập kiểm thử sự kiện độc lập v2 & chốt bảng F1 chính thức — 07/12/2026

- **Phân xử nhãn & khóa `data/event-test-v2/manifest.json` (`PI 1.2 / 3.1 / 3.2`):**
  - Sinh viên trực tiếp rà soát trên `/annotate.html` và lưới tọa độ khung gốc: xác nhận `canmore-normal-60s` (`60,0s`, `1.800` khung, `CC-BY-4.0`) có `events: []` (đo FP), `boynton-red` (`1280×720`, SUV đỏ đậm vượt vạch ở khung `f=34`, `1,134s`, `[0,50; 0,64]`) và `ninghai-wrong` (`1280×720`, SUV trắng đi tiến ngược chiều ở khung `f=42`, `1,401s`, `[0,567; 0,522]`).
  - Qua kiểm tra từng khung gốc `aurora-red-0010` (`f=126..329`), phát hiện xe bán tải trắng dừng lại hợp lệ trước vạch (`f=290..329`) và xe SUV tối màu rẽ phải khi đèn đỏ (`~7,1s`) không đủ căn cứ biển cấm rẽ phải, đồng thời `326/330` khung bị sương mờ nén `S<90` → `unknown`. Đã đặt `aurora-red-0010` ở trạng thái `review_status: "rejected"` trong `data/event-test-v2/manifest.json` (loại khỏi positive GT chính thức, giữ lại làm ca phân tích giới hạn tín hiệu `fail-closed`).
  - Lệnh `.\.venv\Scripts\python.exe scripts/validate_event_test_manifest.py data/event-test-v2/manifest.json --strict-adjudication` trả về **`valid=true, locked=true, adjudicated_clean=true, accepted_count=3, source_groups=3, normal_video_count=1, errors=[]`**, trong khi `data/event-review-v2-20261201/pre-inference-freeze.json` giữ nguyên hash tiền suy luận (`frozen_inputs_valid=true`).
- **Kết quả đánh giá `evaluate_events.py` trên `event-test-v2` ([event_test_v2_summary.json](../output/Event_Test_v2_20261207/event_test_v2_summary.json)):**
  - **Lượt chạy mù tiền suy luận (`2.088` khung, cấu hình v1 trước khi chỉnh vạch Canmore):**
    - `YOLOv8s_run35_v2` (`4,003 FPS` CPU): vượt đỏ `TP=1/FP=1/FN=0` (`P=0,5000, R=1,0000, F1=0,6667` — 1 FP do vạch v1 chạm bóng xe đỗ Canmore ở `18,667s`); ngược chiều `TP=1/FP=0/FN=0` (`P=1,0000, R=1,0000, F1=1,0000`).
    - `YOLOv8n_run35_v2` (`7,645 FPS` CPU): vượt đỏ `TP=1/FP=1/FN=0` (`P=0,5000, R=1,0000, F1=0,6667` — 1 FP Canmore ở `19,100s`); ngược chiều `TP=0/FP=0/FN=1` (`P=null, R=0,0000, F1=0,0000` — bỏ sót `ninghai-wrong`).
  - **Đối chứng độ nhạy vạch Canmore (`canmore-stopcurb-v2`, đặt vạch ra mép ngã tư thực tế, giữ nguyên model/engine/ngưỡng):**
    - `YOLOv8s_run35_v2` (`3,949 FPS` CPU): vượt đỏ `TP=1/FP=0/FN=0` (`F1=1,0000`, `0/1.800` FP trên 60s Canmore); ngược chiều `TP=1/FP=0/FN=0` (`F1=1,0000`).
    - `YOLOv8n_run35_v2` (`6,940 FPS` CPU): vượt đỏ `TP=1/FP=0/FN=0` (`F1=1,0000`); ngược chiều `TP=0/FP=0/FN=1` (`F1=0,0000`).
- **Kiểm thử phần mềm & gói source sau cập nhật:**
  - Bổ sung kiểm thử hồi quy `test_real_locked_event_test_v2_manifest_passes_strict_adjudication` trong `tests/test_event_test_manifest.py`.
  - `.venv\Scripts\python.exe -m unittest discover -s tests -v`: **290/290 đạt** (`40,649s`). `node --test tests/test_annotation_draft.mjs`: **5/5 đạt** (`210,06 ms`).

## Hoàn thiện kiểm chứng nguồn sạch v2, cổng sidecar và gói bàn giao — 01/12/2026 (bổ sung sau lượt diễn tập)

- **Đóng lỗ hổng cổng phân xử (`PI 1.4`):** `scripts/validate_event_test_manifest.py` và `scripts/evaluate_events.py` nay đọc trực tiếp sidecar `*adjudication*.json` (`effective_event_ground_truth`, `adjudicated_clean`, `disputed_videos`, `--strict-adjudication`, `--adjudication` / `official_metrics_withdrawn`). Chạy `--strict-adjudication` trên `data/event-test/manifest.json` trả về `valid=false` (exit code `1`), ngăn dùng F1 phụ thuộc ca `OTA Monon disputed`. Bổ sung kiểm thử tự động đưa tổng suite lên **289/289 Python** và **5/5 JavaScript**.
- **Chuẩn bị và chạy mù bộ nguồn sạch v2 ([manifest](../data/event-review-v2-20261201/manifest.json)):** 4 clip thuộc 4 nhóm nguồn độc lập (`2.418` khung gốc) đều được kiểm đếm giải mã khớp `reported_frames == decoded_frames` và khóa hash trước suy luận (`pre-inference-freeze.json`), không đổi checkpoint/engine/ngưỡng:
  - `boynton-red` (`1280×720`, `147` khung): cả `s-v2` (`car #12`, conf `0,872`) và `n-v2` (`car #10`, conf `0,891`) phát đúng SUV đỏ đậm vượt đèn đỏ tại `1,2346s`; `0/147` khung đèn `unknown` thô.
  - `aurora-red-0010` (`720×480`, `330` khung): điều kiện sương mờ nén làm `S < 90` trên `326/330` khung thô → `unknown` → `0` cảnh báo (khẳng định giới hạn `fail-closed` an toàn nhưng mất nhạy khi đèn mờ).
  - `ninghai-wrong` (`1280×720`, `141` khung): `s-v2` phát `2,002s`; `n-v2` bỏ sót.
  - `canmore-normal-60s` (`1280×720`, `1.800` khung = `60,0s`, `Zenodo 14041920 CC-BY-4.0`, đủ pha xanh→vàng→đỏ→xanh): đọc sạch `99,3%` khung có màu đèn (`13` khung thô `unknown` lúc chuyển pha). Cấu hình v1 (`stop_line` sát bóng bánh trước xe đang đỗ) phát `1` FP tại `18,667s` (`s`) / `19,100s` (`n`) do dao động đáy hộp `~0,002`. Chạy đối chứng nhạy vạch `canmore-stopcurb-v2` (đặt vạch ra mép ngã tư thực tế) cho **`0 / 1.800` FP trên cả `s-v2` (`455,0s`) và `n-v2` (`262,1s`)**.
- **Đồng bộ hồ sơ & kiểm chứng bàn giao:** cập nhật `completion-audit.json`, `final-checks.json`, báo cáo [H02_Bao_cao_20261201.docx](../output/H02_Bao_cao_20261201.docx) và [Source_Release_20261201](../output/Source_Release_20261201/receipt.json). **Cổng đánh giá sự kiện vẫn giữ trạng thái chờ con người ký `human_adjudication=verified` trên [ADJUDICATION_CHECKLIST_20261201.md](ADJUDICATION_CHECKLIST_20261201.md) trước khi công bố F1 chính thức.**

## Kiểm thử demo và diễn tập — 01/12/2026

- [Bằng chứng mới](../output/Defense_Completion_20261201/README.md): sáu preset phát triển, thêm một clip Ninghai 720p có SUV chạy tiến ngược dòng trên cùng phần đường. s nhận đúng xe trong bảy cảnh; n bỏ sót North Miami/Aventura/Ninghai. Bốn camera đỏ cùng nhóm ATS 2015; không suy ra event accuracy từ số cảnh. ROI West v1 và vùng đường phân cách v1 từng gây lỗi, giữ nguyên trước khi sửa cấu hình v2. Không đổi engine/ngưỡng/model.
- Đã chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **287/287 đạt, 88,366 giây**, log `work/logs/tests-defense-completion-20261201.log`. `node --test tests/test_annotation_draft.mjs`: **5/5**, 212,8264 ms, log cùng thư mục. Runner check-only sáu demo và hai bộ review qua hash/schema. Mỗi run hoàn tất đều có decoded_frames = processed_frames; xem completion-audit.json.
- Diễn tập Playwright trên máy hiện tại: North Miami preset → phân tích → đồng bộ video → duyệt → export CSV/JSON → restart và đọc lại confirmed; upload M4 → lưu JSON config riêng → phân tích → duyệt. Hai job 225/205 khung, hai confirmed. CSV tải qua UI đã kiểm tra nội dung review/note/khung, JSON giữ dự đoán gốc. API receipt và DOM snapshot được lưu. Chỉ console favicon 404; không lỗi JavaScript ứng dụng quan sát được. Ảnh cuối M4 không lưu do công cụ cấp quyền timeout; có snapshot DOM/API thay thế, không ghi là có ảnh.
- Hai bộ review mới đã freeze input/config/nhãn/weights trước inference và hash giữ nguyên sau chạy. Kingsport/M25: 8 lượt đều 0 cảnh báo, gồm 2 clip sự kiện tạm và 2 normal mỗi clip 3 giây. Ninghai: s một wrong_way car #1 tại 2,002 giây, n không có. Nhãn là AI tạm, human_adjudication pending, locked=false. Không F1; 6 giây normal không đủ khẳng định false-positive rate.
- Lượt này có nhiều công việc CPU đồng thời, không dùng FPS của run để so sánh model. Chưa huấn luyện thêm, chưa sửa Word 30/11. Gate disputed cũ chưa tích hợp sidecar và hồ sơ sự kiện độc lập chưa chốt, không kết luận hoàn thành đồ án. Các đoạn 30/11 bên dưới là lịch sử tại thời điểm đó.

## Kiểm tra bản Word và đối chiếu tham khảo — 30/11/2026

- Đã hoàn thiện [báo cáo 37 trang](../output/H02_Bao_cao_20261130.docx) và [đối chiếu chất lượng 5 trang](../output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx), render bằng Microsoft Word và xem từng trang PNG 130 dpi; xem lại mọi trang thay đổi sau chỉnh sửa. Đã kiểm tra mục lục/danh mục, 16 bảng/10 hình có field đánh số, không lỗi field hoặc trang trắng ngoài ý muốn. Biên bản/hash: [REPORT_REVIEW_20261130.json](REPORT_REVIEW_20261130.json).
- Đếm lại nhãn từ CSV/tệp YOLO: tổng 2.407 ảnh/55.156 hộp; riêng train 1.933 ảnh/49.785 hộp; 150 ảnh AAU có 885 hộp, 16 ảnh rỗng. Sửa thống kê train lẫn tổng và AAU của bản cũ. Các chỉ số detector giữ theo JSON đã lưu, không đo hoặc huấn luyện lại.
- Rút diễn giải ngược chiều OTA phụ thuộc nhãn disputed; ghi việc matcher Friant có thể ghép proxy sai xe. Bổ sung cặp demo mới cùng ca n bỏ sót, 12 tình huống sai/khó và giới hạn vận hành 600 giây. Không gọi tất cả 27 cảnh báo Idiap là FP, không dùng hai demo làm F1 độc lập.
- Hai PDF tham khảo được trích văn bản, đọc phần phương pháp/kết quả và xem các trang liên quan. So sánh sáu tiêu chí, trích trang nguồn; không sao chép hình/kết quả làm thực nghiệm H02 hoặc xếp hạng độ chính xác khi khác dữ liệu. Bằng chứng sự kiện độc lập H02 còn yếu so với mức Group 3 công bố. Không thay CLO/PI/đề cương gốc; SHA-256 DOCX gốc khớp Git HEAD.
- Lượt này chỉnh tài liệu, không thay engine, model, dữ liệu test hoặc API. Giữ bằng chứng kiểm thử ứng dụng gần nhất 287/287 Python, 5/5 JS; không nhận là đã chạy lại suite hoặc diễn tập trình duyệt trong lượt Word. Gate disputed, đánh giá sự kiện độc lập, mở rộng demo và bàn giao trên máy khác vẫn chưa hoàn tất.

## Rà soát toàn dự án và gom thư mục — 30/11/2026 (trước mốc Word phía trên)

- [Báo cáo hiện hành](PROJECT_REVIEW.md) ghi các thiếu sót theo ưu tiên. Tại mốc dọn thư mục Word còn kết luận OTA/F1 cũ; vấn đề văn bản này đã xử lý ở mốc Word phía trên. Gate chưa xét sidecar disputed, mới hai demo chạy thành công với s, còn đánh giá sự kiện độc lập, diễn tập UI và bàn giao đầy đủ; chưa kết luận đủ bảo vệ.
- Đã chuyển 51 tài liệu vào `docs/history/`, 73 thư mục output cũ vào `output/archive/`, 58 log vào `work/logs/`, cùng các bản lưu tệp cũ. Output từ 88 xuống 16 thư mục trực tiếp sau dọn; sau tạo gói source kiểm chứng có 17. [Bản đồ](RELOCATION_MAP.json) có 193 mục di chuyển cuối cùng. Không xóa dữ liệu, trọng số hoặc Git history; chỉ có một nhánh main. Hai ZIP cũ qua CRC/hash sau khi quyền đọc sandbox được giải quyết.
- Kiểm tra hash 22 tệp model/metadata/test JSON giữ nguyên; đề cương DOCX so với blob Git HEAD khớp. Cả 60 tệp được Git theo dõi chuyển vị trí còn đủ và không bị ignore. Toàn bộ liên kết tệp/thư mục cục bộ trong README, docs và chỉ mục scripts không còn đích thiếu tại lúc kiểm tra; hai link Word 24/11 vốn thiếu được chú thích và dẫn sang bản lưu thực có 25/11. Nội dung metadata thí nghiệm lịch sử giữ nguyên, tra bản đồ nếu còn đường dẫn cũ.
- Lượt đầu sau chuyển có 1 lỗi fixture package: test tạo Colab doc ở vị trí cũ. Đã cập nhật fixture cho `docs/history/`, không bỏ assertion. `.venv/Scripts/python.exe -m unittest discover -s tests -v` chạy lại: **287/287 đạt, 33,101 giây** (`work/logs/tests-restructure-final-20261130.log`). `node --test tests/test_annotation_draft.mjs`: **5/5 đạt**; `node --check` cho app.js/annotate.js đạt; Python core/scripts/tests biên dịch được.
- Gói source mới ban đầu thiếu bản notebook output dùng đối chiếu parity; đã bổ sung dependency, giữ test. `scripts/package_source.py --verify` chạy trong thư mục giải nén riêng: **287 test, 286 đạt + 1 skip (thiếu media holdout theo chủ đích source-only), 32,814 giây**. ZIP CRC/hash member và import độc lập đều đạt. Biên nhận `output/Source_Release_20261130/receipt.json`, 210 tệp source, khoảng 9 MB, không có media/checkpoint. Đây là kiểm chứng source bằng Python hiện có trên cùng máy; không khẳng định đã cài môi trường mới hoặc kiểm thử máy khác/Docker.
- CSV/YAML v2 kiểm tra lại hợp lệ: **1.933 train / 242 val / 232 test**, `errors=[]` (`work/logs/dataset-restructure-audit-20261130.json`). Event gate giữ `valid=true`, `locked=true`, `accepted_count=4` (`work/logs/event-gate-restructure-20261130.json`); vẫn không phân xử disputed. Runner demo mới trong scripts qua `--check-only`, không phụ thuộc import helper work. Không inference/train thêm trong lượt dọn.

## Chạy cặp North Miami / M4 và tích hợp demo — 30/11/2026

- Chạy `work/run_defense_pair_20261130.py`: hai video × hai checkpoint n/s-v2 × cùng camera config/ByteTrack/ngưỡng đã ghi trước suy luận. **860/860 khung xử lý và giải mã lại đầu ra**. North Miami: s một `red_light` đúng xe xám #38 tại 4,7047 giây; n không có sự kiện. M4: s một `wrong_way` đúng xe đỏ #4 tại 3,52 giây; n đúng xe đỏ #5 tại 2,28 giây. Đã xem ba ảnh sự kiện, đối chiếu ảnh nguồn và tracks; không phát cảnh báo khác trong bốn lượt. M4 không có tín hiệu nên không phát đỏ. Không đổi engine hoặc ngưỡng sau kết quả.
- Đèn North Miami khảo sát đủ 225 khung: raw `219 red / 6 unknown`, không ép unknown thành đỏ. Bản n không có quan sát track xe mục tiêu quanh vạch. Diagnostic raw tại 5 khung có hộp chồng lên xe nhưng nhãn dao động `car/other_vehicle`; đây là yếu tố khả nghi, chưa chứng minh nguyên nhân duy nhất của mất track. Hộp bản s chỉ dùng định vị khảo sát, không gọi là GT độc lập. Giữ ca n bỏ sót để phân tích lỗi.
- Đã thêm hai input/cấu hình vào menu pilot, giữ nguồn, logo/chữ, split phát triển và yêu cầu người dùng duyệt. Cấu hình chuẩn tại `configs/defense-north-miami.json`, `configs/defense-m4.json`; hồ sơ `output/Defense_Pair_20261130/visual-review.json`, `run-summary.json`. Kiểm tra API bằng `TemporaryDirectory`: danh mục có đủ hai mục, preview 200, SHA-256 đúng, camera config hợp lệ (`api-smoke.json`). Chưa smoke UI bằng trình duyệt. Không công bố F1/khả năng triển khai từ hai ca này.
- Gate khóa cũ sau tích hợp: `valid=true`, `locked=true`, `accepted_count=4`, không trùng pilot mới (`work/event-test-after-defense-pair-20261130.json`). **Tranh luận OTA vẫn còn**, validator cấu trúc không phân xử hành vi. Không sửa manifest/GT/prediction test cũ.
- `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **287/287 đạt trong 40,665 giây**, `work/logs/tests-defense-pair-20261130.log`. OpenH264 báo thiếu thư viện; fallback/transcode hoàn tất và toàn bộ annotated MP4 giải mã khớp số khung. Không huấn luyện thêm hoặc thay checkpoint.

## Chọn video theo mẫu NJIT — 30/11/2026 (trước lượt chạy cặp)

- Chuẩn bị `output/Defense_Videos_20261130/manifest.json`: **8 clip / 1.697 khung giải mã đủ**, 4 vượt đỏ 720p thuộc bốn camera trong **cùng bản tổng hợp ATS 2015**, 3 ứng viên ngược chiều mới và 1 tham chiếu NJIT cũ có sẵn cảnh báo tác giả. Không gọi là tám nguồn độc lập hoặc kết quả inference H02. Giữ watermark/chữ, không inpaint hoặc phóng ảnh rồi gọi HD. Lưu tệp gốc, hash, phép cắt và mốc nguồn. Cắt lại đuôi Aventura sau QA vì bản đầu lẫn khung của cảnh tiếp theo; bản cuối kết thúc trước chuyển cảnh. Kiểm tra lại ảnh đầu/giữa/cuối của từng clip.
- Ngược chiều mới ưu tiên M4 (854×480, xe đỏ ngược xe tải vàng cùng phần đường, có dải phân cách) và SO-TAD `test/50` (640×480 có viền đen, SUV đen ngược mũi tên/các xe cùng phần đường, ngày/mặt đường ướt). SO-TAD `train/131` chỉ thấy xe trắng thứ hai khoảng 0,7 giây trước va chạm, giữ **dự phòng ngắn**, không giảm ngưỡng để ép phát hiện. NJIT chỉ minh họa tiêu chí. Chưa đủ 3–4 ca raw rõ, dài và tương đương nhau để kết luận hoàn tất bộ đánh giá ngược chiều.
- Đã phát hiện mô tả AI sai: SO-TAD `test/191` là xe ở chiều đối diện hợp lệ, `test/110` là xe máy cắt ngang. Bản tin Tuổi Trẻ Hà Nội–Hải Phòng 1080p phát lặp cùng cảnh xe máy đi cùng hướng ô tô; chưa quan sát đoạn chạy ngược được mô tả trong bài. Không nhận các ca đó. NVIDIA summary chỉ phục vụ retrieval, không sao chép thành GT. SO-TAD được lấy chọn lọc bằng HTTP Range từ split ZIP công khai, kiểm tra CRC từng member, tránh tải cả 27 GB; script và mục lục được giữ để tái lập.
- Đây là kiểm tra tệp và quan sát media, **chưa chạy model trên clip mới, chưa có GT độc lập hoặc số đo sự kiện**. Không thay mô hình/engine/train/test khóa; không coi giấy phép annotation là quyền media. Chi tiết nguồn và mốc xem: `docs/DEMO_GUIDE.md`.
- Lệnh quy định `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **287/287 đạt, 37,264 giây**, log `work/logs/tests-defense-pack-20261130.log`. OpenH264 có cảnh báo thư viện, fallback hoàn thành kiểm tra. Các bài kiểm tra phần mềm không xác nhận nhãn sự kiện của video mới.

## Đính chính ca OTA Monon theo phản hồi sinh viên — 29/11/2026

- Rút kết luận “bắt đúng SUV bạc ngược chiều” trong lượt trình diễn trước. Sinh viên nhận xét xe đang lùi để đi ra đường chính. Đã xem lại ảnh nguồn tại 0, 2, 4, 6, 8, 10 giây: xe ở cung phía trên bên trái, nhưng ảnh 320×180 chưa đủ xác nhận hướng đầu xe, số tiến/lùi hoặc căn cứ loại trừ thao tác lùi. Chuyển ca này sang **disputed / không dùng làm ví dụ vi phạm đã xác nhận**, không tự gán thành normal.
- Hồ sơ nhãn cũ vẫn ghi `verified` và nhãn tác giả OTA là 22; đây là bằng chứng lịch sử, không giải quyết được tranh luận của H02. Tạo `data/event-test/ota-monon-adjudication-20261129.json` để ghi rõ trạng thái mới, giữ nguyên manifest/GT và prediction đã khóa nhằm truy vết. Validator hiện chỉ kiểm tra hồ sơ/hình học/độ phủ, **không đọc sidecar tranh luận và không xác minh được ngữ nghĩa hành vi**. `valid=true` trước đây không còn là căn cứ gọi ca này đúng.
- Các TP/Recall/F1 `wrong_way` trong báo cáo test cũ phụ thuộc một ca dương tính này; tạm rút giá trị diễn giải về chất lượng ngược chiều cho tới khi phân xử nhãn và có ca thay thế đúng phạm vi. Không dùng phản hồi để chỉnh ngưỡng rồi đánh giá lại trên chính tập test cũ. Chỉ số detector và kết quả vượt đỏ không tự bị thay đổi bởi đính chính này.
- Yêu cầu chọn cảnh mới theo sinh viên: phần đường/làn có hướng hợp lệ rõ, xe chạy ngược trong chính phần đường đó; ưu tiên đường hai chiều phân định rõ, xe chạy tiến thay vì ca lùi/ra chỗ đỗ mơ hồ. Đã đối chiếu video NJIT camera 1 ở khoảng 6 giây, có dải phân cách và mũi tên; giữ làm ví dụ tham khảo vì có dự đoán tác giả sẵn. Chưa có video raw thay thế được duyệt trong lượt đính chính. Không thay mã engine hoặc huấn luyện.

## Rà soát video theo phản hồi trước bảo vệ — 29/11/2026

- Tìm và tải 11 MP4 công khai vào `data/raw/defense-candidates-20261129/`, tổng 454.658.401 byte; giải mã đủ 75.075/75.075 khung. Đây là kiểm kê kỹ thuật và rà ảnh lấy mẫu, không phải đánh giá sự kiện hoặc xác nhận xem toàn bộ diễn biến của hai tệp NJIT dài 30 phút. `video2.mp4` ở Zenodo là ứng viên giao lộ ban ngày 1280×720, chưa xác minh sự kiện. Các nguồn còn lại có giao diện phát, dự đoán AI sẵn, watermark stock, chuyển cảnh, đêm, xe tải ngoài lớp hoặc PTZ/quay màn hình. Chưa nhận nguồn mới vào train/test; xem mục video trong `DEMO_GUIDE.md`.
- Cắt bản quay Quang Trung khung nguồn `[450,1350)`, thời gian bản ghi `[15,45)` giây thành 900 khung/30 giây. Giữ bản gốc, timestamp và watermark; không crop/resize, không thay cadence nguồn. Đã xem 11 ảnh QA lấy mẫu và hai đầu đoạn, không thấy desktop/thanh trình phát tại các mốc đó. Đưa vào menu với nhãn chỉ nhận diện/theo dõi và công khai nguồn quay lại YouTube; không tạo nhãn vi phạm.
- Chạy lại hai ca đã có bằng chứng, dùng `yolov8s_trafficcam_run35_v2_best.pt`, không chỉnh mô hình/ngưỡng: IIHS scene 3 xử lý/giải mã lại đủ 152 khung, một `red_light` tại 1,334668 giây (`car #5`); OTA Monon đủ 233 khung, một `wrong_way` tại 4,30 giây (`car #4`). Đã mở hai ảnh sự kiện: xe đỏ IIHS và SUV bạc OTA đúng đối tượng quan sát trước đó. Không tính F1 mới; đây là chạy lại minh họa, không phải thí nghiệm test độc lập mới. Các kết quả ở `output/Defense_Demo_20261129/`. OTA vẫn chỉ 320×180, chưa đáp ứng yêu cầu video rõ nét cho bảo vệ.
- Lần chạy toàn bộ đầu phát hiện một lỗi kiểm tra do đưa bản sao OTA đã thuộc holdout vào danh mục pilot: 286/287 đạt, `test_real_locked_event_test_manifest_is_valid` thất bại vì trùng hash pilot. Đã bỏ OTA khỏi danh mục phát triển, giữ kết quả trình diễn sau đánh giá riêng ở `output/`. Không sửa validator, không đổi tên/hash để né kiểm tra, không thay tập test khóa. Gate cuối: `valid=true`, `locked=true`, `accepted_count=4`, `errors=[]`.
- Lệnh quy định `.venv/Scripts/python.exe -m unittest discover -s tests -v` chạy lại sau điều chỉnh: **287/287 đạt trong 31,688 giây** (`work/logs/tests-defense-video-final-20261129.log`). API smoke dùng `TemporaryDirectory`, kiểm tra danh mục/preview; hai video đầu ra giải mã lại khớp số khung xử lý. Cảnh báo OpenH264 xuất hiện, cơ chế chuyển mã dự phòng hoàn tất H.264. Chưa smoke giao diện bằng trình duyệt; không có thay đổi mã ứng dụng/engine trong lượt lựa chọn video này.

## Cập nhật hoàn thiện cuối 29 tháng 11 năm 2026 — Khóa `event-test`, Đánh giá `Viaduct` (`test=232`), `Idiap 600s v2` & Báo cáo Word mới

- **Kiểm chứng vận hành liên tục 600 giây trên `YOLOv8s_run35-v2` ([Idiap_runtime_run35_v2_s_20261129/audit.json](../output/Idiap_runtime_run35_v2_s_20261129/audit.json)):**
  - Chạy đủ luật (`detection_only=False`) `3.000/3.000` khung hình (`frame_delta=0`, H.264 giải mã lại đủ `3.000`) trong `1.293,624s` (`2,319 FPS` CPU), đỉnh RSS `544,1 MiB`, `20.480` quan sát (`14.167 car / 6.313 motorcycle`, **`0` lớp phụ lọt tracker**).
  - **`repeated_track_events = {}` (`0` cảnh báo lặp ID)** so với `4` ID lặp trên `run30` (xác nhận vá `H1` `track_buffer` triệt để); `3.000/3.000` khung `ped-corner` là `unknown` → `0 red_light` giả; còn `27` sự kiện `wrong_way` (giảm `-27%` so với `37`) do đường Rue de Lausanne hai chiều và người đi bộ tầm xa trên độ phân giải `360×288`.
- **Khóa & đánh giá tập kiểm thử sự kiện độc lập ([data/event-test/manifest.json](../data/event-test/manifest.json), [event_test_summary.json](../output/Event_Test_Run35_v2_20261129/event_test_summary.json)):**
  - Đánh dấu từ chối 5 clip tập dev cũ (chống rò rỉ) và khóa `locked=true` trên **4 clip ban ngày chưa từng dùng chỉnh luật từ 3 nhóm nguồn độc lập**: `zenodo-friant-video6` (`red_light`, `CC-BY-4.0`), `ota-monon-wrong-way` (`wrong_way` + xe hợp pháp ngược chiều, `CC BY-NC-SA 4.0`), `ota-monon-normal-window` (`normal` 200 khung `tar 185920..186119`), `fetv-005-000-normal` (`normal` 126 khung). `validate_event_test_manifest.py`: **`valid=true, locked=true, accepted=4, source_groups=3, errors=[]`**.
  - Kết quả với ngưỡng khóa cố định: `YOLOv8n_run35_v2` đạt **`6,799 FPS` CPU** (`121,334s`), `0 FP` trên `326` khung bình thường, bắt đúng `OTA wrong-way #1 car @ 5,20s` (`TP=1/FP=0/FN=0`), nhưng ở `Friant video6` kiểm chứng ảnh chỉ rõ `n` sót xe máy xa và `car #5` cắt ngang tình cờ khớp GT (`1,767s [0,507; 0,629]` — lỗi ghép proxy). `YOLOv8s_run35_v2` đạt **`3,268 FPS` CPU** (`252,433s`), `0 FP` trên `326` khung bình thường, bắt chính xác `OTA wrong-way #4 car @ 4,30s` (`0,20s` / lệch `0,014`), bắt đúng **`motorcycle #37 (0,932)`** tại `video6` nhưng do ID switch `#16 → #37` sau `car #9` nên cắt sau vạch tại `2,033s [0,652; 0,629]` (lệch `0,117 > 0,10` → `0/1/1` Đỏ) và cạnh trên polygon dính mũi `car #9` (`1/1/0` Ngược).
- **Đánh giá duy nhất tập detector `test` (`Viaduct`, 232 ảnh / 3.855 hộp, [Detector_Eval_Test_Viaduct_20261129](../output/Detector_Eval_Test_Viaduct_20261129/phase2_run35v2/20261129T151742Z-07d7f969/comparison.json)):**
  - `YOLOv8n_run35` → **`YOLOv8n_run35_v2`**: `mAP@0,50` tăng **`0,5091 → 0,5558`** (`+4,67` đpt), `mAP@0,50:0,95` `0,3277 → 0,3486`, `P=0,7514`, `R=0,4741`, `motorcycle mAP@0,50` `0,4374 → 0,5021`.
  - `YOLOv8s_run35` → **`YOLOv8s_run35_v2`**: `mAP@0,50` tăng **`0,5670 → 0,6126`** (`+4,56` đpt), `mAP@0,50:0,95` **`0,3695 → 0,4169`** (`+4,74` đpt), `P=0,7698`, `R=0,5316`, `car mAP@0,50` `0,6477`, `motorcycle mAP@0,50` `0,5775` (`193,1 ms/ảnh` CPU).
- **Báo cáo Word hoàn thiện & vệ sinh dự án:** Dựng [H02_Ban_thao_bao_cao_20261129.docx](../output/H02_Ban_thao_bao_cao_20261129.docx) (có Lời cảm ơn, Mục lục tự động Word TOC, đánh số Bảng 1–13 / Hình 1–9 đồng nhất, Bảng 13 trích nguyên văn Mục 6/7 Đề cương gốc), đồng bộ R6 ở `LABELING_VIETNAM.md` và loại bỏ đường dẫn cục bộ khỏi tài liệu/JSON.

## Cập nhật tối 29 tháng 11 năm 2026 — Vá `H1 / H2 / H3 / M1`, tích hợp `run35-v2` vào `models/` & Benchmark 8 clip (`Event_Benchmark_Run35_v2_20261129`)

- **Vá 3 lỗi ứng dụng (`traffic_violation/pipeline.py`, `traffic_violation/app.py`):**
  - **`H2` ([pipeline.py:79-92, 150, 200-210](../traffic_violation/pipeline.py#L79-L92)):** Thêm `_resolve_track_class_ids()` truyền `classes=[...]` theo `config.vehicle_classes` (đã `strip()`) trực tiếp vào `model.track()`, lọc trước bước `ByteTrack`/`OC-SORT` để `person` và `other_vehicle` ở model 4 lớp không bao giờ vào tracker; báo `ValueError` rõ ràng nếu trọng số không khớp lớp cấu hình.
  - **`H1` ([pipeline.py:95-115](../traffic_violation/pipeline.py#L95-L115)):** Kiểm chứng trực tiếp mã nguồn Ultralytics `8.4.215` (`stracks.py:49,54` & `byte_tracker.py:303,318,508`) cho thấy track mất dấu tồn tại tối đa `track_buffer + 2` khung. Đã chỉnh `track_buffer = max(0, math.floor(fps * max_track_gap + 1e-9) - 2)` và kiểm chứng thực địa trên `BYTETracker` lẫn `OCSORT` tại `10 FPS / max_track_gap = 1,0s`: khớp lại đến `dt = 1,0s`, hết hạn ID sau `1,1s`.
  - **`H3 / M1` ([app.py:139-227](../traffic_violation/app.py#L139-L227)):** Chuyển ghi đĩa chunk upload, `video_info()`, `write_jpeg()` và `metadata.json` sang `run_in_threadpool` (không chặn event loop); giữ nguyên đuôi gốc `.mp4/.avi/.mov/.mkv` (`source{suffix}`) và truyền tên tệp gốc vào `job['name']`.
- **Nạp `run35-v2` vào `models/` & cập nhật mặc định:** Cài [yolov8s_trafficcam_run35_v2_best.pt](../models/yolov8s_trafficcam_run35_v2_best.pt) (`40cde1dc...`) và [yolov8n_trafficcam_run35_v2_best.pt](../models/yolov8n_trafficcam_run35_v2_best.pt) (`be7f04ec...`) kèm `.source.json`; đưa lên đầu `PREFERRED_MODELS` trong `app.py` (giữ `run30` để đối chứng).
- **Kiểm thử sau chỉnh sửa cuối cùng:**
  - `.venv\Scripts\python.exe -m unittest discover -s tests -v`: **`286/286` test đạt trong `35,724s`** (gồm 3 ca hồi quy mới cho `H1`, `H2` và `H3/M1`).
  - `node --test tests\test_annotation_draft.mjs`: **`5/5` đạt trong `179,42 ms`**.
- **Đo Benchmark sự kiện 8 clip Post-R1 trên `run35-v2` ([output/Event_Benchmark_Run35_v2_20261129/benchmark_summary.json](../output/Event_Benchmark_Run35_v2_20261129/benchmark_summary.json)):**
  - Kiểm chứng `tracks.jsonl` xác nhận `0` quan sát ngoài `{car, motorcycle}` trên mọi lượt chạy (`H2` đạt).
  - Cả 4 cấu hình (`n ByteTrack` `7,961 FPS`, `s ByteTrack` `3,818 FPS`, `s OC-SORT` `3,807 FPS`, `s ByteTrack conf=0,25` `3,893 FPS`) đều đạt **`0` cảnh báo sai trên 3 clip bình thường (`njit-cam1`, `njit-cam2`, `jackson`)**, đồng thời ở **`IIHS scene-3`** đều bắt đúng vượt đèn đỏ `1,335s` với nhãn lớp **`car`** (`conf=0,764` trên `s`, khắc phục lỗi phân nhầm `motorcycle #11` của `s_run35`).
  - Ở **`IIHS scene-1`**, `s_run35-v2` theo dõi xe SUV `8` khung liên tục (`f=12..19`) thay vì `1` khung ở `s_run35`, vẫn mất dấu trước khi cắt vạch sau va chạm (`f=20`).
  - Hai điểm lệch định lượng cần ghi rõ theo kiểm tra trực tiếp `tracks.jsonl` và ảnh snapshot: (1) ở **`medical-diagnostic`**, cả `n_v2` (`14,3s`, `#15`) và `s_v2` (`14,4s`, `#27 car`, `conf=0,870`) đều bắt đúng chiếc xe đi ngược chiều trong vòng xoay nhưng **sớm hơn `1,228–1,328s`** so với mốc neo đơn điểm GT `15,628s ± 1,0s` (nên bộ đếm tự động tính `0/1/1` dù ảnh Minh chứng là dương tính thật); (2) ở **`IIHS scene-2`** (VHS `640×360` mờ), tại `f=16, 19..22` ngay khi vượt vạch, `s_v2` dồn xác suất của chiếc sedan kem sang lớp mới **`other_vehicle`** (`0,605` ở `f=16`; `0,732` ở `f=19`), khiến điểm lớp `car` tụt dưới `0,10` ở `f=21..22` rồi bị `H2` loại bỏ trước khi đèn flash mất màu ở `f=23` (`FN=1`, tụt `red_light F1` trên 3 ca VHS từ `0,800` xuống `0,500` so với `s_run35`).
- **Phán quyết cổng tiếp theo:** Trọng số `run35-v2` đạt rõ rệt trên bài toán đa camera sạch `val=242` (`mAP50 = 0,8699`) và sửa đúng nhãn xe gầm cầu `scene-3`; nhược điểm dồn sang `other_vehicle` chỉ bộc lộ trên clip VHS nén `1990s` (`IIHS scene-2`). Vẫn cần chạy `Idiap 600s` kiểm chứng thêm nếu muốn, chốt/khóa `data/event-test/manifest.json` (`locked=true`, ≥2 nguồn ban ngày sạch không phải VHS mờ), rồi mới mở khóa **`Viaduct` (`test=232`) đúng 1 lần duy nhất** và cập nhật báo cáo Word.

## Kiểm toán Kết quả Colab Pha 2 (`run35-v2`, 29/11/2026) — [COLAB_RUN35_V2_REVIEW_20261129.md](history/COLAB_RUN35_V2_REVIEW_20261129.md)

- **Toàn vẹn & khóa `test`:** `output/archive/run35-v2-results.zip` (`565.402.294` byte, SHA-256 `d53cfd040f33f14df7043c8b07e7e636c18c990e5b37d324ce7b6593bc0eb5d9`, `CRC testzip: None`, giải nén tại `output/Colab_Run35_v2_20261129/run35-v2/`) đạt `0/2.407` sai lệch SHA-256 so với gói `trafficcam-colab-801010-v2.zip`; `474/474` cặp ảnh/nhãn `val+test` khớp **100%** Pha 1 `v1`; chạy liền mạch (`resume_link: null`), SHA-256 `best.pt` khớp `*-binding-completed.json` (`n`: `be7f04ec...`, `s`: `40cde1dc...`); hai lượt `detector-val` cho metric đồng nhất và **`detector-test/` không tồn tại** (`test` giữ khóa).
- **Kết quả đo trên `val=242` (`classes=[0, 1]`, Tesla T4):**
  - `YOLOv8n_run35-v2` (`15` epoch, best fitness ep 3 / lowest `val/cls_loss` ep 7): `mAP50 = 0,7943` (+6,35 đpt vs Pha 1 `0,7308`), `mAP50-95 = 0,5635`, `P = 0,8487`, `R = 0,6864`; `motorcycle mAP50 = 0,7457` (+11,20 đpt). Phân rã: `NoidaSW = 0,9652`, `NT2 = 0,5329`, `UCF = 0,3445` (gấp 2,38× Pha 1 `0,1446`). FP nền `car+motorcycle` giảm `23.496 → 13.869` (`-41,0%`).
  - `YOLOv8s_run35-v2` (`20` epoch, best fitness ep 8 / best mAP50 ep 7): **`mAP50 = 0,8699`** (+10,63 đpt vs Pha 1 `0,7636`, vượt mốc phấn đấu `≥ 0,80`), `mAP50-95 = 0,6579`, `P = 0,9167`, `R = 0,7538`; `motorcycle mAP50 = 0,8540` (+16,87 đpt) & `R = 0,7286` (+17,41 đpt); đỉnh `BoxF1 = 0,83 @ conf = 0,443`. Phân rã: `NoidaSW = 0,9883`, `NT2 = 0,6586`, `UCF = 0,4567` (gấp 2,28× Pha 1 `0,2004`, `motorcycle = 0,5909`). FP nền `car+motorcycle` giảm `18.136 → 15.150` (`-16,5%`, tách `5.765` `other_vehicle` và `881` `person`), `motorcycle → background` giảm `125 → 50` (`-60,0%`), `val/cls_loss` hạ từ đáy `1,0598` xuống `0,8966` và ổn định ở `1,0390`.
- **Trạng thái cổng tiếp theo:** **Chưa cài `run35-v2` vào `models/` và chưa mở khóa `test` (`Viaduct`)** cho đến khi vá **`H2`** (`model.track()` truyền `classes=[...]` cho model 4 lớp), **`H1`** (`track_buffer`) và **`H3/M1`**, chạy nghiệm thu `run35-v2` trên 8 clip phát triển Post-R1 + thử `600s`, và khóa `data/event-test/manifest.json`. (Phiên rà soát này chỉ kiểm toán dữ liệu/trọng số Colab và ghi báo cáo, chưa sửa mã nguồn hay chạy lại bộ test Python/JS.)

## Cập nhật ngày 29 tháng 11 năm 2026 — Colab v2 đọc stdout lẫn log

- **Lỗi đã xác nhận (Medium):** ô validation gọi `json.loads(eval_proc.stdout)` trong khi stdout bắt đầu bằng log Ultralytics. Log người dùng cung cấp cho thấy evaluator đã trả `status=completed`, `error=null` và lưu `detector-val/20261129T132813Z-1af6cefb/comparison.json`; lỗi parse xảy ra sau đánh giá, trước in báo cáo/vẽ đồ thị.
- **Bản sửa cục bộ:** `notebooks/train_colab.ipynb` và `output/H02_Colab_801010_v2.ipynb` đọc đối tượng JSON cuối stdout, kiểm tra trạng thái hoàn tất trước khi mở báo cáo. `output/recover_run35_v2_val.py` đọc trực tiếp báo cáo đã lưu, in metrics, vẽ CSV và xuất ZIP, không training lại hoặc chấm test. Chưa xác nhận áp dụng bản sửa này lên notebook Drive.
- **Kiểm chứng:** kiểm tra parser với stdout lẫn log, kiểm tra cú pháp notebook/recovery và khóa `RUN_LOCKED_TEST_EVAL=False`; chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **283 tests, OK**. Cảnh báo encoder OpenH264 xuất hiện nhưng bộ kiểm thử hoàn tất thành công.

# Báo cáo kiểm thử chất lượng

## Rà soát toàn bộ dự án ngày 28 tháng 11 năm 2026 (Trước Colab Pha 2 `run35-v2`) — [PROJECT_REVIEW_20261128.md](history/PROJECT_REVIEW_20261128.md)

- **Kiểm chứng phần mềm, dữ liệu & gói Colab `v2` (chạy mới trực tiếp trong `.venv`):**
  - `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`: **283/283 đạt** trong `57,427s`; `node --test tests\test_annotation_draft.mjs`: **5/5 đạt** (`293,26 ms`).
  - `validate_dataset.py` (`valid: true, train=1.933, val=242, test=232`), `validate_training_labels.py` (`valid: true, 55.156 boxes`), `validate_event_test_manifest.py` (`valid: true, locked: false, candidate=5, accepted=0`), `package_training.py --verify` trên `trafficcam-colab-801010-v2.zip` (`crc_valid: true, inventory_hashes_valid: true, manifest_readback_valid: true, 4.865 members, 2.407 images/labels`).
  - Đối chiếu SHA-256 `948/948` ảnh/nhãn `val=242` & `test=232` giữa `v1` và `v2` khớp **100% từng byte** (`MISMATCHES: []`); `notebooks/train_colab.ipynb == output/H02_Colab_801010_v2.ipynb == zip!notebooks/train_colab.ipynb`; `0` tệp mã lệch trong `v2.zip` và `TrafficLab_Source_20261127.zip`; `SECRET_SCAN_HITS: []`.
  - Chạy probe thật trên `ultralytics==8.4.215`: `YOLODataset` giữ đúng danh sách lặp `--rfs-repeat` (`2.173` dòng `train.txt`); `train_colab.run_training` (`nc=4`, `AdamW`, `cos_lr`, `mixup`, `cls_remap 3/4`) + `--resume` tối giản giống ô cuối Colab hoàn tất đủ 2 baseline; `evaluate_detectors.run_comparison(..., per_group=True)` lọc `classes=[0, 1]` hoàn tất không lỗi. (`albumentations` chưa cài trong `.venv` Windows, đã kiểm tĩnh khớp `Albumentations.__init__` nhưng cần quan sát dòng `albumentations:` ở epoch 1 trên Colab.)
- **Phán quyết sẵn sàng trước Colab:** **GO chạy `run35-v2`** (nhánh training/val không bị bug runtime chặn, giữ `RUN_LOCKED_TEST_EVAL = False`).
- **Lỗi kỹ thuật mới tái hiện & hạng mục phải vá SAU Colab (trước khi gắn trọng số 4 lớp `run35-v2`, chốt `event-test` & nộp báo cáo):**
  1. **Cao (`pipeline.py:173-185`):** `model.track()` chạy không truyền `classes=[...]`, khiến `person`/`other_vehicle` (ở model 4 lớp hoặc COCO 80 lớp) có thể ghi đè lớp/ID trong ByteTrack trước bước lọc dòng `181` (vốn cũng đọc `raw_config` chưa `strip()`).
  2. **Cao (`pipeline.py:90`, `engine.py:342-343`):** Đã tái hiện trực tiếp trên `BYTETracker`/`OCSORT` (`fps=10,0`, `max_track_gap=1,0`): `round(fps * max_track_gap)` khiến track giữ lại thêm 1 khung (`1,100s`) và vẫn khớp lại `track_id=1` ngay sau khi `ViolationEngine` đã xóa trạng thái/`emitted`, gây cảnh báo lặp cùng ID.
  3. **Cao (`app.py:111, 139-168, 183`):** `upload()` chạy I/O đồng bộ trong `async def`, ép lưu `.mp4` và hiển thị mọi tác vụ upload là `"source.mp4"`.
  4. **Cổng H02 & hồ sơ:** `output/archive/H02_Ban_thao_bao_cao_20261125.docx` đã lỗi thời so với mốc 28/11 và Bảng 10 gán nhầm mục tiêu số lượng vào cột Đề cương; `data/event-test/manifest.json` còn `locked=false`; thiếu JSON thô trên đĩa cho `run35 --per-group`; Git chưa có commit đầu (`0` commit, còn path cục bộ `D:\ĐATN-K22\...` ở 2 doc & 4 JSON); `README.md:77-81` thiếu `YOLOv8n_run35`, `docs/LABELING_VIETNAM.md:3` chưa cập nhật chính sách R6. Chi tiết xem [PROJECT_REVIEW_20261128.md](history/PROJECT_REVIEW_20261128.md).

## Cập nhật ngày 28 tháng 11 năm 2026 — Benchmark 8 clip Post-R1, vá biên `max_track_gap`, hỗ trợ `OC-SORT` & chuẩn hóa GitHub

- **Vá `traffic_violation/engine.py` & `pipeline.py`:** bổ sung dung sai số thực `1e-9` cho kiểm tra hết hạn `max_track_gap` (khắc phục rơi tập `emitted` do sai số `38,2 - 37,2 = 1,0000000000000071 > 1,0`) và thêm cấu hình tùy chọn `tracker_type` (`"bytetrack"` mặc định hoặc `"ocsort"`), kèm kiểm thử mới trong `tests/test_engine.py` và `tests/test_audit_regressions.py`.
- **Đo lại Benchmark 8 clip phát triển Post-R1 (`output/Event_Benchmark_PostR1_20261127/benchmark_summary.json`):** thay thế kết quả cũ trước R1 trên cả `run30`, `run35` và đối chứng `OC-SORT`: `YOLOv8n_run30` giữ `red_light F1=0,800 / wrong_way F1=0,667 (6,211 FPS CPU, 0 FP)`; `YOLOv8s_run35 + ByteTrack` đạt `red_light F1=0,800 (2/0/1) / wrong_way F1=0,667 (1/0/1) / 0 FP (2,657 FPS)` — cao hơn rõ rệt `YOLOv8s_run35 + OC-SORT` (`red_light F1=0,500`, bỏ sót `IIHS scene-3` do `use_byte=False`), dù ảnh `scene-3` của `s_run35` vẫn phân loại nhầm xe đỏ thành `motorcycle #11`.
- **Đồng bộ GitHub & tài liệu (`R6` / `Pha 2`):** cập nhật `.gitignore`, `README.md`, `docs/DETECTOR_COMPARISON.md`, `docs/OUTLINE_TRACEABILITY.md`, `docs/NEXT_ACTIONS_FOR_STUDENT.md` và cập nhật script bàn giao mã nguồn `work/package_source_handoff.py` (`output/archive/TrafficLab_Source_20261127.zip`). Toàn bộ suite sau chỉnh sửa cuối đạt **283/283 test Python** và **5/5 test JS**.

## Cập nhật tối ngày 27 tháng 11 năm 2026 — Chuẩn bị Pha 2 (`run35-v2`), rà soát `run35` & mở rộng `tests/test_phase2_pipeline.py`

- **Kiểm toán Baseline `run35-801010` ([COLAB_RUN35_REVIEW_20261127.md](history/COLAB_RUN35_REVIEW_20261127.md)):** xác thực toàn vẹn SHA-256 trọng số `yolov8n` (`c5b78d04...`, dừng sớm epoch 12, tốt nhất epoch 2) và `yolov8s` (`0b7add76...`, resume sạch từ epoch 7, dừng sớm epoch 13, tốt nhất epoch 3), cùng bộ tham số `AdamW(lr0=0,001667)`. Tập `test` (`Viaduct`, 232 ảnh) giữ nguyên vẹn (`locked_test_evaluated_by_this_recovery=false`). Phân rã trên `val=242` (`1.516` hộp): `NoidaSW` (`0,9625 / 0,9414`), `NT2/NT4_O3` (`0,5485 / 0,6217`), `UCF` (`0,1446 / 0,2004`); ma trận nhầm lẫn ghi nhận `23.496` FP nền (`n`) và `18.136` FP nền (`s`, chủ yếu nhầm `Auto` chưa gán nhãn).
- **Xây dựng bộ dữ liệu & quy trình Pha 2 (`scripts/prepare_801010_v2.py`):**
  - Tạo `data/staging/trafficcam-801010-v2`: **2.407 ảnh** (`train=1.933 / 80,31%`, `val=242 / 10,05%`, `test=232 / 9,64%`), `0` rò rỉ nhóm nguồn. Khẳng định toàn bộ ảnh và nhãn `val=242` cùng `test=232` trùng khớp **100% từng byte** với `v1`.
  - Riêng `train` được nâng cấp lên 4 lớp (`car, motorcycle, person, other_vehicle`) từ nhãn tác giả sẵn có (`train_excluded_remaining={}`), và bổ sung **150 ảnh giao lộ ban ngày `AAU RainSnow` (`CC-BY-4.0`)** ở 6 chuỗi sạch (`Hasserisvej-1/2/3`, `Hjorringvej-2`, `Ostre-1/3`; đã loại `Hadsundvej-1/2` sau kiểm tra contact sheet do bãi xe bên phải không gán nhãn), mang lại `16` ảnh nền rỗng, `38` ảnh không có `car/motorcycle`, `17` xe máy ngoài miền `BLR` và `868` hộp `car/person/other_vehicle` ban ngày.
- **Nâng cấp script & kiểm thử phần mềm (`scripts/validate_training_labels.py`, `train_colab.py`, `evaluate_detectors.py`, `package_training.py`, `tests/test_phase2_pipeline.py`):**
  - Hỗ trợ song song schema 2 lớp (`val/test`) và 4 lớp (`train`), lọc `classes=[0, 1]` và tùy chọn `--per-group` trong `evaluate_detectors.py`, cờ tối ưu Pha 2 + `Albumentations` + `--rfs-repeat` trong `train_colab.py` (mặc định cũ giữ nguyên tương thích ngược), đồng bộ `notebooks/train_colab.ipynb` với `output/H02_Colab_801010_v2.ipynb`.
  - Đóng gói & kiểm tra `output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip` (`1.030.858.794` byte, SHA-256 `5a3ac3c58394beebf0f48f467542548931db8e4faa2a57eeb9400c825411dba9`, `4.865` member, CRC/inventory/readback và đồng bộ mã nguồn đều đạt).

## Cập nhật ngày 27 tháng 11 năm 2026 — Hoàn tất vá R1–R6 (Option 1) trước khi chạy Colab `run35`

- **Vá R1 (`traffic_violation/signals.py`, `pipeline.py`, `engine.py`):** chuyển `SignalSmoother` sang lọc bất đối xứng fail-closed (`update_detailed`), xóa lịch sử pha đỏ khi gặp `green`/`yellow`, không tổng hợp `'red'` tại khung `'unknown'`, và yêu cầu đồng thời `smoothed == "red"` và `raw == "red"` khi cắt vạch. Cập nhật test tương ứng trong `tests/test_pipeline_support.py` (kiểm chứng cả 3 ca R1 nối với `ViolationEngine`). **Lưu ý:** các số đo `Event_Benchmark_NS_20261125_130849` ở các mục lịch sử bên dưới thuộc phiên bản trước khi sửa R1, chưa phản ánh hành vi mới và cần đo lại sau khi thu `run35`.
- **Vá R2 & R3 (`scripts/validate_event_test_manifest.py`, `tests/test_event_test_manifest.py`):** bổ sung kiểm tra trùng SHA-256/đường dẫn/bản nhãn, chuẩn hóa `source_group`/`camera_group`, kiểm tra trùng video pilot phát triển, giải mã thực video qua `video_info()` và ràng buộc `duration_seconds`, `timestamp` cùng `review["source"]`; nâng cấp fixture `make_manifest` dùng 3 MP4 riêng biệt và thêm kiểm thử phủ định.
- **Vá R4, R5 & R6:** thêm kiểm tra `.extracted-zip.sha256` + `--verify` trong hai notebook Colab; chuẩn hóa `Dockerfile` (`TRAFFIC_HOST`, bỏ `--proxy-headers` mặc định) và nhấn mạnh `-p 127.0.0.1:8000:8000` trong `PRODUCTION_DEPLOYMENT.md`/`README.md`; thống nhất giữ lô 30 ảnh `data/annotation/vn-batch01/` ở phần trạng thái hiện hành trên các tài liệu.
- **Tái đóng gói Colab ZIP mới:** `output/archive/TrafficCAM_Colab_801010_20261125/trafficcam-colab-801010.zip` (`973.794.276` byte, SHA-256 `ef257301ecafed8b05aab21930724d95f89b9fdb0fbece46a93f18e8a9594eee`, CRC/inventory/manifest readback đạt). Kết quả chạy toàn bộ bộ kiểm thử `unittest` (276 ca), `node` (5 ca) và gói bàn giao `TrafficLab_Source_20261125.zip` được xác minh ngay sau cập nhật này.

## Review ngày 26 tháng 11 năm 2026

- Chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **274/274 đạt trong 40,342 giây**; log `work/logs/tests-20261126-full-review.log`. API tests dùng kho tạm. JavaScript `node --test tests/test_annotation_draft.mjs`: **5/5 đạt**. Warnings OpenH264/HTTPX còn xuất hiện, fallback test đạt.
- Kiểm tra ZIP 801010 thực: CRC, inventory hash và manifest readback đạt; 4.564 member, 2.257 ảnh và 2.257 nhãn. Script/notebook trong ZIP khớp workspace. Thống kê nhãn trong ZIP: train 1.783, val 242, test 232; 43.807 hộp. 99,19% hộp xe máy train thuộc BLR; không có ảnh nhãn rỗng.
- **Lỗi còn mở đã tái hiện dù suite đạt:** `SignalSmoother(5)` có thể giữ đỏ khi khung hiện tại unknown/xanh/vàng và engine phát `red_light`; event-test validator cho qua cùng một tệp đổi ID/nhóm, cũng cho qua review 1.000 giây và sự kiện giây 500 trên metadata 10 khung/10 FPS. Đây là fixture kiểm tra phần mềm, không phải số đo mô hình hay sự kiện thật.
- Manifest test sự kiện hiện `valid=true`, `locked=false`, 5 candidate, 0 accepted, GT hai loại và đoạn bình thường đều bằng 0. Chưa đủ căn cứ công bố F1 test độc lập; các benchmark trong cập nhật cũ là bằng chứng phát triển/chẩn đoán cho đến khi có tập độc lập được khóa.
- Không chạy training mới, không chấm test, không sửa ứng dụng/weights/split, không browser smoke hoặc chạy lại 10 phút. Đọc ảnh/nhãn staging trực tiếp bị `PermissionError`; kiểm tra thống kê/tính toàn vẹn phiên này dùng ZIP đọc được. Giả thuyết cache nhãn lỗi không tái hiện trên thư viện đang cài.
- Chỉ dẫn người dùng trong phiên hiện tại yêu cầu **giữ lô 30 ảnh bổ sung**, không tăng công việc gán nhãn; các mục lịch sử bên dưới ghi “bỏ yêu cầu thủ công” chưa thống nhất với chỉ dẫn này và không được dùng để tự thay đổi phạm vi.
- Chi tiết lỗi, điều kiện tái hiện, mức ảnh hưởng và trạng thái PI: [PROJECT_REVIEW_20261126.md](history/PROJECT_REVIEW_20261126.md).

## Cập nhật hoàn thiện 25/11/2026 — ByteTrack hai giai đoạn, Benchmark 8 clip và thử nghiệm 600 giây

- **Bổ sung lọc đèn, trễ vạch dừng và giữ giai đoạn 2 của ByteTrack (`signals.py`, `engine.py`, `pipeline.py`):** thêm `SignalSmoother` (đa số trong cửa sổ `signal_smoothing_window`), `RedLightConfig.line_margin`, và đặt mặc định `CameraConfig.confidence_threshold = None` (chỉ truyền `conf=` khi được cấu hình tường minh) để bảo toàn các hộp `[0,10; 0,25)` cho giai đoạn 2 ByteTrack; cập nhật test ở `tests/test_engine.py`, `tests/test_pipeline_support.py`, `tests/test_api.py`.
- **Đánh giá sự kiện 8 clip đa nguồn (`output/archive/Event_Benchmark_NS_20261125_130849/benchmark_summary.json`):** mở và rà soát trực quan 4/4 ảnh snapshot (`yolov8n` IIHS scene 2/3 & Medical Drive; `yolov8s` Medical Drive) xác nhận 4/4 dương tính thật, `0 FP` trên cả 8 clip (`njit-cam1-normal-window`, `njit-cam2-normal-tail`, `jackson-video1-red-cycle` đều `events=0`; `iihs-scene-1` có 1 GT vượt đỏ nhưng cả hai model đều mất phát hiện tại `f=16..18` thành `FN=1`). `YOLOv8n_run30`: `8,534 FPS` CPU, `red_light` `TP=2/FP=0/FN=1` (`F1=0,800`), `wrong_way` `TP=1/FP=0/FN=1` (`F1=0,667`). `YOLOv8s_run30`: `4,445 FPS` CPU, `red_light` `TP=0/FP=0/FN=3` (`F1=0,000`), `wrong_way` `TP=1/FP=0/FN=1` (`F1=0,667`). Đối chiếu `tracks.jsonl` xác định rõ ở `IIHS scene-2` `yolov8s` mất phát hiện `track_id=17` qua `f=23..26` ngay lúc cắt vạch (`f=25..44` đèn đổi `unknown`), ở `scene-3` tụt xuống `0,032 < 0,10` dưới bóng gầm cầu (`109` vs `192` quan sát), còn `njit-cam1-first-event-window` (`13` khung / `0,800s`) gặp gap `f=4..6` + trễ ByteTrack tới `f=9` chỉ còn `0,200s < min_duration = 0,6s`.
- **Thử nghiệm vận hành 600 giây bật đủ luật (`output/archive/Idiap_runtime_run30_s_20261125/audit.json`):** chạy `first-600s-5fps.avi` (3.000 khung 360×288) bằng `yolov8s_trafficcam_run30_best.pt` với `detection_only=False` hoàn tất **`3.000/3.000` khung** (`frame_delta=0`) trong **`849,001s` (`3,534 FPS` CPU)**, đỉnh RSS **`532,6 MiB`**, `16.305` quan sát, `unknown_signal_frames={"ped-corner": 3000}` -> `0` cảnh báo `red_light`. `37` cảnh báo `wrong_way` gồm `33` ca gán nhầm người đi bộ thành `motorcycle` (do TrafficCAM có `0` ảnh âm tính/người), xe hợp pháp trên đường hai chiều và `4` ID trùng (`120`, `1956`, `2037`, `2322`) do `track_buffer=6,0s` > `max_track_gap=1,0s`.
- **Kiểm thử sau chỉnh sửa cuối cùng:** `274/274` test Python trong workspace, `273 đạt / 1 bỏ qua` trong ZIP giải nén sạch (`test_real_candidate_manifest_is_valid_but_unlocked`), `5/5` test JS, `validate_event_test_manifest.py` hợp lệ (`locked=false`, 5 ứng viên).

## Cập nhật chiều 25/11/2026 — Đã thu `run30`, so sánh n/s, chạy video và rà soát

- **Phạm vi dữ liệu từ GVHD:** sinh viên không còn bắt buộc phải tự gán nhãn dữ liệu thủ công; dùng dữ liệu công khai có nhãn tác giả kèm ghi công nguồn đầy đủ. Lô `vn-batch01` giữ ở mức tùy chọn tham khảo.
- **Thu & đối chiếu `run30-20261125T024123Z`:** đã tải đủ 34 tệp về `output/archive/Colab_Run30_20261125/`, khớp SHA-256 cho `yolov8n_trafficcam_run30_best.pt` (`60dcc082...`) và `yolov8s_trafficcam_run30_best.pt` (`0ac98a6b...`). Cả hai đều chạy đủ 30/30 epoch trên T4, tốt nhất ở epoch 20.
- **Đánh giá detector CPU (`evaluate_detectors.py`):** trên `val` (137 ảnh NoidaSW), `YOLOv8s` đạt `mAP50=0,985 / mAP50-95=0,836` (`YOLOv8n`: `0,966 / 0,791`); trên `diagnostic-test` (75 ảnh UCF góc máy lạ), `YOLOv8s` đạt `mAP50=0,326 / mAP50-95=0,175` (`YOLOv8n`: `0,078 / 0,032`). Trên Quang Trung A+B (360 khung CPU), `YOLOv8n` đạt `6,671 FPS`, `YOLOv8s` đạt `3,958 FPS` nhưng phát hiện nhiều hơn `+52,8%` lượt xe máy (`2.960` so với `1.937`).
- **Chạy video trọng số mới (`New_weights_followup_20261125_120154`):** Medical Drive phát hiện 1 cảnh báo đi ngược chiều ở cả `n` (`15,7s`) và `s` (`16,5s`); NJIT bình thường `FP=0`. Kiểm tra `tracks.jsonl` xác định rõ nguyên nhân rơi cảnh báo ở IIHS (`f=36` nhấp nháy `unknown` ngay trước khi cắt vạch) và NJIT (đứt chuỗi quan sát khung 78–83, track mới chỉ dài `0,267s < 0,6s`).
- **Kiểm thử & gói bàn giao:** sau các chỉnh sửa cấu hình `confidence_threshold`, mặc định `yolov8s_trafficcam_run30_best.pt` và `RedLightConfig.max_unknown_gap`, toàn bộ suite đạt **261/261 Python trong 26,117 giây** ([tests-20261125-step5.log](../work/logs/tests-20261125-step5.log)) và **5/5 JavaScript**; kiểm tra `val_conf_ablation` (`conf=0,25` F1=0,9559 cho s) và `Step3_verify_20261125_122736` (IIHS mất dấu khi vào bóng tối gầm cầu `f=37..42`; Friant TE03 và NJIT bình thường giữ `0` cảnh báo). Gói bàn giao cuối sẽ được tái tạo và kiểm thử ở Bước 6.

## Sau lượt Colab ngày 25/11/2026

Quan sát trực tiếp notebook: marker hoàn tất hai mô hình, biểu đồ s ghi 30 epoch, log validation best.pt s có mAP50=0,985 và mAP50–95=0,834. Mức bằng chứng hiện tại là giao diện/log hiển thị; chưa thu CSV, kiểm hash checkpoint hoặc chấm sự kiện bằng trọng số mới. Không dùng điểm detector làm F1 vi phạm. Chạy lại `scripts/validate_event_test_manifest.py data/event-test/manifest.json`: valid=true, locked=false, candidate_count=5, accepted_count=0, red_light=0, wrong_way=0, normal_video_count=0. Các nhãn phát triển ngắn giữ riêng. Suite gần nhất đã đối chiếu: 253 test/21,946 giây; lượt lưu này chỉ sửa tài liệu, không chạy lại suite. [Review và giới hạn](history/COLAB_RUN30_REVIEW_20261125.md).

## Ngữ cảnh video và patience ngày 25/11/2026

Đã đọc lại đủ 452 khung từ ba lượt chạy bổ sung ngữ cảnh với n/s và ROI bên phải. Cả ba có 0 sự kiện. Kiểm tra dự đoán trước lọc lớp cho thấy xe mục tiêu NJIT có lúc mất hộp, có lúc được nhận thành truck/bus. Ở IIHS, unknown ngay trước điểm cắt làm thời gian đỏ liên tục chưa đạt ngưỡng. Tham số patience mới được kiểm tra bảo toàn khi resume và từ chối thay đổi giữa phiên. Toàn suite đạt 253/253 trong 21,946 giây. [Bằng chứng và cấu hình](history/CONTEXT_FOLLOWUP_20261125.md) · [Nhật ký](../work/logs/tests-20261125-context-and-patience.log).

## Ba bản trích có nhãn ngày 25/11/2026

Đã đọc lại đủ 104 khung đầu ra của ba tác vụ YOLOv8n pretrained. Lượt chạy có 0 cảnh báo so với hai sự kiện gán nhãn. Đoạn bình thường 60 khung không có cảnh báo. Hai mẫu dương tính rất ngắn, cấu hình được chọn trên cảnh đang khảo sát, nên giữ kết quả ở mức chẩn đoán. Bộ kiểm thử phần mềm đạt 252/252 trong 23,879 giây. [Audit và phân tích](history/REVIEWED_CLIPS_BASELINE_20261125.md).

## Review ngày 25/11/2026

Chạy lại toàn bộ đạt 252/252 Python trong 36,567 giây và 5/5 JavaScript. Manifest có năm video ứng viên, hợp lệ về cấu trúc, chưa khóa, accepted_count=0 và số nhãn chuẩn của hai loại cùng số đoạn bình thường đều bằng 0. ZIP bàn giao thiếu ba tệp mới của công cụ vẽ và kiểm tra manifest. [Review tổng thể](history/PROJECT_REVIEW_20261125.md) · [Log Python](../work/logs/tests-20261125-project-review.log) · [Kiểm kê nhãn](../work/event-test-review-20261125.json).

## Cổng dữ liệu test sự kiện — 24/11/2026

Đã chuẩn bị manifest cấm khóa tập test sự kiện H02 tại
[data/event-test/manifest.json](../data/event-test/manifest.json), kèm công cụ
`validate_event_test_manifest.py` và tài liệu quy trình.

Lượt này có năm candidate đã giải mã và hash:

- Hai clip NJIT đi ngược chiều, mỗi clip giữ camera/source group riêng.
- Ba clip IIHS/Redflex ban ngày trích từ cùng compilation, giữ chung source group
  và phải kiểm tra đèn–làn từng cảnh.

Trạng thái hiện tại là `locked=false`, `accepted_count=0`,
`red_light_ground_truth=0`, `wrong_way_ground_truth=0` và
`normal_video_count=0`. Đây không phải tập test đã khóa và không được dùng để
báo cáo F1. Cổng chỉ cho khóa khi có review draft đầy đủ, source group độc lập
và ground truth verified cho cả hai loại sự kiện cùng clip bình thường.

Test mới đạt 25/25 cho nhóm manifest/đánh giá sự kiện. Toàn suite sau bước
tài liệu và cổng dữ liệu đạt **252/252 trong 32,663 giây**.

## Chuỗi xử lý Friant ngày 24/11/2026

Đã xử lý và giải mã lại đủ 251 khung của TE03. Kiểm tra sáu ảnh xác nhận đúng xe bạc ID 12. Điểm đáy hộp đổi phía vạch giữa khung 54 và 55 trong lúc tín hiệu chưa xác định. Tác vụ hoàn tất, không có cảnh báo. Toàn bộ 248 kiểm thử đạt trong 24,946 giây. [Bằng chứng và phạm vi kết luận](history/FRIANT_PIPELINE_20261124.md).

## Ca xa Medical Drive ngày 24/11/2026

Đã chạy cùng clip dẫn xuất 82 khung qua YOLOv8n và YOLOv8s huấn luyện sẵn với ByteTrack. Giải mã lại đủ 82 khung mỗi đầu ra. 70 mốc có hộp tham chiếu của tác giả trong vòng 60 ms được ghi riêng để phân tích hộp xe nhỏ. Bộ kiểm thử phần mềm đạt 248/248 trong 26,257 giây. [Chi tiết và giới hạn](history/MEDICAL_DIAGNOSTIC_20261124.md#ca-xe-xa-và-giới-hạn-quan-sát) · [Nhật ký](../work/logs/tests-20261124-medical-far.log).

## Cảnh báo trên ca thực Medical Drive ngày 24/11/2026

Đã chạy YOLOv8n và ByteTrack với vùng ngược chiều trên camera đã khảo sát. Đọc lại đủ 217 khung, kiểm tra ảnh và clip của một cảnh báo tại 14,6 giây. Đối chiếu trực quan hộp dự đoán với xe trong nhãn tác giả qua sáu mốc trước/sau. Bộ kiểm thử đạt 248/248 trong 28,349 giây. [Phép chạy, giới hạn và nhật ký](history/MEDICAL_DIAGNOSTIC_20261124.md).

## Chọn checkpoint đã tinh chỉnh qua luồng tải video ngày 24/11/2026

Sao chép trọng số chẩn đoán YOLOv8n sau 1 epoch từ `output/archive/TrafficCAM_Diagnostic_20261119/yolov8n/weights/best.pt` vào `models/yolov8n_trafficcam_diag_1epoch.pt`. Khi tải lại giao diện trên máy dự án, tên này xuất hiện trong mục chọn mô hình. Mã tái lập gọi cùng các endpoint với giao diện, gồm đọc danh sách mô hình, tải video lên và khởi chạy tác vụ với tên checkpoint đã chọn. Từ thư mục gốc, chạy `.venv/Scripts/python.exe work/smoke_tuned_api.py`. Mỗi lượt tạo thư mục kết quả riêng.

API ghi nhận đúng tên mô hình, hai nhãn `0=car`, `1=motorcycle` và xử lý hết 180 khung của đoạn A Quang Trung dài 6 giây trên CPU với ByteTrack ở chế độ chỉ phát hiện và theo dõi. Video kết quả giải mã đủ 180 khung. Tốc độ toàn tác vụ 2,043 FPS. Có 52.970 lượt hộp được theo dõi mang nhãn car (294,3 lượt/khung) và 0 lượt motorcycle. Mật độ dự đoán rất cao cần đối chiếu nhãn thật trước khi cân nhắc sử dụng checkpoint này. Kết quả xác minh luồng tích hợp và lớp của trọng số, không cung cấp precision, recall hay số xe thực tế. Hai checkpoint Colab 3 epoch thuộc thí nghiệm khác. [Audit](../output/archive/Tuned_API_smoke_20261124_083200/audit.json) · [Mã tái lập](../work/smoke_tuned_api.py).

## Bàn giao mã nguồn ngày 24/11/2026

Đã tạo [ZIP mã nguồn](../output/archive/TrafficLab_Source_20261124.zip) gồm 78 tệp, 189.273 byte. SHA-256 là `5674981cc522147ad8bc354c81f06ea19e374628452e818685d1a21487029ed8`. Tệp `BAT_DAU.md` ở gốc ZIP hướng dẫn cài đặt, chạy demo trên localhost và chạy kiểm thử. Gói chứa mã ứng dụng, giao diện, công cụ, cấu hình mẫu, notebook sạch và kiểm thử; video, trọng số, nhật ký cá nhân và bộ dữ liệu lưu riêng trên máy. Đã kiểm tra CRC toàn bộ ZIP, giải nén vào thư mục mới và chạy `-m unittest discover -s tests -v` bằng môi trường Python hiện có. Kết quả đạt **248/248 trong 50,659 giây**. Chưa thử cài mới dependency trên máy khác. Riêng 5/5 bài kiểm tra JavaScript của trình gán nhãn đã đạt trên workspace. [Nhật ký bản giải nén](../work/logs/tests-20261124-extracted-source.log) · [Nhật ký JavaScript](../work/logs/tests-20261124-annotation-node.log).

Ngày 23/11/2026: **248/248 kiểm thử đạt trong 65,879 giây**. Kiểm thử mới xác nhận `--coverage-only` đếm hồ sơ đầy đủ mà không xuất điểm; chạy trực tiếp với hồ sơ ứng viên chưa duyệt bị từ chối. Đây là kiểm tra phần mềm, chưa có F1 mới.

## Đối chiếu hồ sơ duyệt khi chấm sự kiện ngày 23/11/2026

Đã chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`, đạt 247/247 trong 22,686 giây. Ca hồi quy mới kiểm tra một cảnh báo trên clip âm tính đã duyệt được tính một FP, đồng thời kiểm tra việc từ chối mã video lặp, dự đoán ngoài phạm vi, bản nháp chưa xem hết và nhãn chưa rõ. Chạy CLI trực tiếp với hàng đợi `annotation-draft-uncertain.json` của dự án trả mã lỗi 2. Các kết quả này kiểm tra công cụ chấm cho PI 1.4. [Nhật ký](../work/logs/tests-20261123-reviewed-events.log).

## Kiểm tra ngày 23/11/2026 trên bản ghi Idiap

Lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v` chạy đạt 246/246 kiểm thử trong 26,568 giây. Phép thử riêng trên video camera thật giải mã lại đủ 3.000 khung và kiểm tra từng dòng nhật ký theo thời gian nguồn trong khoảng 600 giây. Đầu vào 5 FPS và chế độ chỉ nhận diện, theo dõi giới hạn kết luận ở khả năng vận hành trong cấu hình đã đo. [Nhật ký kiểm thử](../work/logs/tests-20261123-idiap.log) · [Phép đo và ảnh minh chứng](history/IDIAP_TRAFFIC_JUNCTION_20261123.md).

Ngày bắt đầu: 17/11/2026. Agent phụ trách: `quality_assurance`.

## Kiểm tra trạng thái đèn ngày 22/11/2026

Đã tái hiện và sửa hai lỗi ảnh hưởng đến PI 1.3. Trường hợp đầu dùng quỹ đạo tổng hợp. Xe xuất hiện trước vạch tại 0,0 s, mất dấu khi trạng thái đèn là `unknown` tại 0,1 s rồi xuất hiện lại sau vạch tại 0,5 s. Pha đỏ hiện tại bắt đầu từ 0,2 s. Trước sửa, ứng dụng báo vượt đèn đỏ dù xe có thể đã qua vạch trong lúc tín hiệu chưa rõ. Sau sửa, việc nối hai vị trí qua khoảng mất dấu chỉ được dùng cho luật vượt đỏ khi pha đỏ hiện tại đã bắt đầu chậm nhất tại lần nhìn thấy xe trước khoảng trống. Trường hợp mất dấu ngắn trong cùng pha đỏ vẫn được kiểm thử. [Quy tắc](../traffic_violation/engine.py) · [Kiểm thử quỹ đạo](../tests/test_engine.py).

Trường hợp thứ hai dùng cấu hình có khoảng trắng đầu và cuối ID đèn. Khâu kiểm tra cấu hình chuẩn hóa ID nhưng khâu đọc vùng đèn dùng khóa gốc khiến làn không tra được kết quả. Pipeline nay dùng danh sách vùng đèn đã kiểm tra để đọc ảnh và ghi nhật ký. Các ngưỡng HSV và thời gian ổn định giữ nguyên trong cả hai sửa đổi. Chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v` đạt 246/246 trong 36,116 giây. [Kiểm thử pipeline](../tests/test_pipeline_support.py) · [Nhật ký](../work/logs/tests-20261122-signal-safety.log).

Ngày 21/11/2026, chạy lại `.venv/Scripts/python.exe -m unittest discover -s tests -v` và đạt **244/244 trong 56,619 giây**. Các luồng sinh H.264 hoàn tất qua đường dự phòng FFmpeg khi OpenCV thiếu OpenH264. [Nhật ký](../work/logs/tests-20261121-continue.log).

Mốc 20/11: **244/244 kiểm thử đạt trong 20,929 giây**. Công cụ `scripts/check_student_boxes.py` đã đối chiếu 6 PNG trong lô Quang Trung với `frames.csv`; cả 6 đang chờ JSON. Kiểm thử mới dùng ảnh tổng hợp để kiểm tra liên kết pixel và tọa độ bbox. Nhãn đạt kiểm tra cấu trúc vẫn cần xem trên ảnh để phát hiện xe bị bỏ sót hoặc gán nhầm lớp.

Đây là báo cáo kiểm thử mã nguồn đang xây dựng, chưa phải kết quả đánh giá mô hình trên video giao thông thực.

**Kết quả ngày 20/11/2026: 243/243 kiểm thử đạt** (`.venv/Scripts/python.exe -m unittest discover -s tests -v`, agent QA). `tests/test_region_transitions.py` bổ sung bốn quỹ đạo tổng hợp: chuyển vùng không cộng bước qua biên, rời rồi vào lại phải tính thời gian từ đầu, điểm nằm đúng biên chung, và hai vùng chồng lấn đổi thứ tự khai báo. Không tái hiện lỗi engine trong các ca này. Chưa đo F1 sự kiện trên video có nhãn độc lập.

| Bộ kiểm thử | Số ca | Phạm vi |
|---|---:|---|
| `tests/test_engine.py` | 35 | Quy tắc hai loại sự kiện, thời gian, hình học, hướng theo vùng, chống lặp, cấu hình |
| `tests/test_pipeline_support.py` | 20 | Nhận màu đèn, lưu trữ, tệp lỗi, thiếu mô hình, minh chứng vùng chồng, Unicode JPEG, bảo vệ timestamp và đóng tệp trước hoàn tất |
| `tests/test_api.py` | 23 | Upload, cấu hình, tác vụ, ảnh/clip minh chứng, duyệt, CSV, demo đang bận và runtime có tên tiếng Việt |
| `tests/test_dataset.py` | 14 | Nguồn, hash trùng, split và đối chiếu manifest với YOLO YAML |
| `tests/test_evaluation.py` | 19 | Ghép sự kiện một-một, sai lớp/nguồn/vị trí/thời điểm, mẫu số 0 và dữ liệu mô phỏng |

| `tests/test_annotation_frames.py` | 2 | Trích ảnh thật, nguồn/hash, Unicode, chống ghi đè và chia chéo nguồn |
| `tests/test_detection_only.py` | 2 | Chế độ chỉ nhận diện phải tường minh, không sinh sự kiện, cấu hình khứ hồi |
| `tests/test_pilots.py` | 3 | Danh mục/video/preview, mô hình được chọn, bận, đường dẫn; dữ liệu tạm cô lập |
| `tests/test_roboflow_import.py` | 6 | Gắn nhãn vào nguồn, đổi ID lớp, thiếu/trùng nhãn, khung sai, hash và rò rỉ nguồn |

## Phạm vi

Đối chiếu mục 7 của đề cương H02: hai loại sự kiện nghi vi phạm (vượt đèn đỏ và đi ngược chiều), camera cố định ban ngày, video ghi sẵn, xe máy và ô tô. CLO/PI và cấu trúc báo cáo theo mục 6/8 được giữ nguyên.

## Các tầng bằng chứng

| Tầng | Có thể kết luận | Không thể kết luận |
|---|---|---|
| Quỹ đạo tổng hợp | Logic vạch, đèn, hướng, thời gian và chống lặp | Chất lượng nhận diện trên camera thực |
| Video tổng hợp | Quy trình upload/xử lý/lưu/xem minh chứng | mAP hoặc F1 thực tế |
| Ảnh validation TrafficCAM | mAP detector trên 137 ảnh validation của pilot, đối chiếu hai checkpoint | F1 vi phạm hoặc chất lượng trên tập test độc lập |
| Video thực tách biệt | Chất lượng mô hình và sự kiện trong phạm vi dữ liệu | Khái quát cho mọi camera/điều kiện |

## Mười tình huống khó trên video cho Chương 3

Các tình huống dưới đây dùng cho PI 3.1. Chúng ghi nhận hiện tượng có thể xem lại trong dữ liệu khảo sát và bước kiểm chứng tương ứng. Khi chưa có nhãn độc lập, trạng thái của mô hình ở từng ca không được quy thành TP, FP hoặc FN.

| Ca | Mốc và quan sát | Ảnh hưởng và kiểm tra |
|---|---|---|
| 1 | TE03, 1,6–2,4 s. Ô tô bạc từ phía gần sang phía xa đường vạch nháp. Bóng đỏ nhìn thấy trong vùng ảnh của đầu đèn giữa. | Cần xác nhận vạch dừng và đèn điều khiển đúng hướng trước khi gán thời điểm. [Ảnh từng 0,1 s](../output/archive/Event_Candidates_20261119/reviewed/TE03-crossing-followup.jpg). |
| 2 | TE04, 37,5–41 s. Xe máy tiến từ bên trái, có đèn mũi tên và đầu đèn tròn trong ảnh. | Tách đèn theo chuyển động được điều khiển và hiệu chỉnh hình học cho góc này. [Cửa sổ W02](history/EVENT_CANDIDATES_20261119.md#hàng-đợi-temporal-review-cụ-thể). |
| 3 | TE01, 0 s. Cảnh đêm, vùng đèn đường sáng và chói trên nền tối. | Loại khỏi dữ liệu ban ngày trước khi đo chất lượng. [Khung đầu](../output/archive/Event_Candidates_20261119/TE01/sec-0000.jpg). |
| 4 | QT01, 4–9 s. Thấy đèn ở bên phải ảnh và xe chạy theo các hướng khác nhau. | Xác minh quan hệ đầu đèn với làn và hướng rẽ. Màu ở một ROI chưa đủ để gán vượt đỏ. [Vùng cần xác minh](../output/archive/Event_Candidates_20261119/reviewed/QT01-association-uncertain.jpg). |
| 5 | FETV `002_014`. Tác giả mô tả xe máy đỏ đi ngược chiều. Hai lượt pretrained đã chạy mà không ghi sự kiện. | Cần định vị xe, mốc tương đối và làn trước khi xem lại detector, ID và cấu hình vùng. [Ghi nhận pilot](DATASETS.md#kiểm-tra-nguồn-đã-tải) · [Ví dụ nhãn tác giả](https://github.com/MoyoG/FETV#annotation-format). |
| 6 | FETV `004_008`, frame 0–44. Ô tô bạc đổi hướng khi rẽ phải qua hai vạch sang đường. | Kiểm tra vùng trước và sau khi rẽ. Chưa xác minh được chiều hợp lệ của nhánh ra. [Bảng khung hình](../output/archive/FETV_Direction_Followup/004_008_f000-044.jpg). |
| 7 | FETV `006_035`, frame 77–95. Hai phía đảo giao thông có xe chạy ngược hướng nhau trong ảnh. | Cần cấu hình hướng riêng cho từng vùng. [Bảng khung hình](../output/archive/FETV_Median_20261120/006_035.jpg). |
| 8 | FETV `001_017`, frame 0–35. Xe lớn chiếm phần lớn làn phía trái trước khi rời vùng. | Kiểm tra các xe nhỏ bị khuất và khả năng duy trì ID. Đây là rủi ro quan sát, chưa đo có mất ID. [Bảng khung hình](../output/archive/FETV_001_Direction_20261121/001_017.jpg). |
| 9 | FETV `001_035`, frame 106. Thời điểm decoder lệch hơn một chu kỳ khung so với `frame/FPS`. | Đối chiếu cadence trước khi dùng mốc tương đối để gán hoặc chấm sự kiện. [Audit](../output/archive/FETV_001_Direction_20261121/decode-audit.json). |
| 10 | `car_person.mp4`. Cùng góc camera có cọc tiêu, người mặc áo phản quang và các lượt timestamp lùi. | Chưa dùng để chấm thời gian hoặc suy hướng hợp lệ khi điều kiện phân luồng và nguồn tệp còn thiếu. [Rà soát nguồn](history/WRONG_WAY_SOURCE_REVIEW_20261121.md). |

## Trạng thái ban đầu

- Đã đọc yêu cầu PI 1.1–4.2 trong `work/build_outline.py`.
- Đã viết bộ kiểm thử độc lập cho engine, xử lý ảnh đèn, lưu trữ, lỗi pipeline và API.
- Chưa có bằng chứng video thực hoặc kết quả huấn luyện.
- Các mục tiêu mAP@0.5/F1 0,80 là mục tiêu phấn đấu, không phải kết quả đã đạt.

## Lệnh và kết quả

Lệnh: `.venv\Scripts\python.exe -m unittest discover -s tests -v`

Lần 1: 35 kiểm thử engine, **35 đạt**. Dữ liệu là quỹ đạo tổng hợp có tọa độ chuẩn hóa. Các tình huống gồm đúng đèn theo hướng, đèn không rõ, xe đã qua vạch trước đỏ, cắt vạch ngược hướng, ngoài đoạn vạch, đứng yên rung, thiếu quỹ đạo, chống lặp và hai vùng có hai hướng khác nhau.

Lần 2: 51 kiểm thử engine/hỗ trợ, **42 đạt, 9 lỗi dọn tài nguyên SQLite trên Windows**. Các thao tác cơ sở dữ liệu giữ kết nối mở sau khối `with`, dẫn đến `WinError 32` khi dọn thư mục tạm. Đã chuyển lỗi và cách tái hiện cho agent phát triển; cần sửa và chạy lại trước khi kết luận đạt. Bộ API đang được bổ sung, chưa chạy ở thời điểm ghi nhận lần 2.

Lần 3: 72 kiểm thử, **71 đạt, 1 lỗi hồi quy demo đang bận**. Lỗi kết nối SQLite đã được sửa và toàn bộ kiểm thử lưu trữ/dọn tài nguyên đạt. Quy trình API mô phỏng đã tạo được 80 khung hình, đúng hai sự kiện (mỗi loại một), ảnh/clip minh chứng, cập nhật duyệt và xuất CSV.

Lần 4: 82 kiểm thử, **82 đạt trong 3,431 giây**. Gồm 35 engine, 16 xử lý đèn/lưu trữ/lỗi pipeline, 21 API và 10 kiểm tra manifest dữ liệu. Các ca mới kiểm tra rò rỉ nguồn giữa các tập, ảnh trùng giữa các tập, thiếu nguồn/giấy phép/ảnh/cột, tập trống, hash sai và trường hợp hợp lệ. Đây vẫn là dữ liệu/ảnh/video nhân tạo phục vụ kiểm tra phần mềm.

Lần 5: 101 kiểm thử, **101 đạt trong 9,551 giây**, bổ sung 19 ca đánh giá sự kiện. Kiểm tra đúng ghép một-một, không so sánh ID trực tiếp, dự đoán lặp tính FP, không ghép chéo nguồn, sai lớp/vị trí/thời gian và trường hợp ghép tối đa mà phép tham lam bỏ sót. CLI yêu cầu xác nhận rõ khi chấm dữ liệu mô phỏng.

Lần sau khi hoàn tất cài lại phụ thuộc: 106 kiểm thử, **106 đạt trong 5,995 giây**. Có thêm 4 ca manifest–YAML và 1 ca tích hợp vùng chồng: hai sự kiện cùng xe/cùng khung hình/cùng loại ở hai vùng vẫn có tên ảnh/clip khác nhau, tệp đã đọc được khi trạng thái hoàn tất được công bố. Một lần chạy xen giữa lúc cài lại OpenCV bị lỗi module không đầy đủ; đã bỏ kết quả đó và chạy lại trên môi trường ổn định.

Lần cuối sau sửa lỗi đường dẫn tiếng Việt phát hiện từ browser smoke: 110 kiểm thử, **110 đạt trong 6,868 giây**. Runtime nằm trong `Đồ án Nguyễn Đắc Tuấn/dữ liệu kiểm thử`: upload tạo preview JPEG giải mã được; demo hoàn tất và cả hai ảnh sự kiện giải mã từ bytes đúng kích thước. Có ca ghi JPEG có tên tiếng Việt, lỗi mã hóa ảnh được báo rõ, và ca mô phỏng decoder timestamp nhảy để xác nhận pipeline báo lỗi yêu cầu CFR thay vì tự tạo thời điểm sai. Payload sự kiện và CSV đều chứa `video_id` khớp tác vụ, nối được với schema công cụ đánh giá.

Lần cuối sau sửa video phát trong trình duyệt: 110 kiểm thử, **110 đạt trong 10,585 giây**. Pipeline chuyển video/clip dự phòng sang H264 bằng `imageio-ffmpeg` trước khi công bố hoàn tất. Kiểm thử kiểm tra codec tác vụ là `avc1` hoặc `h264-transcoded`, đọc FOURCC thực tế của video đầu ra và giải mã được video/ảnh dưới đường dẫn tiếng Việt. Xác nhận container/codec này không thay thế bước phát thử trong trình duyệt do root thực hiện riêng.

Môi trường kiểm thử: Windows; Python 3.12.14 trong `.venv`; OpenCV 4.14.0, FastAPI 0.163.1, HTTPX 0.28.1; `imageio-ffmpeg` 0.8.1 dùng cho xuất H264. Lệnh trên có cảnh báo deprecation của Starlette TestClient/HTTPX và log không tìm được OpenH264 tích hợp OpenCV. Pipeline đã dùng bộ mã hóa H264 dự phòng thành công và đóng/đọc được tệp; API trả được minh chứng nhưng kiểm thử này chưa xác nhận phát video trong trình duyệt.

## Lỗi đã phát hiện

| Mã | Mức độ | Mô tả | Phạm vi PI | Trạng thái |
|---|---|---|---|---|
| QA-001 | P2 | `sqlite3.Connection` làm context manager chỉ commit/rollback, không đóng kết nối; rò rỉ tài nguyên và khóa tệp trên Windows | 4.1, 4.2 | Đã sửa, kiểm thử hồi quy đạt |
| QA-002 | P2 | Gọi demo lần hai tạo lại tệp nguồn dùng chung trước khi kiểm tra tác vụ đang chạy; có thể ghi đè video của tác vụ đầu | 4.1, 4.2 | Đã sửa kiểm tra bận và thư mục riêng; hồi quy đạt |
| QA-003 | P2 | Bộ đệm minh chứng hai giây giữ nguyên độ phân giải/FPS; trường hợp được phép 4K/240 FPS có thể chiếm khoảng 12 GB RAM | 4.2 | Đã giới hạn 96 MiB và ghi thời lượng thực; đã đọc mã, chưa stress-test 4K |
| QA-004 | P2 | Kiểm tra manifest độc lập chưa chứng minh đường dẫn ảnh/tập của YOLO data.yaml khớp với manifest | 1.2, 2.2 | Đã ràng buộc YAML khi train; kiểm thử khớp đúng, đảo train/test và ảnh ngoài manifest đạt |
| QA-005 | P1 | Root phát hiện từ browser smoke: OpenCV `imwrite` không ghi được preview/minh chứng dưới đường dẫn tiếng Việt trên Windows | 4.1, 4.2 | Đã dùng imencode + ghi bytes; hồi quy runtime/ảnh Unicode đạt |
| QA-006 | P1 | Root phát hiện từ browser smoke: tệp `mp4v` không phát được trong trình duyệt đang dùng | 4.1, 4.2 | Đã chuyển fallback sang H264; hồi quy codec/giải mã đạt, root phát thử trình duyệt riêng |

## Smoke test suy luận pretrained

Đã đọc kết quả do root lưu tại `runtime/inference-smoke/result.json`: `passed: true`, YOLOv8n pretrained suy luận CPU trên ảnh ví dụ chính thức `bus.jpg` lặp thành video tám khung hình và pipeline hoàn tất. Đây là kiểm tra cài đặt/suy luận/đọc ghi tệp; ảnh lặp không phải video giao thông thực và không kiểm chứng phát hiện vi phạm. Trọng số không phải mô hình do sinh viên huấn luyện; trường `quality_metrics` là `null`. Không sử dụng thời gian/FPS của smoke test này như benchmark đồ án.

## Phần chưa được kiểm chứng

- Chưa huấn luyện/tinh chỉnh hai mô hình. Đã có pilot YOLO pretrained trên FETV và Hà Nội; xem ghi nhận thực tế bên dưới, chưa có chất lượng trên test độc lập.
- Chưa có bộ kiểm thử thực có nhãn tách theo video nguồn; chưa đo mAP, Precision/Recall/F1 thực tế.
- Chưa có thử nghiệm video thực tổng thời lượng tối thiểu 10 phút hoặc bảng so sánh mô hình.
- Kiểm thử tự động API không thay thế kiểm tra tương tác trình duyệt, thao tác cấu hình vùng và phát video trên máy người dùng.
- Timestamp hiện tính bằng chỉ số khung hình/FPS: cần video FPS cố định (CFR) hoặc chuyển đổi và lưu lại nguồn/quy trình. Pipeline đã kiểm tra sai lệch với timestamp decoder khi decoder cung cấp giá trị dương; ca nhảy thời điểm bị từ chối đã đạt. Đây chưa phải hỗ trợ chính xác cho video VFR hoặc bảo đảm phát hiện mọi VFR khi decoder không cung cấp timestamp.
- Kiểm tra manifest chưa kiểm tra nhãn khung bao sai, ảnh gần trùng, quyền sử dụng thực tế hay chất lượng video. Các nguồn/giấy phép là thông tin khai báo cần người phụ trách xác minh.

## Kiểm tra trình duyệt cuối cùng
Agent tích hợp đã chạy demo qua giao diện local, thấy đủ hai loại sự kiện và mở được minh chứng. Video H264 được trình duyệt giải mã với readyState=4, videoWidth=640, duration=8, currentTime=8 và error=null sau khi phát. Ảnh giao diện: traffic-lab-preview.png. Đây là video tổng hợp, không chứng minh chất lượng mô hình trên video giao thông thực.


## Cập nhật tích hợp ngày 17/11/2026

Coordinator áp dụng vai trò QA, bổ sung kiểm tra hồi quy; đây không phải lần kiểm toán độc lập bởi một agent mới. Lệnh quy định `.venv\Scripts\python.exe -m unittest discover -s tests -v` đạt **124/124 trong 9,139 giây**; log `work/logs/tests-latest.log`. 123 ca cũng đã đạt trước khi bổ sung xuất JSON dự đoán. Kiểm tra JSON bảo toàn cả dự đoán bị bác bỏ, không xuất kết quả tác vụ chưa hoàn tất.

### Chạy video thật, chưa phải benchmark

- Hà Nội: `runtime/jobs/5cd65b2713ae4a3e84db64315f2ea6e9/pilot-report.json`, YOLOv8n pretrained CPU, clip chuẩn hóa 1280×720, 10 FPS, 170 frame/17 giây. Hoàn tất 170 frame, 2.791 quan sát track, 170 frame có xe, 30,143 giây toàn chuỗi, 5,64 FPS xử lý trên máy hiện tại. Không suy ra độ chính xác từ số quan sát này. Chế độ detection_only không cấu hình hướng/đèn và không phát cảnh báo vi phạm. Nguồn trùng lô train, không dùng test.
- FETV: YOLOv8n và YOLOv8s pretrained đã chạy trên pilot ngắn; cả hai không sinh sự kiện với cấu hình đang dùng. Đây là giới hạn hiện tại, không phải minh chứng phát hiện thành công tình huống tác giả mô tả. Không có GT độc lập nên chưa công bố TP/FP/FN hay F1.
- Trình duyệt đã phát video kết quả Hà Nội đến hết: duration=17, currentTime=17, readyState=4, videoWidth=1280, error=null. Minh chứng `docs/vntraffic-real-inference.png`. Không dùng ảnh mô phỏng làm bằng chứng suy luận thật.
- Trang `/annotate.html` nạp được nguồn Hà Nội và hiển thị đúng 17 giây; đã kiểm tra chặn xuất nhãn chuẩn khi thiếu tên người gán/xác nhận xem hết. Chưa có nhãn thật nào được gán/xuất trong lượt kiểm tra giao diện này.

### Giới hạn bổ sung

Nhập ZIP Roboflow cần người phụ trách xác nhận version không thay đổi hình học; script không tự chứng minh được lời xác nhận. Rà soát nhãn trực quan vẫn bắt buộc. Trang nhãn sự kiện giữ bản nháp trong phiên trình duyệt, cần tải tệp trước khi đóng; chưa hỗ trợ nhập lại bản nháp. Chưa có bộ video test thật đủ hai loại sự kiện và tổng thời lượng yêu cầu, chưa có thí nghiệm fine-tune hoặc mAP/F1 thật.

Kiểm tra cuối sau thay đổi xác minh ID lớp/đường dẫn dọn tệp tạm: 124/124 đạt trong 9,139 giây. `node --check` đạt cho app.js và annotate.js.

## Triển khai sàng lọc dữ liệu ngày 18/11/2026

Áp dụng vai trò phát triển và QA trong cùng chat, không phải kiểm toán độc lập bởi subagent.

- Lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **149 ca đạt trong 23,879 giây**. Bộ hiện có gồm các ca đánh giá detector/chuyển polygon bổ sung so với mốc 124 trước đây; đợt này thêm một ca tích hợp `test_video_screening.py`.
- Ca mới dùng video tổng hợp trong thư mục tạm, kiểm tra giải mã, đường dẫn tiếng Việt, ảnh ghép đọc được, không tự phê duyệt sự kiện, chặn ghi đè kết quả và phát hiện hash nguồn bị thay đổi. Không dùng fixture để đo chất lượng AI.
- Lệnh `scripts/screen_videos.py --inventory output/archive/Tuan1_DuLieu/Danh_muc_video.csv --output output/archive/Video_Audit_All_20261118` qua Python trong `.venv`: **205 video khớp hash, giải mã đủ số khung khai báo; không ghi nhận lỗi kỹ thuật**. Trước đó đã tạo gói 11 mẫu đại diện với `--representatives`.
- Đã xem 11 ảnh ghép trong gói mẫu, ghi nhận ở `VIDEO_SCREENING_WORKFLOW.md`; chưa xem hết diễn biến 205 video hoặc duyệt nhãn sự kiện. CSV review còn trống, `ready_for_training=false`.
- Full decode không chứng minh CFR, quyền media hoặc tính độc lập nguồn. Chẩn đoán khung gần tĩnh không tự phân biệt xe đứng chờ với feed snapshot. Chưa thay logic tín hiệu/quỹ đạo hoặc huấn luyện mô hình.
- Vẫn có cảnh báo Starlette/HTTPX và encoder OpenH264 như các lần trước; các kiểm thử fallback H264 đạt. Không phát thử trình duyệt mới trong đợt dữ liệu này.

### Rà soát video sinh viên bổ sung

- Đã chạy `.venv/Scripts/python.exe work/review_uploaded_videos.py` trên 5 MP4 mới. Ba tệp khớp số khung khai báo; bản ghi `2026-11-18 20-02-02.mp4` lệch 1 frame, `sysvideo` lệch 3 frame. Không diễn giải `technical_failures=0` thành mọi tệp đạt điều kiện: hai tệp vẫn mang trạng thái `needs_review`.
- Đã xem năm ảnh ghép, chưa xác minh đầy đủ sự kiện hoặc quyền media. Kết luận sơ bộ và tệp minh chứng: `UPLOADED_VIDEO_REVIEW_20261118.md`.
- Lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **149/149 đạt trong 14,389 giây**. Cảnh báo encoder/deprecation như trước, fallback đạt. Không có phép đo chất lượng mô hình mới.

### Chuẩn bị clip rà soát và cập nhật chiến lược dữ liệu

- `scripts/prepare_review_clip.py` tạo clip riêng, lưu hash nguồn/đích và khoảng frame; giữ bản gốc, từ chối ghi đè thư mục, kiểm tra giải mã đầu ra và nguồn không thay đổi. Chuẩn hóa thời gian theo FPS bản ghi, không nhận đây là thời gian camera.
- `tests/test_review_clip.py` dùng video tổng hợp trong thư mục tạm, kiểm tra đúng khoảng frame/nội dung/offset, đường dẫn Unicode, ngăn ghi đè và từ chối khoảng sai/NaN/vượt nguồn.
- Lệnh quy định `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **150/150 đạt trong 17,323 giây**. Cảnh báo OpenH264/Starlette như trước; fallback đạt.
- Clip thật 15–45 giây của bản quay YouTube đã giải mã 900 frame; đã xem ảnh mẫu mỗi giây/crop đèn, chưa có GT hoặc phép đo detector. Tỷ lệ cặp ảnh gần tĩnh trong ROI đường là 58,62%, chuỗi dài nhất 0,3 giây danh nghĩa; không suy thành FPS nguồn hoặc quyết định nhận dữ liệu.
- Theo yêu cầu mới, dữ liệu công khai và nhãn tác giả làm phần chính; Việt Nam/tự gán chỉ bổ sung thực hành. Các chỉ tiêu nguồn/split/sự kiện trong H02 vẫn cần đạt bằng dữ liệu thực, không tự nới lỏng.

### Nhập nhãn COCO công khai

- Lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **155/155 đạt trong 36,813 giây**. Thêm 5 ca ở `test_public_coco.py`: ánh xạ lớp đúng, giữ bytes ảnh/provenance, rò rỉ camera/hash, từ chối bbox sai/NaN/out-of-bounds, sentinel rỗng phải đúng mẫu và có opt-in, không xuất gói dở khi tiền kiểm lỗi. Fixture tạm, không phải dữ liệu thực để đo mô hình.
- Tải thực 22 ảnh mẫu và JSON nhãn AAU; lần tải đầu bị ngắt khi vẽ bbox sentinel, đã sửa phần vẽ để ghi số sentinel và tạo gói v2 mới. Thư mục đầu dở không tính vào kết quả.
- JSON RGB có 2.198 ảnh, 13.297 bản ghi; 1.503 sentinel instance rỗng. Số motorbike 41 bản ghi gồm 23 sentinel, chỉ 18 bbox kích thước dương trước rà soát trực quan. Không dùng tổng khai báo để khẳng định chất lượng hoặc quy mô tập được nhận.
- Chuyển 9 ảnh ban ngày mẫu theo 4 nhóm camera đề xuất, 47 bbox mục tiêu. Hai lệnh kiểm tra manifest–YAML và labels đạt với `python -X utf8`; lệnh manifest chạy console cp1258 ban đầu lỗi in Unicode, không phải lỗi dữ liệu. Gói còn thiếu motorcycle trong train/val, `ready_for_training=false`.
- FishEye8K Bike gộp xe đạp/xe máy theo bài báo gốc; không ánh xạ trực tiếp. AAU chỉ bổ trợ, chưa đủ bộ chính. Chưa có fine-tune hoặc mAP/F1 thực. Cảnh báo OpenH264/Starlette như trước; fallback trong kiểm thử đạt.

## Review và audit nhãn tracking ngày 19/11/2026

- Một subagent general đã review tĩnh độc lập theo QA/tutor; coordinator kiểm tra nhãn và chạy lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **158/158 đạt trong 33,033 giây**.
- Thêm 3 ca tạm cô lập trong `tests/test_vntraffic_audit.py`: tracking khớp không tự trở thành nhãn train hai lớp; phát hiện lệch bản ghi/trùng/hình học/frame; phát hiện danh sách lệch và NaN.
- Audit dữ liệu thật lưu tại `output/VnTraffic_Label_Audit_20261119.json`: 205 track JSON, 501 chỉ số frame, 16.036 bbox ở mỗi export; 8.770 bản ghi mỗi phía không khớp chính xác frame/ID/bbox. JSON không có trường lớp, TXT cột 8 đều -1; chưa đủ cơ sở nhập nhãn detector hai lớp. Không sửa nguồn hoặc suy lớp từ kích thước bbox.
- Ba rủi ro tĩnh cần tái hiện (mất quan sát trong quy tắc ngược chiều, ngưỡng frame kết thúc sớm, resume training) ghi ở [PROJECT_REVIEW_20261119.md](history/PROJECT_REVIEW_20261119.md); chưa nhận là lỗi đã tái hiện/đã sửa.
- Cảnh báo encoder và HTTPX còn xuất hiện, các test fallback đạt; không chạy browser smoke hoặc đo chất lượng mô hình mới.

## Tích hợp agent engine, training, data — 19/11/2026

- Coordinator chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **192/192 đạt trong 39,525 giây**. Tăng 34 ca so với 158: 6 engine, 21 training/resume, 7 acquisition. Dữ liệu test tạm/mock không được dùng làm số đo mô hình.
- Lỗi ngược chiều được tái hiện: tại t=0 thấy xe, t=0,3 thiếu quan sát, t=0,6 thấy lại; trước sửa vẫn có thể tính cả khoảng đó thành chuyển động liên tục. Nay mất quan sát reset thời gian/độ dịch chuyển ngược chiều; giữ chống lặp và quy tắc đỏ. Nếu caller không gửi update trong khoảng thiếu, engine vẫn không nhận ra khoảng thiếu ngắn chỉ từ hai timestamp.
- Training hash toàn bộ ảnh/nhãn và ràng buộc YAML/manifest, snapshot loại download hook; checkpoint có sidecar và binding. Hồ sơ mỗi invocation riêng, kế hoạch hai mô hình có completion receipts. QA độc lập đối chiếu source Ultralytics 8.4.215, phát hiện lỗi resume xong n bỏ dở s, agent đã sửa và QA review lại xác nhận luồng có phục hồi mô hình còn thiếu. Test không chạy GPU; checkpoint cũ thiếu provenance bị từ chối. Cần giữ nguyên đường dẫn/artifact; không chạy đồng thời nhiều invocation cùng output.
- Acquisition TrafficCAM dùng HTTP Range, cap tổng response body 50 MB; thực khoảng 3,14 MB kể cả probe. Có tests cap/range/HTML/ZIP member, chưa chứng minh mọi server hoặc archive được hỗ trợ. Coordinator đã xem overlay mẫu thật; không dùng ảnh này làm GT sự kiện hay bằng chứng đủ bộ chính.
- Đính chính diễn giải audit VnTraffic: 205 là số entry JSON, chỉ 85 có quan sát; 120 rỗng. Chạy lại `work/data-source-review-vntraffic-20261119.py` xác nhận frame+bbox khớp 16.036/16.036, ID TXT là thứ hạng các ID JSON không rỗng. Khác biệt ID không phải lỗi tọa độ/thời điểm. Vẫn không có lớp xe xác định.
- Rủi ro ngưỡng 95% frame trong pipeline chưa sửa. Cảnh báo HTTPX/OpenH264 vẫn xuất hiện, fallback đạt; chưa browser smoke mới, chưa thử 10 phút hoặc có mAP/F1 mới.

## Sửa kết thúc video và ngữ cảnh xuất kết quả — 19/11/2026

- **Tái hiện trước sửa:** khai báo 40 frame, decoder dừng sau 39 vẫn `completed`, `progress=1`. Metadata 41/đọc 40 và khai báo 39/đọc 40 cũng được nhận. Bộ targeted trước sửa: 22 test, 6 failure và 2 error tính cả subtest/kiểm tra field mới; không phải 8 lỗi sản phẩm độc lập.
- **Sau sửa:** bỏ ngưỡng 95%, yêu cầu khai báo số khung hữu hạn/dương/nguyên, ghi `decode_audit` và `processed_frames` cuối trước khi kiểm tra số khung. Bất kỳ chênh lệch đều thất bại với thông báo cần xác minh nguồn/metadata; không công bố output hoàn tất. Audit có số khung khai báo/giải mã, delta, thời lượng frame_count/FPS và timestamp khung cuối. Kiểm tra không phân biệt chắc chắn EOF do lỗi với metadata lệch; không mặc định chênh 1 frame là tệp hỏng.
- Agent QA review tĩnh độc lập xác nhận hướng sửa/đường dọn tài nguyên, đồng thời phát hiện CSV còn xuất dự đoán tác vụ lỗi thiếu ngữ cảnh. Đã thêm cột job_status/decode_count_status/reported_frames/processed_frames lấy từ job, không tin trường context trong event. CSV vẫn giữ dự đoán dở để chẩn đoán; JSON đánh giá tiếp tục trả 409 cho tác vụ chưa hoàn tất.
- Thêm 2 test pipeline (có subtest cho decoder dừng sớm, metadata lệch hai chiều, số khung không hợp lệ) và 1 test API cho CSV lọc/all-jobs, trạng thái nguồn đáng tin cậy, chặn JSON tác vụ lỗi. Test minh chứng hiện có kiểm tra audit matched của video tổng hợp đủ 80 frame.
- Lệnh `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **195/195 đạt trong 48,218 giây**. Dữ liệu tạm/tổng hợp, không có chỉ số AI hoặc benchmark video thật mới. Cảnh báo HTTPX/OpenH264 vẫn xuất hiện, fallback đạt. Giới hạn mới: tệp thiếu metadata số khung hoặc lệch dù 1 frame cần kiểm tra/chuẩn hóa có provenance; không bỏ qua để đủ thời lượng test.

### Kết quả xác minh dữ liệu song song

Agent dữ liệu đọc thêm nguồn/historical files tác giả TrafficCAM, chưa tìm được license ảnh/nhãn, class guide LMV hoặc mapping camera/phiên. Quyết định vẫn candidate; không có dữ liệu train được nhận thêm trong lượt này. [TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md](history/TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md) chứa URL kiểm tra, lỗi truy cập được ghi rõ và thư hỏi tác giả soạn sẵn nhưng chưa gửi. Không nhận giấy phép bài arXiv thay cho dataset.

## Acquisition nhiều video, LabelMe converter và QA thực

- Coordinator chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **207/207 đạt trong 20,519 giây**. Tăng 12 ca so với 195: thêm 5 acquisition (nay 12) và 7 importer. Output acquisition 2 mẫu/1 mẫu/0 mẫu trong log unittest là fixture tạm, không phải số tải thật. Không dùng thời gian test làm benchmark sản phẩm.
- Mở rộng acquisition lưu được kết quả partial, hash, bytes/response và ảnh ghép. Lượt thật chọn 78 thư mục, lấy đủ 6 cặp rồi lỗi mạng; 72 thất bại do kết nối. Body mới 6.221.274 byte, không cộng bộ đếm probe lịch sử; xác minh lại hash 13 file manifest đạt. Xem `data/raw/trafficcam-multivideo-review-v1/acquisition.json`.
- Agent QA độc lập mở sáu ảnh overlay và crop so external/embedded: cùng đường ban ngày; chưa thấy lệch vị trí, nhưng bytes/pixel không giống nhau. Kiểm tra nghiêm 295 polygon, 294 hợp lệ; LMV shape 30 của `BLR_1651660159.3116336` tự giao. Loại cả frame, không tự sửa hoặc bỏ riêng nhãn để làm ảnh âm tính.
- Gói `data/staging/trafficcam-six-review-v1/`: 5 ảnh train, 203 bbox (109 car/94 motorcycle), 1 nhóm nguồn, 50 nhãn lớp khác giữ trong JSON gốc. Nhãn YOLO đạt kiểm tra; bytes JPG/JSON giữ nguyên. Manifest–YAML từ chối đúng `Tập val trống`/`Tập test trống`; không bỏ qua cổng dữ liệu để train.
- Importer có opt-in mapping, xác nhận rà soát, kiểm tra polygon/hình học/đường dẫn, chặn rò rỉ video/source_group/hash và xuất atomically. Tests dùng fixture độc lập, không tự chứng minh class semantics hoặc chất lượng toàn TrafficCAM. LMV→car chỉ provisional cho lựa chọn đã rà soát; người rà soát lượt này là agent, không gọi là nhãn sinh viên hoặc GT người gán độc lập.
- Theo yêu cầu mới, không gửi/chờ thư tác giả. Terms chưa rõ giữ `unknown`, tiếp tục nội bộ trên mẫu được rà soát; không ghi là giấy phép đã được xác nhận. Cảnh nhỏ/che khuất, rider-inclusive boxes và một mảnh xe ở mép ảnh chưa có nhãn vẫn là hạn chế staging. Chưa train, chưa GT vi phạm hoặc mAP/F1 thực; cảnh báo HTTPX/OpenH264 còn xuất hiện, fallback test đạt.

## Mẫu đa cảnh và diagnostic training thật

- Agent acquisition bổ sung lựa chọn trải thư mục/round-robin prefix, `--max-videos`, `--exclude-acquisition`, timeout và dừng hai lỗi mạng liên tiếp. Thêm 4 ca (211 tổng): kế hoạch cache khi mất mạng, loại đã tải/chọn trải cảnh, retry ID lỗi, dừng đúng số lỗi. Tải thật đủ 15 cặp mới, 13.933.236 body byte; hash readback đạt. Không coi prefix là nhóm camera.
- Agent QA rà soát 15 ảnh riêng, strict audit toàn bộ 426 polygon và crop external/embedded. Loại 8 frame (2 tự giao, 1 có 50 cặp polygon trùng, 5 coverage chưa phù hợp). Chọn 7 ảnh/84 bbox tại `data/staging/trafficcam-diverse-review-v1/`: 3 train (34 car/21 motorcycle), 2 val (6/9), 2 diagnostic test (3/11). 4 nhóm cảnh chia rời, không chấm diagnostic test. Xem hồ sơ diverse review để biết từng quyết định.
- Coordinator chạy thật `scripts/train_colab.py` từ workdir `models` để dùng pretrained local, epochs=1/batch=2/device=cpu/imgsz=640/seed=42; cả n/s completed, chưa tích hợp trọng số diagnostic vào ứng dụng. Kết quả và configs dưới `output/archive/TrafficCAM_Diagnostic_20261119/`, không nhận là training chính thức quy mô H02.
- Agent QA độc lập đọc thực 6 checkpoint, đúng car/motorcycle, kiểm tra 28 hash mục tiêu khớp. Best/last sau finalize khác sidecar trước finalize; completion receipts là bằng chứng bytes cuối, không nhận best/last đã strip là checkpoint resumable. epoch0 còn optimizer và sidecar khớp; chưa thực nghiệm resume trên GPU/phiên ngắt thật.
- Chạy lại `scripts/evaluate_detectors.py --split val --device cpu --batch 2` với hai best.pt, dữ liệu và manifest chung: completed. Report `output/archive/TrafficCAM_Diagnostic_Validation_20261119/20261119T053005Z-b17be9f0/comparison.json`. mAP50 n=0,4197441823, s=0,2285392710 trên 2 ảnh/15 bbox; chỉ diagnostic validation, không là benchmark H02 hoặc kết luận chọn n. Chưa có event F1/FPS toàn chuỗi. Warning `half` deprecated không làm hỏng validation.
- Full suite coordinator `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **211/211 đạt trong 21,619 giây**. Cảnh báo HTTPX/OpenH264 cũ, fallback đạt. Chưa browser smoke hoặc 10 phút video mới. Không cần lặp lại suite chỉ do cập nhật tài liệu.

## Bộ mở rộng 300 raw / 137 selected

- Agent acquisition phục hồi lượt bị ngắt: 252 cặp cũ + 48 cặp còn thiếu, tổng 300 cặp/30 thư mục/300 JPG unique. Hash 601 file giữ lại khớp; body tích lũy 251.194.941 byte. Có 15 ảnh raw trùng mẫu trước, không tính thành ảnh mới lần nữa. Tệp raw ở `data/raw/trafficcam-expanded-300-v1/`.
- Thêm 6 test acquisition (nay 22), gồm spacing toàn thư mục, opt-in budget lớn, backoff/transport và phục hồi giữ accounting/hash, từ chối dữ liệu hỏng trước mạng. Coordinator full suite: `.venv/Scripts/python.exe -m unittest discover -s tests -v` **217/217 đạt trong 19,512 giây**. Log fixture tải trong unittest không phải lượt mạng thật.
- QA agent xem 300 overlay thumbnails và đại diện cảnh, strict validate 6.825 polygon; 90 shape sai ở 58 frame. Loại cả frame hình học sai/nhãn trùng; thêm 101 frame coverage/taxonomy chưa phù hợp sau loại kỹ thuật. 137 ảnh được chọn, 2.273 bbox, 17 thư mục, 5 nhóm cảnh, split 90/32/15. 129 ảnh selected mới so các gói staging trước; không cộng gộp package trùng.
- Cả validator nhãn và manifest/YAML đạt, byte-preservation đạt. Rà soát theo lô bởi agent, không phải human per-object sign-off; tiny/occluded/rider-inclusive labels và provisional LMV mapping còn giới hạn. Diagnostic test chưa khóa thành final H02 test. Chưa train bộ mở rộng; không dùng kết quả epoch1 gói 7 ảnh làm số đo bộ137.
- Coordinator đính chính mục tiêu bị agent ghi quá mức: đề cương ≥2.000 ảnh từ ≥20 video, không yêu cầu20 visual scenes. Report/helper đã đổi sang thống kê directory/scene riêng và ghi chưa xác minh số original video độc lập; không tự nâng yêu cầu phạm vi. Chi tiết [TRAFFICCAM_EXPANDED_REVIEW_20261119.md](history/TRAFFICCAM_EXPANDED_REVIEW_20261119.md).

## Full acquisition và bộ1.277ảnh có bbox

- Agent tải đủ ZIP Fully_annotate2.020.305.572byte, network body2.020.305.573byte kể probe, giữ archive/source identity.2.340cặp,78thư mục,2.338uniqueJPG;2.032unique mới so306unique trước. CRC toàn bộ member và giải mã/hash/schema/dimensions đạt. Có3test mới full acquisition budget/range/identity/resume, không giả lập số tải thật.
- QA đọc đủ78sheets và đại diện8cảnh, audit4.680hash đầu vào/65.791shape.881shape strict-invalid nhưng715có extent hữu hạn/in-bounds/diện tích dương. Opt-in `--bbox-extent-only` giữ segmentation lỗi dưới dạng lỗi gốc, ghi minmaxbbox và nguồn index; default strict không đổi, không clip/sửa tọa độ. `--deduplicate-exact-shapes` chỉ gộp shape record giống hoàn toàn, lưu mọi index; không gộp theo IoU/bbox hay class đơn thuần. Thêm6test cho extent/dedup/provenance/bounds/giữoverlap, importer13test.
- Gói cuối `data/staging/trafficcam-full-review-v1/`:1.277ảnh/31.963bbox, split1.086/116/75.1.063frame loại theo lý do chính:8imagePath mismatch,136extentfail,919coverage/taxonomyhold.153duplicate records loại trong gói,127làtarget.176bbox emitted từ strict-invalidpolygon nhưng extent-valid, tọa độ không sửa. Lưu sidecar transformations và authorJSONbytes.
- Các classalias Motor Bike/Moterbike/Bike chưa được xác minh: giữ cả frame ngoài lựa chọn thay vì âm thầm bỏ xe mục tiêu. Bản giao1.277ảnh thay bản trung gian1.306; tài liệu/manifest cuối nhất quán.49publisherdirs không là49originalvideos đã kiểm chứng; không tự nâng đòi hỏi thành20cảnh. Agent batchreview, khônghuman-signoff hay eventGT.
- Actual manifest/labels CLI, bytepreservation, bboxrecomputation và source split đều đạt. Coordinator chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **226/226đạt trong25,337giây**. Không train/eval bộmới, không phát sinh mAP/F1mới; warningsHTTPX/OpenH264 cũ, fallbackđạt. Báo cáo [TRAFFICCAM_FULL_REVIEW_20261119.md](history/TRAFFICCAM_FULL_REVIEW_20261119.md).

## First-frame và gói ghép 2.257 ảnh

- Tải range-only cặp frame0 có JSON từ ba partition: 336 + 560 + 1.128 = **2.024 cặp**, không tải toàn bộ archive hơn 31 GB hoặc đếm frame2…58 chưa nhãn. CRC/member size/hash và ảnh/JSON dimensions đạt; 1.600.541.540 body byte gồm listing/recovery, không có cặp pending. Có 2.020 unique hash, 27 hash trong số đó đã có ở full raw, nên 1.993 unique mới so full raw.
- Thêm 5 test first-frame về chỉ chọn cặp có nhãn, tên member trùng, CRC/range, central directory lớn được chia request và accounting budget khi phục hồi. Coordinator full suite `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **231/231 đạt trong 23,678 giây**. Cảnh báo HTTPX/OpenH264 cũ, fallback đạt, chưa browser smoke mới.
- QA agent mở 57 overlay sheets phủ 2.024 ảnh, xem native representatives/các cặp có sai khác lớn. Kiểm tra 4.048 hash file và 34.080 shape. Chọn 980 ảnh; loại 1.044 theo lý do chính gồm 46 extent lỗi, 115 đêm/chưa rõ, 6 mismatch sau các gate trước, 217 nhãn possible-target chưa ánh xạ, 640 coverage/taxonomy, 20 ảnh trùng đã chọn. Tổng mismatch external/embedded thực là 7, một ảnh còn thuộc gate đêm. Không thay JPG bằng ảnh nhúng hoặc tự sửa nhãn.
- Ghép giữ nguyên 1.277 selections cũ thành **2.257 ảnh / 43.807 bbox**, mọi hash ảnh selected duy nhất. Cả validator, byte-preservation, recompute toàn bộ bbox và split-group consistency đạt. Review theo lô bởi agent, không human per-object sign-off. Chưa train/eval bộ ghép.
- **Hạn chế split còn mở:** 2.045/137/75 tương ứng khoảng 90,6/6,1/3,3%, chưa theo mục tiêu 70/15/15 của H02. Structural-valid không phải final acceptance; cần chốt source/session split hoặc bổ sung nguồn đánh giá, không random ảnh trong cùng phiên. 1.029 publisher directory IDs không thay cho số original videos được xác minh. 75 ảnh UCF vẫn diagnostic, không locked final test; chưa GT vi phạm mới.
- Alias review độc lập xác nhận Motor Bike trong hai thư mục BLR có thể map có scope; Moterbike có record một điểm trên mặt đường và directory taxonomy hold; Bike chứa cả bicycle/motorcycle/auto nên không map hàng loạt. 28 ảnh recovery là tiềm năng, **không cộng vào 2.257 ảnh**. Báo cáo [TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md](history/TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md) và [TRAFFICCAM_ALIAS_REVIEW_20261119.md](history/TRAFFICCAM_ALIAS_REVIEW_20261119.md).

## Đóng gói portable Colab, split và ứng viên sự kiện

- `scripts/package_training.py` tạo ZIP portable;8test mới cho import sau đổi chỗ, hash/ảnh không giải mã, nhãn thiếu/hình học, path traversal/absolute path, source_group leakage, ZIP tamper/extra member và overwrite. Coordinator chạy full suite: `.venv/Scripts/python.exe -m unittest discover -s tests -v` **239/239đạt trong24,111giây**. Cảnh báo HTTPX/OpenH264 vẫn có, fallbackđạt.
- ZIP thực `output/archive/TrafficCAM_Colab_Pilot_20261119/trafficcam-colab-pilot.zip` có4.560file,973.793.922byte. SHA-256 `d7f41c1d62a309b848fbeaa793f2124a32eb1e3d2da902b4f30f012dad97fde2`.2.257ảnh decoded/hashmatch, nhãn/audit/group splitđạt; ZIP CRC/từngmemberhash/manifestreadbackđạt. Chỉ bao gồm nội dung phục vụtraining/evidence, khôngweights/secrets/rawZIP/runtime. Env là hostmetadata, không giả làColabGPU. ZIP chưa được chạyColab thật.
- Splitagent kiểm kê1.029directories, đọcclock và15similaritypairs; full/first cùngtraffic/time hoặc cáchvàigiây. Không phục hồi đủoriginalsessionIDs.729whole-groupassignments,540nonempty, gần nhất79,00/10,72/10,28%; khôngcách nào trong±5điểm phầntrăm của70/15/15. Không tựđổiảnh/splitđể đạt tỷlệ; diagnostic90,6/6,1/3,3giữđểtruyvết, officialtargetcònmở.
- Eventagent decode15.910frame/5file, xem25sheets và crop. TE03có draftROI/line cùnglampthật; TE04compilation có overlapTE03, không đếm nguồnđộc lập. QT01offset+15giây sangbảnquay, chưaYouTube/cameratime.4windowsreview/0eventGTverified; chưađủwrongwaycandidate. Draftconfig review-only khôngexecutable; coordinatorxemTE03evidence xácnhận phải tiếp tụcđối chiếu line–signal association, khôngchấmpointGT.
- Khôngtrain/eval2.257ảnh ởlượt này; khôngmAP/F1mới. Hướngdẫnpilot3epoch/2models tại [COLAB_PILOT_20261119.md](history/COLAB_PILOT_20261119.md), bằngchứngsplit vàevents trongcácbáocáotươngứng.

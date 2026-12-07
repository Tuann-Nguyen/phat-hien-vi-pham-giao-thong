## Cập nhật ưu tiên 01/12/2026 (Hoàn tất kỹ thuật trước khi diễn luyện bảo vệ)

- **Tỷ lệ hoàn thành theo trọng số Đề cương (`H02.DTC235200800`, 10 PI = 100%):** **93,0%** (CLO 1: `33,25/35%`, CLO 2: `39,00/40%`, CLO 3: `11,25/15%`, CLO 4: `9,50/10%`). Xem bảng tính từng PI tại [PROGRESS_SUMMARY.md](PROGRESS_SUMMARY.md). **Cổng nghiệm thu sự kiện độc lập: CHỜ NGƯỜI DÙNG KÝ PHÂN XỬ NHÃN.**
- **Đã hoàn thiện thêm trước giai đoạn diễn luyện 01/12:**
  - **Đóng lỗ hổng cổng phân xử sidecar (PI 1.4):** nâng cấp `scripts/validate_event_test_manifest.py` đọc sidecar `*adjudication*.json` (`effective_event_ground_truth`, `adjudicated_clean`, `disputed_videos`, cờ `--strict-adjudication`) và `scripts/evaluate_events.py` (`--adjudication` gắn cờ `official_metrics_withdrawn`). Bộ kiểm thử tự động đạt **289/289 Python** + **5/5 JS**.
  - **Chuẩn bị & chạy mù bộ kiểm chứng nguồn sạch v2 ([manifest](../data/event-review-v2-20261201/manifest.json)):** gồm chu kỳ dài **60,0s / 1.800 khung `CC-BY-4.0` Canmore** (đủ pha xanh→vàng→đỏ→xanh), **Boynton Beach 720p** (cả `n-v2` và `s-v2` bắt đúng `1,2346s`), **Aurora 480p** (minh chứng giới hạn `S < 90` làm đèn `unknown` → `0` cảnh báo an toàn), và **Ninghai 720p** (`s` bắt `2,002s`, `n` bỏ sót). Sau khi chỉnh vạch Canmore ra mép ngã tư (`canmore-stopcurb-v2`), cả **`s-v2` và `n-v2` đạt `0 / 1.800` FP suốt 60 giây**. Kèm phân tích nguyên nhân kỹ thuật của `Kingsport` (`unknown` 1 khung tại `t=5,706s`) và `M25` (`step ≈ 0,0001` đổi dấu cosine).
  - **Đồng bộ báo cáo Word & gói source 01/12:** cập nhật [H02_Bao_cao_20261201.docx](../output/H02_Bao_cao_20261201.docx), xuất & kiểm tra giải nén độc lập `output/Source_Release_20261201/`, tạo [Cẩm nang Ôn tập & Diễn luyện 7 phút](DEFENSE_REHEARSAL_GUIDE.md), [Bảng kiểm Phân xử Nhanh](ADJUDICATION_CHECKLIST_20261201.md) và ảnh tổng hợp [event-v2-review-20261201.jpg](figures/event-v2-review-20261201.jpg).
- **Việc còn lại chỉ cần quyết định/ký xác nhận của con người để mở diễn luyện / chốt 100%:**
  1. **Phân xử bằng mắt:** xem và ký nhận các ca đã chuẩn bị sẵn trong [ADJUDICATION_CHECKLIST_20261201.md](ADJUDICATION_CHECKLIST_20261201.md), khóa manifest v2 bằng `--strict-adjudication`, rồi chạy `evaluate_events.py` chốt bảng `F1` chính thức.
  2. **Stage & commit Git sạch:** xác nhận ghi nhận các thay đổi 30/11–01/12 lên nhánh `main` (`vn-batch01` 30 ảnh giữ tùy chọn theo `AGENTS.md`).

Phần dưới là biên bản review/kế hoạch mốc 30/11 để truy vết.

# Rà soát toàn dự án — 30/11/2026

## Kết luận

Ứng dụng ngoại tuyến, dữ liệu huấn luyện, hai checkpoint n/s-v2, đánh giá detector và cặp demo thật đã có bằng chứng. **Đã hoàn thiện bản Word theo bằng chứng hiện có, chưa đủ căn cứ chốt toàn bộ đồ án/bảo vệ:** đánh giá sự kiện có ca tranh luận, bộ demo chưa phủ đủ số cảnh mong muốn và bàn giao đầy đủ chưa diễn tập. Mốc 0,80 trong đề cương là mục tiêu phấn đấu, không được đổi số đo để tuyên bố đạt.

Phạm vi rà soát: yêu cầu trong DOCX gốc (gồm bảng PI), package/app/API/engine/geometry/signals/store/pipeline, script train/package/evaluate, notebook và cấu hình, hồ sơ n/s/600s/demo, metadata test, bản Word 29/11, kiểm thử và cấu trúc Git/thư mục. Đây là rà soát trong một chat, không phải kết quả của các agent độc lập hoặc phép đánh giá video mới. UI chưa được thao tác trực tiếp bằng trình duyệt, không có Docker build mới.

## Việc chưa hoàn thành, theo mức ưu tiên

### 1. Đã xử lý — bản Word phản ánh bằng chứng hiện hành

Đã tạo [báo cáo 30/11, 37 trang](../output/H02_Bao_cao_20261130.docx), thay bản 29/11 trong chỉ mục hiện hành. Rút diễn giải chất lượng ngược chiều phụ thuộc OTA, ghi vấn đề ghép proxy sai xe Friant; bổ sung North Miami/M4 và ca n bỏ sót, 12 ca sai/khó, kết quả 287 test, cấu hình và hướng dẫn tái lập. Đếm lại nhãn: sửa số hộp train và AAU; tách detector, sự kiện, kiểm thử và thử vận hành. Không gọi 27 cảnh báo Idiap là FP khi chưa có GT độc lập.

Giữ cấu trúc ba chương; đề cương gốc nguyên byte so với Git HEAD. Đã cập nhật mục lục/danh mục bằng Word và xem toàn bộ 37 trang, sửa lại các trang thay đổi; 16 bảng và 10 hình đánh số bằng field. [Bản đối chiếu chất lượng 5 trang](../output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx) so sánh sáu tiêu chí với hai PDF sinh viên cung cấp, ghi trang nguồn và phân biệt số tác giả công bố với kết quả H02. H02 có ưu điểm về truy vết và công khai giới hạn; bằng chứng sự kiện độc lập còn yếu hơn mức Group 3 công bố, không xếp hạng độ chính xác giữa các bộ dữ liệu. Biên bản/hash ở [REPORT_REVIEW_20261130.json](REPORT_REVIEW_20261130.json). Bản 29/11 giữ nguyên để truy vết.

### 2. Cao — chất lượng sự kiện độc lập chưa chốt

`data/event-test/manifest.json` có `locked=true`, nhưng `ota-monon-wrong-way` bị tranh luận vì chưa loại trừ thao tác lùi. Sidecar `ota-monon-adjudication-20261129.json` đã lưu tranh luận; validator hiện chưa đọc sidecar, nên gate cấu trúc có thể hợp lệ trong khi ý nghĩa nhãn không còn được chấp nhận. `scripts/evaluate_events.py::read_reviewed_truth` chỉ đọc certainty trong review JSON, không tự phân xử sidecar. Không dùng điểm cũ làm kết quả xác nhận mới.

Việc cần làm: quyết định công khai cách phân xử nhãn, bổ sung điều kiện sử dụng kết quả theo trạng thái review/phiên bản và có bộ đánh giá sự kiện mới nếu cần. Chọn nguồn chưa dùng phát triển, có GT và khoảng bình thường được duyệt; khóa ngưỡng trước đo. Không ghi đè test cũ hoặc lấy hai demo đã cấu hình làm holdout mới.

### 3. Cao — chưa đạt quy mô demo người dùng muốn

Bộ tám clip có bốn cảnh đỏ ATS cùng một bản tổng hợp, hai ngược chiều ưu tiên M4/SO-TAD 50, một SO-TAD 131 rất ngắn và NJIT có overlay tác giả. Chỉ **North Miami/M4** đã chạy cả n/s trong lượt mới: s đúng cả hai xe; n bỏ sót North Miami. Sáu clip còn lại chưa có lượt H02 tương ứng trong bộ này. Chưa đủ 3–4 ca ngược chiều raw rõ và đủ ngữ cảnh. Quyền media một số bản tin/dataset mirror còn cần xác minh, không suy từ giấy phép annotation.

Việc cần làm: ưu tiên thêm SO-TAD 50 và các cảnh ATS còn lại, giữ nhãn/nguồn/cấu hình riêng; bổ sung đoạn bình thường và xe ở phần đường đối diện hợp lệ. Tiếp tục tìm ca ngược chiều sạch nếu hai dự phòng không đạt. Không tính nhiều góc cùng một vụ thành nhiều nguồn độc lập hoặc xóa lớp tác giả để gọi raw.

### 4. Trung bình — phân tích lỗi có nền tảng nhưng chưa chốt theo bản cuối

`QUALITY_REPORT.md` đã có **10 tình huống khó**, không thiếu hoàn toàn phần này. Tuy nhiên, nhiều tình huống là khảo sát nguồn cũ/chưa gán nhãn độc lập. Cần cập nhật trạng thái trên checkpoint cuối và đưa thêm lỗi thực tế: n mất chuỗi xe North Miami, dao động car/other_vehicle; trường hợp sai ID/ghép proxy ở Friant; phân biệt lùi với ngược chiều ở OTA. Không biến quan sát chưa đo thành TP/FP/FN.

Detector test Viaduct 232 ảnh: mAP50 n-v2 = 0,5558; s-v2 = 0,6126, s Recall = 0,5316. Mục tiêu 0,80 chưa đạt trên test này dù val s tốt hơn; kết luận phải nêu domain shift và giới hạn camera. Không tự mở đợt train mới chỉ để tăng điểm trên test đã xem.

### 5. Trung bình — bàn giao và diễn tập sử dụng chưa chốt

API/test có bằng chứng; chưa có lượt thao tác UI trọn quy trình bằng trình duyệt trên bản cuối hoặc Docker build mới trong lượt review này. Thử 600 giây đã có đủ 3.000 khung ở 5 FPS và 2,319 FPS xử lý, nhưng số cảnh báo của thử vận hành không phải độ đúng sự kiện. Không yêu cầu thời gian thực theo đề cương.

Hai ZIP bàn giao 25/11, 27/11 đã kiểm tra CRC/hash và chuyển vào archive sau khi giải quyết hạn chế đọc của sandbox; chúng vẫn là gói lịch sử. Đã bổ sung `scripts/package_source.py --verify`: gói source mới giải nén riêng chạy **287 test: 286 đạt, 1 skip do không kèm video holdout cục bộ**, có xác minh import từ đúng thư mục giải nén và đối chiếu hash từng member. Gói source không có video/trọng số, không thay thế bàn giao demo đầy đủ. Trước nộp cần diễn tập trên máy sạch, đưa checkpoint/media đúng quyền vào máy và bảo đảm báo cáo khớp phiên bản.

### 6. Thấp — lịch sử và mã tái lập trước đây quá phân tán

Đã xử lý trong lượt này: 51 tài liệu vào `docs/history/`, 73 thư mục cũ vào `output/archive/`, 58 log vào `work/logs/`; cập nhật 113 tệp văn bản trong lượt di chuyển. Đã đưa runner demo và installer vào `scripts/`, runner không import helper từ `work/`. Thêm chỉ mục tài liệu/lệnh và bản đồ di chuyển. Các file trong Git được chuyển vẫn còn đủ, không xóa thí nghiệm hoặc dữ liệu để giảm số lượng.

## Đối chiếu yêu cầu đề cương

- PI 1.1–1.3: có đặc tả, nguồn dữ liệu, kiến trúc và luật; còn vấn đề phạm vi quan sát/quyền media ở một số nguồn sự kiện.
- PI 1.4: có công cụ và quy ước đo; việc sử dụng nhãn đang tranh luận là điều kiện còn chặn kết luận.
- PI 2.1–2.2: đã chọn/tinh chỉnh hai mô hình và lưu hồ sơ; không còn là bước bắt buộc phải train lại.
- PI 3.1–3.2: đã có test detector/so sánh n-s/FPS; phần sự kiện và phân tích lỗi phiên bản cuối còn cần hoàn tất.
- PI 4.1: luồng ứng dụng và cặp demo đã có, cần diễn tập UI cuối.
- PI 4.2: đã vượt số lượng test phần mềm và có thử 600 giây; còn kiểm chứng gói bàn giao đầy đủ và hồ sơ báo cáo cuối.

## Kiểm chứng sau dọn

Lượt test đầu sau chuyển thư mục có 1 lỗi: fixture trong `test_audit_regressions.py` còn tạo tài liệu Colab ở đường dẫn cũ. Đã sửa fixture sang `docs/history/` phù hợp dependency thật của `package_training.py`, không bỏ assertion hoặc nới điều kiện đóng gói. Lượt chạy lại workspace **287/287 đạt trong 33,101 giây**; JS **5/5 đạt**, hai JS chính qua kiểm tra cú pháp. Gói source lần đầu thiếu `output/H02_Colab_801010_v2.ipynb` mà bài test parity cần; đã thêm đúng dependency vào gói và chạy lại thành công, không bỏ bài test. Biên nhận ở `output/Source_Release_20261130/receipt.json`; bản gói lỗi/log được giữ riêng để truy vết.

Kiểm tra lại dataset CSV ↔ YAML hợp lệ với `train=1933 / val=242 / test=232`, không lỗi cấu trúc/nhóm nguồn theo validator. Điều này không kiểm chứng đúng mọi nhãn hoặc loại trừ ảnh gần trùng. Manifest event-test vẫn hợp lệ về cấu trúc và giữ khóa; tranh luận OTA chưa được giải quyết bởi lần kiểm tra này.

Đã kiểm tra 60 tệp đã được Git theo dõi chuyển vị trí đều còn tồn tại và không bị `.gitignore` che; hash 22 tệp model/metadata/test JSON được đối chiếu giữ nguyên trong receipt. Đề cương và các tệp nằm trong danh mục chuyển được kiểm tra riêng khi chốt. Ba ảnh sự kiện/cặp demo và các checkpoint vẫn ở vị trí đang sử dụng. [Bản đồ](RELOCATION_MAP.json) dùng cho đường dẫn cũ trong metadata lịch sử không bị viết lại. Hai link Word 24/11 vốn thiếu tệp đã được chú thích trung thực và dẫn sang bản lưu 25/11, không dựng lại bản 24/11 giả.

## Thứ tự hoàn thiện đề xuất

1. Dùng bản Word 30/11 để trao đổi với GVHD; phần chỉnh nội dung/bản in theo bằng chứng hiện có đã hoàn tất. Không dùng lại kết luận OTA/F1 của bản 29/11.
2. Phân xử/gắn trạng thái sử dụng điểm sự kiện OTA; xác lập kế hoạch đánh giá mới tách khỏi demo phát triển.
3. Mở rộng video và kiểm soát bình thường, so sánh n/s cùng cấu hình, giữ cả bỏ sót.
4. Chốt 10 ca sai/khó trên phiên bản cuối, diễn tập UI, đóng gói và kiểm tra bàn giao đầy đủ.

Không có nhánh Git thừa cần xóa: workspace hiện chỉ có `main` và một worktree. Các sửa UI/app đã có từ trước lượt review được giữ nguyên, không nhận là thay đổi do dọn thư mục.

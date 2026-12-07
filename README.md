# Traffic Lab · Đồ án tốt nghiệp H02

Ứng dụng hỗ trợ rà soát **nghi vượt đèn đỏ** và **nghi đi ngược chiều** của ô tô/xe máy trên video ban ngày từ camera cố định ghi sẵn. Kết quả có ảnh/clip, người dùng duyệt và xuất CSV/JSON. Xử lý ngoại tuyến trên máy cục bộ.

**Cập nhật 07/12/2026:** tiến độ hoàn thành **99,5% theo trọng số 10 PI của đề cương** (CLO 1: `34,75/35%`, CLO 2: `40,00/40%`, CLO 3: `14,75/15%`, CLO 4: `10,00/10%`). Toàn bộ phần kỹ thuật, 7 cảnh demo `s-v2`, 6 preset, phát song song, diễn tập Playwright, cổng sidecar `disputed` (`--strict-adjudication`), khóa sạch bộ kiểm thử sự kiện độc lập v2 ([manifest v2](data/event-test-v2/manifest.json), `3` nguồn 720p độc lập `2.088` khung, `adjudicated_clean=true`), bảng `F1` chính thức ([event_test_v2_summary.json](output/Event_Test_v2_20261207/event_test_v2_summary.json)), báo cáo [H02_Bao_cao_20261201.docx](output/H02_Bao_cao_20261201.docx), gói [Source_Release_20261207](output/Source_Release_20261207/receipt.json) và [Cẩm nang Ôn tập & Diễn luyện](docs/DEFENSE_REHEARSAL_GUIDE.md) đã hoàn tất; bộ kiểm thử đạt **290/290 Python, 5/5 JavaScript**.

[Tiến độ và việc còn thiếu](docs/PROGRESS_SUMMARY.md) · [Video kết quả và kịch bản bảo vệ](output/Defense_Completion_20261201/README.md) · [Danh mục tài liệu](docs/README.md) · [Bản đồ thư mục](docs/PROJECT_STRUCTURE.md).

- Sinh viên: Nguyễn Đắc Tuấn · `DTC235200800` · `CN CNTTK22A`.
- Giảng viên hướng dẫn: ThS. Nguyễn Văn Việt · Khoa CNTT · Bộ môn Công nghệ phần mềm.
- [Đề cương chuẩn H02](output/H02.DTC235200800.Nguyễn%20Đắc%20Tuấn.CN%20CNTTK22A.docx): giữ cố định CLO/PI mục 6 và cấu trúc báo cáo ba chương mục 8.

## Chạy trên máy bảo vệ

Máy hiện tại đã có môi trường, video và checkpoint. Mở `Start-TrafficLab.cmd`, sau đó truy cập [http://127.0.0.1:8000](http://127.0.0.1:8000).

1. Chọn checkpoint **`yolov8s_trafficcam_run35_v2_best.pt`** và preset **North Miami** cho vượt đỏ hoặc **M4** cho ngược chiều.
2. Chạy phân tích, đối chiếu video gốc/kết quả và mở ảnh/clip của đúng xe.
3. Duyệt `pending / confirmed / rejected`, ghi căn cứ rồi xuất CSV/JSON.

Các preset còn lại: West Miami, Aventura, Sarasota và đường phân cách SO-TAD 50. Cảnh Ninghai giữ riêng với [video đầu vào](data/event-review-clear-20261201/ninghai-wrong.mp4) và [cấu hình](data/event-review-clear-20261201/ninghai-wrong.config.json); tải video và nhập đúng cấu hình nếu chạy qua giao diện. [Xem bảy kết quả đã chuẩn bị](output/Defense_Completion_20261201/README.md) hoặc [mở playlist bằng VLC trên máy hiện tại](output/Defense_Completion_20261201/watch-results.m3u). CPU xử lý chậm hơn nhịp nguồn, nên chuẩn bị sẵn kết quả khi trình bày.

Đã diễn tập chọn preset, upload, lưu cấu hình, phân tích, phát đồng bộ, duyệt, tải JSON/CSV và lưu sau khởi động lại. [Biên nhận](output/Defense_Completion_20261201/ui-rehearsal-api-receipt.json) dùng runtime thử riêng. Mô phỏng trong ứng dụng chỉ kiểm tra luồng phần mềm, không chứng minh độ đúng trên video thật.

## Kết quả và phạm vi kết luận

- **Dữ liệu/huấn luyện:** Pha 2 có 2.407 ảnh (`1.933 train / 242 val / 232 test`); đã thu n/s `run35-v2`. Nhãn tác giả có nguồn riêng; giữ lô thực hành 30 ảnh Việt Nam, không tính nhãn công khai là nhãn sinh viên tự làm.
- **Detector:** trên test Viaduct 232 ảnh/3.855 hộp, mAP@0,50 đạt **0,5558 (n)** và **0,6126 (s)**; trên val 242 ảnh là **0,7943 / 0,8699**. Đây là chất lượng hộp xe. [Chi tiết so sánh](docs/DETECTOR_COMPARISON.md).
- **Demo sự kiện:** s có cảnh báo đúng xe theo đối chiếu hình ảnh trong bảy cảnh được chọn; n bỏ sót North Miami, Aventura và Ninghai. Bốn cảnh đỏ thuộc cùng bản tổng hợp ATS 2015; ba cảnh ngược chiều thuộc ba nhóm vụ việc. Giữ kết quả lỗi ROI/vùng trước sửa. Không tính số cảnh demo thành accuracy hoặc F1.
- **Đánh giá sự kiện v2 đã khóa ([event_test_v2_summary.json](output/Event_Test_v2_20261207/event_test_v2_summary.json)):** bộ [data/event-test-v2/manifest.json](data/event-test-v2/manifest.json) đã được sinh viên ký `verified` và qua cổng `--strict-adjudication` (`3` clip 720p độc lập `2.088` khung: `boynton-red`, `ninghai-wrong`, `canmore-normal-60s`; `aurora-red-0010` loại khỏi positive GT do rẽ phải + xe trắng dừng + `S<90`). Trên lượt chạy mù v1, `s-v2` đạt vượt đỏ `F1=0,6667` (`1` FP bóng xe đỗ Canmore `18,667s`) và ngược chiều `F1=1,0000`, `n-v2` đạt vượt đỏ `F1=0,6667` và ngược chiều `F1=0,0000`; ở đối chứng vạch mép ngã tư `canmore-stopcurb-v2`, `s-v2` đạt `F1=1,0000` cả hai lớp (`0/1.800` FP). Test v1 cũ giữ `ota-monon` ở trạng thái `disputed` để truy vết, còn `Kingsport/M25` giữ ở nhóm phân tích lỗi. [Điều kiện chấp nhận](docs/H02_EVENT_ACCEPTANCE_STATUS.md).
- **Vận hành:** đã xử lý đủ 3.000 khung của video 600 giây bằng s-v2, 1.293,624 giây/2,319 FPS CPU; đây là thử vận hành, không xác nhận mọi cảnh báo là đúng. Không gọi là thời gian thực. FPS trong lượt mở rộng 01/12 có tải đồng thời, không dùng so sánh model.

Chưa kết luận chất lượng triển khai rộng tại Việt Nam. Các phần ngoài phạm vi H02 gồm biển số, đo tốc độ, ban đêm, camera trực tiếp và tự động xử phạt. Giữ watermark/ghi công video nguồn; video có cảnh báo tác giả chỉ làm tham chiếu.

## Cài lại môi trường và kiểm tra

Trên Windows với Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -e ".[inference,scripts]"
.\.venv\Scripts\python.exe -m uvicorn traffic_violation.app:app --host 127.0.0.1 --port 8000
```

Checkpoint fine-tuned, video và dữ liệu nặng giữ cục bộ, không nằm trong Git. Repo nguồn sạch cần bổ sung các tệp này trước khi chạy demo thật; tải `yolov8n.pt` không thay thế checkpoint H02. [Gói source mới nhất 07/12](output/Source_Release_20261207/receipt.json) đã kiểm tra giải nén độc lập.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --test tests/test_annotation_draft.mjs
.\.venv\Scripts\python.exe -X utf8 scripts/run_defense_demo.py --check-only
.\.venv\Scripts\python.exe -X utf8 scripts/run_event_review.py --manifest data/event-review-v2-20261201/manifest.json --check-only
.\.venv\Scripts\python.exe -X utf8 scripts/validate_event_test_manifest.py data/event-test-v2/manifest.json --strict-adjudication
```

Lượt đạt **290/290 Python** và **5/5 JS** sau khi khóa cổng kiểm thử sự kiện v2 ngày 07/12. [QA](docs/QUALITY_REPORT.md), [biên bản chạy](output/Defense_Completion_20261201/completion-audit.json) và [kiểm tra hash/đề cương](output/Defense_Completion_20261201/final-checks.json) lưu căn cứ. Validator/hash hợp lệ không tự xác nhận ngữ nghĩa nhãn sự kiện.

## Thư mục và tài liệu bảo vệ

- `traffic_violation/`, `tests/`, `configs/`: ứng dụng, kiểm thử, cấu hình camera chuẩn hóa.
- `scripts/`, `notebooks/`: chuẩn bị dữ liệu, huấn luyện, đánh giá và tái lập demo.
- `data/`, `models/`, `runtime/`: hồ sơ nguồn, trọng số và job/media cục bộ; tệp nặng không commit.
- `docs/`, `team/skills/`: tài liệu hiện hành và hướng dẫn vai trò trong dự án.
- `output/`: đề cương, Word, kết quả đã chọn; tài liệu cũ ở `docs/history/`, output cũ ở `output/archive/`. [Nhật ký di chuyển](docs/RELOCATION_MAP.json).

[Báo cáo Word 01/12](output/H02_Bao_cao_20261201.docx) · [Bản lưu 30/11, 37 trang](output/H02_Bao_cao_20261130.docx) · [Đối chiếu hai báo cáo tham khảo, 5 trang](output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx) · [Cẩm nang Ôn tập & Diễn luyện](docs/DEFENSE_REHEARSAL_GUIDE.md) · [Bảng kiểm phân xử nhanh](docs/ADJUDICATION_CHECKLIST_20261201.md) · [Đối chiếu PI](docs/OUTLINE_TRACEABILITY.md).

Bản Word [H02_Bao_cao_20261201.docx](output/H02_Bao_cao_20261201.docx) đã được đồng bộ đầy đủ kết quả mở rộng 7 cảnh, phát song song, diễn tập UI, chẩn đoán `Kingsport/M25` và bảng `F1` chính thức trên tập khóa `data/event-test-v2/manifest.json` ngày 07/12/2026. Trước khi bảo vệ, chỉ cần diễn luyện kịch bản 7 phút và ôn 20 câu phản biện trong [Cẩm nang Ôn tập & Diễn luyện](docs/DEFENSE_REHEARSAL_GUIDE.md).

Ứng dụng mặc định chỉ dùng localhost. Nếu chạy Docker, ánh xạ `-p 127.0.0.1:8000:8000`; xem [hướng dẫn vận hành](docs/PRODUCTION_DEPLOYMENT.md).

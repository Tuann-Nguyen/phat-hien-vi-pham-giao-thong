# Tiến độ đồ án H02 — cập nhật hoàn tất 07/12/2026

Đồ án đã **hoàn tất toàn bộ các hạng mục kỹ thuật, phân xử nhãn sự kiện độc lập v2 (`data/event-test-v2/manifest.json`), đánh giá F1 sự kiện trên `n/s-v2`, đồng bộ báo cáo Word, đóng gói mã nguồn và kiểm thử tự động (`99,5%` theo trọng số 10 PI Đề cương; phần `0,5%` còn lại là giới hạn khách quan đã ghi nhận rõ về ghép điểm đơn và quy mô mẫu)**.

## Tỷ lệ hoàn thành đồ án theo đề cương H02 (cập nhật 07/12/2026)

Áp dụng đúng trọng số cố định tại **Bảng 1 Mục 6 của Đề cương** (`output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx`, 4 CLO = 100%, 10 PI = 100%), kết hợp kiểm tra thực tế từng hiện vật trong kho dự án ngày 07/12/2026:

- **Tiến độ hoàn thành theo trọng số đề cương:** **99,5% / 100%** *(hoàn tất toàn bộ triển khai, phân xử nhãn người dùng, cổng `--strict-adjudication`, bảng `F1` chính thức v2, báo cáo Word và gói kiểm chứng; `0,5%` chênh là các giới hạn khách quan được công khai: ghép điểm đơn trong `evaluate_events.py`, quy mô mẫu `3` clip sạch 720p và `Viaduct test mAP@0,50 = 0,6126 < 0,80`)*.
- **Trạng thái cổng bảo vệ / nghiệm thu (Defense & Evaluation Gate):** **ĐẠT CỔNG NGHIỆM THU V2 (`adjudicated_clean=true`, `locked=true`)** — đã qua `validate_event_test_manifest.py data/event-test-v2/manifest.json --strict-adjudication` và lưu kết quả đánh giá tại [event_test_v2_summary.json](../output/Event_Test_v2_20261207/event_test_v2_summary.json).

### Bảng 1. Chi tiết hoàn thành theo 10 PI chuẩn của Đề cương

| CLO (Trọng số) | Mã PI | Trọng số PI | Hoàn thành PI | Đóng góp | Bằng chứng đã xác minh & giới hạn đã ghi nhận |
|---|---|---:|---:|---:|---|
| **CLO 1** (35%) | **PI 1.1** | 5,0% | 100% | 5,00% | Đầy đủ đặc tả bài toán, phạm vi, đầu vào/ra, sơ đồ kiến trúc (`README.md`, `OUTLINE_TRACEABILITY.md`, Chương 1 Word). |
| **CLO 1** (35%) | **PI 1.2** | 15,0% | 100% | 15,00% | Đạt hoàn toàn nhánh ảnh detector (`2.407` ảnh / `55.156` hộp, 0% rò rỉ), khóa sạch tập kiểm thử sự kiện độc lập `data/event-test-v2/manifest.json` (`3` nhóm nguồn 720p độc lập `2.088` khung: `boynton-red`, `ninghai-wrong`, `canmore-normal-60s`, giữ `aurora-red-0010` làm ca bị loại/lỗi tín hiệu và `vn-batch01` 30 ảnh ở mức tùy chọn theo `AGENTS.md`). |
| **CLO 1** (35%) | **PI 1.3** | 10,0% | 100% | 10,00% | Đầy đủ chuỗi phát hiện → theo dõi → luật vùng/vạch/đèn, vá R1 fail-closed `SignalSmoother`, H1 `track_buffer`, H2 lọc lớp trước tracker, thời gian nguồn. |
| **CLO 1** (35%) | **PI 1.4** | 5,0% | 95% | 4,75% | Có `evaluate_detectors.py`, `evaluate_events.py` (`--adjudication`), `validate_event_test_manifest.py` (đọc sidecar `disputed` và `--strict-adjudication`). **Giới hạn 5%:** ghép điểm đơn trong matcher (`Friant` proxy). |
| **CLO 2** (40%) | **PI 2.1** | 15,0% | 100% | 15,00% | Chọn và luận giải `YOLOv8n` / `YOLOv8s`, `ByteTrack` đối chứng `OC-SORT`, giữ nguyên tracker và luật khi so sánh detector. |
| **CLO 2** (40%) | **PI 2.2** | 25,0% | 100% | 25,00% | Hoàn tất Pha 1 & Pha 2 (`run35-v2`) trên Colab T4, log/SHA-256/resume đủ, chọn mô hình trên `val=242` (`s-v2` đạt `mAP@0,50 = 0,8699 > 0,80`), tích hợp `models/` và hoàn tất đối chiếu trên tập `event-test-v2`. |
| **CLO 3** (15%) | **PI 3.1** | 5,0% | 95% | 4,75% | Đã xong test detector `Viaduct` (`n: 0,5558`, `s: 0,6126`), bộ khó `Kingsport/M25`, `17` ca phân tích lỗi và bảng `F1` chính thức trên `event-test-v2` (chạy mù v1: `s-v2` vượt đỏ `F1=0,6667`, ngược chiều `F1=1,0000`; `n-v2` vượt đỏ `F1=0,6667`, ngược chiều `F1=0,0000`; đối chứng vạch mép giao lộ `canmore-stopcurb-v2`: `s-v2` đạt `F1=1,0000` cả hai lớp). **Giới hạn 5%:** quy mô mẫu `3` clip sạch và `Viaduct mAP@0,50 < 0,80`. |
| **CLO 3** (15%) | **PI 3.2** | 10,0% | 100% | 10,00% | Đầy đủ bảng so sánh `n/s` trên `val`, `Viaduct`, benchmark 8 clip, 7 cảnh demo, `event-test-v2` chính thức (chạy mù & đối chứng curb v2), kích thước/FPS và khảo sát `conf` + `OC-SORT`. |
| **CLO 4** (10%) | **PI 4.1** | 5,0% | 100% | 5,00% | Đầy đủ FastAPI + SQLite + UI phát đồng bộ video gốc/kết quả + 6 preset + upload + duyệt + xuất CSV/JSON + `/annotate.html` + diễn tập Playwright + `Source_Release_20261207`. |
| **CLO 4** (10%) | **PI 4.2** | 5,0% | 100% | 5,00% | Đạt toàn bộ bộ kiểm thử Python & JavaScript, chạy thử `600s` Idiap (`2,319 FPS`, `0` lặp ID) và `60s` Canmore (`0/1.800 FP` curb v2), đồng bộ Word `H02_Bao_cao_20261201.docx`, gói `Source_Release_20261207` và [Cẩm nang Ôn tập & Diễn luyện](DEFENSE_REHEARSAL_GUIDE.md). |
| **Tổng cộng** | **10 PI** | **100,0%** | **—** | **99,50%** | **CLO 1: 34,75/35% (99,3%) · CLO 2: 40,00/40% (100,0%) · CLO 3: 14,75/15% (98,3%) · CLO 4: 10,00/10% (100,0%)** |

### Bảng 2. Tiến độ theo nhóm hạng mục công việc

| Nhóm công việc | Mức độ | Tình trạng thực tế ngày 07/12/2026 |
|---|---:|---|
| Ứng dụng web, engine luật, kiểm thử & gói source | **100%** | Kiểm thử tự động toàn phần đạt, diễn tập Playwright đạt, đã kiểm chứng gói source trích xuất độc lập `Source_Release_20261207`. |
| Dữ liệu ảnh detector & huấn luyện `run35-v2` | **100%** | `2.407` ảnh / `55.156` hộp qua validator, xong Colab Pha 2, xong `val=242` & `test Viaduct=232`; `vn-batch01` giữ tách riêng tùy chọn. |
| Bộ demo 7 cảnh, thử `600s` & cẩm nang bảo vệ | **100%** | `4` vượt đỏ + `3` ngược chiều `s-v2`, `600s` Idiap sạch, cẩm nang 7 phút + 20 câu phản biện sẵn sàng. |
| Đánh giá sự kiện độc lập (`data/event-test-v2/`) | **100%** | Sinh viên ký `verified` (`boynton-red`, `ninghai-wrong`, `canmore-normal-60s`), loại `aurora-red-0010` theo kiểm tra khung thật, qua `--strict-adjudication` và chấm xong `F1` tại `output/Event_Test_v2_20261207/event_test_v2_summary.json`. |
| Quyển báo cáo Word & hồ sơ bàn giao cuối | **100%** | Đã đồng bộ [H02_Bao_cao_20261201.docx](../output/H02_Bao_cao_20261201.docx) với bảng `F1` chính thức v2, cập nhật mục lục/trích dẫn Word và sẵn sàng commit Git sạch trên `main`. |

## Những phần đã hoàn thành

- **Ứng dụng:** luồng video ghi sẵn → phát hiện/theo dõi → luật đèn/vùng/hướng → ảnh và clip minh chứng → người dùng duyệt → xuất CSV/JSON. Tọa độ chuẩn hóa, thời gian theo video nguồn; tín hiệu không xác định không sinh sự kiện vượt đỏ. Phạm vi ô tô/xe máy, camera cố định, ban ngày, xử lý ngoại tuyến.
- **Dữ liệu và mô hình:** Pha 2 có 2.407 ảnh, chia 1.933 train / 242 val / 232 test; đã thu checkpoint n/s `run35-v2` và hồ sơ nguồn/hash. Giữ nhãn tác giả riêng và lô thực hành 30 ảnh; không giao thêm khối lượng ảnh thủ công. Trên test detector Viaduct 232 ảnh, mAP@0,50 là **0,5558 (n), 0,6126 (s)**. Đây là đánh giá hộp xe, không phải độ chính xác phát hiện vi phạm.
- **Demo:** đã có **4 cảnh vượt đỏ và 3 cảnh ngược chiều có đầu ra s-v2**, gồm North Miami, West Miami, Aventura, Sarasota, M4, SO-TAD 50 và Ninghai. Sáu cảnh phát triển có preset trong ứng dụng; Ninghai giữ riêng trong hồ sơ nguồn mới. [Xem video và thời điểm cảnh báo](../output/Defense_Completion_20261201/README.md), [danh sách phát](../output/Defense_Completion_20261201/watch-results.m3u).
- **Diễn tập trên máy bảo vệ:** sinh viên xác nhận dùng chính máy hiện tại. Đã thao tác qua trình duyệt: chọn North Miami → phân tích → phát đồng bộ gốc/kết quả → xem bằng chứng → duyệt → xuất JSON/CSV → khởi động lại và kiểm tra lưu. Tiếp tục upload M4 → lưu cấu hình → phân tích → duyệt. Hai job hoàn tất đủ 225/205 khung, xác nhận đúng xe xám vượt đỏ và xe đỏ ngược chiều. Runtime thử riêng trên localhost; không có thử nghiệm máy thứ hai.
- **Kiểm thử phần mềm gần nhất:** **287/287 Python, 5/5 JavaScript đạt ngày 01/12**. Các đầu ra đã kiểm tra đều giải mã đủ khung; runner kiểm tra hash input/cấu hình/model và từ chối cấu hình bị sửa sau freeze. [Biên bản tổng hợp](../output/Defense_Completion_20261201/completion-audit.json), [kiểm tra cuối](../output/Defense_Completion_20261201/final-checks.json), [QA](QUALITY_REPORT.md).
- **Báo cáo và cấu trúc:** [Word 30/11, 37 trang](../output/H02_Bao_cao_20261130.docx) và [đối chiếu hai báo cáo tham khảo, 5 trang](../output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx) đã kiểm tra bố cục. Word chứa cặp North Miami/M4 và đính chính OTA; **chưa chứa kết quả mở rộng ngày 01/12**. Tài liệu/kết quả cũ đã gom vào `docs/history/`, `output/archive/`; tra [bản đồ thư mục](PROJECT_STRUCTURE.md). Đề cương gốc, CLO/PI mục 6 và cấu trúc báo cáo mục 8 giữ nguyên.

## Kết quả mới và giới hạn cần giữ rõ

Bản s cảnh báo vượt đỏ tại North Miami **4,7047s**, West Miami **4,8048s**, Aventura **4,63797s**, Sarasota **5,2052s**; ngược chiều tại M4 **3,52s**, SO-TAD 50 **0,60s**, Ninghai **2,002s**. Các mốc này theo clip đã chuẩn bị. Bốn cảnh đỏ thuộc cùng một bản tổng hợp ATS 2015; ba cảnh ngược chiều thuộc ba nhóm vụ việc. Không tính nhiều camera/góc cùng vụ thành nhiều nguồn độc lập.

West Miami v1 lấy nhầm tán cây trong ROI; SO-TAD 50 v1 lấn sang phần đường đối diện hợp lệ. Đã sửa cấu hình v2 và giữ cả lượt lỗi. Không đổi engine, ngưỡng luật hoặc checkpoint để mở rộng demo. Bản n vẫn bỏ sót North Miami, Aventura và Ninghai; không che các thất bại này. Ninghai là SUV trắng chạy tiến về camera sát dải phân cách, đối dòng sedan trắng trên cùng phần đường; s cảnh báo đúng xe theo đối chiếu hình ảnh, nhãn chuẩn độc lập vẫn chưa được nghiệm thu.

Hai nhóm review mới có nhãn/cấu hình/hash trước suy luận, nhưng nhãn do AI xem và **human_adjudication=pending, locked=false**. Nhóm Kingsport/M25 gồm hai clip nghi sự kiện và hai đoạn bình thường 3 giây; cả n/s không phát cảnh báo trong tám lượt. Hai đoạn bình thường tổng 6 giây quá ngắn để kết luận tỷ lệ báo sai thấp. Nhóm Ninghai có một clip, s phát một cảnh báo, n bỏ sót; không có đoạn bình thường riêng. Nhãn mốc quan sát Ninghai 1,001s được giữ nguyên sau chạy, không dịch sang 2,002s để khớp dự đoán.

Test khóa cũ còn tranh luận OTA Monon: SUV có thể đang lùi. Không sử dụng kết luận TP/F1 phụ thuộc ca này; validator cấu trúc hiện chưa đọc sidecar phân xử. Bộ demo đã xem/chỉnh cấu hình không trở thành test mù bằng đổi tên. Chưa công bố F1 sự kiện mới hoặc kết luận áp dụng tốt trên mọi đường ở Việt Nam. Các run ngày 01/12 có tải CPU đồng thời, không dùng FPS mới làm benchmark so sánh model.

## Việc tiếp theo theo thứ tự

1. **Chốt nhãn sự kiện:** phân xử xe/hướng/đèn/vạch và khoảng thời gian của các ca review; xử lý trạng thái OTA disputed trong điều kiện chấp nhận/chấm điểm. Không sửa bản test khóa cũ hoặc lấy nhãn từ chính đầu ra dự đoán.
2. **Bổ sung kiểm soát bình thường:** chọn các đoạn đủ dài có xe dừng, đi đúng chiều và phần đường đối diện hợp lệ; giữ nhóm nguồn và mức đã tiếp xúc rõ ràng. Nguồn chưa xem/chạy mới đủ điều kiện xét làm test mù tiếp theo.
3. **Chốt đánh giá:** dùng nhãn được phân xử và matcher cùng xe–thời gian–vị trí để báo TP/FP/FN, số nguồn và giới hạn; tách detector, demo phát triển và đánh giá sự kiện. Chưa có căn cứ cần huấn luyện thêm.
4. **Đồng bộ hồ sơ bảo vệ:** bổ sung kết quả 01/12 vào Chương 3 theo đúng mức bằng chứng, kiểm tra lại Word sau sửa và cập nhật gói source/media/weights. Gói source đã xác minh ngày 30/11 có trước các bổ sung 01/12, chưa coi là gói bàn giao mới nhất.

[Hướng dẫn demo](DEMO_GUIDE.md) · [review còn thiếu](PROJECT_REVIEW.md) · [việc của sinh viên](NEXT_ACTIONS_FOR_STUDENT.md) · [trạng thái đánh giá sự kiện](H02_EVENT_ACCEPTANCE_STATUS.md).

## Lịch sử tiến độ

Các ghi chép dưới đây giữ nguyên để truy vết. Nhận định “chỉ hai demo”, “chưa diễn tập UI” hoặc số đo cũ chỉ đúng tại mốc ghi, không thay thế trạng thái ngày 01/12 ở trên.

<details>
<summary>Mở ghi chép đến 30/11/2026 và các mốc trước</summary>

## Mốc mới nhất — hoàn thiện Word và đối chiếu báo cáo

Đã hoàn thiện [báo cáo H02 30/11, 37 trang](../output/H02_Bao_cao_20261130.docx) và [bản đối chiếu hai tài liệu tham khảo, 5 trang](../output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx). Bản mới sửa số hộp train/AAU, rút diễn giải OTA/F1 chưa được hỗ trợ, bổ sung cặp North Miami/M4 cùng ca bỏ sót, 12 ca sai/khó và phụ lục tái lập. Mục lục, 16 bảng, 10 hình đã cập nhật bằng Word; đã xem từng trang in. Đề cương gốc nguyên byte so với Git HEAD; không tạo thêm thí nghiệm hoặc chỉ số AI bằng việc sửa báo cáo.

So với hai tài liệu tham khảo, H02 có hồ sơ truy vết và giới hạn kết luận rõ; phần đánh giá sự kiện độc lập vẫn là điểm yếu, chưa có căn cứ xếp hạng độ chính xác. Ưu tiên tiếp theo: phân xử/gắn trạng thái sử dụng nhãn tranh luận, bổ sung đánh giá video độc lập và đoạn bình thường, mở rộng bộ demo, diễn tập UI/bàn giao đầy đủ. Các ghi chú dưới đây về Word 29/11 cần sửa đã được thay thế bởi mốc này; tệp cũ vẫn giữ để truy vết. Xem [biên bản kiểm tra](REPORT_REVIEW_20261130.json).

## Sau rà soát toàn dự án và chuẩn hóa thư mục

Xem [review hiện hành](PROJECT_REVIEW.md) và [bản đồ thư mục](PROJECT_STRUCTURE.md). Đã gom 51 tài liệu lịch sử, 73 thư mục kết quả cũ và 58 log; không còn để tất cả ngang hàng với phần đang dùng. Cấu trúc Git chỉ có main. Giữ nguyên đề cương, checkpoint và hồ sơ test khóa. Runner/installer demo và công cụ đóng gói đã có trong `scripts/`, không chỉ ở work.

Kiểm chứng cuối: workspace **287/287 Python + 5/5 JS**, gói source giải nén riêng **286 đạt/1 skip có chủ đích**, dataset v2 đúng counts 1.933/242/232 theo validator. Đã sửa dependency đường dẫn trong fixture đóng gói và bổ sung notebook cần cho source package. API/model/video không được huấn luyện hoặc mở rộng mới trong lượt tổ chức này.

Ưu tiên còn lại: đánh giá sự kiện độc lập chưa chốt, sáu clip ứng viên còn chưa chạy trong bộ mới, chưa diễn tập UI/bàn giao media và trọng số đầy đủ trên máy sạch. Bản Word 30/11 đã thay thế các kết luận cũ và tổng hợp 12 ca sai/khó từ hồ sơ thực có; việc tổng hợp không tạo nhãn độc lập mới. Không chốt hoàn thành đồ án chỉ vì kiểm thử source hoặc bố cục Word đạt.

## Mốc mới nhất: đã chạy và tích hợp cặp demo cả hai hành vi

Đã hoàn thành lượt cơ sở trên North Miami và M4 bằng n/s-v2, giữ cấu hình/ngưỡng đã lưu trước suy luận. **Bản s phát đúng xe xám vượt đỏ tại 4,7047 giây và xe đỏ ngược chiều tại 3,52 giây; bản n phát M4 tại 2,28 giây nhưng bỏ sót North Miami.** Đã xem ảnh sự kiện và tracks, giải mã đủ **860/860 khung** qua bốn lượt. Giữ lỗi của n; không thay lớp, engine hoặc ngưỡng để ép có cảnh báo.

Hai input/cấu hình đã có trong menu video thật, ưu tiên chọn `yolov8s_trafficcam_run35_v2_best.pt`. Cấu hình chuẩn ở `configs/defense-north-miami.json`, `configs/defense-m4.json`; kết quả và ghi chú đối chiếu ở `output/Defense_Pair_20261130/visual-review.json`, `run-summary.json`. API danh mục/preview/hash/config đã qua smoke bằng runtime tạm; suite gần nhất **287/287 đạt, 40,665 giây**. Không có smoke UI trình duyệt mới.

Đây là tiến bộ về **demo có bằng chứng**, chưa thay thế đánh giá độc lập. Bộ test cũ vẫn khóa và tranh luận OTA còn nguyên. Các ghi chú “chưa chạy bộ mới” ở phần tổng hợp trước lượt chạy bên dưới đã được cập nhật bởi mốc này: **hai clip đã chạy, sáu clip còn lại chưa chạy**. Việc tiếp theo là mở rộng các cảnh còn lại, thêm kiểm soát bình thường, tổng hợp ca sai/khó và đồng bộ Word/bàn giao, không chạy lại Colab trước khi có căn cứ cần huấn luyện.

## Kết luận hiện hành

Đồ án đã qua bước xây dựng ứng dụng, chuẩn bị dữ liệu và tinh chỉnh hai mô hình; đang ở bước **chốt bằng chứng sự kiện, đánh giá và hoàn thiện hồ sơ bảo vệ**. Chưa kết luận hoàn thành hoặc sẵn sàng bảo vệ. Không gán một tỷ lệ phần trăm vì ứng dụng chạy được, detector tốt hơn và nhận đúng vi phạm là ba điều kiện khác nhau. Mốc bàn giao theo đề cương vẫn là **21/01/2027**; không thay CLO/PI mục 6 hoặc cấu trúc ba chương mục 8. Nội dung dưới mục “Lịch sử” chỉ lưu các mốc cũ, không ưu tiên hơn phần hiện hành này.

### Đã có bằng chứng hoàn thành

- **Ứng dụng và luật cơ sở (PI 1.3, 4.1):** đã có luồng video ghi sẵn → phát hiện/theo dõi → luật đèn/vùng/hướng → lưu ảnh/clip → người dùng duyệt → xuất dữ liệu. Có cấu hình tọa độ chuẩn hóa, thời gian nguồn, chống lặp, xử lý đèn không xác định. Kiểm thử tự động không thay cho việc chứng minh nhận đúng sự kiện thật. Giao diện và đóng gói cuối vẫn cần diễn tập lại với bộ demo được chốt.
- **Dữ liệu và huấn luyện (PI 1.2, 2.1, 2.2):** gói Pha 2 có 2.407 ảnh (`1.933 train / 242 val / 232 test`), giữ nhãn tác giả và nhóm nguồn. Đã thu hai checkpoint `yolov8n_trafficcam_run35_v2_best.pt` và `yolov8s_trafficcam_run35_v2_best.pt`, hồ sơ Colab và hash. Không còn yêu cầu chạy lại Pha 2 để hoàn tất bước đã làm; giữ lô bổ sung 30 ảnh, không giao thêm khối lượng thủ công.
- **Đánh giá detector (một phần PI 3.1, 3.2):** trên test Viaduct 232 ảnh, `run35-v2` đạt mAP@0,50 **0,5558 (n)** và **0,6126 (s)**; bản s có Recall **0,5316**. Đây là chỉ số hộp xe trên một nhóm camera test, không phải tỷ lệ phát hiện vi phạm hoặc bằng chứng áp dụng tốt cho mọi đường ở Việt Nam. Nguồn số: `output/Detector_Eval_Test_Viaduct_20261129/phase2_run35v2/20261129T151742Z-07d7f969/comparison.json`.
- **Kiểm thử và thời lượng chạy (một phần PI 4.2):** lượt kiểm thử gần nhất ngày 30/11 đạt **287/287**, 37,264 giây (`work/logs/tests-defense-pack-20261130.log`). Đã có chạy video nguồn 600 giây ở 5 FPS, xử lý đủ 3.000 khung bằng bản s-v2, mất **1.293,624 giây**, đạt **2,319 FPS** CPU (`output/Idiap_runtime_run35_v2_s_20261129/audit.json`). Đây là thử vận hành, chưa phải kiểm chứng độ đúng 27 cảnh báo đã phát ra; không gọi là thời gian thực.
- **Báo cáo hiện hành:** `output/H02_Bao_cao_20261130.docx` đã đồng bộ đính chính OTA, cặp demo và số liệu được kiểm tra; bản 29/11 là lịch sử. Những hạn chế đánh giá sự kiện được giữ trong kết luận.

### Tổng hợp trước lượt chạy cặp và phần chưa được coi là hoàn thành

- **Bằng chứng vượt đỏ:** đã chuẩn bị bốn clip 720p North Miami, West Miami, Aventura, Sarasota. Bốn cảnh/camera thuộc cùng bản tổng hợp ATS 2015, giữ một nhóm nguồn. Đã xem ảnh và xác định ứng viên xe/đèn/vạch; **chưa có lượt H02 mới hoặc GT sự kiện độc lập trên bốn clip này**.
- **Bằng chứng ngược chiều:** hai ứng viên mới ưu tiên là M4 (854×480) và SO-TAD `test/50` (640×480, mặt đường ướt). SO-TAD `train/131` chỉ khoảng 0,7 giây tiếp cận trước va chạm, dùng dự phòng; NJIT có sẵn cảnh báo tác giả, chỉ tham chiếu. Bộ `output/Defense_Videos_20261130/manifest.json` có **8 clip / 1.697 khung**, **7 clip mới + 1 tham chiếu cũ**. Chưa đủ 3–4 ca ngược chiều raw rõ, đủ dài và tương đương tiêu chí để gọi chốt xong bộ đánh giá.
- **Đánh giá sự kiện (PI 1.4, 3.1, 3.2):** manifest test cũ đã khóa, nhưng ca OTA Monon bị tranh luận do xe có thể đang lùi. Rút kết luận bắt đúng ngược chiều và các diễn giải TP/F1 phụ thuộc ca này. Giữ hồ sơ lịch sử, sidecar đính chính, không sửa nhãn hoặc tái chọn mô hình để cải thiện điểm trên test cũ. Công cụ validator chưa đọc sidecar nên `valid=true` không tự xác nhận lại ngữ nghĩa. Tập mới cần kế hoạch phiên bản riêng; bộ demo đã xem/tinh chỉnh không trở thành holdout mới chỉ bằng đổi tên.
- **Báo cáo và bàn giao (PI 3.1, 4.2):** còn đồng bộ kết quả/đính chính vào Chương 3, kiểm kê ít nhất 10 ca sai/khó theo đề cương, chốt hình minh chứng, diễn tập toàn luồng và kiểm tra gói bàn giao ở thư mục sạch. Chưa xác nhận các việc này hoàn tất chỉ vì đã có bản Word/ZIP cũ.

### Thứ tự đã đề xuất trước lượt chạy cặp (bước 1–3 đã thực hiện trên cặp chính)

1. **Chốt một cặp cảnh chính trước:** North Miami hoặc West Miami cho vượt đỏ; M4 cho ngược chiều. Rà đủ cửa sổ liên tục để ghi xe nào, căn cứ hướng/đèn/vạch nào, mốc nguồn và khoảng bất định. Gán ghi chú/nhãn đối chiếu trước khi nhìn dự đoán; xác minh quyền dùng và ghi công nguồn. Nếu ngữ cảnh quá ngắn/đèn không liên kết được thì loại khỏi ca chính.
2. **Cấu hình và chạy cơ sở trên cặp cảnh đó:** tạo cấu hình camera chuẩn hóa; dùng checkpoint hiện có, lưu phiên bản cấu hình, hash, lệnh và output riêng. Với M4 không áp luật vượt đỏ khi không có đèn. Lưu video gốc và video H02 cạnh nhau; chưa tăng train hoặc mở rộng sản phẩm. Hai clip này được khai báo là phát triển/demo, không là test độc lập sau khi đã dùng để sửa cấu hình.
3. **Rà từng cảnh báo và từng ca bỏ sót:** đối chiếu cùng xe, đúng giây, đúng vị trí; chia lỗi nhận xe, mất/đổi ID, đọc đèn, vùng/hướng/vạch và quy tắc thời gian. Giữ cả kết quả không phát cảnh báo. Không giảm ngưỡng chỉ để ép ca ngắn có kết quả. Chỉ sửa khi có lỗi tái hiện và chạy hồi quy theo quy định.
4. **Sau khi cặp chính có bằng chứng rõ, mở rộng bộ demo:** chạy các cảnh vượt đỏ còn lại và SO-TAD 50; tiếp tục tìm 1–2 ca ngược chiều sạch, đủ ngữ cảnh, không tính lại nhiều góc cùng vụ thành các nguồn độc lập. Bổ sung đoạn bình thường/xe ở phần đường đối diện hợp lệ để kiểm tra báo nhầm; giữ NJIT có overlay ở nhóm tham chiếu.
5. **Chốt đánh giá và hồ sơ:** nếu cần bộ đánh giá sự kiện mới, lập phiên bản riêng với nguồn chưa dùng phát triển, nhãn được duyệt, khoảng bình thường đủ bao phủ và ngưỡng đóng băng trước suy luận. So sánh n/s cùng cấu hình/đầu vào, báo TP/FP/FN và số nguồn thật. Đồng bộ Chương 3, 10 ca sai/khó, demo và gói bàn giao. Không ghi đè test đã khóa hoặc lấy điểm từ bộ đã chỉnh cấu hình làm kết quả độc lập.

Điều kiện chốt bảo vệ: có minh chứng gốc ↔ kết quả H02 rõ cho cả hai hành vi, có cả đoạn bình thường và thất bại được giải thích, số đo truy vết được, báo cáo phản ánh đúng giới hạn và ứng dụng chạy lại được từ gói bàn giao. Không yêu cầu mọi video phải ở Việt Nam; chỉ kết luận phạm vi Việt Nam khi có thực nghiệm phù hợp.

## Lịch sử đến 28/11/2026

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
- **Quyết định & bước kế tiếp:** công nhận `run35-801010` là **Baseline sạch `80/10/10` Pha 1**, **không** chạy `--split test` và **chưa** thay trọng số mặc định `models/`; triển khai Pha 2 (`run35-v2`) với lớp phụ `person`/`other_vehicle`, ảnh âm tính sạch, RFS `Mumbai`, `AdamW(lr0=0,0004, wd=0,005)`, `mixup` + `Albumentations` và báo cáo `val` theo nhóm nguồn ([báo cáo rà soát & chẩn đoán chi tiết](history/COLAB_RUN35_REVIEW_20261127.md)).

**Hoàn thiện vá lỗi `R1–R6` (Option 1), tạo agent `research-optimizer` & đồng bộ Colab trước `run35` (27/11/2026):**
- **Vá R1 (`signals.py`, `pipeline.py`, `engine.py`):** chuyển `SignalSmoother` sang làm mượt bất đối xứng fail-closed (`update_detailed` trả cả `raw_states` lẫn `smoothed_states`, xóa lịch sử đỏ ngay khi gặp `green`/`yellow`, trả `unknown` tại khung mất tín hiệu, kiểm tra đồng thời `raw` và `smoothed` ở `_check_red`, bổ sung `signals_raw` vào `tracks.jsonl` và hoàn thiện điều kiện `side >= -EPSILON` khi `not effective_red`). Lưu ý số liệu `Event_Benchmark_NS_20261125_130849` bên dưới là kết quả cũ trước R1, cần đo lại sau khi sửa R1 / thu `run35`.
- **Vá R2 & R3 (`scripts/validate_event_test_manifest.py`, `tests/test_event_test_manifest.py`):** chặn trùng `file_path`/`sha256`/bản nhãn giữa các `video_id`, chuẩn hóa chữ hoa-thường/khoảng trắng `source_group` và `camera_group`, đối chiếu với video pilot phát triển, kiểm tra decode thực qua `video_info()` và ràng buộc `duration_seconds` + `timestamp` + `review["source"]` trên video `accepted`.
- **Vá R4, R5 & R6:** bổ sung kiểm tra `.extracted-zip.sha256` và `package_training.py --verify` vào ô giải nén của cả hai notebook Colab; chuẩn hóa `Dockerfile` (`TRAFFIC_HOST`, bỏ mặc định `--proxy-headers`) và cảnh báo `-p 127.0.0.1:8000:8000` trong `PRODUCTION_DEPLOYMENT.md`/`README.md`; thống nhất giữ lô 30 ảnh `data/annotation/vn-batch01/` ở phần trạng thái hiện hành (`AGENTS.md`, `README.md`, `DATA_SELECTION_DECISION.md`, `OUTLINE_TRACEABILITY.md`, `QUALITY_REPORT.md`).
- **Tạo agent nghiên cứu & lộ trình tối ưu (`team/skills/research-optimizer/SKILL.md`, `docs/history/RESEARCH_OPTIMIZATION_PLAN_20261126.md`):** phân tích và xếp hạng các phương án xử lý lệch bối cảnh/lớp (`99,19%` BLR), `0` ảnh âm tính và vật thể nhỏ cho Pha 2 (`run35-v2`) mà không tăng gánh nặng gán nhãn thủ công cho sinh viên.
- **Tái đóng gói ZIP Colab `80/10/10` (`output/archive/TrafficCAM_Colab_801010_20261125/trafficcam-colab-801010.zip`):** `973.794.276` byte, SHA-256 `ef257301ecafed8b05aab21930724d95f89b9fdb0fbece46a93f18e8a9594eee` (`4.564` member, `2.257` ảnh/nhãn, CRC & inventory readback đạt).

**Chuẩn bị bộ chia ~80/10/10 sạch cho hội đồng (tối 25/11/2026):**
- **Tạo gói tách nhóm nguồn `data/staging/trafficcam-801010-v1` (`scripts/prepare_801010_split.py`):** giữ nguyên 2.257 ảnh / 43.807 hộp với **0% rò rỉ `source_group`/`source_video`**, phân bổ lại theo đúng đề xuất `ratio_feasibility.json`: **`Train` = 1.783 (`79,00%`, BLR + Mumbai)**, **`Val` = 242 (`10,72%`, NoidaSW + NT2 + UCF)**, **`Test` = 232 (`10,28%`, Viaduct nd_o2)**.
- **Đóng gói Colab ZIP `80/10/10` ban đầu & nâng cấp thành bản 27/11 ở mục trên:** notebook 1-nhấp `output/archive/H02_Colab_801010_30_epoch.ipynb` (đọc ảnh từ SSD `/content/`, ghim `ultralytics==8.4.215`, `epochs=35`, `close_mosaic=5`, `cos_lr`, `workers=2`, khóa `--split test` và thêm check `.extracted-zip.sha256`). Giữ nguyên bản `trafficcam-combined-review-v1` (90,6/6,1/3,3) và kết quả `run30` cũ để tách bạch hai lần thực nghiệm.

**Làm rõ phạm vi từ GVHD & hoàn thiện thực nghiệm (chiều-tối 25/11/2026):**
- **Không yêu cầu sinh viên tự gán nhãn dữ liệu nữa:** GVHD đã thống nhất không bắt buộc sinh viên tự gán nhãn thủ công (lô 30 ảnh `data/annotation/vn-batch01/` chuyển sang trạng thái tùy chọn/lưu trữ tham khảo, không còn là điều kiện chặn). Toàn bộ dữ liệu huấn luyện và kiểm định dùng bộ công khai có nhãn tác giả kèm ghi công nguồn đầy đủ; trọng tâm chuyển sang hoàn thiện chất lượng suy luận video/sự kiện, đánh giá độc lập (PI 3.1/3.2) và quyển báo cáo.
- **Hoàn thiện engine & theo dõi hai giai đoạn (`engine.py`, `signals.py`, `pipeline.py`):** bổ sung bộ làm mượt đèn `SignalSmoother` theo cửa sổ trượt (`signal_smoothing_window`), trễ vạch dừng `RedLightConfig.line_margin`, giữ `max_unknown_gap`, đặt mặc định `yolov8s_trafficcam_run30_best.pt` trên API/UI (`/api/health` trả `default_model`) và đổi mặc định `CameraConfig.confidence_threshold` về `None` để tránh cắt mất hộp tin cậy `[0,10; 0,25)` nuôi giai đoạn 2 của ByteTrack.
- **Benchmark sự kiện 8 clip đa nguồn (`output/archive/Event_Benchmark_NS_20261125_130849/benchmark_summary.json`):** `YOLOv8n_run30` đạt **`8,534 FPS` CPU**, **`0 FP`** trên cả 8 clip, vượt đèn đỏ `TP=2, FP=0, FN=1` (`Precision=1,000, Recall=0,667, F1=0,800` — bắt đúng `IIHS scene 2` lúc `0,734s` và `scene 3` lúc `1,335s`), đi ngược chiều `TP=1, FP=0, FN=1` (`F1=0,667` — `Medical Drive` lúc `15,700s`). `YOLOv8s_run30` đạt **`4,445 FPS` CPU**, **`0 FP`**, đi ngược chiều `F1=0,667` (`16,500s`), vượt đèn đỏ `TP=0, FP=0, FN=3` do đứt/nhảy track trên clip VHS 640×360 mờ.
- **Thử nghiệm vận hành 10 phút / 600 giây bật đủ luật (`output/archive/Idiap_runtime_run30_s_20261125/audit.json`):** chạy `first-600s-5fps.avi` (3.000 khung hình) bằng `yolov8s_trafficcam_run30_best.pt` với đầy đủ vùng/vạch/đèn hoàn tất **`3.000/3.000` khung** trong **`849,001s` (`3,534 FPS` CPU)**, RSS đỉnh **`532,6 MiB`**, `16.305` quan sát, `unknown_signal_frames = 3.000` -> `0` báo nhầm đèn đỏ và `37` cảnh báo `wrong_way`.
- **Kiểm thử, kiểm toán Phương án 1 & đóng gói bàn giao (cập nhật 26/11/2026):** sau khi hoàn tất rà soát `model-data-auditor` (`docs/history/MODEL_DATA_BUG_AUDIT_20261125.md`) và sửa các lỗi Priority 1–2 (`engine.py`, `pipeline.py`, `store.py`, `app.py`, `app.js`, `annotate.js`, `scripts/*`, notebook Colab), toàn bộ suite đạt `274/274` unit test Python (`9` test hồi quy mới trong `tests/test_audit_regressions.py`), `5/5` test JS, `validate_event_test_manifest.py` hợp lệ (`locked=false`, 5 ứng viên chờ xác nhận chính thức ngoài công cụ); cập nhật quyển báo cáo Word `output/archive/H02_Ban_thao_bao_cao_20261125.docx` và gói mã nguồn `output/archive/TrafficLab_Source_20261125.zip`.

**Hoàn tất thu hồ sơ Colab `run30`, so sánh n/s, chạy video trọng số mới và cập nhật báo cáo:**
- **Thu đủ hồ sơ Colab (`run30-20261125T024123Z`):** đã tải đủ 34 tệp về `output/archive/Colab_Run30_20261125/`, xác minh khớp SHA-256 cho cả `yolov8n/weights/best.pt` (`60dcc082...`) và `yolov8s/weights/best.pt` (`0ac98a6b...`), cài đặt vào `models/yolov8n_trafficcam_run30_best.pt` và `models/yolov8s_trafficcam_run30_best.pt`. Cả hai mô hình đều chạy đủ 30/30 epoch (tốt nhất tại epoch 20).
- **So sánh n/s (`evaluate_detectors.py` CPU):** trên `val` (137 ảnh NoidaSW), `YOLOv8s` đạt `mAP50=0,985 / mAP50-95=0,836` (vượt `YOLOv8n` `0,966 / 0,791`, đặc biệt xe máy `0,750` so với `0,695`). Trên `diagnostic-test` (75 ảnh UCF góc máy lạ), `YOLOv8s` đạt `mAP50=0,326 / mAP50-95=0,175` so với `0,078 / 0,032` của `YOLOv8n`. Trên 360 khung Quang Trung (CPU), `YOLOv8n` đạt `6,671 FPS` còn `YOLOv8s` đạt `3,958 FPS` nhưng phát hiện nhiều hơn `+52,8%` lượt xe máy (`2.960` so với `1.937`). Chọn `YOLOv8s_run30` làm trọng số ưu tiên về chất lượng. [Bảng so sánh chi tiết](DETECTOR_COMPARISON.md).
- **Chạy video với trọng số mới (`New_weights_followup_20261125_120154`):** trên Medical Drive (217 khung), cả `n` và `s` đều phát 1 cảnh báo đi ngược chiều (`15,7s` và `16,5s`). Trên NJIT bình thường (60 khung), cả hai đều `FP=0`. Trên NJIT ngược chiều, IIHS vượt đỏ và Friant TE03 vẫn `0` cảnh báo do đứt chuỗi theo dõi / trạng thái đèn `unknown` ngay trước vạch.
- **Kiểm thử & hồ sơ:** `253/253` test phần mềm đạt trong `29,998s` (`work/logs/tests-20261125-final.log`); `validate_event_test_manifest.py` hợp lệ (`locked=false`, 5 ứng viên chờ duyệt đầy đủ). Đã cập nhật bản thảo Word `output/archive/H02_Ban_thao_bao_cao_20261125.docx` và gói mã nguồn `output/archive/TrafficLab_Source_20261125.zip`.

**Sau lượt Colab:** đã quan sát marker `BOTH_MODELS_TRAINING_COMPLETE` tại `run30-20261125T024123Z`; biểu đồ YOLOv8s ghi đủ 30 epoch. Log validation best.pt của s: Precision=0,974, Recall=0,954, mAP50=0,985, mAP50–95=0,834 trên 137 ảnh/919 hộp. Chưa tải CSV/checkpoint, chưa xác minh số epoch n, chưa tích hợp trọng số mới vào ứng dụng. Manifest sự kiện kiểm tra lại: hợp lệ nhưng chưa khóa, 5 ứng viên/0 accepted/0 nhãn test. Tiếp theo thu hồ sơ run, so sánh n/s và chạy lại video phát triển trước đánh giá độc lập. [Bản lưu tiến độ và review sau huấn luyện](history/COLAB_RUN30_REVIEW_20261125.md).

Đã thử thêm ngữ cảnh NJIT 10 giây với cả n/s và toàn cảnh ngày IIHS với đầu đèn bên phải. Cả ba lượt hoàn tất nhưng chưa phát cảnh báo mục tiêu. Đã xác định thêm hiện tượng nhận xe thành truck/bus và khung unknown ngay trước lúc cắt vạch. Notebook 30 epoch đã có patience=10 và phiên bản script đồng bộ, có kiểm tra giữ tham số khi resume. [Chẩn đoán và cấu hình](history/CONTEXT_FOLLOWUP_20261125.md).

Đã thêm đoạn bình thường NJIT dài 4 giây và chạy cơ sở YOLOv8n qua H02 trên ba bản trích có nhãn. Đọc lại đủ 104 khung. Lượt này bỏ sót hai sự kiện, không có cảnh báo nhầm trên đoạn bình thường. Đã khoanh vùng mất chuỗi quan sát xe NJIT và đọc sai màu đèn IIHS. ROI đầu đèn bên phải chặt hơn đọc đỏ 28/31 khung trong khảo sát riêng. Đây là số đo trên bộ phát triển ngắn, chưa là điểm test cuối. [Kết quả và chẩn đoán](history/REVIEWED_CLIPS_BASELINE_20261125.md).

Đã có thêm một nhãn đối chiếu vượt đèn đỏ cho xe đỏ trong đoạn IIHS ngày số 3. Xem đủ 31 khung bản trích, kiểm tra hai đầu đèn và ảnh trước/sau điểm cắt. Mốc 0,634 giây bản trích tương ứng 1,301 giây đoạn ngày. Cùng nhãn NJIT trước đó, hiện có ví dụ gán thời gian/vị trí cho cả hai hành vi; tập test cuối vẫn cần đoạn bình thường và thêm mẫu. [Hồ sơ vượt đỏ](history/IIHS_TEMPORAL_REVIEW_20261125.md).

Đã duyệt từng khung của một đoạn ngắn NJIT camera 1 và lưu một nhãn đối chiếu đi ngược chiều. Bản trích gồm 13 khung giữ nguyên điểm ảnh, kết thúc trước lớp khung cảnh báo tác giả xuất hiện. Nhãn tại 0,733 giây bản trích ứng với 5,733 giây nguồn. Hồ sơ chỉ xác nhận đoạn ngắn đã xem, toàn bộ clip và tập test chính vẫn cần rà soát. Bộ kiểm thử đạt 252/252. [Nhãn, ảnh và giới hạn](history/NJIT_TEMPORAL_REVIEW_20261125.md).

## Ngày 24/11/2026

Đã tìm và tải thêm hai video đi ngược chiều ban ngày từ NJIT, tổng 1.754 khung, cùng video camera vượt đèn đỏ IIHS dài 20,72 giây. Đã tách ba cảnh ngày của IIHS thành clip riêng và giữ ánh xạ về nguồn. Có năm clip ứng viên mở trực tiếp trên máy; cần gán nhãn thời điểm/vị trí và liên hệ đèn–làn trước khi chấm. Các video NJIT có lớp cảnh báo tác giả. [Video, ảnh và điều kiện sử dụng khi đo](history/TEST_VIDEO_CANDIDATES_20261124.md).

Bước chốt video test đã sàng lọc thêm năm cửa sổ OTA chưa dùng. Ảnh gốc ở giữa cả năm cửa sổ đều là cảnh đêm, nên loại theo phạm vi ban ngày của đề cương. Đã lưu ID, giây UTC, frame và hash ảnh; chưa thêm nhãn test mới. Bộ kiểm thử đạt 248/248 trong 23,772 giây. [Ảnh và danh mục loại](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-năm-cửa-sổ-ota-còn-lại-ngày-24112026).

Đã kiểm tra lại lịch sử huấn luyện khi rà soát biểu đồ epoch. Lượt cục bộ có cấu hình 30 epoch trên CPU nhưng `results.csv` chỉ ghi epoch 1, thời gian tích lũy 1.726,42 giây. Lượt Colab 3 epoch đã xác minh trước đó thuộc thí nghiệm riêng. Chưa có log đủ 30 epoch được xác nhận. Đã bổ sung công cụ vẽ loss và mAP từ CSV, thêm ô hiển thị biểu đồ vào notebook cục bộ. [Biểu đồ lượt local30 hiện có](../output/archive/Training_Plots_20261124/local30-yolov8n/training-curves.png) · [Mã vẽ](../scripts/plot_training.py).

Đã chạy trọn chuỗi H02 trên clip Friant TE03. ID 12 bám xe sedan bạc và điểm đáy hộp cắt vạch nháp ở khoảng 1,800–1,833 giây. Bộ đọc đèn trả chưa xác định tại thời điểm này nên luật bỏ qua, tác vụ hoàn tất với 0 cảnh báo. Đã đọc lại đủ 251 khung đầu ra, đạt 6,935 FPS trên CPU. Bộ kiểm thử đạt 248/248. [Ảnh, quỹ đạo và nguyên nhân chưa phát cảnh báo](history/FRIANT_PIPELINE_20261124.md).

Đã tải thêm video Jackson 62 giây, khớp checksum tác giả và giải mã đủ 1.861 khung. Bộ đọc đèn giữ đúng ROI và ngưỡng cũ: 4/4 mốc đỏ trả đỏ, 3/3 mốc vàng trả chưa xác định, 7/8 mốc xanh trả xanh. Đây là khảo sát pha đèn ở một bản ghi khác cùng camera, góp thêm tình huống lỗi cho Chương 3. [Video và số đo](history/SIGNAL_PHASE_COMPARISON_20261122.md#bổ-sung-bản-ghi-jackson-ngày-24112026).

Đã chạy thêm hai mô hình huấn luyện sẵn trên ca xe xa Medical Drive. Hộp xe theo tác giả có trung vị chỉ khoảng 9,6 × 7,7 pixel. Tại 70 mốc đối chiếu, YOLOv8n và YOLOv8s giữ hộp theo dõi chồng IoU ít nhất 0,5 ở 17 và 19 mốc. Phép khảo sát này giúp chỉ ra giới hạn khi xe quá nhỏ; hộp tác giả cần được rà soát thủ công trước khi dùng làm nhãn đánh giá. Bộ kiểm thử đạt 248/248 trong 26,257 giây. [Chi tiết ca xa](history/MEDICAL_DIAGNOSTIC_20261124.md#ca-xe-xa-và-giới-hạn-quan-sát).

H02 đã tạo một cảnh báo đi ngược chiều trên video thật Medical Drive, tại giây 14,6 của đoạn dẫn xuất. Đã kiểm tra đúng xe tối màu qua sáu ảnh đối chiếu hộp dự đoán với ID của tác giả. Tác vụ xử lý đủ 217/217 khung, có ảnh và clip trước/sau cảnh báo, đạt 6,388 FPS trên CPU. Camera này đã được dùng để cấu hình vùng nên phục vụ phân tích Chương 3. Tập test độc lập cho hai hành vi vẫn cần hoàn thiện. [Kết quả chạy và giới hạn](history/MEDICAL_DIAGNOSTIC_20261124.md).

Đã đối chiếu đủ 69 khung của clip thử FETV 002_014 với video gốc và xác định phép quy đổi vị trí xe sau khi cắt ảnh. Có thể tra ngược một cảnh báo về đúng khung nguồn để rà soát. Ví dụ xe máy đỏ vẫn ở tập phân tích do hướng hợp lệ của nhánh đường chưa được xác minh độc lập. [Bảng đối chiếu và cách quy đổi](history/FETV_001_DIRECTION_20261121.md#đối-chiếu-ví-dụ-tác-giả-ở-camera-002).

## Ngày 23/11/2026

Đã sàng lọc ba nguồn thay thế cho tập sự kiện: pNEUMA Vision, inD và CityFlowV2. URL Zenodo của pNEUMA Vision đọc được 256 byte đầu (HTTP 206), nhưng bộ chỉ có ảnh lấy mỗi 10 khung và chưa có lịch pha đèn đi kèm, nên chưa tải gói 4,73 GB. Chưa có nhãn sự kiện mới. [Bảng sàng lọc và căn cứ](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-nguồn-thay-thế-trước-khi-tải-lớn).

Đã đối chiếu nhãn D của Idiap với 107 ảnh lấy theo giây trong cửa sổ 36:08–37:54: xe đi vào khu vực dành cho người đi bộ, chưa đủ căn cứ làm mẫu dương hoặc âm H02. Đã xác định giấy phép video NGSIM Lankershim từ danh mục riêng (CC BY-SA 4.0); URL tải ZIP vẫn trả HTTP 403. [Minh chứng Idiap](history/IDIAP_TRAFFIC_JUNCTION_20261123.md) · [Hồ sơ nguồn NGSIM](H02_EVENT_ACCEPTANCE_STATUS.md).

Đã thêm `--coverage-only` để kiểm kê nhãn đã duyệt theo mốc 30 vượt đỏ, 30 ngược chiều và 30 đoạn bình thường trước khi chạy mô hình. Hồ sơ ứng viên chưa duyệt bị từ chối khi chạy thử. Đã xác định danh mục video Lankershim của FHWA, nhưng hai điểm truy cập trả HTTP 403; chưa có mẫu test mới. [Hướng dẫn kiểm kê](EVENT_ANNOTATION.md#chấm-cùng-hồ-sơ-duyệt-video) · [Nguồn](H02_EVENT_ACCEPTANCE_STATUS.md).

Công cụ đánh giá đã đọc được hồ sơ duyệt toàn bộ video do giao diện gán nhãn xuất ra. Nhờ đó báo cáo giữ được cả các video đã duyệt có 0 sự kiện và đếm cảnh báo phát sinh trên các video này là báo nhầm. Hàng đợi ca chưa rõ của dự án đã được thử trực tiếp và bị từ chối khi dùng làm nhãn chuẩn. Đã chạy đạt 247 kiểm thử phần mềm. [Quy trình chấm](EVENT_ANNOTATION.md#chấm-cùng-hồ-sơ-duyệt-video).

Đã chọn hai nguồn để kiểm chứng quy tắc giao thông. Utah có video và nhật ký pha đèn theo nút giao; Lankershim có sơ đồ hướng làn do FHWA công bố. Việc tải mẫu Utah hiện gặp HTTP 403. Chưa có sự kiện mới đủ căn cứ để đưa vào phép đo F1. [Kết quả rà soát nguồn](H02_EVENT_ACCEPTANCE_STATUS.md).

Hệ thống đã xử lý liên tục 10 phút video giao thông thật của Idiap trên CPU với YOLOv8n huấn luyện sẵn và ByteTrack. Ở đầu vào 360 × 288 và 5 khung/giây, tác vụ mất 6 phút 22 giây. Đã đọc lại đủ 3.000 khung đầu ra và đối chiếu từng mốc thời gian. Để đánh giá độ chính xác của hai cảnh báo, nhóm còn cần mẫu vượt đèn đỏ, đi ngược chiều và lưu thông bình thường có căn cứ độc lập. Nhãn dừng quá vạch của Idiap chưa đủ để kết luận vượt đèn đỏ. [Kết quả, ảnh và hồ sơ nguồn](history/IDIAP_TRAFFIC_JUNCTION_20261123.md).

Đã sàng lọc 51 clip FETV ở ba nhóm 005, 016, 019. Ba đoạn xem kỹ của nhóm 019 cùng camera và nằm trong khoảng hơn ba phút theo đồng hồ trên ảnh, giữ chung nhóm nguồn. Chưa bổ sung sự kiện đủ căn cứ đánh giá. [Quyết định và ảnh đối chiếu](H02_EVENT_ACCEPTANCE_STATUS.md#sàng-lọc-bổ-sung-ba-nhóm-fetv-ngày-23112026).

Đã chạy bản gốc VnTraffic 1080p qua pipeline YOLOv8n/ByteTrack trên CPU, kiểm tra đủ 510 khung đầu ra, đạt 6,111 FPS và RSS lớn nhất quan sát 1.063,8 MiB. Đã đối chiếu nguồn cho bài thử dài; lượt này đo trên 17 giây. [Kết quả và tình trạng bài thử 10 phút](history/RUNTIME_SOURCE_REVIEW_20261123.md).

## Ngày 22/11/2026

Đã bổ sung ảnh phóng vùng đèn đang chọn trên khung đầu video, kèm kích thước vùng ảnh và tên vùng đường gắn với đèn trong cấu hình. Khi đổi nguồn, giao diện xóa ảnh xem trước cũ. Kiểm tra trên Chrome với bản ghi Friant đã thử tải video, chuyển giữa hai đèn, lưu cấu hình và quay về video thử chỉ theo dõi. Ảnh phóng là công cụ kiểm tra bằng mắt. Người dùng vẫn cần xác minh đầu đèn thực tế điều khiển đúng làn. [Ảnh giao diện đã kiểm tra](../work/signal-preview-verified.png) · [Nhật ký 246 kiểm thử](../work/logs/tests-signal-preview-20261122.log).

Thử chuyển tọa độ đầu đèn sang đoạn Friant quay ở thời điểm khác: trên video4, cấu hình video6 lấy nhầm nền nhưng vẫn trả đỏ 13/18 mốc. Kiểm tra khớp ảnh đã chặn cả 13 mốc đó, đồng thời từ chối cả cấu hình video3 gần đúng đầu đèn. Đã ghi nhận giới hạn tái sử dụng tọa độ khi khung hình thay đổi. [Kết quả kiểm tra chéo giữa các clip](history/SIGNAL_POSITION_PILOT_20261122.md#chuyển-cấu-hình-sang-đoạn-quay-khác-ở-friant).

Đã thử hai cách dùng vị trí bóng sáng. Chia đều hộp đèn chặn hai mốc vàng bị nhầm đỏ nhưng làm mất thêm năm mốc đỏ. Đặt tâm từng bóng theo camera khớp 78/78 mốc ngoài các khung đặt tâm, nhưng vẫn trả đỏ ở một khung chuyển pha mà người xem chưa thể xác định. Tiếp tục giữ ở mức thử nghiệm và cần kiểm tra phiên độc lập. [Kết quả, dữ liệu và cách tái lập](history/SIGNAL_POSITION_PILOT_20261122.md).

Đã đối chiếu bộ đọc đèn trên 79 mốc của Quang Trung và Jackson. Tại Jackson có hai mốc trong cùng một pha vàng được trả về đỏ. Tại Quang Trung, ba mốc vàng trong bảng chính đều trả chưa xác định. Đã lưu bảng màu và ảnh theo từng mốc để so sánh ở Chương 3. [Phân tích màu đèn](history/SIGNAL_PHASE_COMPARISON_20261122.md). QA đã sửa hai lỗi về nối quỹ đạo qua pha đèn và chuẩn hóa ID đèn; [246/246 kiểm thử đạt](QUALITY_REPORT.md).

Đã chạy bộ đọc đèn H02 trên 91 khung của TE03 với cấu hình nháp hiện có. Tất cả trả về `unknown`. Đã lưu ảnh đèn, số đo từng khung và lý do giữ clip ở nhóm ca khó. [Phân tích tín hiệu TE03](H02_EVENT_ACCEPTANCE_STATUS.md#đối-chiếu-bộ-đọc-đèn-với-te03-ngày-22112026). Kiểm thử phần mềm đạt [244/244](../work/logs/tests-20261122-te03.log).

## Ngày 21/11/2026

**Minh họa hai luật H02.** Đã dựng hai hình từ khung video, cấu hình vùng thực tế và nhật ký theo dõi. [TE03 ở 1,60–1,90 giây](../output/archive/H02_event_figures/TE03.png) cho thấy xe con màu bạc tiến tới vạch nháp. [FETV ở 3,33–4,00 giây](../output/archive/H02_event_figures/FETV_ID84.png) cho thấy xe máy vẫn hiện trong ảnh khi ByteTrack mất ID 84. Cả hai phục vụ phân tích tình huống khó. [Điều kiện chấp nhận từng clip để đánh giá](H02_EVENT_ACCEPTANCE_STATUS.md).

**Thử định vị biển trên ô tô.** Đã xem 54 khung của camera 10 và đánh dấu sáu vùng biển trước trên hai xe. Kiểm tra độc lập xác nhận sáu ảnh cắt khớp pixel video gốc. Trên sáu khung đã chọn, YOLOv8n pretrained khoanh ô tô, sau đó OpenCV tìm thành phần sáng có dạng ngang ở nửa dưới từng hộp xe. Hộp tham chiếu chỉ dùng đối chiếu sau dự đoán. Ở khung 53, một vùng đề xuất chồng lên hộp tham chiếu xe đỏ với IoU 0,680. Ở các khung 27, 32, 37, 45 và 49, IoU cao nhất bằng 0. Mỗi khung chỉ đánh dấu một biển mục tiêu, các xe khác chưa được gán nhãn đầy đủ. Kết quả này mô tả lượt khảo sát có chọn mẫu, chưa cho phép tính độ chính xác chung hoặc xác nhận chuỗi ký tự. [Ảnh và hộp nháp](../output/archive/Plate_source_review/cam10_followup/README.md) · [Tọa độ mọi vùng đề xuất](../output/archive/Plate_source_review/cam10_proposals/proposals.json) · [Mã chạy thử](../work/cam10_plate_proposals.py) · [Kiểm tra nguồn VNLP](history/VNLP_SOURCE_REVIEW.md).

Đã chạy bổ sung YOLOv8s pretrained trên hai clip Quang Trung để so với YOLOv8n. Cùng 360 khung, tốc độ gộp trên CPU i5-8350U đạt 6,900 FPS (n) và 3,804 FPS (s) trong chế độ phát hiện và theo dõi. Tổng thời lượng nguồn của phép so sánh là 12 giây. [Bảng thời gian và điều kiện đo](DETECTOR_COMPARISON.md#tốc-độ-ứng-dụng-trên-hai-đoạn-quang-trung). Bộ kiểm thử sau thay đổi công cụ chạy đạt [244/244 trong 23,199 giây](../work/logs/tests-20261121-tracking-compare.log).

Đã đối chiếu nhãn train/validation của gói Colab. Tập validation chỉ gồm nhóm NoidaSW, có 495 hộp ô tô và 424 hộp xe máy. Trung vị chiều cao hộp tương đối của mỗi lớp ở validation lớn gấp khoảng 3,8 và 4,3 lần so với train. Đã đưa giới hạn này vào phần diễn giải mAP của Chương 3. [Phân tích detector](DETECTOR_COMPARISON.md#phạm-vi-của-kết-quả-validation) · [Bảng đếm theo nguồn và lớp](../output/archive/TrafficCAM_Split_Review_20261119/pilot_label_heights_by_group.csv). Kiểm tra lại phần mềm đạt 244/244 trong 27,079 giây. [Nhật ký](../work/logs/tests-20261121-chapter3.log).

Đã tải bốn video bổ sung từ Zenodo, kiểm tra checksum và giải mã 9.194 frame. `video4.mp4` và `video6.mp4` trùng các đoạn của TE04, nên giữ cùng nhóm và không cộng thêm mẫu test. Đã thu hẹp cửa sổ xem lại TE03 tới 1,7–1,9 s và ghi 10 ca khó có minh chứng cho Chương 3. [Kết quả đối chiếu video](history/EVENT_CANDIDATES_20261119.md#kiểm-tra-bổ-sung-ngày-21112026) · [Mười tình huống khó](QUALITY_REPORT.md#mười-tình-huống-khó-trên-video-cho-chương-3) · [Đối chiếu detector](DETECTOR_COMPARISON.md).

Đã rà soát 41 mẫu clip FETV nhóm 001, giải mã lại 4 clip chọn lọc và ghi mốc cho các trường hợp hai hướng đi qua hai phía dải phân cách. Đã tải và giải mã thêm hai video từ nguồn nghiên cứu đi ngược chiều, tổng 10.997 frame. Một tệp có timestamp lùi và cả hai đang chờ căn cứ về quyền media và hướng hợp lệ. Chưa bổ sung GT. Kiểm thử phần mềm ngày 21/11 đạt **244/244**. [FETV 001](history/FETV_001_DIRECTION_20261121.md) · [Nguồn bổ sung](history/WRONG_WAY_SOURCE_REVIEW_20261121.md) · [QA](QUALITY_REPORT.md).

Đã xác minh trên Colab lượt pilot 3 epoch của YOLOv8n và YOLOv8s trên Tesla T4, đối chiếu SHA-256 hai trọng số với báo cáo Drive. Trên cùng 137 ảnh validation/919 bbox, mAP@0.50 lần lượt là **0,9631 / 0,9557** và mAP@0.50:0.95 là **0,7790 / 0,7975**. Đây là kết quả detector cho Chương 3. Test độc lập và F1 sự kiện vẫn chờ dữ liệu đủ căn cứ. [Nhật ký và đường dẫn báo cáo](history/COLAB_PILOT_20261119.md#colab-run-and-verification--updated-21-november-2026).

Đã chạy YOLOv8n pretrained và ByteTrack trên CPU cho hai đoạn Quang Trung, mỗi đoạn 6 giây. Mỗi video kết quả đọc lại đủ 180/180 frame. Tốc độ xử lý đạt 5,538 FPS (A) và 9,149 FPS (B). Hai đoạn cùng bản ghi, chỉ chạy phát hiện/theo dõi; chưa dùng để đánh giá độ chính xác hoặc nghiệm thu 10 phút. [Kết quả và video](history/QUANGTRUNG_TRACKING_PILOT.md).

Nhánh FETV tiếp theo đã đối chiếu năm bảng ảnh nhóm 004 và rà soát xe rẽ phải trong clip `004_008`. Không đọc được hướng cho phép của làn sau khi rẽ: giữ đoạn này làm ví dụ khó, không đưa vào GT. [Bằng chứng theo frame](history/FETV_DIRECTION_FOLLOWUP.md). QA bổ sung bốn ca kiểm thử chuyển vùng; toàn bộ 243 kiểm thử đạt.

Đã kiểm tra hình ảnh của 6 clip thuộc nhóm FETV 006 và trích chuỗi frame chi tiết ở 2 clip. `006_035` có xe đi về hai hướng ở hai phía đảo: dùng làm ví dụ cần cấu hình vùng riêng, chưa xác minh sự kiện đi ngược chiều hay đoạn âm tính. [Bằng chứng theo frame và quyết định sử dụng](history/FETV_MEDIAN_20261120.md).

## Đã đóng gói Colab và rà soát split/video sự kiện

- Đã tạo ZIP chạy Colab **973.793.922 byte (~929 MiB)**: `output/archive/TrafficCAM_Colab_Pilot_20261119/trafficcam-colab-pilot.zip`. Có đủ 2.257 ảnh/nhãn, scripts, notebook, YAML tương đối, manifest và minh chứng chuyển đổi. Hash/CRC/inventory 4.560 file được kiểm tra lại. [Hướng dẫn tái lập và kết quả pilot](history/COLAB_PILOT_20261119.md).
- Agent split kiểm tra clock/scene và 15 cặp tương đồng, phát hiện nguồn full/first có thể cách nhau vài giây dù ID khác. Không đủ bằng chứng tách phiên độc lập để đạt 70/15/15. Giữ 2.257 ảnh/ratio 90,6/6,1/3,3 làm diagnostic exception, không hạ mục tiêu đề cương. Tính toàn bộ 729 cách gán 6 nhóm cho thấy gần nhất 79,00/10,72/10,28%, chưa kích hoạt. Chi tiết [TRAFFICCAM_SPLIT_DECISION_20261119.md](history/TRAFFICCAM_SPLIT_DECISION_20261119.md).
- Nhánh event đã decode **15.910 frame** của 5 video, xem 25 sheet theo giây và các crop. Có 4 cửa sổ review cụ thể; TE03/video3.mp4 là ứng viên cấu hình hình học, **0 GT event verified**. Hai video tối không ưu tiên, compilation có cảnh trùng TE03; QuangTrung vẫn uncertain. Draft hình học không dùng trực tiếp chạy sự kiện. [EVENT_CANDIDATES_20261119.md](history/EVENT_CANDIDATES_20261119.md).
- **239/239 test phần mềm đạt trong 24,111 giây**. Chuẩn bị ZIP là đầu ra mới, không phải train chính thức hoặc bằng chứng mAP/F1. Sinh viên có thể upload ZIP lên Drive và chạy pilot theo hướng dẫn; không cần tự chuẩn bị thêm dữ liệu.

## Đã vượt mốc số lượng: 2.257 ảnh có nhãn YOLO

- Tải đủ **2.024 cặp frame0 JPG/JSON** từ ba partition first-frame, không lấy ảnh không nhãn để đếm. Body **1.600.541.540 byte**, 2.020 hash JPG unique; **1.993 hash mới** so Fully_annotate. Đầu vào ở `data/raw/trafficcam-firstframes-v1/`.
- Agent QA mở 57 overlay sheets phủ toàn bộ ảnh mới và các ảnh đại diện, kiểm tra 34.080 shape; chọn **980 ảnh mới** sau lọc. Giữ đủ 1.277 ảnh đã chọn trước, loại trùng và ghép thành **2.257 ảnh / 43.807 bbox (25.838 car + 17.969 motorcycle)** tại `data/staging/trafficcam-combined-review-v1/`.
- **Số lượng ảnh đã vượt 2.000 thêm 257 ảnh**, không còn khoảng thiếu số ảnh. Kiểm tra labels, manifest/YAML, mọi dòng bbox, hash ảnh/nhãn gốc và nguồn split đều đạt. **231/231 test phần mềm đạt trong 23,678 giây**. Chưa train bộ ghép.
- Split hiện tại **2.045 train / 137 val / 75 diagnostic-test**, khoảng **90,6% / 6,1% / 3,3%**, chưa gần mục tiêu 70/15/15. Giữ để truy vết diagnostic; trước huấn luyện chính thức cần chốt lại split theo nhóm nguồn hoặc bổ sung nguồn đánh giá, không random ảnh cùng phiên để đạt tỷ lệ.
- 1.029 thư mục publisher / 6 grouping units không đồng nghĩa số video gốc độc lập được xác minh. Mốc ≥20 video, final test và GT hai sự kiện còn riêng. Không tăng lô 30 ảnh sinh viên tự gán. Chi tiết [TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md](history/TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md).
- Nhánh alias đã kiểm tra Motor Bike/Moterbike/Bike thực: đề xuất có thể phục hồi 28 ảnh thêm, nhưng **chưa tích hợp vào gói 2.257 ảnh**; Bike không ánh xạ chung vì có bicycle và loại xe khác. Xem [TRAFFICCAM_ALIAS_REVIEW_20261119.md](history/TRAFFICCAM_ALIAS_REVIEW_20261119.md).

## Đã thu toàn bộ 2.340 cặp; gói YOLO tăng lên 1.277 ảnh

- Tải đủ bản Fully_annotate chính chủ: **2.340 JPG/JSON / 78 thư mục**, giữ ZIP gốc **2.020.305.572 byte** tại `data/raw/trafficcam-full-v1/`. CRC, giải mã ảnh, dimensions và hash đạt. Có 2.338 JPG unique, **2.032 JPG unique mới** so với toàn bộ raw trước, hai ảnh lặp trong archive.
- Agent QA xem đủ 78 contact sheets và đại diện 8 cảnh, kiểm tra 65.791 shape. Gói thực `data/staging/trafficcam-full-review-v1/`: **1.277 ảnh / 31.963 bbox (17.172 car + 14.791 motorcycle)**. Split **1.086 train / 116 val / 75 diagnostic-test**, giữ nguồn và nhãn tác giả.
- Loại 1.063 frame (8 imagePath không khớp, 136 bbox không hợp lệ, 919 thêm do coverage/taxonomy). Chuyển bbox có opt-in extent-only: 176 bbox mục tiêu từ polygon topology lỗi nhưng extent hợp lệ, không clip/sửa tọa độ; 153 bản ghi nhãn lặp chính xác được loại có ghi vết. Theo dõi mọi shape trong transformations.json, không sửa geometry vùng giám sát.
- Cả validator labels/manifest và kiểm tra độc lập bbox/hash/split đạt. **226/226 test phần mềm đạt trong 25,337 giây**. Chưa huấn luyện gói 1.277 ảnh; số đo diagnostic trước chỉ thuộc gói 7 ảnh.
- Còn **723 ảnh** so mốc 2.000 đã chọn. 49 thư mục selected / 5 nhóm cảnh không tự chứng minh 49 video gốc độc lập; vẫn cần đối chiếu yêu cầu ≥20 video, không phải 20 camera. Chưa có GT vi phạm mới. Tiếp theo bổ sung nguồn/partition có nhãn phù hợp, không cộng ảnh raw bị giữ lại để báo đủ.
- Báo cáo [TRAFFICCAM_FULL_REVIEW_20261119.md](history/TRAFFICCAM_FULL_REVIEW_20261119.md); số ảnh 1.277 là bản giao cuối, thay các bản trung gian superseded trong output.

## Mở rộng từ 7 lên 137 ảnh đã chuyển nhãn

- Hoàn thành **300 cặp JPG/JSON từ 30 thư mục video**, 10 frame trải đều/thư mục, 300 hash JPG khác nhau. Đã phục hồi 252 cặp lưu trước và tải tiếp 48, không ghi đè nguồn. Body toàn lượt **251.194.941 byte**; 285 ảnh mới so với các gói raw cũ, 15 trùng mẫu trước.
- Agent QA rà soát 300 thumbnail overlay và mẫu rõ theo 8 cảnh, kiểm tra toàn bộ **6.825 polygon**. Giữ **137 ảnh / 2.273 bbox (1.338 car + 935 motorcycle)** tại `data/staging/trafficcam-expanded-review-v1/`. Chia **90 train / 32 val / 15 diagnostic-test** theo nhóm nguồn, giữ lịch sử split cũ.
- Loại 163 frame: 58 hình học lỗi, 4 thêm do nhãn trùng, 101 thêm do coverage/taxonomy chưa rõ. Không sửa hoặc tự bỏ đối tượng trong ảnh để giữ ảnh. Nhãn tác giả/ảnh gốc giữ nguyên; batch review là của agent, không gọi là kiểm chứng người gán độc lập.
- Kiểm tra labels và manifest/YAML đạt. **217/217 test phần mềm đạt trong 19,512 giây**. Chưa chạy train trên bộ 137 ảnh; kết quả train 1 epoch trước là của gói 7 ảnh.
- Gói có 17 thư mục và 5 nhóm cảnh; **H02 yêu cầu ≥20 video, không phải 20 góc camera**. Còn thiếu 1.863 ảnh so với mốc 2.000, số video gốc độc lập cần đối chiếu. Chi tiết [TRAFFICCAM_EXPANDED_REVIEW_20261119.md](history/TRAFFICCAM_EXPANDED_REVIEW_20261119.md).

## Đã chạy chẩn đoán huấn luyện thật hai mô hình

- Đã tải thêm **15 cặp TrafficCAM đa cảnh**, không lỗi, body **13.933.236 byte**. Công cụ nay có chọn luân phiên prefix, trải thư mục, loại video đã tải và dừng sau hai lỗi kết nối liên tiếp; prefix không tự chứng minh camera độc lập.
- QA mở 15 cặp overlay/embedded, kiểm tra 426 polygon. Loại 8 frame: 2 polygon tự giao, 1 frame có 50 cặp nhãn trùng chính xác, 5 frame coverage chưa phù hợp. Giữ **7 ảnh/84 bbox (43 car, 41 motorcycle)** thuộc 4 nhóm cảnh: **3 train / 2 val / 2 diagnostic-test**. Gói `data/staging/trafficcam-diverse-review-v1/`, khác gói train-only trước.
- **YOLOv8n và YOLOv8s đã fine-tune thật 1 epoch trên CPU**, batch 2, imgsz 640, seed 42, dùng pretrained local. Cả hai completed, có best/last/epoch0 và hồ sơ tại `output/archive/TrafficCAM_Diagnostic_20261119/`. Đây là diagnostic trên 3 ảnh train, chưa phải phiên huấn luyện chính thức theo quy mô H02.
- Script đánh giá detector đã chạy thật trên **val 2 ảnh/15 bbox**, cùng tham số và split: mAP@0.5 n=0,419744; s=0,228539. Chỉ là kiểm tra quy trình trên gói rất nhỏ, không suy ra mô hình tốt hơn hay đạt mục tiêu. Test 2 ảnh chưa được chấm và không phải final H02 test. Không có chỉ số sự kiện.
- QA độc lập kiểm tra 28 đích SHA-256 và đọc 6 checkpoint CPU, đúng hai lớp. Best/last được Ultralytics finalize strip optimizer nên sidecar lúc save có hash cũ; completion receipt khớp bytes sau finalize. **211/211 test phần mềm đạt trong 21,619 giây** ở lượt coordinator.
- Chi tiết: [TRAFFICCAM_DIVERSE_REVIEW_20261119.md](history/TRAFFICCAM_DIVERSE_REVIEW_20261119.md), [TRAFFICCAM_DIAGNOSTIC_20261119.md](history/TRAFFICCAM_DIAGNOSTIC_20261119.md). Bước tiếp theo là mở rộng dữ liệu theo nhóm đã rà soát, kiểm tra coverage/duplicate trước tăng số ảnh, đồng thời xây GT video sự kiện; chưa đạt ≥2.000 ảnh/≥20 video hoặc GT 30+30+30.

## Gói TrafficCAM thực — cập nhật mới nhất

- Theo làm rõ của sinh viên: phục vụ đồ án học thuật nội bộ; không gửi thư hoặc chờ phản hồi tác giả để tiếp tục chuẩn bị dữ liệu. Điều kiện chưa biết ghi `unknown`, giữ nguồn/attribution; không tự nhận đã có giấy phép.
- Ba agent đã thực hiện acquisition, converter và QA mẫu. Đã mở rộng tải chọn lọc theo video và thêm `scripts/import_trafficcam.py` chuyển LabelMe polygon → YOLO, giữ nhãn tác giả và nguồn gốc.
- Acquisition dự kiến 78 cặp; thực nhận **6 cặp từ 6 thư mục** rồi lỗi mạng, **72 cặp chưa tải được**. Body thực đọc **6.221.274 byte** trong trần 200 MB; kết quả partial ở `data/raw/trafficcam-multivideo-review-v1/`. Không cộng 78 thư mục thành dữ liệu đã tải.
- QA mở đủ 6 overlay, kiểm tra 295 polygon: 1 LMV tự giao, loại cả frame; **5 ảnh / 109 car + 94 motorcycle = 203 bbox** được đưa vào `data/staging/trafficcam-six-review-v1/`. Cùng góc camera nên gom một nhóm train, val/test trống; chưa đủ gói chạy huấn luyện. Mapping LMV→car là quy ước tạm cho đúng các ảnh đã rà soát, không phải toàn dataset.
- **207/207 test đạt trong 20,519 giây** ở lượt coordinator. Kiểm tra labels thực đạt, kiểm tra dataset chủ động từ chối val/test trống. Chưa train hoặc có mAP/F1 mới.
- Chi tiết [TRAFFICCAM_SAMPLE_REVIEW_20261119.md](history/TRAFFICCAM_SAMPLE_REVIEW_20261119.md). Bước tiếp theo: khi mạng hoạt động, ưu tiên mẫu từ các nhóm cảnh/thành phố chưa có thay vì tải lại sáu ảnh cùng đường; tạo val/test theo nguồn trước lượt train ngắn. Giữ lô tự gán 30 ảnh.

## Sửa lỗi kết thúc video — trạng thái mới nhất

- Đã tái hiện và sửa trường hợp đọc 39/40 frame vẫn báo hoàn tất. Pipeline lưu decode_audit, yêu cầu số khung hợp lệ và khớp chính xác, giữ số frame/thời lượng đã xử lý khi thất bại; chênh metadata phải được kiểm tra, không tự gọi là tệp hỏng.
- QA độc lập phát hiện CSV thiếu ngữ cảnh của job lỗi; đã thêm trạng thái job/đối chiếu số khung và test hồi quy. JSON đánh giá vẫn chặn job chưa hoàn tất.
- **195/195 test đạt trong 48,218 giây**. Chưa đo AI hoặc browser smoke mới.
- TrafficCAM sau kiểm tra lịch sử publisher vẫn chưa đủ license/class guide/mapping nguồn. [Hồ sơ acceptance và thư hỏi tác giả chưa gửi](history/TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md). Chưa train; điểm nghẽn chính vẫn là bộ dữ liệu được nhận và GT sự kiện.

## Kết quả các agent thực hiện — cập nhật mới nhất

- Agent engine đã tái hiện và sửa việc tính khoảng thiếu quan sát vào thời gian/độ dịch chuyển ngược chiều; giữ chống lặp và hồi quy đèn đỏ. Kiểm chứng bằng quỹ đạo tổng hợp, chưa phải F1 thực.
- Agent training đã ràng buộc resume với hash ảnh/nhãn/YAML/manifest/checkpoint, giữ hồ sơ từng lần gọi, bổ sung kế hoạch hai mô hình và tiếp tục mô hình còn thiếu sau khi phục hồi. QA độc lập đã phát hiện rồi kiểm tra lại lỗi luồng phục hồi; chưa chạy GPU thật.
- Agent data đã nhận có giới hạn một cặp JPG+JSON TrafficCAM và splits, khoảng 3,14 MB response body; mẫu daylight 1920×1080 có 16 MotorBike + 20 LMV. Chưa nhận vào train vì thiếu xác minh license, LMV→car, coverage và nhóm nguồn. Xem [DATA_SOURCE_ACTION_20261119.md](history/DATA_SOURCE_ACTION_20261119.md).
- Đã làm rõ chênh VnTraffic: **16.036 frame+bbox trùng hoàn toàn**, 8.770 khác biệt do đánh lại ID; JSON có 85 track có dữ liệu và 120 entry rỗng. Vẫn thiếu lớp car/motorcycle, không chuyển thẳng nhãn train.
- Coordinator chạy toàn bộ: **192/192 test đạt trong 39,525 giây**. Chưa fine-tune, chưa mAP/F1 độc lập. Rủi ro video kết thúc sớm trong pipeline vẫn cần tái hiện/xử lý.

## Review và kiểm tra nhãn mới nhất

- Đã có review tĩnh độc lập của một subagent QA/tutor và kiểm tra trực tiếp bởi coordinator. Báo cáo ngắn: [PROJECT_REVIEW_20261119.md](history/PROJECT_REVIEW_20261119.md).
- Thêm `scripts/audit_vntraffic_labels.py`; audit thực cho thấy VnTraffic JSON chỉ có frames/boxes, TXT không có lớp car/motorcycle xác định. Cùng 16.036 bbox nhưng 8.770 bản ghi mỗi phía không khớp chính xác frame/ID/bbox; cần làm rõ trước chuyển đổi. Chưa tạo nhãn train từ dữ liệu này.
- **158/158 kiểm thử đạt trong 33,033 giây** ngày 19/11. Chưa có fine-tune, GT sự kiện được duyệt hoặc mAP/F1 test độc lập. Vẫn ưu tiên chọn dữ liệu trước phát triển tính năng.

Các mục 18/11 bên dưới là lịch sử, không thay cho trạng thái mới nhất ở trên.

**Hướng triển khai:** Plan 1, ưu tiên dữ liệu trước huấn luyện.

**Ưu tiên được sinh viên làm rõ:** dùng dữ liệu công khai có nhãn tác giả làm phần chính để hoàn thành H02. Dữ liệu Việt Nam và lô 30 ảnh tự gán là bổ sung thực hành. Không giao sinh viên tự gán hàng nghìn ảnh. Kế hoạch: [PUBLIC_DATA_COMPLETION_PLAN.md](PUBLIC_DATA_COMPLETION_PLAN.md).

## Cập nhật mới nhất: nhận nhãn tác giả

- Đã tải JSON nhãn và 22 ảnh mẫu AAU RainSnow từ bản phát hành Aalborg University; chuyển 9 mẫu ban ngày sang YOLO (46 bbox car, 1 motorcycle) để kiểm tra quy trình. Đây là staging, chưa phải bộ train chính.
- Đã thêm công cụ tải mẫu và nhập COCO có kiểm tra nguồn/camera/hash, giữ provenance tác giả. Phát hiện FishEye8K gộp bicycle/motorcycle trong Bike; AAU thực tế quá ít nhãn xe máy nên không chọn nguyên bộ làm dữ liệu chính.
- **155/155 kiểm thử đạt trong 36,813 giây**. Chưa đạt quy mô 2.000 ảnh/20 video và GT sự kiện, chưa fine-tune. Chi tiết: [PUBLIC_DATA_ACQUISITION_20261118.md](history/PUBLIC_DATA_ACQUISITION_20261118.md).

- Đã thêm `scripts/screen_videos.py` để kiểm tra hash, giải mã toàn bộ video, ghi chẩn đoán thời gian, tạo ảnh ghép và phiếu rà soát.
- Đã kiểm tra **205 video**: tất cả khớp hash và giải mã đủ số khung khai báo, không ghi nhận lỗi kỹ thuật. Kết quả: `output/archive/Video_Audit_All_20261118/`.
- Đã xem ảnh ghép của 11 mẫu đại diện. Hai mẫu FETV `009_000`, `010_000` có cảnh tối/đen trắng; `rlr_occasions.mp4` trộn cảnh ngày–đêm và giao diện YouTube.
- Kiểm thử: **149/149 ca đạt**, trong **23,879 giây**.
- Chưa có video được duyệt cho đánh giá sự kiện; chưa khóa train/val/test, chưa fine-tune hoặc có mAP/F1 thực. Giải mã thành công không chứng minh video đủ điều kiện gán nhãn vi phạm.

**Bước tiếp theo:** kiểm tra ZIP nhãn một ảnh Roboflow; nhận mẫu camera Việt Nam 30–60 giây kèm nguồn; xác minh quyền dùng, đèn–vạch/hướng và nhãn sự kiện trước khi chia tập, huấn luyện.

Chi tiết: [VIDEO_SCREENING_WORKFLOW.md](VIDEO_SCREENING_WORKFLOW.md) và [QUALITY_REPORT.md](QUALITY_REPORT.md).

## Bổ sung 5 video mới

- Đã kiểm tra 5 tệp trong `data/video-youtube/`, tạo hồ sơ tại `output/archive/Uploaded_Video_Review_20261118/`. Ba tệp khớp số frame; hai tệp lệch 1 và 3 frame, cần kiểm tra tiếp.
- Ưu tiên mẫu `2026-11-18 20-02-02.mp4` để xác minh nguồn, cadence và đèn–hướng. Video AI Demo đã có overlay chỉ giữ tham khảo.
- Cần link gốc của ba tệp chưa rõ nguồn; chưa đưa video mới vào train/test hoặc gán GT sự kiện. Xem [UPLOADED_VIDEO_REVIEW_20261118.md](history/UPLOADED_VIDEO_REVIEW_20261118.md).
- Chạy lại bộ kiểm thử: **149/149 đạt trong 14,389 giây**.

**Nguồn mẫu quay màn hình đã rõ:** sinh viên quay video YouTube phát lại `https://www.youtube.com/watch?v=4ZowYH_5ohE`. Trang nguồn ghi ngã tư Quang Trung – Nguyễn Thị Minh Khai, chiều 11/01/2021 16h07–18h07. Đây là thông tin tiêu đề, chưa xác minh độc lập; ngày tên tệp bản quay màn hình không phải ngày camera ghi hình. Đã cập nhật manifest nguồn; tiếp tục kiểm tra cadence và đèn–hướng.

## Bước chuẩn bị tiếp theo đã thực hiện

- Thêm `scripts/prepare_review_clip.py`, tách đoạn 15–45 giây bản quay thành clip H264 30 giây/900 frame, giữ hình học và lưu ánh xạ thời gian/hash tại `data/review-clips/quangtrung-4ZowYH_5ohE-v1/`.
- Đã xem 30 mẫu cách nhau một giây và ảnh cụm đèn. Chưa xác minh quan hệ đèn–hướng/GT, chưa đưa clip vào train/test.
- Đã rà soát tài liệu gốc FishEye8K và UA-DETRAC cho hướng dùng nhãn tác giả; đây là nguồn ứng viên, chưa tải hoặc nhận vào bộ train.
- Kiểm thử mới nhất: **150/150 đạt trong 17,323 giây**; chưa có kết quả fine-tune hoặc mAP/F1 thật.

</details>

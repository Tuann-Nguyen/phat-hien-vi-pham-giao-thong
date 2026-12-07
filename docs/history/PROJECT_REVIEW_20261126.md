# Rà soát toàn dự án H02 ngày 26 tháng 11 năm 2026

Ứng dụng đã có chuỗi xử lý video, lưu minh chứng, duyệt và xuất kết quả; hai checkpoint run30 có trên máy. Chưa đủ bằng chứng để công bố hoàn tất đánh giá độc lập của H02. Ưu tiên sửa điều kiện phát cảnh báo đỏ, củng cố cổng dữ liệu sự kiện và hoàn thiện test video đã duyệt trước khi kết luận chất lượng.

Review này áp dụng vai trò QA và model/data auditor trong một chat, không có agent độc lập. Không thay đổi mã ứng dụng, trọng số, split hoặc đề cương; chỉ thêm hồ sơ review và cập nhật báo cáo QA.

## Căn cứ và phạm vi

- Đọc nội dung đề cương hiện có trong `output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx`, SHA-256 `969f0b61c3d867b27c85ade936ba1fbfb83c96a06d7cfc29235ac291ed8960e8`. Giữ nguyên mục 6, mục 8 và header. Không kiểm định lại bố cục Word trong lượt này.
- Đối chiếu mã trong `traffic_violation/`, giao diện và trang gán nhãn, các script training/resume, package, split, validators và đánh giá; đọc các báo cáo cũ để phân biệt lỗi đã sửa.
- Chạy kiểm thử, ba ca tái hiện chuyển màu đèn, fixture manifest sự kiện, kiểm tra ZIP thực và thống kê toàn bộ nhãn trong ZIP. Không chạy thêm training/inference dài, không chấm test và không truy cập Colab trong lượt review này.
- Đề cương hiện tại yêu cầu thống nhất quy mô với GVHD và chia theo video/phiên; không ghi bắt buộc tỷ lệ 70/15/15, 2.000 ảnh hay 30 sự kiện mỗi loại. Không biến các mục tiêu từ tài liệu lịch sử thành điều kiện mới.

## Phát hiện đã xác minh

### R1 Cao Bộ làm mượt có thể phát vượt đỏ khi khung hiện tại không đỏ

**Vị trí:** `traffic_violation/signals.py:48–54`, nơi tính majority; `pipeline.py:182` đọc kết quả làm mượt và `pipeline.py:195` đưa vào engine. PI 1.3, 4.2.

Với `window=5`, cho năm khung đỏ liên tiếp rồi một khung đen (`unknown`), xanh hoặc vàng. Xe ở trước vạch đến 0,4 giây và qua vạch lúc 0,5 giây. Cả ba ca đều cho tín hiệu đã làm mượt `red` và phát `red_light`, dù `signal_states` tại 0,5 giây lần lượt là `unknown`, `green`, `yellow`. Test hiện có `test_signal_smoother_bridges_single_unknown_flicker_only` còn yêu cầu giữ đỏ qua khung unknown, nên suite xanh không bảo vệ ràng buộc này.

**Tác động:** cấu hình có smoothing lớn hơn 1 có thể tạo dương tính giả ở khoảng mất tín hiệu hoặc chuyển pha. Cấu hình camera mặc định hiện có `window=1`; không quy lỗi cho mọi lần chạy mặc định. README ghi benchmark 8 clip dùng `SignalSmoother(5)`, nên phải rà lại tác động của thay đổi này trước khi tái sử dụng các số benchmark.

**Hướng sửa:** giữ riêng tín hiệu gốc và tín hiệu làm mượt; chỉ cho phép phát sự kiện nếu quan sát hiện tại xác nhận đỏ, hoặc trả unknown khi quan sát hiện tại phủ định đỏ. Có thể dùng lịch sử để ổn định việc bắt đầu pha đỏ, nhưng không để lịch sử biến unknown/xanh/vàng thành bằng chứng đỏ tại điểm cắt. Ghi cả hai trạng thái vào track log. Thêm test chuyển pha nối smoother với engine.

### R2 Cao Cổng test sự kiện không phát hiện cùng tệp được đổi ID và nhóm

**Vị trí:** `scripts/validate_event_test_manifest.py:68–81`, `:113–116`, `:173–174`. PI 1.2, 1.4, 3.1.

Fixture tạo ba mục có ID và tên nhóm khác nhau nhưng cùng `file_path`, cùng SHA-256. Mỗi mục có bản review riêng để đáp ứng vượt đỏ, ngược chiều và đoạn bình thường. Validator trả `valid=true`, `locked=true`, `accepted_count=3`, ba nhóm nguồn. Việc đọc SHA chỉ kiểm tra tệp khớp dòng khai báo, chưa đối chiếu trùng giữa các dòng.

**Tác động:** có thể khóa nhầm một tập chỉ gồm các bản sao, làm tăng giả số nguồn độc lập. Đây là lỗi của cổng kiểm tra; manifest thật hiện không có video accepted, nên chưa kết luận dữ liệu thật đã mắc lỗi này.

**Hướng sửa:** từ chối SHA-256 hoặc đường dẫn thực bị lặp dưới ID khác; chuẩn hóa định danh nguồn/camera; đối chiếu các bản cắt với nguồn và khoảng thời gian. Hash chỉ bắt trùng byte, vẫn cần rà trùng cảnh/clip và kiểm tra giao với nguồn phát triển.

### R3 Vừa Thời lượng bản nhãn không được ràng buộc với video

**Vị trí:** `scripts/validate_event_test_manifest.py:138–152`. PI 1.4, 3.1.

Trong fixture R2, metadata video ghi 10 khung / 10 FPS, nhưng bản review ghi 1.000 giây và sự kiện ở giây 500; validator vẫn trả valid. Timestamp chỉ được so với `duration_seconds` do chính bản review khai báo.

**Hướng sửa:** đối chiếu thời lượng review với số khung/FPS của bản đã chuẩn bị và decode audit; đối chiếu hash nguồn của review với mục manifest. Cho phép sai số có căn cứ cho metadata nguồn; không chỉ tin hai trường khai báo không được kiểm chứng. Fixture không phải media thật và không chứng minh một nhãn thực đã sai thời gian.

### R4 Vừa Ghi đè ZIP không đảm bảo notebook dùng bản mới

**Vị trí:** `output/archive/H02_Colab_801010_30_epoch.ipynb:45–55`, tương tự `notebooks/train_colab.ipynb`.

Ô giải nén chỉ kiểm tra hai tệp `dataset/data.yaml` và `scripts/train_colab.py` đã tồn tại. Nếu đã giải nén bản A trong cùng runtime rồi upload bản B ghi đè ZIP, chạy lại ô này bỏ qua giải nén và dùng A. Validator sau đó chỉ kiểm tra dataset A tự nhất quán, không ràng buộc A với ZIP B. Trường hợp này xảy ra khi tái sử dụng runtime; phiên mới chưa có thư mục giải nén sẽ không bị.

**Hướng sửa:** lưu SHA-256 ZIP sau giải nén và đối chiếu trước khi dùng lại. Nếu không khớp, giải nén vào thư mục mới hoặc dừng với thông báo cụ thể. Khi resume phải giữ đúng dữ liệu và script đã ghi trong provenance, không tự thay bằng bản mới.

### R5 Vừa Đường triển khai Docker chưa bảo đảm chỉ truy cập localhost

**Vị trí:** `Dockerfile:30`, `docs/PRODUCTION_DEPLOYMENT.md`.

Docker chạy Uvicorn với `--host 0.0.0.0`; ứng dụng không có xác thực và có API sửa cấu hình/duyệt sự kiện. Bind như vậy trong container không tự chứng minh đã public, nhưng khi publish bằng `-p 8000:8000` có thể cho máy khác truy cập. Tài liệu production còn đề xuất public cloud/tunnel, khác giới hạn localhost của chỉ dẫn hiện tại.

**Hướng sửa:** nếu dùng Docker để chạy local, công bố lệnh publish `127.0.0.1:8000:8000` và kiểm tra thực tế host binding. Giữ `0.0.0.0` bên trong container khi cần bridge networking. Không mở tunnel hoặc triển khai public trong phạm vi hiện tại. `Start-TrafficLab.cmd` đã bind `127.0.0.1` đúng.

### R6 Vừa Tài liệu hiện hành mâu thuẫn về lô gán nhãn nhỏ

**Vị trí:** `README.md:71`, `docs/DATA_SELECTION_DECISION.md:5`, `docs/OUTLINE_TRACEABILITY.md:10`, `docs/QUALITY_REPORT.md` các cập nhật cũ.

Các tệp ghi đã bỏ yêu cầu gán nhãn thủ công theo thông tin được ghi ngày 25/11. Chỉ dẫn người dùng cung cấp trong chat này yêu cầu giữ lô 30 ảnh, không tăng khối lượng thủ công khi chưa có nhu cầu rõ. Không có căn cứ từ lần review này để khẳng định GVHD thực sự đã thay đổi yêu cầu.

**Hướng sửa:** thống nhất phần trạng thái hiện hành theo chỉ dẫn mới nhất: giữ lô 30 ảnh bổ sung, tách nhãn tác giả khỏi nhãn sinh viên, không tăng khối lượng sinh viên. Giữ ghi nhận lịch sử theo ngày để truy vết. Review này ghi mâu thuẫn và chưa viết lại toàn bộ tài liệu hay đề cương.

## Dữ liệu và bằng chứng thực nghiệm

ZIP `trafficcam-colab-801010.zip` kiểm tra lại đạt CRC, toàn bộ inventory hash và manifest readback: 4.564 member, 2.257 ảnh, 2.257 nhãn; tổng giải nén 1.174.031.199 byte. Tất cả script và notebook bên trong khớp workspace; manifest bên trong khớp `trafficcam-801010-v1`. Không còn dùng phát hiện cũ “ZIP thiếu script” cho gói mới này.

| Tập | Ảnh | Car | Motorcycle | Nhóm nguồn |
|---|---:|---:|---:|---|
| Train | 1.783 | 23.343 | 15.093 | BLR, Mumbai |
| Val | 242 | 721 | 795 | NoidaSW, UCF, NT2/NT4 |
| Test detector | 232 | 1.774 | 2.081 | Viaduct |

Tổng 43.807 hộp, không có nhãn rỗng trong 2.257 ảnh của ZIP. BLR đóng góp 14.970/15.093 = 99,19% hộp xe máy train. Tỷ lệ chia ảnh gần 80/10/10 không khắc phục lệch bối cảnh này. Đây là rủi ro khái quát, không phải bằng chứng mô hình chắc chắn thất bại. Không tăng công việc gán nhãn sinh viên để xử lý rủi ro này; xem kết quả val theo nhóm/lớp rồi mới xác định nhu cầu dữ liệu bổ sung.

Validator xác nhận nhóm/nguồn được khai báo tách tập; việc đó không tự chứng minh định danh phiên gốc chính xác hay không có gần trùng. Test detector mới chỉ có một nhóm Viaduct, nên kết quả phải ghi rõ giới hạn theo cảnh. Trọng số run30 thuộc split cũ; không dùng kết quả run30 để đại diện run35 với split mới.

Manifest thật `data/event-test/manifest.json`: `valid=true`, `locked=false`, 5 candidate, 0 accepted, 0 GT vượt đỏ, 0 GT ngược chiều, 0 đoạn bình thường được chấp nhận. Nhãn ảnh TrafficCAM không thể thay thế nhãn sự kiện theo thời gian. Các F1 từ bộ clip phát triển trong tài liệu cũ chưa phải F1 test độc lập được khóa.

Hai checkpoint run30 fine-tuned đã tồn tại trong `models/` cùng hai checkpoint pretrained; nhận định cũ “chưa tải trọng số về máy” đã hết hiệu lực. Lượt này không suy ra trạng thái hoàn tất run35 trên Colab.

## Kiểm thử và giới hạn review

| Kiểm tra | Kết quả phiên này |
|---|---|
| `.venv/Scripts/python.exe -m unittest discover -s tests -v` | 274/274 đạt, 40,342 giây trong lượt có lưu log |
| `node --test tests/test_annotation_draft.mjs` | 5/5 đạt |
| `scripts/package_training.py --verify …/trafficcam-colab-801010.zip` | Đạt CRC, inventory, manifest |
| Ba ca chuyển màu nối smoother và engine | Tái hiện R1 cả ba ca |
| Manifest trùng và sai thời lượng tổng hợp | Tái hiện R2, R3 |

Warnings OpenH264/HTTPX còn xuất hiện; test fallback ghi video và API vẫn đạt. Không diễn giải cảnh báo codec thành toàn bộ pipeline hỏng. Thăm dò cache nhãn trên Ultralytics cài tại máy cho thấy sửa tọa độ cùng độ dài tệp vẫn được nạp lại; giả thuyết cache cũ không tái hiện, không xếp thành lỗi.

Đọc ảnh/nhãn staging trực tiếp gặp `PermissionError` trên các tệp liên kết. Thống kê nhãn và kiểm tra tính toàn vẹn ở trên lấy từ ZIP đọc được, không tuyên bố đã chạy thành công hai validator trực tiếp trên staging trong phiên này. Không thay quyền tệp. Không review trực quan lại toàn bộ media/nhãn tác giả hoặc benchmark 10 phút sau sửa đổi gần nhất; không tái xác minh nguồn/giấy phép qua Internet. Giữ thông tin chưa rõ theo hồ sơ hiện có, không coi là cổng chờ mới.

## Mức hoàn thiện theo PI

| PI | Nhận định |
|---|---|
| 1.1 | Phạm vi hai hành vi, xe máy/ô tô, video cố định ban ngày thể hiện trong thiết kế |
| 1.2 | Có bộ detector và hồ sơ nguồn; test sự kiện độc lập chưa được chấp nhận; còn lệch cảnh/lớp |
| 1.3 | Có detector, tracking, luật, hình học chuẩn hóa; R1 ảnh hưởng điều kiện phát vượt đỏ |
| 1.4 | Có ghép sự kiện một-một; cần R2/R3 và test độc lập trước khi kết luận chỉ số |
| 2.1 | Có YOLOv8n/s, ByteTrack, HSV và các tài liệu giải thích |
| 2.2 | Có code training/resume/provenance và checkpoint run30; run35 chưa được xác nhận trong review |
| 3.1 và 3.2 | Có kết quả phát triển lịch sử; chưa hoàn tất so sánh trên test sự kiện độc lập đã khóa |
| 4.1 | Luồng web/API/lưu/duyệt/xuất được test; không có browser smoke mới |
| 4.2 | Đạt số lượng test phần mềm; báo cáo cũ có chạy 600 giây nhưng không thay kiểm định lại phiên bản cuối |

## Thứ tự xử lý

1. Sửa R1 và bổ sung kiểm thử chuyển pha/unknown; đo lại các clip phát triển từng dùng smoothing.
2. Sửa R2/R3; xác minh nguồn, thời gian, đèn–làn/hướng và nhãn của test sự kiện trước khi khóa.
3. Sửa R4 cho các lần upload/rerun sau; giữ nguyên hồ sơ và dữ liệu nếu có training đang chạy.
4. Thu đủ run35, kiểm tra checkpoint/log/epoch, so sánh trên val và khóa lựa chọn trước khi chạy test detector. `epochs=35` là mức tối đa, `patience=10` có thể dừng sớm.
5. Thống nhất tài liệu, chạy demo và bài thử tối thiểu 10 phút trên bản cuối, viết tối thiểu 10 ca sai/khó; giữ chạy localhost.

Git hiện liệt kê toàn bộ cây dự án ở trạng thái untracked. Chưa có baseline commit để so diff hoặc chứng minh bản phát hành; nên chốt bản mã sau khi xử lý lỗi. Review không tự tạo commit.

## Hồ sơ tái lập

- [Log Python](../../work/logs/tests-20261126-full-review.log)
- [Kết quả ZIP](../../work/zip-verify-20261126.json)
- [Bằng chứng cấu trúc và ca tái hiện](../../work/project_review_20261126_evidence.json)
- [Script tái hiện](../../work/review_project_20261126.py)
- [Thăm dò cache không tái hiện lỗi](../../work/label_cache_review_20261126.json)

`work/` là bằng chứng local bị gitignore; nếu bàn giao hồ sơ review, cần đóng gói riêng các tệp được dẫn ở đây.

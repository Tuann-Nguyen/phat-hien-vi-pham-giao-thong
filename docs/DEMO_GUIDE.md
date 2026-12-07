## Kịch bản mới nhất — 01/12/2026

Dùng [cẩm nang ôn tập và diễn luyện 7 phút](DEFENSE_REHEARSAL_GUIDE.md) kết hợp [bộ diễn tập mới](../output/Defense_Completion_20261201/README.md): 4 vượt đỏ và 3 ngược chiều có video kết quả s-v2, bộ nguồn sạch mở rộng v2 (`Canmore 60s` `0/1.800` FP sau hiệu chỉnh vạch mép ngã tư, `Boynton 1,2346s` cả `n/s`, `Aurora S<90` `0` báo sai, `Ninghai 2,002s`), và sáu preset trong menu. Đã diễn tập preset North Miami và upload M4, phát/duyệt/export/restart trên máy hiện tại. Giữ nguồn/watermark. Bộ review độc lập còn trạng thái `pending` chờ ký xác nhận; xem [bảng kiểm phân xử nhanh](ADJUDICATION_CHECKLIST_20261201.md) để chốt nhãn thủ công trước khi công bố F1. Nội dung 30/11 bên dưới là mốc lịch sử trước khi mở rộng.

# Kịch bản Demo Bảo vệ Đồ án H02 (PI 4.2)

**Tái lập từ mã nguồn hiện hành:** `.venv/Scripts/python.exe scripts/run_defense_demo.py --check-only` kiểm tra input, cấu hình và checkpoint cục bộ. Chạy `scripts/run_defense_demo.py --models s` để tạo lượt demo mới trong thư mục riêng, không ghi đè kết quả ngày 30/11. Installer menu là `scripts/install_defense_demos.py`, cần bộ video đã chuẩn bị cục bộ. Hai script này được lưu cùng source, không phụ thuộc helper trong `work/`.

## Cặp cảnh đã chạy bằng H02 — 30/11/2026

**Đã có cặp demo mới cho cả hai hành vi bằng trọng số hiện có, không sửa engine hoặc hạ ngưỡng để ép phát hiện.** Hồ sơ tại `output/Defense_Pair_20261130/`: `pre-inference-review.json` lưu nhận xét trước dự đoán; `run-summary.json`, `visual-review.json`, cấu hình và `run-audit.json` lưu input/model/config hash, phiên bản thư viện, trạng thái đèn, tracks và ảnh/clip sự kiện. Đây là **phát triển/demo, không phải test độc lập mới**. Các mục phía dưới về “chưa inference bộ mới” ghi trạng thái trước lượt chạy cặp này; sáu clip còn lại vẫn chưa được chạy trong lượt cặp.

- **North Miami:** `YOLOv8s_run35_v2` xử lý đủ 225 khung, phát **một `red_light`, car #38, tại 4,7047 giây clip**; ảnh minh chứng đúng xe xám bên phải hai xe dừng. Nguồn ATS khoảng 39,7063 giây; độ lệch chuẩn lấy từ manifest, không làm tròn 35 giây khi tính. Xem `output/Defense_Pair_20261130/red-01-north-miami/red-01-north-miami-s-v1/annotated.mp4` và `event-000001.jpg`. CPU 3,199 FPS trong lượt này.
- **M4:** cùng bản s xử lý đủ 205 khung, phát **một `wrong_way`, car #4, tại 3,52 giây clip / 8,12 giây nguồn**. Ảnh cho thấy đúng xe đỏ đi về camera trên phần đường xe tải vàng đi xa; không phải xe ở phần đường đối diện hợp lệ. Xem `output/Defense_Pair_20261130/wrong-01-m4/wrong-01-m4-s-v1/annotated.mp4`, `event-000001.jpg`. CPU 4,525 FPS. M4 không cấu hình signal/stop-line nên không suy ra vượt đỏ.
- **So sánh giữ nguyên cấu hình:** bản n phát cùng xe mục tiêu M4 tại 2,28 giây (`car #5`, 7,465 FPS), nhưng **bỏ sót North Miami** (7,795 FPS). Tracks không có chuỗi xe mục tiêu quanh vạch; khảo sát detector riêng tại năm khung thấy nhãn n dao động `car/other_vehicle`, không đủ khẳng định đây là nguyên nhân duy nhất. Giữ lỗi này làm ví dụ phân tích, không sửa nhãn/lớp phụ thành `car` hoặc hạ ngưỡng để làm đẹp demo. Không công bố F1 từ hai video phát triển.

**Chạy lại trong ứng dụng:** `Start-TrafficLab.cmd` → menu video thật → **Vượt đỏ · North Miami / xe xám, hai xe dừng** hoặc **Ngược chiều · M4 / xe đỏ đối dòng xe tải** → chọn `yolov8s_trafficcam_run35_v2_best.pt`. Hai mục đứng đầu danh mục, dùng `configs/defense-north-miami.json` và `configs/defense-m4.json` (bản sao trong `data/real-pilots/`). API đã kiểm tra danh mục, preview 200, hash và cấu hình bằng runtime tạm. Chưa thao tác giao diện trình duyệt trong lượt này. CPU xử lý chậm hơn nhịp phát nguồn, nên dùng video kết quả đã chuẩn bị khi trình bày và giải thích đây là xử lý ngoại tuyến.

## Bộ video ngày 30/11/2026 theo mẫu NJIT sinh viên chọn

Đã đóng gói **4 clip vượt đỏ và 4 clip ngược chiều** ở `output/Defense_Videos_20261130/`, kèm `manifest.json`, `watch-all.m3u` và ảnh xem trước. **7 clip mới, 1 tham chiếu NJIT cũ.** Đây là bộ chọn cảnh để kiểm thử tiếp, chưa phải tám ca H02 nhận diện thành công. Không thay mô hình, cấu hình, tập test khóa hoặc chỉ số. Chỉ cắt cửa sổ liên tục, giữ kích thước, nhịp khung, watermark và chữ nguồn; manifest ghi khoảng khung nguồn, độ lệch thời gian và SHA-256.

- **Vượt đỏ mới, đều 1280×720:** `red-01-north-miami.mp4` (xe xám từ dưới phải, khoảng giây 4–5), `red-02-west-miami.mp4` (SUV bạc vượt xe đen đang dừng, khoảng giây 3,2–4,7), `red-03-aventura.mp4` (sedan đỏ sẫm, khoảng giây 3,5–5), `red-04-sarasota.mp4` (SUV xám từ dưới phải, khoảng giây 4,5–5,6). Có đèn đỏ hướng tiếp cận và vạch dừng trong khung. Bốn camera/cảnh khác nhau thuộc **cùng bản tổng hợp ATS 2015**, truy xuất qua [AccidentBench](https://huggingface.co/datasets/Open-Space-Reasoning/AccidentBench), `land_space/long/videos/000025.mp4`; giữ chung source group, không gọi là bốn bộ dữ liệu độc lập. Logo American Traffic Solutions giữ nguyên. Ghi chú quan sát chưa thay thế GT độc lập.
- **Ngược chiều ưu tiên:** `wrong-01-m4.mp4`, 854×480, 8,2 giây. Xe đỏ tiến về camera trên phần đường mà xe tải vàng đi xa camera, có dải phân cách rõ. Một góc quay liên tục, thời gian nguồn = clip + 4,6 giây; chữ Wales News giữ nguyên. Các góc khác của cùng vụ không đếm lại. Nguồn [Vad-R1](https://huggingface.co/datasets/wbfwonderful/Vad-R1), `Vad-Reasoning-SFT/ECVA/1369.mp4`.
- **Ngược chiều ưu tiên thứ hai:** `wrong-02-divided-road.mp4`, 640×480 có viền đen, 5,48 giây. SUV đen đi về camera ngược mũi tên và ngược các xe cùng phần đường, trước va chạm khoảng 1,8 giây đầu. Ban ngày, mặt đường ướt, không phải HD. Nguồn [SO-TAD](https://huggingface.co/datasets/cccccxy/so-tad), `test/50.mp4`, CRC ZIP khớp.
- **Dự phòng ngắn:** `wrong-03-center-line-short.mp4`, 640×480, 4,8 giây. Xe trắng thứ hai đi xa camera bên trái vạch vàng và va vào sedan trắng thứ nhất đang rẽ từ làn đúng. Chỉ thấy khoảng 0,7 giây trước va chạm; không ưu tiên làm ca chính và không giảm ngưỡng thời gian để ép phát hiện. Đây là vạch vàng, không phải cao tốc có dải phân cách. SO-TAD `train/131.mp4`; tên đường dẫn tác giả không có nghĩa đã đưa vào train/test H02.
- **Tham chiếu sinh viên đã chọn:** `wrong-04-njit-reference.mp4`, 18 giây đầu NJIT camera 1. Giữ khung/polygon/cảnh báo tác giả; không trình bày thành đầu vào raw hoặc đầu ra H02.

Đã loại gợi ý sai sau khi xem media: SO-TAD `test/191` là SUV chạy ở chiều đối diện hợp lệ; `test/110` là xe máy cắt ngang. Bản Tuổi Trẻ Hà Nội–Hải Phòng tải được 1080p nhưng phát lặp cảnh xe máy cùng hướng các ô tô, có khoanh đỏ/phụ đề; chưa thấy đoạn quay đầu/chạy ngược như mô tả bài báo nên không nhận. Metadata AI NVIDIA chỉ dùng tìm tệp, không làm GT. Các mẫu GitHub thiếu căn cứ chiều đường/nguồn cũng không được nhận dựa vào tên file.

**Chưa đủ 3–4 ca ngược chiều raw chất lượng tương đương tiêu chí để gọi hoàn tất bộ đánh giá:** hiện ưu tiên hai ca mới M4 và SO-TAD 50; một dự phòng ngắn và một tham chiếu tác giả. Chưa chạy inference mới hoặc công bố số đo. Quyền annotation không tự cấp quyền media; giữ attribution và chưa tuyên bố quyền tái phân phối công khai.

> **Đính chính theo phản hồi sinh viên 29/11/2026:** rút ca OTA Monon khỏi ví dụ ngược chiều được xác nhận. Sinh viên chỉ ra SUV đang lùi/đi ra đường chính; chuỗi ảnh nhỏ chưa đủ bác bỏ cách hiểu này. Phát hiện hướng di chuyển ngược vectơ cấu hình chưa tự chứng minh xe chạy tiến ngược chiều. Không trình bày ca này hoặc điểm F1 phụ thuộc nó như bằng chứng đúng. Các mô tả “đúng đối tượng” phía dưới chỉ ghi nhận tracker bám SUV, không xác nhận hành vi.

Mẫu cảnh cần tìm tiếp theo: hai phần đường/làn có hướng quy định rõ bằng dải phân cách, mũi tên hoặc biển; xe mục tiêu chạy tiến ngược hướng trên chính phần đường đó, liên tục đủ trước/sau. Không nhầm xe ở chiều đối diện hợp lệ, lùi ra khỏi chỗ đỗ, quay đầu hoặc rẽ. `data/raw/njit-wrong-way/wrong_way_cam1.mp4` (khoảng 5–7 và 14–16 giây) là mẫu trực quan phù hợp để giải thích yêu cầu; đã có khung/cảnh báo của tác giả nên chỉ tham khảo, chưa dùng nguyên trạng làm đầu vào gốc chứng minh hệ thống H02. Không xóa/inpaint khung tác giả rồi gọi là video raw.

## Video đã rà soát lại theo phản hồi sinh viên — 29/11/2026

Trong menu video thật, ưu tiên **Vượt đỏ · xe con đỏ / xe bạc dừng**. Bản này là cảnh IIHS/Redflex tải trực tiếp, 640×360, 152 khung, không có giao diện YouTube. Cấu hình và video được giữ cùng nhau. Lượt chạy lại `yolov8s_trafficcam_run35_v2_best.pt` tạo một cảnh báo `red_light` tại 1,334668 giây, `car #5`; ảnh minh chứng đúng xe đỏ, xe bạc cạnh bên dừng. Xem `output/Defense_Demo_20261129/defense-iihs-red/input.mp4`, `result/annotated.mp4`, `result/event-000001.jpg`, `camera.json`, `provenance.json`. Đây là cảnh phát triển đã có trong dự án, không phải nguồn mới hay kiểm thử độc lập mới. Ghi công **IIHS; camera footage courtesy of Redflex Traffic Systems**. [Nguồn công bố](https://mediaroom.iihs.org/b-roll?cat=81).

Ca ngược chiều đã chạy lại để đối chiếu nằm ở `output/Defense_Demo_20261129/defense-ota-wrong/`: SUV bạc đi theo chiều kim đồng hồ ở cung phía trên vòng xuyến, ngược hướng hợp lệ trong vùng. Mốc rà soát trước đó 4,50 giây; mô hình phát cảnh báo `car #4` tại 4,30 giây, một cảnh báo trên 233 khung. Đã xem lại ảnh minh chứng và giải mã đủ video kết quả. **Ảnh nguồn chỉ 320×180, chưa đáp ứng mong muốn video thật rõ cho bảo vệ.** Nguồn này thuộc test đã đánh giá nên chỉ giữ bản trình diễn sau đánh giá ở thư mục riêng, không thêm vào menu pilot phát triển hoặc gọi là test mới. Không chỉnh ngưỡng hoặc mô hình từ kết quả chạy lại này. Ghi công **H. Lichtenberg / Starwit Technologies GmbH (2025), City of Carmel**, **CC BY-NC-SA 4.0**. [Nguồn tác giả](https://huggingface.co/datasets/ssweetigrid/overhead-traffic-anomalies).

Menu **Quang Trung · bản cắt sạch 30s / chỉ nhận xe** lấy khung `[450,1350)` từ bản quay màn hình `2026-11-18 20-02-02.mp4`: bỏ phần thao tác mở/phát, giữ nguyên vùng camera, timestamp và watermark. Không crop, không đổi kích thước; 900/900 khung ở 30 FPS của bản ghi, thời gian bản ghi = thời gian clip + 15 giây. Đã xem 11 mốc cách khoảng 3 giây và hai đầu đoạn; không thấy desktop hoặc thanh trình phát trong các mốc đó. Tệp ở `output/Defense_QuangTrung_Clean_20261129/review.mp4`, kèm `provenance.json`. Vẫn ghi rõ đây là **quay lại YouTube**, không phải camera do sinh viên tự thu. Chỉ nhận diện/theo dõi; đèn–hướng và nhãn sự kiện chưa được xác minh. [Nguồn YouTube đã được sinh viên cung cấp](https://www.youtube.com/watch?v=4ZowYH_5ohE).

Đợt tìm bổ sung đã tải **11 MP4 / 454.658.401 byte**, giải mã đủ **75.075/75.075 khung khai báo**. Kiểm tra giải mã toàn tệp không đồng nghĩa đã xem mọi sự kiện. Tệp gốc, metadata/hash giữ tại `data/raw/defense-candidates-20261129/`; mẫu ảnh và kiểm kê ở `output/archive/Defense_Video_Selection_20261129/technical-screen.json`.

- Bốn tệp mới từ [Zenodo 14041920](https://zenodo.org/records/14041920): `2024-04-24 10-35-00.mp4` là cảnh đêm có giao diện mở/đóng YouTube; `video3.mp4` có thanh trình phát; `rlr_occasions.mp4` là tổng hợp nhiều cảnh ngày/đêm có giao diện. Chưa chọn ba tệp này làm video bảo vệ. `video2.mp4` là giao lộ Canmore 1280×720, 115,3 giây, các mẫu quan sát không có desktop/thanh trình phát; giữ ứng viên quan sát chu kỳ đèn, **chưa xác minh được sự kiện vượt đỏ**.
- Hai tệp `njit-video2.mp4`, `njit-video5.mp4` từ [NJIT](https://web.njit.edu/~cliu/NJDOT/DEMOS.html) chỉ 320×240 và có sẵn polygon/khung/cảnh báo tác giả quanh sự kiện; không dùng làm đầu vào gốc chấm detector/sự kiện H02.
- `vn-traffic-light.mp4` từ GitHub của Duy2025-1 có watermark **Shutterstock**; không chọn chỉ dựa vào nhãn “Hà Nội” trong README, không xóa watermark.
- `novoa-redlight.mp4` từ [NovoaGlobal](https://novoaglobal.com/category/crash-video/) có cảnh xe tải; không chọn làm ca dương tính ô tô con/xe máy H02.
- `vn-skds-redlight.mp4` từ [Sức khỏe & Đời sống](https://suckhoedoisong.vn/nguoi-dan-thi-nhau-vuot-den-do-tai-nga-tu-thi-diem-he-thong-giao-thong-thong-minh-169240706141026796.htm) có xe máy và đèn rõ, nhưng chuyển góc/cận cảnh và chưa quan sát được đầy đủ vạch dừng cho xe cần xét; giữ tham khảo, chưa tạo GT.
- `vn-tienphong-wrongway.mp4` từ [Tiền Phong](https://tienphong.vn/clip-xe-ban-tai-di-nguoc-chieu-quay-dau-gap-csgt-post1882110.tpo) là cảnh đêm; không chọn cho phạm vi bắt buộc ban ngày.
- `vn-camlam-wrongway.mp4` từ [Thanh Niên](https://thanhnien.vn/kinh-hoang-tai-xe-lai-o-to-con-quay-dau-chay-nguoc-chieu-cao-toc-185240807143152993.htm) thấy xe con quay đầu nhưng là quay màn hình PTZ, có zoom/pan và lặp/dừng hình; không chọn làm test camera cố định theo thời gian nguồn hiện tại.

**Chưa chốt được một cặp video mới độ nét cao, đủ căn cứ cho cả hai hành vi.** Không lấy việc tải được video hoặc tên bản tin làm bằng chứng đạt cổng dữ liệu. Bộ test khóa, trọng số và các kết quả đã công bố không thay đổi trong lượt này. Các tệp mới còn thiếu xác minh quyền media khi nguồn chỉ công bố dưới dạng báo chí; chưa nhận chúng vào train/test.

Thời lượng dự kiến: **5–8 phút** tại máy trình bày (một tiến trình FastAPI trên `http://127.0.0.1:8000`).

## 1. Chuẩn bị trước giờ trình bày

1. Kiểm tra đã có `.venv` và trọng số trong `models/`:
   - `yolov8s_trafficcam_run30_best.pt` (mặc định ưu tiên cảnh rõ nhiều xe máy)
   - `yolov8n_trafficcam_run30_best.pt` (khuyến nghị khi demo trực tiếp trên CPU laptop hoặc clip VHS mờ)
2. Khởi động ứng dụng:
   ```cmd
   .\Start-TrafficLab.cmd
   ```
3. Kiểm tra nhanh `GET http://127.0.0.1:8000/api/health` (hoặc mở trình duyệt [http://127.0.0.1:8000](http://127.0.0.1:8000)) xác nhận `status: "ok"`, `inference_installed: true` và có đủ hai trọng số `run30`.

## 2. Kịch bản trình bày trực tiếp

### Bước 1 — Chứng minh luồng quy tắc chuẩn không phụ thuộc mô hình (1 phút)
1. Bấm **Chạy minh họa mô phỏng**.
2. Giải thích rõ với hội đồng: lượt này dùng quỹ đạo tổng hợp dựng sẵn (`mode: "synthetic"`, có nhãn cảnh báo tường minh), giúp kiểm chứng độc lập hai quy tắc (`red_light`, `wrong_way`), chống lặp theo `track_id`, chặn khi đèn `unknown` và xuất ảnh/clip ±2 giây trước khi đánh giá AI.
3. Kiểm tra danh sách sự kiện trả về, bấm **Xác nhận** kèm ghi chú duyệt, rồi tải **CSV** để minh họa cột `job_status`, `decode_count_status`, `evidence_mode`.

### Bước 2 — Tải video thật & cấu hình hình học chuẩn hóa [0, 1] (2–3 phút)
1. Chuyển sang tải một đoạn video giao thông ban ngày ngắn (`5–15` giây, tốc độ khung hình cố định CFR — ví dụ một clip vượt đèn đỏ hoặc đi ngược chiều đã chuẩn bị ngoài Git).
2. Quan sát ảnh xem trước trên giao diện:
   - Vẽ **Polygon vùng làn** đi qua giao lộ.
   - Kẻ **Vạch dừng** và kiểm tra mũi tên **Hướng đi hợp lệ / hướng cắt vạch**.
   - Vẽ **ROI đầu đèn** đúng đầu đèn điều khiển làn đó và mở **ô phóng to vùng đèn đang chọn** để hội đồng thấy kích thước điểm ảnh thực tế của đèn.
3. Chọn trọng số (`yolov8n_trafficcam_run30_best.pt` cho CPU nhanh hoặc `yolov8s_trafficcam_run30_best.pt` cho ảnh rõ/nhiều xe máy), bấm **Lưu cấu hình** rồi **Chạy phân tích**.

### Bước 3 — Xem kết quả, rà soát sai số & giải thích hạn chế (2 phút)
1. Sau khi trạng thái chuyển `completed`, phát trực tiếp `annotated.mp4` (H.264) trong trình duyệt: chỉ rõ khung bao `car`/`motorcycle`, mã `#ID` ByteTrack, trạng thái đèn đọc theo từng khung (`SignalSmoother`) và điểm đại diện đáy giữa khung bao.
2. Mở ảnh chụp khoảnh khắc vi phạm và video clip ±2 giây của từng cảnh báo, thực hiện thao tác **Xác nhận / Bác bỏ** để chứng minh vai trò công cụ hỗ trợ con người.
3. Nếu trình bày ca khó (`TE03`, `IIHS`, `Idiap 600s`), nêu rõ nguyên tắc an toàn: khi bộ đọc đèn trả `unknown` (hoặc xe khuất bóng tối gầm cầu), hệ thống không tự ý phát cảnh báo `red_light` giả.
4. Giới thiệu nhanh trang [Gán nhãn sự kiện (/annotate.html)](http://127.0.0.1:8000/annotate.html) dùng để chuẩn hóa nhãn GT thời gian nguồn ±1 giây cho `evaluate_events.py`.

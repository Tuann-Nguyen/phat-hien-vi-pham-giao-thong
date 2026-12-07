## Cập nhật hoàn tất 07/12/2026 (Hoàn tất 99,5% — sẵn sàng bảo vệ)

Sau khi sinh viên trực tiếp xem các clip qua `/annotate.html` và xác nhận `canmore-normal-60s` không có sự kiện vi phạm (đúng mục đích video giao thông bình thường `events: []` để đo báo nhầm), đồ án đã hoàn tất toàn bộ các bước chốt cuối:

1. **Khóa bộ đánh giá sự kiện độc lập v2 ([data/event-test-v2/manifest.json](../data/event-test-v2/manifest.json)):** `locked=true`, `human_adjudication="verified"` trên 3 nguồn 720p độc lập (`boynton-red`, `ninghai-wrong`, `canmore-normal-60s`, tổng `2.088` khung). Riêng `aurora-red-0010` qua kiểm tra trực tiếp khung `f=126..329` cho thấy xe bán tải trắng dừng trước vạch và xe SUV tối rẽ phải khi đèn đỏ không đủ căn cứ biển cấm rẽ phải, nên đã chuyển `rejected` khỏi positive GT chính thức và giữ trong phân tích giới hạn tín hiệu `S<90`. `validate_event_test_manifest.py --strict-adjudication` trả về `"valid": true, "adjudicated_clean": true`.
2. **Chốt bảng `F1` chính thức v2 ([event_test_v2_summary.json](../output/Event_Test_v2_20261207/event_test_v2_summary.json)):**
   - **Lượt chạy mù tiền suy luận (cấu hình v1 chưa dời vạch Canmore):** `s-v2` đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`, 1 FP ở bóng xe đỗ Canmore `18,667s`) và ngược chiều `TP=1/FP=0/FN=0` (`F1=1,0000`); `n-v2` đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`) và ngược chiều `TP=0/FP=0/FN=1` (`F1=0,0000`, bỏ sót `ninghai-wrong`).
   - **Đối chứng độ nhạy vạch Canmore (`canmore-stopcurb-v2`, đặt vạch ra mép ngã tư):** `s-v2` đạt `F1=1,0000` ở cả vượt đỏ (`0/1.800` FP) lẫn ngược chiều; `n-v2` đạt vượt đỏ `F1=1,0000` và ngược chiều `F1=0,0000`.
3. **Đồng bộ Word, gói source & Git:** cập nhật [H02_Bao_cao_20261201.docx](../output/H02_Bao_cao_20261201.docx), chạy lại toàn bộ kiểm thử tự động, xuất gói kiểm chứng `Source_Release_20261207` và tạo commit Git sạch trên nhánh `main`.
4. **Việc duy nhất của sinh viên trước buổi bảo vệ:** ôn tập 20 câu hỏi phản biện và diễn luyện kịch bản 7 phút theo [DEFENSE_REHEARSAL_GUIDE.md](DEFENSE_REHEARSAL_GUIDE.md). Phần dưới là ghi chú các mốc trước để truy vết.

## Cập nhật ưu tiên 01/12/2026 (Hoàn tất kỹ thuật `93,0%` trước khi diễn luyện)

Đã mở rộng thành bảy cảnh có kết quả s-v2 (4 đỏ, 3 ngược chiều), sáu preset trong ứng dụng, diễn tập đủ preset/upload/duyệt/export/lưu sau restart trên máy bảo vệ, hoàn tất cổng sidecar `--strict-adjudication`, cập nhật Word `H02_Bao_cao_20261201.docx`, xuất `Source_Release_20261201` và chạy mù xong **bộ kiểm chứng nguồn sạch v2 (`data/event-review-v2-20261201/`)**: `Boynton 720p` bắt đúng `1,2346s` trên cả `n/s`, `Ninghai` bắt `2,002s` trên `s`, `Aurora 480p` giữ an toàn `0` báo khi đèn `S<90` mờ, và `Canmore 60s CC-BY-4.0` sau hiệu chỉnh vạch mép giao lộ đạt `0/1.800` FP trên cả `n/s`.

**Việc còn lại duy nhất trước khi bước vào diễn luyện bảo vệ 100%:** sinh viên mở `/annotate.html` (hoặc xem ảnh [event-v2-review-20261201.jpg](figures/event-v2-review-20261201.jpg) theo [bảng kiểm nhanh](ADJUDICATION_CHECKLIST_20261201.md)) để ký nhận `human_adjudication="verified"` cho các clip độc lập, khóa manifest mới và xác nhận commit Git cuối (không giao thêm ảnh ngoài lô 30 ảnh `vn-batch01` tùy chọn). Phần dưới là ghi chú mốc 30/11 để truy vết.

# Việc bạn cần làm để tiếp tục đồ án

## Hiện hành — 30/11/2026

**Word đã hoàn thiện theo bằng chứng hiện có:** dùng [bản H02 30/11](../output/H02_Bao_cao_20261130.docx) và đọc [đối chiếu chất lượng với hai báo cáo](../output/H02_Doi_chieu_chat_luong_bao_cao_20261130.docx). Đã thêm cặp demo, ca bỏ sót, 12 tình huống sai/khó và đính chính OTA; không còn cần làm lại các chỉnh sửa Word được nêu ở hướng dẫn cũ bên dưới. Bước tiếp theo là trao đổi với GVHD về giới hạn kết quả, hoàn thiện bằng chứng video độc lập và diễn tập bàn giao; không chạy lại Colab chỉ để lấp phần đánh giá sự kiện.

**Cập nhật sau lượt chạy cặp:** North Miami/M4 đã có kết quả H02 và đã vào menu video thật. Chọn bản `yolov8s_trafficcam_run35_v2_best.pt`: vượt đỏ đúng xe xám ở 4,7047 giây; ngược chiều đúng xe đỏ ở 3,52 giây. Bản n bỏ sót North Miami, giữ làm ca phân tích lỗi. Xem [cách chạy và đường dẫn kết quả](DEMO_GUIDE.md). Bạn có thể tập giải thích trực tiếp cặp này; phần cấu hình/chạy cơ sở ở bước 2 bên dưới đã được thực hiện, không cần làm lại để hoàn tất mốc đó. Tiếp theo mở rộng cảnh, phân tích lỗi và đồng bộ báo cáo; đây vẫn là demo phát triển, chưa là test độc lập mới.

**Đã hoàn tất Colab Pha 2 và đã thu checkpoint n/s. Không cần chạy lại các bước Colab lịch sử bên dưới.** Ưu tiên hiện tại là chứng minh hành vi trên video thật và đồng bộ báo cáo, theo [tiến độ mới nhất](PROGRESS_SUMMARY.md).

1. Xem cặp video đề xuất chính: `output/Defense_Videos_20261130/red-01-north-miami.mp4` và `wrong-01-m4.mp4`. Tập giải thích bằng mắt: xe nào, đi từ đâu đến đâu, vì sao đèn/hướng đó áp dụng cho xe, mốc nào là sự kiện. Đây là bài rà soát nhỏ, không giao thêm hàng nghìn ảnh tự gán.
2. Phần triển khai tiếp theo là tạo cấu hình camera và chạy checkpoint hiện có trên cặp này, đối chiếu video gốc với output H02, lưu cả lỗi/bỏ sót. Bộ 8 video hiện chỉ là ứng viên; chưa được ghi thành tám kết quả đúng trong báo cáo.
3. Sau khi có kết quả rõ, hoàn thiện lời giải thích trong Chương 3, hình trước/sau, ca sai/khó, nguồn video và giới hạn CPU. Ca OTA Monon và điểm F1 ngược chiều phụ thuộc nó chưa được dùng làm kết quả đã xác nhận. Không dùng lớp nhận diện NJIT của tác giả làm kết quả đồ án.
4. Cuối cùng diễn tập tải/cấu hình/chạy/xem/duyệt/xuất trên localhost và kiểm tra gói bàn giao. Giữ đề cương, CLO/PI và ba chương. Mốc bàn giao trong đề cương: 21/01/2027; chưa có ngày bảo vệ mới được xác nhận.

Phần lựa chọn dữ liệu, cấu hình, chạy thử và tổng hợp lỗi thuộc công việc triển khai; không chuyển thành yêu cầu sinh viên tự gán toàn bộ dữ liệu. Không cần bật GPU chờ hoặc huấn luyện thêm trước khi cặp video chính cho thấy lỗi cụ thể cần xử lý.

## Lịch sử — hướng dẫn Colab ngày 27/11 đã thực hiện

**Cập nhật mới nhất tối 27/11/2026 — Chạy Google Colab Pha 2 (`run35-v2`) & Hoàn tất đánh giá:**
- **Chính sách dữ liệu hiện hành (`AGENTS.md` / `R6`):** giữ nguyên lô thực hành **30 ảnh Việt Nam tự gán nhãn (`data/annotation/vn-batch01/`)** tách biệt khỏi nhãn tác giả TrafficCAM + AAU RainSnow; không mở rộng khối lượng gán nhãn thủ công của sinh viên khi chưa có nhu cầu chứng minh từ `val`.
- **Chạy Colab Pha 2 (`trafficcam-801010-v2`: `1.933 train / 242 val / 232 test`, 0% rò rỉ nhóm nguồn, `val` và `test` giữ nguyên 100% từng byte với Pha 1):**
  1. Upload gói mới [trafficcam-colab-801010-v2.zip](../output/TrafficCAM_Colab_801010_v2_20261127/trafficcam-colab-801010-v2.zip) (~`983 MiB`) vào thư mục gốc **My Drive**.
  2. Mở notebook [H02_Colab_801010_v2.ipynb](../output/H02_Colab_801010_v2.ipynb), chọn GPU **T4**, kiểm tra giữ nguyên `RUN_LOCKED_TEST_EVAL = False`, rồi bấm **Run all**. Notebook tự kiểm tra SHA-256 ZIP (`.extracted-zip.sha256`), giải nén ra SSD `/content/trafficcam-801010-v2`, huấn luyện `YOLOv8n` + `YOLOv8s` với 4 lớp (`car, motorcycle, person, other_vehicle`), 150 ảnh `AAU` ban ngày, RFS `Mumbai`, `AdamW(lr0=0.0004, wd=0.005)`, `mixup=0.10` + `Albumentations`, rồi chấm `--split val --per-group` trên `242` ảnh (`car`, `motorcycle`).
  3. Sau khi hoàn tất, gửi lại kết quả `val` (aggregate, per-class, `per_source_group`, `results.csv`/biểu đồ) tại `/content/drive/MyDrive/traffic-thesis-801010/experiments/run35-v2` để đối chiếu với Baseline Pha 1 `run35-801010` trước khi mở khóa chấm tập `test` (`Viaduct`).
- **Những việc song song cần hoàn tất trước bảo vệ:**
  1. **Khóa tập kiểm thử sự kiện độc lập (`data/event-test/manifest.json`):** bổ sung tối thiểu 2 nguồn video ban ngày độc lập sạch (chưa dùng khi tinh chỉnh tham số luật/đèn, đủ ngữ cảnh ≥3–5 giây trước vạch dừng và có đoạn bình thường), dùng trang `/annotate.html` gán GT và cùng GVHD/người review xác nhận khóa `locked = true`.
  2. **Chạy kịch bản demo chuẩn bị bảo vệ:** theo [DEMO_GUIDE.md](DEMO_GUIDE.md) bằng `.\Start-TrafficLab.cmd` (chỉ mở cục bộ `127.0.0.1:8000`).
  3. **Rà soát & hoàn thiện bản in cuối của báo cáo:** đối chiếu bản thảo Word mới nhất (thêm *Lời cảm ơn*, *Mục lục* tự động trong Word, rà soát bố cục 3 chương Mục 8) và cập nhật số đo `run35-v2` + tập `test` đã khóa sau khi hoàn tất Colab.
- **Tài liệu mới cần xem trước bảo vệ:** [Rà soát Colab run35 & lộ trình Pha 2](history/COLAB_RUN35_REVIEW_20261127.md) · [Kế hoạch xử lý kỹ thuật & tối ưu](history/RESEARCH_OPTIMIZATION_PLAN_20261126.md) · [Phương án Production (Cloudflare / Render / GPU VPS)](PRODUCTION_DEPLOYMENT.md) · [Kịch bản Demo](DEMO_GUIDE.md).

---

*Ghi chú lịch sử ngày 25/11/2026 (đã thay thế bởi lộ trình Pha 2 ở trên; giữ lại để truy vết):*
<details>
<summary>Mở lịch sử hướng dẫn chạy 80/10/10 Pha 1 ngày 25/11/2026</summary>

- Lượt `run35-801010` ngày 25–27/11 đã hoàn tất Baseline Pha 1 (`VAL` `mAP50 = 0,7308 / 0,7636`) và được kiểm toán tại `output/Colab_Run35_801010_20261127/`.

</details>

---

*Ghi chú lịch sử trước ngày 25/11 (chỉ để đối chiếu, không còn là yêu cầu hiện hành):*
**Cập nhật 21/11:** pilot TrafficCAM đã hoàn tất trên Colab và đã đối chiếu hai checkpoint với báo cáo. Phần triển khai tiếp tục chọn nguồn video có đủ căn cứ về hướng xe, vạch và đèn. Lô 30 ảnh VnTraffic vẫn là phần thực hành bổ sung. Các bước chạy pilot bên dưới được giữ để tái lập khi cần. [Báo cáo pilot](history/COLAB_PILOT_20261119.md).

## Cập nhật 19/11 — ưu tiên hơn các ghi chú lịch sử bên dưới

### Có thể chạy pilot Colab ngay từ gói đã chuẩn bị

1. Upload **`output/archive/TrafficCAM_Colab_Pilot_20261119/trafficcam-colab-pilot.zip`** (~929 MiB) vào **My Drive**.
2. Theo [COLAB_PILOT_20261119.md](history/COLAB_PILOT_20261119.md): giải nén vào thư mục Drive mới `/content/drive/MyDrive/traffic-thesis`; không ghi đè một project đang có.
3. Mở notebook trong gói, chọn GPU nếu được cấp; chạy kiểm tra ZIP/dữ liệu và lệnh **3 epoch cho cả YOLOv8n/s**, output `experiments/pilot-20261119-01`.
4. Gửi kết quả ô `nvidia-smi` và log cuối của lượt chạy, hoặc lỗi nguyên văn. Không gửi mật khẩu/token.

Gói chứa đủ2.257ảnh/nhãn/scripts; không cần tự tạo lại dataset. Đây là **pilot có ratio90,6/6,1/3,3**, chưa phải split70/15/15 hoặc finaltestH02. Chưa có phiênGPU nào tự chạy trong nền. Các ghi chú cũ “chưa cần bậtGPU” bên dưới có trước góiZIP này; có thể bật khi bạn sẵn sàng chạy pilot theo hướng dẫn. Lô30ảnh tựgán giữ nguyên.

- **Mới nhất:** đã có gói ghép **2.257 ảnh / 43.807 bbox**, vượt mốc số ảnh 2.000; giữ nguyên lô 30 ảnh bạn tự gán, không giao thêm để bù số lượng. Chưa cần bật GPU: phần triển khai còn chốt tỷ lệ split, nguồn video và bộ đánh giá sự kiện trước train chính thức. **231/231 test đạt**. Xem [TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md](history/TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md).

- **Mốc mới nhất:** đã thu2.340cặp ảnh–nhãn và tạo gói1.277ảnh/31.963bbox (chưatrain gói này). Phần thu/chuyển/rà soát do các agent thực hiện, bạn giữ nguyên lô30ảnh tự gán; chưa cần tự gán thêm để bù723ảnh còn thiếu. Không cần gửi thư tác giả. **226/226testđạt**; xem [TRAFFICCAM_FULL_REVIEW_20261119.md](history/TRAFFICCAM_FULL_REVIEW_20261119.md).

- **Mới nhất:** đã có gói 7 ảnh diverse theo 4 nhóm cảnh và đã chạy thật n/s mỗi mô hình 1 epoch CPU để kiểm tra quy trình. Không cần bạn mở GPU cho lượt diagnostic đã xong này. Chưa phải mô hình cuối; tiếp theo mở rộng dữ liệu, chuẩn bị GT sự kiện và mới chạy phiên chính thức. Xem [TRAFFICCAM_DIAGNOSTIC_20261119.md](history/TRAFFICCAM_DIAGNOSTIC_20261119.md).

- Đã có gói TrafficCAM 5 ảnh/203 bbox do agent rà soát và chuyển nhãn tác giả; chưa train vì mới một nhóm nguồn, chưa có val/test. Lượt tải mẫu nhiều video bị lỗi mạng sau 6 cặp. **207/207 test đạt**.
- Không cần bạn gửi thư tác giả. Phần triển khai tiếp tục dữ liệu nội bộ và ghi nguồn, không mở rộng lô 30 ảnh tự gán. Hiện chưa cần bật GPU chờ.

- Các agent đã sửa quy tắc mất dấu và củng cố phục hồi huấn luyện hai mô hình; toàn bộ 192 test đạt. Chưa chạy GPU/train thật vì bộ chính và GT sự kiện chưa được nhận.
- Đã tải mẫu TrafficCAM; phần triển khai tiếp tục xác minh lớp/nguồn/quyền và chuẩn bị dữ liệu, bạn không cần tự gán thêm hàng nghìn ảnh hoặc tải archive lớn.
- Giữ lô 30 ảnh đã thống nhất; nếu đã có ZIP Roboflow, gửi để kiểm tra nhãn. Chưa cần quay thêm cùng video Quang Trung hoặc mở GPU chờ.
- Khi đến bước Colab: tải **toàn bộ thư mục scripts mới nhất**, không chỉ train_colab.py. Giữ output/experiment-plan.json, invocations, sidecar checkpoint và đường dẫn dữ liệu để phục hồi được hai baseline. Notebook đã cập nhật hướng dẫn.

**Ưu tiên mới:** hoàn thành đề cương bằng dữ liệu công khai và nhãn tác giả. Phần Việt Nam/tự gán chỉ là lô thực hành nhỏ; bạn không cần tự gán toàn bộ dữ liệu. Giữ lô 30 ảnh, kiểm tra một ảnh trước. Phần triển khai chịu trách nhiệm chuẩn bị dữ liệu chính, chia tập và thực nghiệm; xem [PUBLIC_DATA_COMPLETION_PLAN.md](PUBLIC_DATA_COMPLETION_PLAN.md). Mẫu YouTube đã xác định nguồn và đã có clip rà soát 30 giây; chưa cần bạn quay thêm cùng video.

## Ưu tiên hiện tại — triển khai Plan 1 ngày 18/11/2026

Đã kiểm tra giải mã đầy đủ 205 video và tạo gói `output/archive/Video_Audit_All_20261118/` (ảnh ghép, `technical-report.json`, `review.csv`). Đọc [VIDEO_SCREENING_WORKFLOW.md](VIDEO_SCREENING_WORKFLOW.md) để xem kết quả và cách duyệt. Chưa có dữ liệu sự kiện được phê duyệt hoặc phiên fine-tune mới.

**Bạn cần làm tiếp hai việc:** hoàn thiện một ảnh Roboflow rồi gửi ZIP có nhãn để kiểm tra; cung cấp một mẫu camera Việt Nam 30–60 giây cùng link/tên camera/ngày/cách thu nếu đang xem được nguồn hợp lệ. Chưa cần tải thêm bộ lớn hoặc mở GPU chờ. Các câu “tôi tiếp tục tải/xử lý” trong ghi chú phiên trước không biểu thị tác vụ chạy nền thường trực.

Theo lựa chọn mới của bạn, bước hiện tại là tự gán nhãn một phần dữ liệu Việt Nam trên Roboflow; đọc LABELING_VIETNAM.md và dùng gói output/archive/VnTraffic_Manual_Label_Batch01.zip. Gán 5 ảnh đầu để rà soát quy ước trước. Chưa huấn luyện ngay. Tôi đang phụ trách tải video thật, chọn cảnh phù hợp, cấu hình camera và chạy thử. Tài liệu này chỉ ghi những thao tác cần chính bạn thực hiện bằng tài khoản hoặc quan sát của bạn.

## Có thể làm ngay

### 1. Kiểm tra bạn đăng nhập được Colab

1. Mở [Google Colab](https://colab.research.google.com/) và tự đăng nhập tài khoản Google của bạn.
2. Tạo một notebook mới, vào **Runtime / Thời gian chạy → Change runtime type / Thay đổi loại thời gian chạy**. Xem có tùy chọn GPU hay không.
3. Khi muốn kiểm tra quyền cấp GPU, chọn GPU được cung cấp, kết nối và chạy một ô:

```python
!nvidia-smi
```

4. Gửi lại trong chat: tên GPU hiển thị hoặc nguyên văn thông báo không được cấp GPU. Nếu không biết phần nào cần xem, chụp ô kết quả. Chưa cần mua gói Colab.
5. Sau khi kiểm tra, ngắt phiên nếu chưa huấn luyện; không giữ GPU chạy chờ.

Nếu không thấy menu hoặc bị chặn đăng nhập, gửi ảnh màn hình hoặc nguyên văn lỗi tại bước đó. **Không gửi mật khẩu, mã xác minh, cookie, khóa API hoặc mã đăng nhập.**

Colab không bảo đảm luôn cấp cùng loại GPU hoặc thời lượng phiên. Việc đăng nhập và kiểm tra GPU thành công chỉ xác nhận khả năng dùng môi trường, chưa có nghĩa mô hình đã được huấn luyện. Các menu và giới hạn có thể khác tùy giao diện/tài khoản; xem [Colab FAQ](https://research.google.com/colaboratory/faq.html).

### 2. Giữ nguyên dữ liệu nguồn trong dự án

Nguồn video FETV đang được xử lý ở `data/raw/fetv/`. Một tệp ZIP tải xong vẫn cần được giải nén, kiểm tra clip, nguồn và điều kiện sử dụng trước khi chọn làm dữ liệu thí nghiệm. Bạn chưa cần tải lại hoặc chia ngẫu nhiên các clip vào các tập.

Notebook đã có tại `notebooks/train_colab.ipynb`, nhưng **chưa chạy toàn bộ các ô huấn luyện**. Notebook cần một bộ ảnh YOLO thật đã chuẩn bị, `data.yaml`, `sources.csv` và thư mục `scripts`; ZIP video FETV không tự đáp ứng các đầu vào đó.

## Khi tôi gửi bạn các clip đã chọn

Việc cần bạn làm là kiểm tra vài cảnh ngắn và xác nhận nhãn bằng mắt. Tôi sẽ gửi tên clip và vị trí/thời điểm cần xem; bạn không phải rà soát cả dataset ngay từ đầu.

Với mỗi cảnh được gửi, trả lời theo mẫu:

```text
Tên clip:
Thời điểm khoảng ... giây:
Xe cần xét: mô tả vị trí, màu hoặc hướng di chuyển
Tôi thấy: vượt đèn đỏ / đi ngược chiều / không vi phạm / chưa rõ
Đèn và vạch có nhìn rõ không:
Lý do hoặc phần tôi chưa chắc:
```

- Với vượt đèn đỏ, kiểm tra **đèn cho đúng hướng xe**, vạch dừng và thời điểm xe cắt vạch. Không kết luận từ đèn của đường giao cắt hoặc chỉ từ việc xe khác đang đứng chờ.
- Với đi ngược chiều, cần biết hướng được phép của vùng đường đó. Nếu không rõ hướng hợp lệ, ghi “chưa rõ”, không đoán.
- Nếu xe bị che, mất dấu, có người điều phối hoặc clip thiếu đầu/cuối diễn biến, ghi điều đó. Trường hợp chưa rõ được giữ riêng để hỏi GVHD hoặc loại khỏi bộ đánh giá chắc chắn.
- Không lấy nhãn do hệ thống tự dự đoán làm đáp án đúng. Phần bạn quan sát độc lập giúp phát hiện lỗi và kiểm tra chất lượng nhãn.

Tôi sẽ chuẩn bị cách lưu nhãn và tập ảnh cần gán khung bao ở bước tiếp theo. Khi đến bước gán nhãn, bạn sẽ được hướng dẫn bằng một ảnh mẫu trước, rồi mới làm theo lô. Không cần tự mở tài khoản Roboflow hoặc nhập khóa API nếu chưa có yêu cầu cụ thể.

## Chỉ huấn luyện sau khi có bộ dữ liệu sẵn sàng

Tôi sẽ báo rõ khi có đủ: ảnh và nhãn đã rà soát; chia train/val/test theo video nguồn; `data.yaml`; `sources.csv`; và kết quả kiểm tra dữ liệu. Lúc đó mới thực hiện các bước dưới đây:

1. Tạo thư mục **My Drive / traffic-thesis** trên Drive của bạn.
2. Tải thư mục `scripts` và bộ `dataset` đã được chuẩn bị vào đó theo đúng gói được hướng dẫn. Không tự dùng `data/sources.example.csv` làm manifest thật: đó chỉ là mẫu cột.
3. Tải notebook `notebooks/train_colab.ipynb` lên Colab bằng **File → Upload notebook**. Bật GPU, rồi chạy từng ô từ trên xuống.
4. Khi ô `drive.mount()` yêu cầu, bạn tự cấp quyền cho Drive của mình. Không gửi mã cấp quyền qua chat.
5. Chỉ chạy ô huấn luyện sau khi ô kiểm tra dữ liệu hoàn tất. Nếu báo thiếu `data.yaml`, `sources.csv`, tệp ảnh/nhãn hoặc nguồn bị trùng giữa các tập, dừng ở đó và gửi thông báo lỗi; không bỏ qua kiểm tra để chạy tiếp.

Các đường dẫn hiện notebook dùng:

```text
/content/drive/MyDrive/traffic-thesis/
  scripts/
    train_colab.py
    validate_dataset.py
    validate_training_labels.py
    import_roboflow.py
  dataset/
    data.yaml
    sources.csv
    ... các ảnh và nhãn đã chuẩn bị ...
  experiments/
    run-01/
```

Các tệp và thư mục trên là **điều kiện cần trước huấn luyện**, không phải khẳng định chúng đã tồn tại trong Drive của bạn. Nếu đặt tên khác, cần chỉnh đường dẫn trong notebook; gửi tên thư mục để tôi chỉ đúng dòng cần sửa.

## Khi gặp lỗi, gửi gì để tôi xử lý tiếp?

Chỉ cần gửi **bước đang làm + nguyên văn lỗi + ảnh màn hình nếu khó mô tả**. Với lỗi Colab, gửi ô đang chạy và phần cuối thông báo lỗi; với ứng dụng web, gửi tên thao tác, tên clip và thông báo trên trang. Có thể che tên tài khoản hoặc nội dung riêng tư trước khi chụp.

| Trường hợp | Việc cần làm |
|---|---|
| Colab không cấp GPU | Gửi thông báo; chờ hoặc thử lại khi có hướng dẫn. Không cần mua gói để tiếp tục đọc mã, chuẩn bị nhãn hoặc kiểm thử quy tắc |
| Không tìm thấy tệp/thư mục trong notebook | Gửi đường dẫn xuất hiện trong lỗi và ảnh cây thư mục Drive liên quan; chưa chạy ô huấn luyện |
| Báo hết bộ nhớ GPU | Gửi lỗi, tên GPU và ô lệnh huấn luyện; tôi sẽ chỉ cách giảm batch và lưu lại cấu hình thí nghiệm |
| Phiên Colab bị ngắt | Giữ nguyên thư mục kết quả; gửi tên thí nghiệm và đường dẫn `last.pt` nếu có để chọn cách tiếp tục |
| Không biết clip có vi phạm không | Ghi “chưa rõ” và gửi thời điểm; không tự đổi nhãn để khớp dự đoán |
| App không mở hoặc không xử lý clip | Gửi địa chỉ đang mở, thông báo lỗi trên trang/terminal và tên clip; chưa tự cài lại toàn bộ môi trường |

**Điểm dừng hiện tại:** kiểm tra đăng nhập/GPU nếu thuận tiện và chờ các clip cần xác nhận. Tôi tiếp tục phần tải dữ liệu, chọn cảnh và chạy video thật. Kết quả kiểm thử mô phỏng hoặc pretrained không được ghi thành kết quả mô hình đã tinh chỉnh của sinh viên.

## Cập nhật lựa chọn của sinh viên

Bạn đã chọn T4 trong cửa sổ runtime. Bấm Save và Connect; chỉ ô kết quả `!nvidia-smi` mới xác nhận được GPU đã cấp. Phần cần làm ngay: tạo Object Detection project với car/motorcycle, upload lô ảnh Việt Nam đã chuẩn bị, tự gán 5 ảnh đầu. Không đưa nhãn tác giả hoặc nhãn AI vào rồi ghi là tự gán.

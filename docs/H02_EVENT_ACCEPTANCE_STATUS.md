# Điều kiện đưa video vào đánh giá sự kiện H02

## Trạng thái hiện hành — 07/12/2026 (Khóa bộ test sự kiện độc lập `event-test-v2`)

- **Đã khóa sạch [data/event-test-v2/manifest.json](../data/event-test-v2/manifest.json) (`locked=true`, `human_adjudication="verified"`):** gồm **3 clip 720p từ 3 nhóm nguồn độc lập (`2.088` khung)**: `boynton-red` (`red_light` tại `1,134s`, `[0,50; 0,64]`), `ninghai-wrong` (`wrong_way` tại `1,401s`, `[0,567; 0,522]`) và `canmore-normal-60s` (`normal`, `60,0s` đủ chu kỳ xanh–vàng–đỏ–xanh, `events: []` do sinh viên xác nhận trực tiếp).
- **Loại khỏi positive GT chính thức (`rejected`):** `aurora-red-0010` (`720×480`) sau khi kiểm tra trực tiếp từng khung `f=126..329` cho thấy xe bán tải trắng dừng lại hợp lệ trước vạch (`f=290..329`) và xe SUV tối màu rẽ phải khi đèn đỏ (`~7,1s`) không đủ căn cứ biển cấm rẽ phải, đồng thời `326/330` khung bị đèn mờ `S<90` → giữ làm ca phân tích giới hạn tín hiệu `fail-closed`.
- **Cổng kiểm tra nghiêm ngặt `--strict-adjudication`:** `validate_event_test_manifest.py data/event-test-v2/manifest.json --strict-adjudication` trả về `valid=true, adjudicated_clean=true, accepted_count=3, source_groups=3, errors=[]`.
- **Kết quả đo tại [event_test_v2_summary.json](../output/Event_Test_v2_20261207/event_test_v2_summary.json):**
  - *Chạy mù tiền suy luận (cấu hình v1 chưa dời vạch Canmore):* `s-v2` đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`) và ngược chiều `TP=1/FP=0/FN=0` (`F1=1,0000`); `n-v2` đạt vượt đỏ `TP=1/FP=1/FN=0` (`F1=0,6667`) và ngược chiều `TP=0/FP=0/FN=1` (`F1=0,0000`).
  - *Đối chứng độ nhạy vạch Canmore (`canmore-stopcurb-v2`):* `s-v2` đạt `F1=1,0000` cả vượt đỏ (`0/1.800` FP) lẫn ngược chiều; `n-v2` đạt vượt đỏ `F1=1,0000` và ngược chiều `F1=0,0000`.
- **Hồ sơ v1 (`data/event-test/manifest.json`):** giữ nguyên `locked=true` kèm sidecar `ota-monon-adjudication-20261129.json` (`disputed`) để truy vết lịch sử; bị chặn bởi `--strict-adjudication`.

## Trạng thái lịch sử — 30/11/2026

**Sau lượt chạy cặp:** đã inference North Miami và M4 bằng cả n/s-v2, có kết quả đúng hai hành vi với bản s và đã tích hợp menu demo (`output/Defense_Pair_20261130/visual-review.json`). Hai clip này hiện rõ ràng thuộc phát triển/demo; sáu clip còn lại trong bộ tám chưa chạy ở lượt cặp. Các ghi chú “chưa inference bộ mới” phía dưới ghi trạng thái trước lượt này. Chưa có GT độc lập mới hoặc điểm F1 mới; kết quả đúng trên demo không phân xử ca OTA cũ.

Manifest cũ `data/event-test/manifest.json` hiện **`locked=true`**, không còn ở trạng thái 0 accepted như các mốc lịch sử bên dưới. Đã chạy đánh giá ngày 29/11. Tuy nhiên, ca OTA Monon đang **disputed** vì không đủ căn cứ loại trừ thao tác lùi; rút kết luận nhận đúng ngược chiều và diễn giải TP/F1 phụ thuộc ca này. Giữ manifest/GT/prediction khóa để truy vết, kèm `data/event-test/ota-monon-adjudication-20261129.json`. Validator cấu trúc hiện chưa đọc sidecar, do đó kết quả hợp lệ không tự xác nhận lại hành vi.

Bộ mới `output/Defense_Videos_20261130/manifest.json` gồm 4 cảnh vượt đỏ ATS, 2 ứng viên ngược chiều ưu tiên (M4, SO-TAD 50), 1 dự phòng ngắn SO-TAD 131 và 1 tham chiếu NJIT có overlay tác giả. **Chưa có inference H02 mới hoặc GT độc lập trên bộ mới.** Bốn ATS cùng source group. Chưa đưa các clip này vào train/test H02; tên thư mục `train/test` SO-TAD là tên tác giả. Sau khi dùng để chọn/sửa cấu hình, phải ghi là phát triển/demo; không đổi tên để coi thành holdout mới.

Ưu tiên chốt đèn–hướng–vạch và nhãn thời gian trên một cặp North Miami/M4, rồi chạy cơ sở và kiểm tra lỗi. Muốn công bố đánh giá độc lập mới phải có phiên bản riêng, nguồn chưa dùng phát triển, bao phủ đoạn bình thường, nhãn được duyệt và ngưỡng đóng băng trước đo. Không ghi đè bộ test cũ hoặc tự sửa nhãn tranh luận thành normal. Xem [tiến độ và điều kiện hoàn thành](PROGRESS_SUMMARY.md), [nguồn/mốc xem video](DEMO_GUIDE.md).

## Lịch sử trước khi khóa test

Ngày 25/11/2026, đã tạo thêm một nhãn red_light cho xe con đỏ ở đoạn IIHS ngày số 3. Thời điểm đại diện 1,301 giây trên đoạn ngày, giữ khoảng bất định khung 38–40. Bản trích 31 khung có hồ sơ đã duyệt và điểm đáy giữa xe chuẩn hóa. Tập test cuối chưa khóa. [Ảnh đèn, vạch và nhãn](history/IIHS_TEMPORAL_REVIEW_20261125.md).

Ngày 25/11/2026, đã lưu một nhãn wrong_way cho bản trích 13 khung của NJIT camera 1, có điểm ảnh thủ công và ánh xạ về video nguồn. Lượt này xác nhận chuyển động của xe con trong đoạn ngắn. Chưa cập nhật thành tập test cuối hoặc gán âm tính cho toàn bộ video. [Hồ sơ duyệt](history/NJIT_TEMPORAL_REVIEW_20261125.md).

## Trạng thái manifest test — 24/11/2026

[Manifest candidate độc lập](../data/event-test/manifest.json) đã khóa bằng
`locked=false`: 5 clip candidate, 0 clip accepted, 0 ground truth vượt đỏ,
0 ground truth ngược chiều và 0 clip bình thường đã duyệt. Manifest không tạo
GT mới hoặc tự xác nhận vi phạm. Công cụ
[validate_event_test_manifest.py](../scripts/validate_event_test_manifest.py)
chặn khóa nếu thiếu review verified, source group, hai loại sự kiện và
cảnh bình thường.

## Sàng lọc năm cửa sổ OTA còn lại ngày 24/11/2026

Đã đối chiếu bảng nhãn với index để xác định đủ năm cửa sổ chưa dùng của Medical Drive và S116th Street. Giữ ID tác giả, thời gian UTC, nhóm camera/ngày và danh sách khung trước khi mở ảnh. [Danh mục cửa sổ](../output/archive/OTA_holdout_plan_20261124/windows.json).

Đã lấy đúng một ảnh giữa mỗi cửa sổ bằng HTTP Range trên TAR, kiểm tra header TAR và lưu hash ảnh. Cả năm ảnh quan sát là cảnh đêm, đèn đường và đèn xe sáng rõ. Loại các cửa sổ này khỏi tập đánh giá ban ngày. Việc lấy mẫu chỉ phục vụ loại theo ánh sáng, chưa tạo nhãn vi phạm hoặc nhãn bình thường. [Nguồn ảnh và quyết định](../output/archive/OTA_holdout_plan_20261124/samples.json).

| Nhãn tác giả | Camera | Khung mẫu | Ảnh đã xem |
|---|---|---:|---|
| 22, aea4b… | Medical Drive | 427218 | [Ảnh](../output/archive/OTA_holdout_plan_20261124/RangelineSMedicalDr-427218.jpg) |
| 22, 12ade… | Medical Drive | 271792 | [Ảnh](../output/archive/OTA_holdout_plan_20261124/RangelineSMedicalDr-271792.jpg) |
| 23, 512c7… | S116th Street | 571048 | [Ảnh](../output/archive/OTA_holdout_plan_20261124/RangelineS116thSt-571048.jpg) |
| 23, 27d69… | S116th Street | 683381 | [Ảnh](../output/archive/OTA_holdout_plan_20261124/RangelineS116thSt-683381.jpg) |
| 23, b4fb9… | S116th Street | 473738 | [Ảnh](../output/archive/OTA_holdout_plan_20261124/RangelineS116thSt-473738.jpg) |

Phần còn dùng được hiện tại của OTA gồm ca Medical Drive gần đã có cảnh báo, ca xa dùng phân tích hộp nhỏ và ca Monon chờ xác định nhánh cùng ID xe. Chưa thể chốt tập test chỉ từ tám nhãn 22/23. [Mã lập danh mục](../work/plan_ota_holdout.py) · [Mã đọc ảnh theo vùng byte](../work/sample_ota_holdout.py).

## 24/11/2026 — đã lấy được nhãn tác giả và chuỗi ảnh OTA

**Một ca đi ngược chiều có thể kiểm tra trực tiếp tại Medical Drive.** Đối chiếu camera `RangelineSMedicalDr` với thông báo TP Carmel xác nhận vòng xuyến đã mở tại South Range Line Road và Medical Drive. Hướng lưu thông quanh đảo là ngược chiều kim đồng hồ. Đã lấy đúng hộp theo ID gốc `b95176df8634329cafd54753b5124714` tại 164 khung. Xe tối màu tiến từ gần camera, rẽ sang trái ở phía gần của đảo, chạy theo chiều kim đồng hồ để quay về nhánh vừa đến. Xe đỏ sau nó đi vòng về bên phải đảo. Đã kiểm tra bằng ảnh gốc; hộp theo dõi của tác giả chỉ giúp định danh khi có nhiều xe. [Ảnh có ID theo mã tác giả](../output/archive/OTA_Medical_review_b951/author-track.jpg) · [Thông báo của thành phố](https://content.govdelivery.com/accounts/INCARMEL/bulletins/31689e1) · [Quy ước vòng xuyến của cơ quan quy hoạch Central Indiana](https://s3-us-east-2.amazonaws.com/mpo-website-2025/wp-media-folder-impo/wp-content/uploads/2025/12/IMPO-Central-Indiana-Vision-Zero-Toolkit-10-17-25.pdf).

Trong video dẫn xuất 320 × 180, đã giải mã lại 188/188 khung với thời điểm trình chiếu khớp từng mili giây nguồn. Từ khung 46354 đến 46366, đáy giữa xe đo trên ảnh đi từ khoảng (146,84) đến (128,79) pixel trong 1,402 giây. Khung sau tương ứng 15,628 s tính từ đầu đoạn, vị trí chuẩn hóa (0,400; 0,439). Đây là một điểm xác nhận xe **đã** đi ngược, chưa phải thời điểm kích hoạt sớm nhất theo cấu hình H02. Dùng minh họa dương tính trong Chương 3; giữ riêng khỏi tập test chấm F1. Ca mã 22 thứ hai (`5234…`) thuộc xe rất nhỏ ở xa camera, không dùng làm nhãn điểm đã xác minh. [Clip giữ thời gian gốc](../output/archive/OTA_Medical_review_b951/medical-diagnostic.mp4) · [Hồ sơ nhãn minh họa](../output/archive/OTA_Medical_review_b951/diagnostic-event.json) · [Bốn ảnh gốc phóng to tại khung 46354, 46360, 46363, 46366](../output/archive/OTA_Medical_review_b951/anchor-crops.png) · [Ca ở xa](../output/archive/OTA_Medical_review_5234/author-track.jpg).

H. Lichtenberg, Starwit Technologies GmbH (2025), *Overhead Traffic Anomalies*, dữ liệu TP Carmel, Indiana, CC BY-NC-SA 4.0. Đã tải ba bảng nhãn của tác giả và từ điển. Đếm được **8 dòng có mã 22 hoặc 23**: MononElmStreetNB có một ca mã 22, RangelineS116thSt có ba ca mã 23, RangelineSMedicalDr có bốn ca mã 22. Mã 22 mô tả đi ngược trong thời gian ngắn rồi thoát đúng hướng, mã 23 chỉ xe ở phía đường sai. Mỗi dòng có ID đối tượng, giờ đầu và cuối theo mili giây UTC. [Trang tác giả và giấy phép](https://huggingface.co/datasets/ssweetigrid/overhead-traffic-anomalies) · [Các bảng nhãn đã tải](../data/raw/ota-review).

Đã tải shard Monon 238.489.600 byte và ghép bảng thời gian với ảnh gốc của đối tượng `b147881ec0f93d439d4f8afce1b8f39d`. Cửa sổ nhãn 14:18:40,887–14:19:00,322 UTC ngày 28/07/2025. Giải mã 233 ảnh 320 × 180 quanh cửa sổ, khoảng cách giữa hai ảnh liên tiếp 96–105 ms. Chuỗi quan sát là camera cố định ban ngày, xe ô tô màu xám di chuyển ở phần trên của giao lộ; có xe thứ hai đi vào khung. Thành phố xác nhận các đường cho xe hai bên hành lang Monon là đường một chiều. Để chốt nhãn H02 cần định vị chính xác nhánh một chiều trên hình, đối chiếu xe với ID tác giả và xác định mốc đủ thời gian đi ngược cùng tọa độ đáy xe. Khoảng 19,435 giây của tác giả là thời lượng nhãn, chưa phải thời điểm kích hoạt luật H02. Giữ camera Monon chung một nhóm nguồn; hai camera còn lại chưa dùng chỉnh luật. [Chuỗi ảnh có mốc tương đối với đầu nhãn](../output/OTA_Monon_review/window.jpg) · [Thời gian gốc và SHA-256](../output/OTA_Monon_review/window.json) · [Thông báo thành phố](https://content.govdelivery.com/accounts/INCARMEL/bulletins/323b75d) · [Mã tái lập](../work/review_ota_monon.py).

## Nguồn có căn cứ đối chiếu độc lập — 23/11/2026

### Sàng lọc nguồn thay thế trước khi tải lớn

| Nguồn | Đã kiểm tra | Quyết định cho H02 |
|---|---|---|
| [pNEUMA Vision — Zenodo 7426506](https://zenodo.org/api/records/7426506) | Bản phát hành ghi CC BY 4.0. Kiểm tra URL nội dung của `20181029_D4_0900_0930.zip` bằng `Range: bytes=0-255` nhận HTTP 206, xác nhận tệp có thể đọc từng phần (4.729.528.134 byte). [Mô tả của tác giả](https://github.com/shgold/pNUEMA-Vision-toolbox) cho biết chỉ xuất mỗi khung thứ 10 cùng vị trí, hướng thân xe và ID. [FAQ EPFL](https://open-traffic.epfl.ch/index.php/downloads/) cho biết không cung cấp lịch pha đèn. | Có thể khảo sát quỹ đạo và ảnh thưa. Không tải toàn bộ để chấm H02: cần video đủ dày quanh mốc cắt vạch và bằng chứng pha đèn đúng làn. Hướng thân xe trong nhãn cũng không phải hướng được phép. |
| [inD — RWTH Aachen](https://levelxdata.com/ind-dataset/) | Có bản đồ Lanelet2/OpenDRIVE và quỹ đạo; danh mục gói nêu một ảnh nền từ trên cao cho mỗi địa điểm. Quy trình tải yêu cầu đơn xin truy cập được duyệt. | Tham khảo cách mô tả làn; chưa có video gốc khớp quỹ đạo được xác nhận trong gói được mô tả. |
| [AI City 2022 Track 1 — CityFlowV2](https://www.aicitychallenge.org/2022-data-and-evaluation/) | Có video camera cố định và thời gian lệch giữa các camera. Nhãn của track chỉ bao phủ xe đi qua ít nhất hai camera, phục vụ theo dõi liên camera. | Không dùng đoạn thiếu nhãn của nguồn này làm đoạn bình thường. Chưa thấy hồ sơ pha đèn gắn làn hoặc nhãn hai hành vi của H02 trong đặc tả track. |

Chưa có nguồn thay thế nào trong ba nguồn trên đủ căn cứ chấm sự kiện; lượt này chỉ đọc metadata và 256 byte của gói pNEUMA Vision. Khi chọn nguồn tiếp theo, thử trước **một clip gốc có thể tải và một hồ sơ đối chiếu của chính clip đó** (mã camera/phiên, hướng làn hoặc pha đèn có thể ghép theo thời gian). Sau đó mới trích và rà ca đầu tiên. Không suy pha đèn từ dòng xe khi dựng nhãn tham chiếu vượt đỏ.

**Cập nhật video Lankershim:** [danh mục riêng trên Data.gov](https://catalog.data.gov/dataset/next-generation-simulation-ngsim-program-lankershim-boulevard-videos) ghi **CC BY-SA 4.0** cho video, khác hồ sơ quỹ đạo. Có bản gốc và bản chèn ID cho năm camera, hai khoảng quay; camera đánh số từ nam đến bắc. Đã thử `HEAD` và `GET Range: bytes=0-255` trên URL tải ZIP do danh mục công bố; cả hai trả HTTP 403. Chưa có video cục bộ để ghép với sơ đồ làn.

| Nguồn | Căn cứ do đơn vị công bố cung cấp | Tình trạng sử dụng trong H02 |
|---|---|---|
| FHWA Utah | Clip khoảng 20 giây quanh pha vàng. Bộ SPaT Utah có thời điểm và trạng thái theo nhóm tín hiệu tại nút giao. [Video](https://catalog.data.gov/dataset/traffic-signal-change-and-clearance-interval-pooled-fund-study-utah-video-data) · [SPaT](https://catalog.data.gov/dataset/traffic-signal-change-and-clearance-interval-pooled-fund-study-utah-spat-data) | Ưu tiên cho vượt đèn đỏ. Máy chủ trả HTTP 403 khi đọc phần đầu ZIP và khi yêu cầu một dòng SPaT. Chưa xác nhận hai tập có chung nút và khoảng quay. Khi lấy được mẫu, cần ghép mã nút, giờ ghi và nhóm đèn với hướng xe, rồi kiểm tra khung xe cắt vạch. |
| FHWA Arizona | Catalog có clip quanh pha vàng và dẫn đến dữ liệu pha đèn của dự án. [Hồ sơ Arizona](https://catalog.data.gov/dataset/traffic-signal-change-and-clearance-interval-pooled-fund-study-arizona-video-data) | Liên kết SPaT trỏ sang bộ Utah. Không dùng nhật ký này để gán pha cho Arizona. Yêu cầu HEAD và GET một phần gói video đều trả HTTP 403. |
| NGSIM Lankershim Boulevard | Sơ đồ FHWA mô tả hướng của từng làn và vị trí tín hiệu. Dự án có video và quỹ đạo phương tiện. [Sơ đồ và mô tả hiện trường](https://www.fhwa.dot.gov/publications/research/operations/07029/index.cfm) | Ưu tiên cho chiều hợp lệ. Cần khớp camera với giao lộ bằng tên đường và hình học, sau đó xem xe di chuyển trong làn. Chưa xác nhận một trường hợp đi ngược chiều. |

Ba nguồn trên đóng góp **0 sự kiện mới** vào tập đánh giá ở lần rà soát này. Trước khi lưu hoặc chia sẻ trích đoạn, đối chiếu điều khoản sử dụng của đúng tệp.

**Đối chiếu thêm NGSIM:** hồ sơ FHWA ghi ngày thu 16/06/2005, năm camera và hai khoảng 08:30–08:45, 08:45–09:00; bộ đầy đủ có video, thời gian tín hiệu và thông tin biển báo. [Catalog dữ liệu](https://catalog.data.gov/dataset/next-generation-simulation-ngsim-vehicle-trajectories-and-supporting-data) ghi CC BY-SA 3.0 cho hồ sơ quỹ đạo và dẫn riêng tới danh mục video Lankershim `uv3e-y54k`. Cả yêu cầu hai dòng danh mục và yêu cầu metadata cột trên máy chủ video đều trả HTTP 403. Chưa đưa nguồn vào tập test. Nếu truy cập được, ưu tiên ghép một camera với sơ đồ làn và một phiên 15 phút trước khi rà sự kiện.

Ngày 23/11/2026, đã đối chiếu nhãn A của Idiap với hình ảnh tại 02:52–03:32. Xác nhận xe dừng quá vạch. Pha đèn điều khiển xe lúc cắt vạch và chiều đường hợp lệ còn thiếu căn cứ. Nguồn được dùng cho bài thử vận hành. [Ảnh và quyết định sử dụng](history/IDIAP_TRAFFIC_JUNCTION_20261123.md).

Ngày 21/11/2026. Các minh chứng đã rà soát dưới đây phục vụ thiết kế và phân tích lỗi. Tập đánh giá độc lập cho cả hai hành vi và các đoạn giao thông bình thường vẫn còn thiếu. [Đề cương và tiêu chí PI 1.2, 1.4, 3.1](OUTLINE_TRACEABILITY.md).

| Ứng viên | Minh chứng sẵn có | Căn cứ cần bổ sung |
|---|---|---|
| Vượt đèn đỏ · TE03 | Sedan bạc qua đường kẻ đang xét khoảng 1,7–1,9 giây tính từ đầu tệp. Có ảnh đèn thật và chuỗi trước/sau. [Chuỗi khung](../output/archive/Event_Candidates_20261119/reviewed/TE03-crossing-followup.jpg) | Xác nhận đường kẻ là vạch dừng của làn xe, đầu đèn giữa điều khiển làn đó và đã đỏ khi xe cắt. Khi đủ căn cứ, ghi giây và vị trí đáy giữa xe tại thời điểm cắt trong cùng hệ tọa độ với dự đoán. |
| Vượt đèn đỏ · TE04 | Xe máy đi qua vùng vạch ở 1,67–2,33 giây trong bản cắt `video6.mp4`. [Đối chiếu bản tổng hợp](../output/archive/Zenodo_Traffic_Followup_20261121/video6-TE04-overlap.jpg) | Xác định hướng đi thẳng/rẽ và đầu đèn tương ứng. Hai tệp có đoạn trùng, phải giữ chung nhóm nguồn. |
| Đi ngược chiều · FETV 002_014 | Tác giả nêu ví dụ xe máy đỏ. Quỹ đạo quan sát đi qua vùng thử nghiệm. YOLOv8s giữ ID 84 trong vùng 0,533 giây. [Hồ sơ hình học và nhật ký](history/FETV_001_DIRECTION_20261121.md) | Xác minh hướng được phép tại nhánh đường. Đánh dấu giây và điểm neo trên ảnh nguồn độc lập với dự đoán. Nếu dự đoán dùng bản pilot cắt vuông, cần quy đổi tọa độ và đối chiếu thời gian về cùng hệ quy chiếu trước khi ghép. |
| Quang Trung · W03, W04 | Có mốc 19–24 và 29–35 giây của bản quay, thấy hai chiều xe và vùng có đèn. [Ảnh đánh dấu](../output/archive/Event_Candidates_20261119/reviewed/QT01-association-uncertain.jpg) | W03 thiếu liên hệ đèn–làn và quyền rẽ. W04 thiếu căn cứ hướng hợp lệ. Cả hai cửa sổ còn chờ kết luận. |
| Đoạn bình thường | Ảnh và các cửa sổ đã xem nằm trong [hàng đợi rà soát](../output/archive/Event_Candidates_20261119/reviewed/annotation-draft-uncertain.json). | Chọn phiên nguồn phù hợp, ghi đầu/cuối khoảng đã xem đủ và xác nhận điều kiện quan sát từng hành vi. Một đoạn đã chạy chế độ chỉ nhận diện sẽ luôn có danh sách cảnh báo rỗng. |

Khi chuẩn bị tập chính thức, lưu quyền dùng, khóa nhóm nguồn/phiên, lập nhãn độc lập và khóa cấu hình trên tập kiểm định. Các clip ở bảng đã được dùng để phân tích; cần dành phiên riêng cho bài kiểm tra cuối. [Quyết định dữ liệu](DATA_SELECTION_DECISION.md) · [Điều kiện quay video](VIDEO_CAPTURE_GUIDE.md).

## Đầu vào của công cụ đánh giá

### Sàng lọc bổ sung ba nhóm FETV ngày 23/11/2026

Đã đối chiếu SHA-256 và xem khung giữa của 51 clip, gồm [27 clip nhóm 005](../output/archive/FETV_groups_20261123/FETV-source-005.jpg), [12 clip nhóm 016](../output/archive/FETV_groups_20261123/FETV-source-016.jpg) và [12 clip nhóm 019](../output/archive/FETV_groups_20261123/FETV-source-019.jpg). Hai nhóm đầu có vạch sang đường rõ nhưng ảnh mẫu chưa cho căn cứ xác định chiều hợp lệ của một làn cụ thể. Chọn nhóm 019 để xem kỹ vì nhánh trái có dải phân cách, vạch ngang và xe đi qua. [Danh mục tệp, hash và chỉ số khung đã xem](../output/archive/FETV_groups_20261123/screening.csv).

Đã giải mã tuần tự đủ 390 khung của ba clip nhóm 019; kiểm tra trực quan tám mốc mỗi clip và vùng mặt đường ở độ phân giải nguồn. Ở [019_004](../output/archive/FETV_groups_20261123/019_004-sequence.jpg), xe vàng gần như giữ nguyên vị trí trong các mốc đã xem. Ở [019_005](../output/archive/FETV_groups_20261123/019_005-sequence.jpg), xe vàng tiến sát vạch sang đường. [Ảnh chi tiết](../output/archive/FETV_groups_20261123/019_005-approach.jpg) cho thấy đầu xe và các ô sơn, chưa xác minh được quan hệ với đèn điều khiển. Ở [019_007](../output/archive/FETV_groups_20261123/019_007-sequence.jpg), xe từ nhánh trái đi vào giao lộ trong lúc có xe chạy theo hướng khác. Hướng chuyển động trong giao lộ chưa đủ để quy kết xe đi trái chiều của làn.

**Quyết định chia tập.** Đồng hồ CH1 in trên ảnh cho thấy ba đoạn cùng ngày 17/07/2018, lần lượt ở 06:04:47–06:04:55, 06:05:04–06:05:13 và 06:07:46–06:07:54. Giữ chung nhóm nguồn 019; không ghép khoảng trống giữa hai clip thành quỹ đạo liên tục. Giữ ba clip ở tập khảo sát nội bộ, chưa gán nhãn sự kiện hoặc nhãn giao thông bình thường. Quyền media của nguồn FETV vẫn chưa được xác minh. [Đối chiếu đồng hồ đầu và cuối](../output/archive/FETV_groups_20261123/019-clock.jpg).

### Đối chiếu bộ đọc đèn với TE03 ngày 22/11/2026

Đã phát lại khung 0–90 (0,00–3,00 giây của tệp) qua đúng hàm `signal_states` và vùng đầu đèn giữa của cấu hình nháp. SHA-256 video khớp hồ sơ TE03. Cả 91 khung trả về `unknown`. Trong cửa sổ khung 48–57 (1,60–1,90 giây), số pixel thỏa đồng thời điều kiện màu đỏ, độ sáng và độ bão hòa là 0 trên 3.360 pixel vùng đèn ở từng khung. Trong cả 91 khung, giá trị lớn nhất là 7 pixel, trong khi ngưỡng tỷ lệ 2,5% cần ít nhất 84 pixel.

Ảnh phóng nguyên điểm ảnh cho thấy bóng phía trên có màu đỏ sẫm. Trong ô 21 × 19 pixel quanh bóng trên ở khung 48, 54 và 57, mỗi khung chỉ có sáu pixel đạt điều kiện độ bão hòa và độ sáng của ứng dụng. Cả sáu có hue 169 theo thang OpenCV, sát ngoài dải đỏ cao bắt đầu ở 170. Đây là chẩn đoán trên clip đã xem, chưa phải căn cứ đổi ngưỡng toàn hệ thống. [Ảnh đèn khung 54](../output/archive/TE03_signal_review_20261122/lamp-f54.png) · [Kết quả từng khung](../output/archive/TE03_signal_review_20261122/measurements.csv) · [Thống kê bóng trên](../output/archive/TE03_signal_review_20261122/upper_lamp.json).

**Quyết định sử dụng:** giữ TE03 ở nhóm tình huống khó cho Chương 3. Với cấu hình đã thử, luật phải bỏ qua tín hiệu không xác định. Khó khăn đọc màu và bằng chứng về đầu đèn điều khiển làn là hai vấn đề độc lập. Trước khi điều chỉnh ngưỡng, cần kiểm tra thêm các đoạn có pha đèn đã xác minh, gồm cả pha khác đỏ để đo nguy cơ báo nhầm. Tái lập bằng [mã rà soát](../work/review_te03_signal.py).

### Định dạng và quyền sử dụng tập cuối

[Ứng dụng](../traffic_violation/app.py) xuất qua `/api/export.json?job_id=…` toàn bộ cảnh báo của tác vụ đã hoàn tất, kể cả cảnh báo bị người duyệt bác bỏ. Hai mảng JSON dự đoán và nhãn chuẩn dùng cùng `video_id`, `kind`, `timestamp` và `position`. Thời gian tính bằng giây trên nguồn đối chiếu, vị trí là điểm đáy giữa xe chuẩn hóa theo chiều rộng và chiều cao ảnh.

[Công cụ CLI](../scripts/evaluate_events.py) ghép một-một theo video, loại, thời gian và khoảng cách vị trí. Mặc định dung sai thời gian là 1 giây, khoảng cách Euclid trong mặt phẳng tọa độ chuẩn hóa là 0,1. Công cụ trả về TP/FP/FN, precision, recall và F1 theo lớp; chỉ số có mẫu số bằng 0 mang giá trị `null`. Công cụ không kiểm tra quyền dùng, sự độc lập của nguồn hay việc xem đủ các đoạn âm tính. Cần giữ danh mục các video và khoảng đã duyệt bên cạnh hai mảng sự kiện để đối chiếu cả những đoạn không có bản ghi.

Đã kiểm tra giao diện dòng lệnh bằng `scripts/evaluate_events.py --help` và chạy `.venv/Scripts/python.exe -m unittest discover -s tests -v`. Toàn bộ 244 kiểm thử phần mềm đạt trong 31,238 giây, các bài kiểm thử API dùng thư mục tạm. Chưa có phép đo F1 sự kiện trên các ứng viên nêu trên. [Nhật ký kiểm thử](../work/logs/tests-20261121-event-acceptance.log).

# Rà soát ứng viên sự kiện thật — 19/11/2026

## Kiểm tra bổ sung ngày 21/11/2026

Đã tải bốn MP4 bổ sung từ bản ghi Zenodo 14041920. Cả bốn khớp kích thước và MD5 công bố. Đã lưu SHA-256 trong [danh mục tệp gốc](../../data/raw/zenodo-14041920-followup/sources.csv) và giải mã đủ **9.194/9.194 khung**. Trong lần chạy này, bộ giải mã không báo timestamp dương lặp, lùi hay lệch quá ngưỡng so với `frame/FPS`. Các chỉ số này mô tả tệp cục bộ. [Bản ghi Zenodo của Tiago Silva](https://zenodo.org/records/14041920) · [Báo cáo kỹ thuật](../../output/archive/Zenodo_Traffic_Followup_20261121/technical-report.json).

| Tệp | Khung / giây tệp | Kết luận khi chọn nguồn |
|---|---:|---|
| `video4.mp4` | 536 / 17,867 | Cảnh Friant có xe chờ trước vùng giao cắt. Bốn cặp khung cùng vị trí xe khớp TE04 ở 16, 20, 25 và 30 s. Chênh lệch 12,5 s tại cả bốn mốc đối chiếu. Giữ chung nhóm TE04. [So sánh khung hình](../../output/archive/Zenodo_Traffic_Followup_20261121/video4-TE04-overlap.jpg). |
| `video6.mp4` | 266 / 8,867 | Cảnh xe máy của W02 trùng TE04. Năm cặp ảnh ở TE04 38–41 s cho độ lệch 1.122–1.123 frame theo so khớp vùng đường, sau đó đối chiếu vị trí xe và đồng hồ bằng mắt. Giữ chung nhóm TE04. [So sánh khung hình](../../output/archive/Zenodo_Traffic_Followup_20261121/video6-TE04-overlap.jpg). |
| `teste2_6.mp4` | 2.869 / 95,633 | SeeJH/Jackson Town Square, ban ngày. Có thanh phát YouTube ở đầu. Cảnh thấy nhiều đầu đèn và xe cắt ngang, quan hệ đèn–làn và vạch cho chuyển động gần camera chưa rõ. [Bảng khung hình](../../output/archive/Zenodo_Traffic_Followup_20261121/002.jpg). |
| `2024-09-09 15-17-01.mp4` | 5.523 / 184,100 | Bản quay trình duyệt SeeJH tại cùng giao lộ. Đầu/cuối thấy giao diện phát, các mốc giữa thấy giao lộ ban ngày. Giữ chung nhóm cảnh SeeJH chờ xác minh phiên, quyền và góc cho từng đoạn. [Bảng khung hình](../../output/archive/Zenodo_Traffic_Followup_20261121/004.jpg). |

Việc đối chiếu vùng đường dùng ảnh xám thu nhỏ và sai khác tuyệt đối trung bình để tìm cặp gần nhất. Cùng quỹ đạo, vị trí xe và đồng hồ trong các cặp là căn cứ gộp nguồn. Chênh lệch quan sát ở một số mốc chỉ phục vụ tìm đoạn để xem lại, chưa dùng chuyển nhãn. Các clip Friant không được phân bổ sang split khác nhau. Hai video SeeJH vẫn ở mức khảo sát. **Chưa thêm sự kiện ground truth hoặc video test độc lập.** [Phiếu quyết định nguồn](../../output/archive/Zenodo_Traffic_Followup_20261121/review.csv).

**W01, TE03:** ảnh liên tiếp từ frame 48 đến 72, bước 3 frame, cho thấy phần đáy xe bạc ở gần vạch nháp vào khoảng 1,7–1,8 s và phía bên kia tại 1,9 s. Đầu đèn giữa hiện bóng đỏ trong chín ảnh mẫu. Giữ khoảng **1,7–1,9 s** để rà soát vị trí xe, ngữ nghĩa vạch và đèn đúng hướng. [Ảnh gốc có đường vạch nháp và crop đầu đèn](../../output/archive/Event_Candidates_20261119/reviewed/TE03-crossing-followup.jpg).

**W02, video6:** xe máy tăng dần khoảng cách với camera, tiến từ trái ảnh lên vùng giao cắt, qua vùng vạch trong khoảng cần xem kỹ **1,67–2,33 s**. Có nhiều đầu đèn và các luồng xe cắt ngang. Dùng bản cắt gọn này để kiểm tra lại làn và đầu đèn, với thời gian tính từ đầu `video6.mp4`. [Chuỗi 17 ảnh trong 0–5,33 s](../../output/archive/Zenodo_Traffic_Followup_20261121/video6-dense-followup.jpg).

Tái lập sàng lọc từ gốc dự án bằng `.venv/Scripts/python.exe scripts/screen_videos.py --inventory data/raw/zenodo-14041920-followup/sources.csv --output output/archive/Zenodo_Traffic_Followup_20261121` với thư mục đích mới.

## Kết quả bàn giao

**Có 1 ứng viên hình học camera để rà soát tiếp**, tại góc nhìn ban ngày của `video3.mp4` (TE03). Đã tạo cấu hình nháp chuẩn hóa và minh chứng đèn thật–vạch–chuyển động xe. **Có 4 cửa sổ review có ID/giây nguồn cụ thể; 0 sự kiện verified.** Quang Trung giữ `uncertain`, chưa tạo cấu hình khi liên hệ đèn–hướng chưa được xác nhận. Chưa giải quyết được khoảng thiếu GT ngược chiều.

Gói: [`output/Event_Candidates_20261119/`](../../output/archive/Event_Candidates_20261119). Mọi kết quả mới chỉ nằm trong gói này, script mới và tài liệu này. Rà soát vai trò data/AI/dev/QA áp dụng trong cùng phiên; không có kết quả reviewer độc lập hoặc dịch vụ agent thường trực.

## Phương pháp và phạm vi thực sự đã xem

- Đọc AGENTS, skill QA, workflow sàng lọc, quyết định chọn dữ liệu, review video bổ sung và quy ước nhãn sự kiện hiện có.
- Giải mã tuần tự **toàn bộ 15.910 frame của 5 tệp**, gồm 4 video Traffic Evaluation đang có và bản cắt Quang Trung 30 giây. Tính SHA256, ghi FPS khai báo, số frame và timestamp decoder.
- Lấy **533 ảnh gốc mỗi giây**, tạo **25 trang contact sheet** và mở xem cả 25 trang. Tiếp tục giải mã tuần tự/lấy mẫu dày 3 cửa sổ: TE03 0–3 giây bước 0,1; TE04 37,5–41 bước 0,25; QT01 14–20 bước 0,25. Đã mở cả 8 trang detail tương ứng và các ảnh/crop minh chứng tại `reviewed/`.
- Đây là **review ảnh giải mã phủ toàn thời lượng**, không phải xem phát liên tục tất cả frame. `watched_full_clip=false`; chưa đủ để xuất nhãn dương/âm tính hoàn chỉnh hay tuyên bố không bỏ sót sự kiện. Các mốc detail gắn chỉ số frame và giây thực tế; bước 0,25 giây tại 30 FPS phải làm tròn về frame gần nhất.
- Tổng thời lượng danh nghĩa 530,333 giây là tổng **tệp**, không phải 530,333 giây footage độc lập. TE03/TE04 có nội dung chồng lặp.
- Không chạy detector/tracker, không suy diễn nhãn từ tên tệp/tựa video, không tạo video tổng hợp, không huấn luyện. Không chạy full suite ứng dụng cho công việc review media này.

## Nguồn đã kiểm tra và quyết định

ID ở đây là ID review cục bộ, chưa phải job ID của ứng dụng.

| ID | Tệp | Frame đọc/khai báo | Thời lượng danh nghĩa | Quan sát trực tiếp và quyết định |
|---|---|---:|---:|---|
| TE01 | `data/raw/zenodo-14041920/2024-04-24 10-35-00.mp4` | 6.181/6.181 | 206,033 s | Góc giao lộ có watermark SeeJH/Jackson Hole, cảnh đêm, đèn đường và chói sáng. Không chọn cho phạm vi ban ngày; không suy ngày camera từ filename. |
| TE02 | `data/raw/zenodo-14041920/2024-11-04 12-00-31.mp4` | 3.219/3.219 | 107,300 s | Cùng bối cảnh giao lộ SeeJH, trời chạng vạng/tối, đèn đường sáng. Không ưu tiên cho bộ ban ngày. Không coi hai filename là hai camera độc lập. |
| TE03 | `data/raw/zenodo-14041920/video3.mp4` | 251/251 | 8,367 s | Giao lộ ban ngày, ba đầu đèn treo, vạch ngang gần, xe đi xa camera và giao thông cắt ngang; có UI YouTube lúc đầu. **Chọn 1 góc nhìn pilot để review hình học và W01**; không nhận làm raw camera hay GT test. |
| TE04 | `data/raw/zenodo-14041920/rlr_occasions.mp4` | 5.359/5.359 | 178,633 s | Quay trình duyệt/YouTube, nhiều lần cắt ngày–đêm và đổi framing. Toàn tệp không phải một phiên cố định. Đầu tệp lặp cảnh TE03; chọn riêng W02 ban ngày để kiểm tra làn–đèn, không áp cấu hình TE03 lên W02. |
| QT01 | `data/review-clips/quangtrung-4ZowYH_5ohE-v1/review.mp4` | 900/900 | 30,000 s | Cảnh đường ban ngày, đèn cạnh phải và sơn ngang nhìn thấy; có xe hai chiều/rẽ, xe đỗ che vùng gần. Giữ W03/W04 để xác nhận đèn–hướng/hướng hợp lệ; **chưa cấu hình và chưa gán nhãn sự kiện**. |

`inventory.json` lưu hash đầy đủ và mẫu timestamp; `reviewed/sources.csv` lưu ánh xạ nguồn, quyền, nhóm nguồn và thời gian cho từng ID.

### Provenance và thời gian

- TE01–TE04: nguồn tải là https://zenodo.org/records/14041920 ; `record.json`/`source.json` hiện có ghi **Tiago Silva, CC-BY-4.0**. Các hình thực tế chứa media bên thứ ba. Quyền upstream chưa xác minh, không biến giấy phép metadata thành kết luận quyền camera.
- TE04 frame đầu cho thấy URL YouTube `https://www.youtube.com/watch?v=TR-C8egkjP8` và tên kênh Friant Roulette. URL được chép từ ảnh trình duyệt, chưa fetch/đối chiếu độc lập. TE03 và phần đầu TE04 có cùng đường, xe và đồng hồ, nhưng UI/chế độ hiển thị khác; giữ cùng nhóm `zenodo14041920-friant-compilation-overlap`, không coi là hai nguồn test độc lập.
- Từ mẫu mỗi giây, cảnh TE03 trùng khoảng TE04 **3–12 giây**; TE04 có cả thời gian pause/UI. Đây là **khoảng chồng lặp quan sát**, không phải phép cộng offset frame chính xác. Không dùng `TE04 = TE03 + 3` để chuyển nhãn. Đồng hồ hiển thị ở cảnh TE03 khoảng `2022-10-15 13:23:19–27`, chỉ là chuỗi chữ quan sát trên ảnh, chưa xác minh wall-clock.
- QT01: URL do sinh viên xác nhận https://www.youtube.com/watch?v=4ZowYH_5ohE ; quyền upstream vẫn chưa xác minh. Hash bản cắt khớp `provenance.json`: `401b0ee27effb96abb72c3df19a2c4cdbf0b150cb9fa23115cc35fd362bf8b5e`.
- QT01 là **CFR derivative 30 FPS** từ frame `[450,1350)` của bản quay màn hình `data/video-youtube/2026-11-18 20-02-02.mp4`, không crop/resize. `recording_seconds = QT01_seconds + 15`. Offset YouTube, timestamp camera và cadence gốc còn unknown. CFR xuất lại không phục hồi chuyển động bị thiếu.
- Toàn bộ 5 tệp khai báo 30 FPS. Decoder không có timestamp không-tăng trong lượt này; TE02 lệch frame/FPS tối đa khoảng 0,033333 giây, các tệp khác chỉ sai số làm tròn. Các chẩn đoán này **không xác minh CFR/cadence của camera gốc**. Giây trên mọi phiếu là giây danh nghĩa file-local `frame_index / FPS`, không phải giây camera hay YouTube chưa xác định offset.
- Nhóm camera/phiên thật của SeeJH chưa khóa. Mọi bản cắt cùng nguồn phải giữ cùng split; cả gói hiện `unassigned`, pilot đã xem không được gọi là test độc lập chưa đụng tới.

## Ứng viên camera có bằng chứng: TE03, central forward approach

Tệp nháp: [`candidate-camera-TE03.json`](../../output/archive/Event_Candidates_20261119/reviewed/candidate-camera-TE03.json). Đây là schema review riêng, **`executable=false`, `accepted_for_evaluation=false`**, không phải cấu hình đã nạp vào ứng dụng.

Căn cứ từ ảnh gốc 1280×720:

1. Đầu đèn tròn giữa nằm khoảng pixel `[738,10,778,94]`, mặt đèn hướng về phía tiếp cận gần camera; ảnh crop cho thấy bóng đỏ thực, không lấy icon màu của compilation làm tín hiệu.
2. Sơn ngang ở phía gần giao lộ có thể đặt đoạn review khoảng `(0,390)–(1080,455)`. Hướng xe sedan bạc là từ vùng dưới-trái tiến xa camera theo làn gần giữa; đường phân làn hội tụ về phía đầu đèn. Không liên kết đèn giữa với xe chạy cắt ngang hoặc làn rẽ trái có đèn mũi tên riêng.
3. W01 cho thấy sedan bạc chuyển từ phía trước vạch sang phía giao lộ, trong khi đầu đèn thật nhìn đỏ ở các mẫu. Chuỗi crop 0,6 / 1,2 / 1,8 / 2,2 / 2,6 giây hỗ trợ tiếp tục review thời điểm cắt, không phải nhãn đã xác nhận.
4. Hình học được đánh dấu tay, có polygon hành lang và vector chuyển động, chuẩn hóa bằng x/1280, y/720. Cần người thứ hai xác nhận **ý nghĩa vạch dừng**, liên hệ tín hiệu–hướng và đặt điểm đáy giữa xe trước khi bật quy tắc. Chưa xác nhận thời điểm GT; không chọn frame 1,8 s chỉ vì ảnh minh họa nằm gần vạch.

Minh chứng đã mở xem:

- [`TE03-geometry-frame-000054.jpg`](../../output/archive/Event_Candidates_20261119/reviewed/TE03-geometry-frame-000054.jpg): ROI đèn, đường review, hành lang và mũi tên; chữ trên ảnh ghi rõ uncertain.
- [`TE03-road-sequence-000.jpg`](../../output/archive/Event_Candidates_20261119/reviewed/TE03-road-sequence-000.jpg): chuỗi xe–vạch, kèm frame/giây.
- `reviewed/TE03-lamp-frame-000018.jpg` đến `...000078.jpg`: 5 crop đèn thật, phóng nearest-neighbor để xem pixel; phóng to không tăng độ phân giải nguồn.
- `TE03-detail-0-3-0.1/`: 31 ảnh và 3 sheet, bước 0,1 s.

**Không tái sử dụng hình học này cho TE04:** W02 có góc/framing khác, vị trí đèn/vạch thay đổi. Chưa tạo cấu hình ngược chiều từ vector đám đông hoặc cảnh va chạm.

## Hàng đợi temporal review cụ thể

CSV: [`review-windows.csv`](../../output/archive/Event_Candidates_20261119/reviewed/review-windows.csv). JSON nháp: [`annotation-draft-uncertain.json`](../../output/archive/Event_Candidates_20261119/reviewed/annotation-draft-uncertain.json).

| Window | ID / giây local | Giây bản quay nguồn | Nội dung cần rà soát | Trạng thái và chỗ thiếu |
|---|---|---|---|---|
| W01 | TE03 **0–3** | Unknown offset upstream | Sedan bạc, làn tiến xa camera; đèn tròn giữa và vạch ngang gần. | Ưu tiên cao nhất; xác nhận ý nghĩa vạch/đèn, đáy giữa xe và frame cắt. `uncertain`, chưa là positive. |
| W02 | TE04 **37,5–41** | Chính giây TE04; YouTube offset unknown | Xe máy tiến từ phần gần-trái về vùng cắt ngang. Đèn mũi tên trái và đầu đèn tròn có thể thấy riêng. | Xác nhận xe thuộc làn/hướng nào trước; không gán chỉ vì có đèn đỏ/va chạm. `uncertain`, chưa có geometry cho view này. |
| W03 | QT01 **4–9** | **19–24** của bản quay 54,4 s | Xe máy phía phải đi xa camera cạnh vùng sơn ngang, đồng thời có xe đi về camera. | Phải xác nhận đèn cạnh phải điều khiển chuyển động nào và quyền rẽ; `uncertain`. |
| W04 | QT01 **14–20** | **29–35** của bản quay 54,4 s | Các xe máy tiến về camera, có chuyển động cạnh lề phải; bối cảnh hai chiều/rẽ. | Review hướng hợp lệ, không coi vector ngược nhau là ngược chiều. Chỉ là context, không phải đoạn âm tính verified. |

Mọi phần tử nháp đều `verified=false`, `event_timestamp_seconds=null`, `vehicle_bottom_center_normalized=null`. Không thể dùng JSON này như ground truth đầu vào tính F1; không xuất mảng rỗng như tập âm tính đã xem đủ.

### Vì sao Quang Trung chưa có cấu hình

[`QT01-association-uncertain.jpg`](../../output/archive/Event_Candidates_20261119/reviewed/QT01-association-uncertain.jpg) đánh dấu **quan sát** đèn và sơn, không vẽ luật. Crop [`QT01-right-lamp-crop.jpg`](../../output/archive/Event_Candidates_20261119/reviewed/QT01-right-lamp-crop.jpg) thấy đỏ rõ, nhưng độ rõ màu không chứng minh đúng hướng. Có xe đi về camera ở bên trái vạch vàng, xe đi xa ở phía phải, xe đỗ che vùng gần và các quỹ đạo rẽ. Chưa đủ căn cứ biển/mũi tên/điều khiển rẽ để phê duyệt vượt đỏ hoặc ngược chiều. Các pha/đồng hồ nhìn được không thay cho xác nhận liên hệ đèn–làn.

## Tái lập và kiểm tra đã thực hiện

Script mới: `work/review_event_candidates_20261119.py`. Lượt mặc định từ chối tạo đè thư mục output; mỗi lượt detail/package cũng từ chối đè thư mục con. Muốn làm lại từ đầu phải dùng bản sao workspace hoặc đổi hằng `OUT` sang đường dẫn mới, không xóa minh chứng hiện có.

Các lệnh thực tế đã chạy từ thư mục dự án:

```powershell
.\.venv\Scripts\python.exe work/review_event_candidates_20261119.py
.\.venv\Scripts\python.exe work/review_event_candidates_20261119.py --detail TE03 0 3 0.1
.\.venv\Scripts\python.exe work/review_event_candidates_20261119.py --detail TE04 37.5 41 0.25
.\.venv\Scripts\python.exe work/review_event_candidates_20261119.py --detail QT01 14 20 0.25
.\.venv\Scripts\python.exe work/review_event_candidates_20261119.py --package
```

`reviewed/checks.json`: bounds 4 window nằm trong duration, mọi trạng thái uncertain, hash QT01 khớp provenance, tọa độ vạch chuẩn hóa hợp lệ. Tất cả kiểm tra cục bộ này pass; đây không phải đo hiệu năng mô hình. Không chạy suite ứng dụng hoặc training theo phạm vi yêu cầu. Nguồn gốc được giữ nguyên.

## Bước nhỏ kế tiếp

1. **W01 trước:** người review thứ hai mở TE03 0–3 s, dịch frame quanh giai đoạn 1,6–2,4 s để chốt bottom-center cắt vạch; xác nhận vạch dừng và đèn tròn giữa điều khiển làn này. Ghi kết luận/điểm/giây vào một revision mới, không đổi uncertain thành verified chỉ vì crop trông thuyết phục.
2. **W02:** xác nhận làn/hướng xe máy và đầu đèn tương ứng; nếu thuộc làn rẽ trái phải kiểm tra mũi tên riêng. Nếu thiếu căn cứ, loại cửa sổ khỏi GT sự kiện thay vì đoán.
3. **Quang Trung:** đối chiếu một đoạn camera nguồn dài hơn tại đúng cảnh để xác định đèn–làn/quyền rẽ và offset phát lại; tận dụng W03/W04 làm bookmark. Không tăng lô tự gán 30 ảnh của sinh viên.
4. Chưa có ứng viên ngược chiều đủ căn cứ trong 5 tệp này. Nếu cần mở vòng review tiếp, lấy **một** clip FETV ban ngày có mũi tên/biển/hướng hợp lệ thật sự đọc được, không gán toàn bộ 200 clip. Không cần mở rộng mẫu trong lượt này vì đã có 1 camera pilot vượt đỏ để giải quyết trước.

Khoảng thiếu ≥20 video nguồn, sự kiện test từng loại và cảnh bình thường vẫn là yêu cầu chưa đạt; gói này cung cấp điểm bắt đầu kiểm chứng cụ thể, không phải bộ dữ liệu sự kiện hoàn chỉnh.

# Hành động chọn nguồn detector chính — 19/11/2026

## Kết luận thực hiện

**TrafficCAM là ứng viên ưu tiên nhận mẫu tiếp theo, chưa được nhận vào train/test.** Có camera giao thông cố định, lớp `Motor Bike` riêng với `Bike`, nhãn instance tác giả và cấu trúc thư mục theo video. Ba điểm chưa đóng: nghĩa chính xác của `LMV` so với car; quyền sử dụng dữ liệu; kiểm kê số ảnh ban ngày và nhóm camera/phiên thực có trong archive. Không đổi `LMV→car` chỉ từ tên lớp.

**Chưa xác minh được bộ mới nào đủ toàn bộ ≥2.000 ảnh / ≥20 video hợp lệ.** Lượt này đọc trực tiếp trang tác giả, API metadata, mô tả cấu trúc phát hành và ảnh mẫu qua webfetch; không tải archive dataset, không nhập nhãn, không huấn luyện. Số lượng từ xa dưới đây không phải số dữ liệu đã tải hoặc được nhận của H02.

Đã đọc AGENTS.md, skill traffic-development và bốn hồ sơ DATA_SELECTION_DECISION, PUBLIC_DATA_COMPLETION_PLAN, PUBLIC_DATA_ACQUISITION_20261118, PROJECT_REVIEW_20261119. Giữ phần sinh viên tự gán 30 ảnh; nhãn tác giả vẫn phải có attribution riêng.

## 1. TrafficCAM — ưu tiên kiểm tra gói fully annotated

Nguồn chính chủ đã truy cập:

- [Trang dự án](https://math-ml-x.github.io/TrafficCAM/).
- [Hướng dẫn phát hành và schema thư mục](https://raw.githubusercontent.com/Math-ML-X/TrafficCAM/main/TrafficCAM-download.md), tại revision cây GitHub `5aafc6df5bd2a1eb64270a4043b59f550a36df8e`; blob hướng dẫn `4f85d09153ab5621a71e01f54916fb848bd805a0`.
- [API cây tệp](https://api.github.com/repos/Math-ML-X/TrafficCAM/git/trees/main?recursive=1).
- [Bài gốc, mục 3.1–3.3](https://arxiv.org/html/2211.09620v1).
- [Ảnh ví dụ thực trong bài](https://arxiv.org/html/2211.09620v1/More_example.png): đã xem, có cảnh ban ngày góc cao với ô tô/xe máy và cả cảnh đêm. Đây là ảnh minh họa tác giả, không phải mẫu ngẫu nhiên từ archive.
- [Biểu đồ lớp chính chủ](https://raw.githubusercontent.com/Math-ML-X/TrafficCAM/main/resources/DatasetDescription.png): đã xem; tác giả ghi 26.156 instance Motor Bike, 33.118 LMV, 577 Bike. Đây là số trên hình, chưa đếm từ nhãn.

**Lớp và coverage:** 10 lớp gồm Motor Bike, Bus, LMV, Auto, Bike, LCV, E-rickshaw, Tractor, Truck, Pedestrian. Motor Bike/Bike tách biệt, tốt hơn trường hợp FishEye8K gộp Bike. Nhưng chưa có class guide đủ chi tiết để khẳng định mọi LMV đều thuộc car của H02 hoặc quy ước bbox xe máy có bao gồm người lái. Bài nói chỉ gán xe chuyển động và người trên đường chính: xe đỗ/ngoài vùng có thể chưa được gán, cần kiểm tra coverage trước dùng loss detector trên toàn ảnh.

**Schema phát hành đã đọc, chưa đọc JSON nhãn bên trong:**

```text
Fully_annotate/<Video_ID>/frame0.jpg + frame0.json ... frame58.jpg + frame58.json
FirstFrame_annotate/<Video_ID>/frame0.json + các JPG frame0, frame2, ... frame58
```

- Hướng dẫn nêu 78 video fully annotated, thường 30 ảnh/video; 2.024 video chỉ nhãn frame đầu. Vì vậy **không được tính tất cả JPG trong FirstFrame_annotate là ảnh có nhãn**.
- Hướng dẫn ghi một video `BLR_1651662434.7875617` chỉ có 23 raw frame, thiếu frame6/8/50/52/54/56/58. Đây là ví dụ cần kiểm tra manifest thay vì tự điền file.
- Bài báo nêu 4.402 ảnh có nhãn / 59.944 ảnh chưa nhãn; phần mô tả video ghi 2.148 tổng và 2.068 first-frame, khác con số 2.024 trong hướng dẫn phát hành. Ngay số 78 + 2.068 cũng không bằng 2.148. Không hòa giải bằng cách tự chọn số lớn hơn.
- Bài nêu 76 chuỗi ×30 + một ×29 + một ×25 = **2.334 ảnh** trong phần fully annotated (phép tính từ mô tả bài, chưa phải kiểm kê archive). Trần này chỉ dư 334 ảnh so với mốc 2.000 trước lọc đêm/coverage/trùng. Vì vậy gói này có thể vẫn cần ảnh first-frame bổ sung sau khi duyệt.

**Provenance/split:** Video_ID là khóa tối thiểu có ích. Nhiều clip có thể cùng camera/phiên; prefix thành phố như BLR không phải camera ID. Cần gom các clip cùng cảnh/camera/phiên trước chia tập, kiểm tra ảnh trùng/gần trùng. Split tác giả theo video chưa tự bảo đảm độc lập camera cho H02. Chuỗi frame cách 2 chỉ số không đủ để suy ra FPS hay thời lượng nguồn, cũng không chứng minh có ≥20 video gốc độc lập; cần mapping video nguồn. Không dùng các chuỗi ngắn này làm GT hai vi phạm chỉ từ nhãn segmentation.

**Truy cập/quyền:** tác giả dẫn [Fully_annotate.zip](https://drive.google.com/file/d/1h4oUqECDF05vSYMkYgz0aUc_RRzHlh3e/view) và [splits.zip](https://drive.google.com/file/d/1GcQ3J56kU-6TwRqRjzvI28-OF6QUdHeR/view). webfetch xác nhận trang Drive đúng tên tệp; bản text chỉ có liên kết đăng nhập, chưa lấy bytes ZIP hoặc danh sách bên trong. Không kết luận từ đó rằng file private hay tải anonymous chắc chắn được. API repo trả `license=null`, endpoint `/license` trả 404; trang dự án/hướng dẫn đã đọc chưa nêu data license. Giấy phép bài arXiv không thay giấy phép media/annotation.

## 2. MIO-TCD Localization — lớp phù hợp, grouping chưa chứng minh

- [Trang tác giả](https://tcd.miovision.com/) và [dataset](https://tcd.miovision.com/challenge/dataset.html) hoạt động.
- Có **Car, Motorcycle, Bicycle riêng**. Localization còn `Motorized vehicle` nghĩa là xe quá nhỏ để phân loại cụ thể: không đổi lớp này sang motorcycle/car. Pickup truck và Work van cũng là lớp riêng, không tự gộp sang car.
- Publisher công bố **137.743 ảnh localization**; 648.959 ảnh classification là crop phân loại, không cộng vào số frame detector có bbox.
- Đã xem [mẫu localization 00000000.jpg](https://tcd.miovision.com/static/dataset/Samples/localization/00000000.jpg): ảnh ban ngày, góc camera cao, có box Car/Pickup Truck/Articulated Truck; một mẫu không xác minh độ ổn định camera theo thời gian. Đã xem [crop Motorcycle](https://tcd.miovision.com/static/dataset/Samples/classification/motorcycle.jpg), có xe máy/người lái nhưng ảnh nhỏ, không chứng minh quy ước box trong localization.
- Dataset page ghi **CC BY-NC-SA 4.0**, yêu cầu trích Luo et al., *MIO-TCD: A new benchmark dataset for vehicle classification and localization*, IEEE TIP 2018. Đây là bằng chứng quyền cụ thể hơn TrafficCAM.
- Trang nói nguồn từ hàng nghìn camera, nhưng các mẫu đặt tên số `00000000.jpg`; chưa tìm được manifest image→camera/video/phiên trong tài liệu đã đọc. **Số camera công bố không chứng minh ≥20 video có thể nhóm được.** Không random-split ảnh để lấp chỗ thiếu provenance.
- Link archive chính chủ: `https://tcd.miovision.com/static/dataset/MIO-TCD-Localization.tar` (chưa tải/kiểm tra bytes). [API mirror HF](https://huggingface.co/api/datasets/ShantyCam/mio-tcd-localization/tree/main?recursive=true) thực liệt kê một TAR **3.739.303.424 byte** và MIRROR.md, không có manifest rời trong root listing. Đây là metadata mirror, không phải bản tác giả đã tải hoặc bằng chứng giấy phép mới.

**Quyết định:** nguồn bổ trợ detector đáng giữ nếu nhận được mapping nguồn. Chưa chọn làm MAIN vì chưa bảo vệ được chia nhóm video; không tải cả TAR chỉ vì tổng ảnh lớn.

## 3. AVDL — loại khỏi nhánh detector bbox sau đọc schema

- [Zenodo API record 6274296](https://zenodo.org/api/records/6274296): `access_right=open`, `license=cc-by-4.0`; authors Ivars Namatēvs et al. API thực liệt kê `Labels.zip` 7.336.208 byte và `Data.zip` 2.323.488.763 byte, chưa tải.
- [Bài gốc XML của publisher](https://mdpi-res.com/d_attachment/data/data-07-00040/article_deploy/data-07-00040.xml), DOI `10.3390/data7040040`, đọc mục 1 và 2.2–2.3 thay vì dựa abstract. Trang HTML MDPI trả 403 trong lượt này; XML đọc được.
- Công bố 74.108 cặp NPY, sáu lớp Vehicle/Truck/Pedestrian/Bicycle/Motorcycle/Scooter và nguồn 50 camera, 427 clip đã annotate. **Không phải 74.108 full-frame JPG với bbox.**
- Input là ma trận pixel **trên đường ảo** theo thời gian, shape `(n_frames, n_pixels, n_channels)`; nhãn `(n_frames, n_classes)` là vector số đối tượng rời đường ảo. Bài ghi rõ dùng vector thay bbox. Tên file có thời gian/địa điểm/tọa độ đường ảo, không khôi phục được bbox toàn xe từ những vector này.

**Quyết định:** không nhận làm bộ chính YOLO hai lớp; không tải 2,3 GB để chuyển một schema vốn không có bbox. Nhãn Motorcycle riêng và giấy phép mở không bù được sự thiếu loại annotation cần thiết.

## 4. DAVE — không ưu tiên do camera chuyển động

[Bài gốc DAVE, mục 2.1](https://arxiv.org/html/2412.20042v1) xác định thu bằng hai Thinkware F800 dashcam gắn trên MG Hector và Maruti Ciaz. Có Car/MotorBike/Bicycle/Scooter tách biệt, nhưng đây là nguồn xe chạy, không phù hợp lựa chọn MAIN camera cố định. Không tải. Không nhầm với UTS/DAVE ECCV 2016 là nguồn khác.

## 5. Bước nhận dữ liệu tiếp theo đã chọn

**Nhận mẫu TrafficCAM theo thứ tự: splits/metadata → một cặp JSON+JPG có Motor Bike và LMV → một nhóm chuỗi daylight.** Đây là acquisition pilot có mục đích đóng các điểm thiếu cụ thể, chưa phải lệnh nhận toàn bộ dataset.

1. Dùng đúng hai Drive ID ở mục 1 để kiểm tra anonymous download và kích thước trước truyền file; ưu tiên `splits.zip` và ZIP central-directory/range nếu máy chủ hỗ trợ, giới hạn lượt pilot **≤50 MB**, dừng nếu chỉ có archive lớn không thể lấy chọn lọc. Lưu URL, thời điểm, hash ở một thư mục mới. Không dùng khóa/API key hoặc tự chấp thuận điều kiện gated.
2. Từ listing chọn một JSON cùng JPG thật của một Video_ID: kiểm tra field schema, instance/group ID, class strings, polygon hợp lệ, ảnh gốc/kích thước, cách vẽ box xe máy/người lái và coverage xe đứng yên. Chỉ lập converter sau khi có nhãn thật. Không coi schema thư mục ở trên là schema JSON đã kiểm nghiệm.
3. Xác minh data license từ file đi kèm; nếu không có, liên hệ tác giả qua trang dự án để xin điều kiện học thuật, class guide LMV/Motor Bike và mapping camera/phiên/video gốc. Đây là nội dung cần hỏi cụ thể, không phải yêu cầu sinh viên gán lại nhãn hàng loạt.
4. Khi ba điểm đạt mới nhận gói fully annotated trước; đếm cặp ảnh/nhãn daylight thực và nhóm nguồn sau loại trùng, rồi quyết định có cần first-frame partitions. Nếu số ảnh hợp lệ <2.000 hoặc chưa chứng minh ≥20 video nguồn, ghi số thiếu thực và giữ candidate; không tính ảnh không nhãn là âm tính, không nhân clip cắt để đủ video.

MIO-TCD là nhánh dự phòng **khi có source-group manifest**, không tự thay thế TrafficCAM bằng split ảnh ngẫu nhiên. AAU tiếp tục bổ trợ như hồ sơ cũ; FishEye8K không đổi Bike thành motorcycle. Chưa nguồn nào trong lượt này được accepted; detector labels không tự tạo GT đỏ/ngược chiều.

## 6. Làm rõ VnTraffic bằng phép so chỉ đọc

Đã chạy tệp mới `work/data-source-review-vntraffic-20261119.py` trên hai export cục bộ, không sửa nhãn hoặc relabel. Tái lập:

SHA-256 thực tính lại khớp audit trước: JSON `450e4d21194258c88d5319ebbe50438464c1d9957febe9365b77eac6bdb15732`; TXT `1c3d141aa8c80e2dc5916e0923ff203e6923c25ed35f3cbbe0f11cd3dbb51d1c`.

```powershell
.\.venv\Scripts\python.exe -X utf8 work/data-source-review-vntraffic-20261119.py
```

| Phép so thực chạy | Kết quả |
|---|---:|
| JSON track entries / rỗng cả frames và boxes / có dữ liệu | 205 / 120 / 85 |
| Track lệch độ dài frames–boxes | 0 |
| Bản ghi mỗi export | 16.036 |
| Trùng `(frame, ID, bbox)` | 7.266 |
| Trùng `(frame, bbox)` bỏ ID, so multiset chính xác | **16.036 / 16.036** |
| Khóa `(frame,bbox)` chung có nhiều ID gây nhập nhằng | 0 |
| Ánh xạ ID theo hình học | 85↔85, một-một, không xung đột |
| Bản ghi có ID khác nhưng frame+bbox giống | 8.770 |

**Giải thích chênh export:** TXT ID chính xác bằng thứ hạng 1–85 của các JSON ID không rỗng khi sắp tăng dần (đã kiểm tra toàn bộ). Ví dụ JSON 38→TXT 37; 42→38; 148→85. Vì thế 8.770 bản ghi khác ở audit trước được giải thích đầy đủ bằng đánh lại ID trong hai tệp hiện có, không phải lệch frame/bbox. Chưa xác minh phần mềm tác giả đã sinh export theo quy trình nào hoặc độ đúng bbox so với video.

Phát hiện này thu hẹp vấn đề consistency, **không cung cấp car/motorcycle**: JSON vẫn chỉ frames/boxes và TXT cột 8 vẫn -1 theo audit trước. 205 entry không phải 205 track có quan sát. Vẫn một nguồn video, không đáp ứng MAIN hoặc GT vi phạm; giữ lô 30 ảnh tự gán như đã thống nhất.

## Hồ sơ bàn giao

- Tài liệu mới: `docs/history/DATA_SOURCE_ACTION_20261119.md`.
- Phép tính tái lập mới, chỉ đọc đầu vào và in kết quả: `work/data-source-review-vntraffic-20261119.py`.
- Các ảnh web đã xem được phân biệt với dữ liệu lưu cục bộ; không có archive/media/annotation dataset mới được ghi vào workspace trong lượt này. Các số công bố và metadata từ xa chưa cộng vào quy mô H02.
- Ý nghĩa PI 1.2: quyết định nguồn dựa class semantics, coverage, quyền và nhóm nguồn; PI 1.3: so export theo khóa hình học trước kết luận sai thời gian. Không có mAP/F1/GT hay lịch sử train mới.

## Bổ sung: acquisition pilot có giới hạn đã thực chạy

Thực hiện tiếp ngày 19/11/2026, **00:51–00:54 UTC**. Các ghi nhận “chưa tải/chưa đọc JSON” ở phần khảo sát bên trên là trạng thái trước pilot; kết quả mới dưới đây thay thế trạng thái đó cho đúng các tệp đã nhận.

### Truy cập anonymous và lượng nhận

- `drive.google.com/uc?...splits...` trả **303** sang `drive.usercontent.google.com`, body 0 byte. Probe endpoint đích với Range `0-16383` trả **206**, `Content-Range: bytes 0-16383/935562`.
- Lấy đầy đủ **splits.zip: 935.562 byte**, HTTP 200. SHA-256 `d0cdce0825f3cfd35772e7d0a46e9a3df551bb502705d193d42be4016813603b`.
- Endpoint Fully_annotate ban đầu trả HTTP **200 HTML cảnh báo virus scan**, không phải ZIP hay bằng chứng bị khóa quyền. Xác nhận tải anonymous tiêu chuẩn `&confirm=t` trả **206**, hỗ trợ byte ranges. Không đăng nhập, không API key/cookie jar hoặc cloud execution.
- Tổng kích thước archive Fully_annotate xác định qua Content-Range: **2.020.305.572 byte**. Chỉ đọc đuôi ZIP, central directory và các range của một cặp JSON/JPG; **không tải archive đầy đủ**. Listing JSON trên đĩa là bản dẫn xuất từ central directory, không phải manifest JSON publisher tải nguyên trạng.
- Tổng **HTTP response body thực đọc: 3.135.987 byte**, gồm **18.850 byte probe ban đầu + 3.117.137 byte lượt acquisition**, thấp hơn trần **50.000.000 byte**. Đây là bộ đếm payload, không phải phép đo byte TLS/HTTP headers trên card mạng. Không có lượt mạng bổ sung trong bước inspect offline.
- Mỗi request đều streaming, trần đọc hữu hạn; range không đúng hoặc response khai báo quá lớn bị chặn trước đọc body. Không tự theo redirect. Chi tiết status/range/byte/hash: `initial-probes.json` và `acquisition.json` trong thư mục pilot.

### Tệp mẫu thực nhận và kiểm tra

Thư mục mới: **`data/raw/trafficcam-review-20261119/`**.

| Tệp giữ nguyên bytes từ tác giả | Số byte trên đĩa | Ghi nhận |
|---|---:|---|
| `publisher-download.md` | 6.090 | Hướng dẫn tại revision GitHub đã ghi bên trên; SHA-256 trong acquisition.json |
| `publisher-tree.json` | 2.280 | Metadata cây repo pinned revision, không có tệp LICENSE/class guide |
| `splits.zip` | 935.562 | ZIP split nhỏ đã tải đủ, đọc CRC bằng zipfile |
| `sample.json` | 519.045 | `Fully_annotate/BLR_1651660052.1477683/frame0.json` |
| `sample.jpg` | 570.321 | Cùng thư mục/frame, JPEG 1920×1080; đã decode kiểm tra và xem trực tiếp |

SHA-256 mẫu: JSON `ee6e4815dc48cd9b71e2bf5acc42f3da648fa2749c4e8bd631544e28a293e84f`; JPG `4dbe982900c482f76a2e5ac53b0f2c0ea2a9b1e2d6ecf58b8dc3a170489f739e`. Dung lượng JSON/JPG sau giải nén khác số byte compressed đã nhận qua mạng; không cộng chúng lần nữa vào bộ đếm incoming.

**Schema thực:** root có `version=5.0.1`, `flags`, `shapes`, `imagePath`, `imageData`, `imageHeight`, `imageWidth`, theo cấu trúc LabelMe. `imagePath=frame0.jpg`; kích thước JSON khớp JPG. Có **50 shapes**, tất cả `shape_type=polygon`, tất cả `group_id=null`: không coi đây là tracking ID. Kiểm tra ≥3 điểm/polygon, extent có diện tích dương và nằm trong ảnh: không phát hiện lỗi trong mẫu; chưa kiểm tra tự giao polygon hoặc toàn dataset.

| Chuỗi lớp đúng trong JSON mẫu | Số polygon |
|---|---:|
| `MotorBike` | 16 |
| `LMV` | 20 |
| `Auto` | 5 |
| `Pedestrian` | 3 |
| `LCV` | 3 |
| `Bus` | 2 |
| `Truck` | 1 |

Tên lớp thực là **`MotorBike`**, không có dấu cách như tên hiển thị “Motor Bike” trong bài. Mẫu này không có `Bike`, nên không dùng mẫu đơn này để khẳng định đã kiểm tra ảnh cho đủ cả 10 lớp.

Đã xem ảnh và overlay nhãn tác giả `sample-author-overlay.jpg`: cảnh đường phân cách, góc cao, **ban ngày**; các polygon MotorBike ở tiền cảnh bao gồm người lái và cả xe dạng scooter. LMV trong mẫu ôm ô tô con/xe dạng SUV. Đây là bằng chứng trực quan của một mẫu, **chưa đủ định nghĩa toàn bộ LMV hoặc chấp thuận mapping sang car**. Một ảnh không xác minh camera ổn định hay thời lượng/cadence video.

`imageData` có JPEG base64 nhúng: giải mã được **242.913 byte, 1920×1080**, không giống bytes JPG ngoài. Giữ cả hai bản gốc; không tự thay JPG bằng ảnh nhúng hoặc đếm thành hai ảnh độc lập. Kết quả/hash trong `additional-inspection.json`.

### Listing và split thực đọc — không phải số ảnh đã tải

- Central directory hiện có **2.340 cặp tên JPG/JSON trong 78 thư mục video**, mỗi thư mục 30 cặp, không có tên JPG thiếu JSON hoặc ngược lại. Đây là **remote member inventory**, chưa tải/giải mã 2.340 ảnh hoặc xác minh nội dung mọi JSON. Số 2.334 tính từ bài ở phần trước không đúng với listing phát hành đang truy cập.
- Listing không có tệp khớp LICENSE/README/class guide/categories; ngoài ảnh/nhãn có `.DS_Store`. Repo metadata cũng không cung cấp data license. **Chưa xác minh quyền sử dụng dữ liệu**, dù anonymous download hoạt động.
- Đọc actual split files từ ZIP:

| Split tác giả | Dòng ảnh unique | Phần fully annotated | Phần first-frame | Số thư mục video |
|---|---:|---:|---:|---:|
| Supervised train | 2.264 | 240 | 2.024 | 2.032 |
| Validation | 210 | 210 | 0 | 7 |
| Test | 1.530 | 1.530 | 0 | 51 |
| Leave-out | 360 | 360 | 0 | 12 |

Không trùng **tên thư mục video** giữa bốn danh sách đã đọc. Điều này không chứng minh độc lập camera/phiên hoặc không trùng nội dung. FirstFrame images vẫn chưa tải. Số nhãn được dẫn bởi train/val/test/leave-out tổng cộng **4.364**, không tự thay bằng 4.402 của bài. Chưa kiểm kê gói first-frame để giải thích toàn bộ khác biệt.

### Quyết định sau pilot / bước tiếp theo cụ thể

**Giữ TrafficCAM là candidate, chưa accepted, `ready_for_training=false`.** Blocker anonymous access đã đóng cho hai URL trên tại thời điểm kiểm tra. Blocker còn lại: data license/class guide (đặc biệt LMV và quy ước rider), mapping camera/phiên/video gốc, coverage xe đứng yên/ngoài đường chính, số ảnh daylight sau duyệt và độc lập nguồn.

Bước tiếp theo ưu tiên **làm rõ quyền/class guide và nhóm nguồn với tác giả trước nhận lớn**. Khi quyền và semantics được xác minh, dùng listing đã có để lấy mẫu trải 78 thư mục bằng HTTP Range theo một budget mới được chỉ định, duyệt daylight và camera trùng; không cần tải 2 GB để khám phá cấu trúc nữa. Giữ nguyên 30 ảnh thực hành sinh viên; chưa chuyển nhãn YOLO hoặc tạo GT sự kiện.

Công cụ mới: `scripts/acquire_trafficcam_review.py`; kiểm tra không mạng mới: **`tests/test_trafficcam_acquisition.py`**. Lệnh acquisition đã chạy với output mới; chế độ offline sinh overlay/inspection, không sửa nhãn gốc:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/acquire_trafficcam_review.py --output data/raw/trafficcam-review-20261119
.\.venv\Scripts\python.exe -X utf8 scripts/acquire_trafficcam_review.py --output data/raw/trafficcam-review-20261119 --inspect-only
.\.venv\Scripts\python.exe -m unittest tests.test_trafficcam_acquisition -v
```

Output/derived artifacts tạo độc quyền, không ghi đè: không chạy lại hai lệnh sinh tệp vào thư mục đã dùng. Bộ đếm acquisition đã cộng 18.850 byte probe của phiên này; khi tái sử dụng cần quản lý budget tổng của phiên mới. Full regression suite do coordinator chạy theo phân công, không chạy trong pilot này.

**Kết quả kiểm tra cuối:** 7/7 targeted tests đạt trong 0,008 giây; gồm chặn body khai báo quá lớn trước đọc, budget tổng, response không rõ độ dài, HTML giả ZIP/range sai và lấy một ZIP member không tải member lớn còn lại. Đã tính lại hash/kích thước cả 7 tệp trong manifest và đối chiếu tổng body của 12 request acquisition cộng probe: khớp **3.135.987 byte**. Các phép kiểm tra này không dùng mạng.

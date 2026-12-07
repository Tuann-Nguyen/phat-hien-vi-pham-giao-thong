# Nhận dữ liệu công khai và chuyển nhãn tác giả — 18/11/2026

## Kết quả thực tế

1. Đã lấy metadata, danh mục tệp và JSON nhãn RGB/thermal của **AAU RainSnow** từ bản phát hành [Aalborg University / Chris H. Bahnsen trên Kaggle](https://www.kaggle.com/datasets/aalborguniversity/aau-rainsnow). Metadata publisher ghi CC BY 4.0; không cần API key.
2. Đã tải **22 ảnh RGB mẫu**, mỗi chuỗi một ảnh; chưa tải toàn bộ bộ ảnh hoặc video. Có ảnh ghép nhãn tác giả tại `data/raw/aau-rainsnow-samples-v2/author-labels-preview.jpg` và hash/URL từng ảnh trong `acquisition.json`.
3. Đã chuyển **9 ảnh mẫu ban ngày** sang định dạng YOLO để kiểm tra đường đi dữ liệu: `data/staging/aau-daylight-author-review-v1/`. Giữ nguyên bytes ảnh; nhãn có nguồn tác giả, không tính vào phần sinh viên tự gán.
4. Gói chuyển đổi có **46 bbox car + 1 bbox motorcycle**. Chia thử theo camera/địa điểm: 5 ảnh train, 3 val, 1 test. Đây là **split thử quy trình**, chưa khóa test đồ án; train/val còn thiếu motorcycle.
5. Kiểm tra manifest–YAML và cú pháp/hình học 47 bbox đạt. Bộ kiểm thử phần mềm: **155/155 đạt trong 36,813 giây**.

## Những vấn đề đã phát hiện trước khi tốn công train

### FishEye8K không có lớp motorcycle riêng

Đã đọc [bài báo gốc, mục 3.2 và chú thích Hình 1](https://arxiv.org/html/2305.17449v1): lớp **Bike bao gồm bicycle, motorcycle và scooter**. Vì vậy không đổi toàn bộ Bike thành motorcycle, không chọn nguyên bộ này làm dữ liệu hai lớp mà chưa tách nhãn. Không tải 14GB archive của mirror chỉ để phát hiện vấn đề đã biết từ định nghĩa lớp.

### AAU RainSnow chỉ phù hợp bổ trợ

Trong JSON RGB thực tải có **2.198 ảnh / 13.297 bản ghi annotation**, không phải toàn bộ số ảnh đó đã tải. Tác giả mô tả 2.200 ảnh; dự án báo số đọc được từ JSON và chưa tự tạo hai ảnh còn thiếu.

| Lớp | Tổng bản ghi trong JSON | Bbox có kích thước dương |
|---|---:|---:|
| car | 10.024 | 9.601 |
| motorbike | 41 | 18 |
| bicycle | 1.227 | 762 |

Có **1.503 bản ghi** bbox `[1000,1000,-1000,-1000]`, `area=0`, `segmentation=[]`: dấu hiệu instance rỗng của bản export. Chúng không phải bbox xe hợp lệ. 23/41 bản ghi motorbike thuộc dạng này. Không dùng số 41 làm số xe máy đã được xác nhận.

Ảnh mẫu của nhiều chuỗi là đêm/chạng vạng hoặc bị mưa che/lóa. Chỉ 9 mẫu ban ngày được đưa vào staging; chưa xem hết chuỗi hoặc nhận toàn bộ chuỗi đó. Không nhận cả 22 video vào phạm vi ban ngày.

**Quyết định:** AAU có provenance và nhãn lớp tách biệt, dùng bổ trợ/rà soát công cụ; **không dùng làm bộ chính hai lớp** vì xe máy quá ít và nhiều cảnh ngoài phạm vi. Không tăng công sinh viên tự gán để sửa các giới hạn này.

## Công cụ mới

- `scripts/acquire_aau_samples.py`: tải mẫu ảnh theo chuỗi từ bản publisher, kiểm tra giải mã/kích thước, lưu hash và ảnh ghép nhãn. `per-sequence` mặc định 1; thư mục đích phải mới.
- `scripts/import_public_coco.py`: nhập nhãn COCO tác giả theo CSV nguồn được chọn. Chỉ ánh xạ `car→car`, `motorbike/motorcycle→motorcycle`; loại lớp không thuộc bài toán, không đổi bicycle/bus/truck thành xe mục tiêu. Chặn trùng nguồn/camera/hash giữa các tập; không tự clip bbox sai; giữ nguồn và hash annotation/selection.
- Cờ `--ignore-empty-author-instances` chỉ bỏ sentinel rỗng đúng mẫu nêu trên, lưu từng annotation ID đã bỏ. Không tự bỏ bbox hỏng bất kỳ hoặc tạo đối tượng thay thế.
- Import tạo `import-report.json` với số ảnh, bbox theo lớp/tập và lớp còn thiếu. `ready_for_training=false` ở giai đoạn staging; cấu trúc hợp lệ không đồng nghĩa dữ liệu đã đủ H02.

Lệnh đã chạy:

```powershell
.\.venv\Scripts\python.exe scripts/acquire_aau_samples.py --annotations data/raw/aau-rainsnow-review/aauRainSnow-rgb.json --output data/raw/aau-rainsnow-samples-v2
.\.venv\Scripts\python.exe scripts/import_public_coco.py --annotations data/raw/aau-rainsnow-review/aauRainSnow-rgb.json --selection data/raw/aau-rainsnow-samples-v2/daylight-review-selection.csv --images-root data/raw/aau-rainsnow-samples-v2/images --output data/staging/aau-daylight-author-review-v1 --dataset-id aau --ignore-empty-author-instances
.\.venv\Scripts\python.exe -X utf8 scripts/validate_dataset.py data/staging/aau-daylight-author-review-v1/sources.csv --data data/staging/aau-daylight-author-review-v1/data.yaml
.\.venv\Scripts\python.exe -X utf8 scripts/validate_training_labels.py data/staging/aau-daylight-author-review-v1/labels --data data/staging/aau-daylight-author-review-v1/data.yaml
```

Các thư mục trên đã tồn tại; đổi phiên bản đích khi tái chạy. `-X utf8` tránh lỗi xuất tiếng Việt do console Windows cp1258. Lượt tải mẫu đầu ở `data/raw/aau-rainsnow-samples/` bị ngắt khi vẽ bbox sentinel; đó là thư mục dở, không cộng thêm vào 22 ảnh của gói v2.

Tệp truy vết: `data/raw/aau-rainsnow-review/publisher-metadata.json`, `file-listing.json`, `aauRainSnow-rgb.json`, `annotation-audit.json`. Danh mục publisher có các đường dẫn bản sao; không tính chúng thành video hoặc ảnh nguồn độc lập.

## Phần tiếp theo để đạt đề cương

Cần bộ chính có đủ car/motorcycle và nhóm video rõ; chưa đạt mốc 2.000 ảnh/20 video hoặc GT sự kiện 30+30. Công cụ nhập nhãn công khai đã sẵn để dùng cho nguồn COCO phù hợp tiếp theo; không yêu cầu sinh viên thay thế bằng gán thủ công hàng nghìn ảnh. Chưa bắt đầu fine-tune hoặc có mAP/F1 mới.

Liên hệ PI: nguồn/nhãn/chia tập thuộc PI 1.2; chuẩn hóa bbox và tensor nhãn thuộc PI 1.3/2.2. Khi viết Chương 2 cần nêu việc loại sentinel và giữ bicycle riêng, không trình bày như nhãn sinh viên tự tạo.

Trích dẫn AAU: Chris H. Bahnsen và Thomas B. Moeslund, *Rain Removal in Traffic Surveillance: Does it Matter?*, IEEE T-ITS, DOI `10.1109/TITS.2018.2872502`.

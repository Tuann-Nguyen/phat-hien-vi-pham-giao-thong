# Kế hoạch hoàn thiện H02 bằng dữ liệu công khai

## Quyết định theo yêu cầu mới của sinh viên

**21/11 — triển khai bằng dữ liệu công khai trước.** Detector dùng TrafficCAM với nhãn tác giả; hai bộ kiểm tra nhãn YOLO và manifest/YAML đều đạt trên 43.807 bbox và 2.045/137/75 ảnh. Bước kế tiếp là pilot 3 epoch trên cùng split cho YOLOv8n/s. Nhánh sự kiện tiếp tục rà soát video công khai có bằng chứng đèn–làn hoặc hướng được phép. Hai lô ảnh sinh viên (VnTraffic và Quang Trung) hoãn đến giai đoạn bổ sung; không phụ thuộc tiến độ gán nhãn thủ công.

**Mốc số lượng đã đạt:** gói ghép `data/staging/trafficcam-combined-review-v1/` có **2.257 ảnh unique / 43.807 bbox**, gồm 1.277 full-review + 980 first-frame đã chọn, không còn thiếu ảnh so 2.000. Split diagnostic hiện 2.045/137/75 (90,6/6,1/3,3%) chưa gần mục tiêu 70/15/15; cần chốt source/session split hoặc thêm nguồn đánh giá trước phiên chính thức. Chưa xác minh số video gốc độc lập/final test/GT sự kiện, nên không nhận đủ toàn bộ H02 chỉ từ số ảnh. Chưa train bộ ghép. Chi tiết [TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md](history/TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md). Các khoảng thiếu 723 ảnh bên dưới là lịch sử trước mốc ghép.

**Mới nhất sau full acquisition:** đã thu đủ2.340cặp Fully_annotate/78thư mục, chọn1.277ảnh/31.963bbox sau audit/agentbatchreview. Gói `data/staging/trafficcam-full-review-v1/` chia1.086/116/75, giữ diagnostic-test riêng chưa khóafinalH02. Còn723ảnh so2.000; 49thư mục lựa chọn chưa chứng minh49originalvideo độc lập. Cần bổ sung partition/nguồn có nhãn phù hợp và kiểm tra nhómvideo để đóng mốc dữ liệu, không yêu cầu20camera khác nhau. Chưa train gói1.277ảnh. Chi tiết [TRAFFICCAM_FULL_REVIEW_20261119.md](history/TRAFFICCAM_FULL_REVIEW_20261119.md).

**Mở rộng mới:** đã tải đủ300 cặp từ30 thư mục, sau rà soát chọn137 ảnh/2.273 bbox, split90/32/15. Gói `data/staging/trafficcam-expanded-review-v1/` kiểm tra cấu trúc đạt, còn diagnostic/provisional, chưa train. H02 giữ ≥2.000 ảnh/≥20 video, không thêm yêu cầu20 camera/cảnh khác nhau; 17 thư mục selected chưa tự chứng minh17 video gốc độc lập. Còn1.863 ảnh so mốc2.000. Xem [TRAFFICCAM_EXPANDED_REVIEW_20261119.md](history/TRAFFICCAM_EXPANDED_REVIEW_20261119.md).

**Mốc thực nghiệm mới:** gói diverse 7 ảnh/4 nhóm cảnh đã kiểm tra cả nhãn và split (3/2/2); n/s hoàn tất diagnostic fine-tune 1 epoch CPU và validation cùng 2 ảnh. Chưa đạt quy mô dữ liệu/GT H02; gói vẫn `ready_for_training=false` để phân biệt với bộ chính. Diagnostic được chạy có chủ đích để kiểm chứng công cụ sau kiểm tra dữ liệu, không thay cổng nhận bộ chính hoặc final test. Xem [TRAFFICCAM_DIAGNOSTIC_20261119.md](history/TRAFFICCAM_DIAGNOSTIC_20261119.md). Các ghi chú cũ “chưa fine-tune” phía dưới là lịch sử trước mốc này.

**Làm rõ mới nhất:** sinh viên không yêu cầu gửi thư tác giả; mục tiêu đồ án nội bộ, không thương mại. Bỏ việc gửi/chờ thư khỏi critical path. Giữ URL/attribution và ghi terms chưa xác minh là `unknown`, không tạo thông tin cấp phép. Ưu tiên rà soát ảnh/nhãn, nguồn, chia tập và thực nghiệm; các đoạn lịch sử dưới đây đề nghị chờ tác giả không còn là thứ tự triển khai hiện tại.

**Đầu ra thực mới:** đã tải 6 cặp TrafficCAM (lượt 78 thư mục bị ngắt mạng); chọn 5 ảnh train-only có 203 bbox sau QA, lưu `data/staging/trafficcam-six-review-v1/`. Một nhóm cảnh, chưa val/test, chưa training-ready. Công cụ `scripts/import_trafficcam.py` đã sẵn. Cần lấy mẫu từ nhóm nguồn khác để chốt val/test trước chạy ngắn; chưa nâng gói 5 ảnh thành bộ nghiệm thu ≥2.000 ảnh/≥20 video. Xem [TRAFFICCAM_SAMPLE_REVIEW_20261119.md](history/TRAFFICCAM_SAMPLE_REVIEW_20261119.md).

**Điểm chặn TrafficCAM sau rà soát bổ sung:** [TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md](history/TRAFFICCAM_ACCEPTANCE_REVIEW_20261119.md) ghi các nguồn và lịch sử publisher đã đọc; chưa có quyền dữ liệu rõ, guide LMV/coverage hoặc nhóm camera/phiên. Giữ candidate, không train/ánh xạ LMV→car chỉ từ mẫu. Bước hữu ích tiếp theo là lấy xác nhận cụ thể tác giả theo thư đã soạn hoặc tìm nguồn thay thế có bằng chứng nhóm nguồn; không tải lại archive lớn để lặp cùng câu hỏi.

**Audit 19/11:** VnTraffic cục bộ chưa cung cấp lớp car/motorcycle xác định; JSON chỉ có frames/boxes, TXT cột 8 đều -1. Phép so bổ sung xác nhận frame+bbox khớp hoàn toàn, khác biệt export do đánh lại ID (85 track có dữ liệu, 120 entry rỗng). Không chuyển trực tiếp thành nhãn detector. TrafficCAM đã nhận một cặp ảnh/nhãn + splits thực; còn cần license, nghĩa LMV và mapping nguồn trước acceptance. Xem [DATA_SOURCE_ACTION_20261119.md](history/DATA_SOURCE_ACTION_20261119.md); giữ nguyên lô 30 ảnh tự gán.

**Cập nhật sau tải mẫu:** đã kiểm tra nhãn/ảnh thật AAU RainSnow và chuyển thử COCO→YOLO; FishEye8K được xác minh gộp bicycle/motorcycle trong Bike nên không đổi trực tiếp sang motorcycle. AAU quá ít xe máy để làm bộ chính. Xem [PUBLIC_DATA_ACQUISITION_20261118.md](history/PUBLIC_DATA_ACQUISITION_20261118.md); các mô tả ứng viên ban đầu bên dưới không phải quyết định nhận vào train.

Ưu tiên hoàn thành đề cương H02. Dùng dữ liệu công khai và nhãn tác giả phù hợp làm phần chính. Video Việt Nam và phần sinh viên tự gán là bổ sung thực hành, không yêu cầu toàn bộ dữ liệu là Việt Nam hoặc sinh viên tự gán hàng nghìn ảnh. Giữ lô 30 ảnh hiện có, không mở rộng số ảnh tự gán chỉ để tăng số lượng.

## Phân công và yêu cầu giữ nguyên

- Phần triển khai: tìm/tải nguồn, đọc nhãn tác giả, chuyển định dạng, rà soát mẫu, thống kê/chia tập, chuẩn bị Colab, tinh chỉnh hai mô hình và đánh giá.
- Sinh viên: hoàn thiện một ảnh rồi lô nhỏ đã thống nhất; hỗ trợ xác nhận vài tình huống khó; thao tác tài khoản/GPU khi cần. Không giao sinh viên tự chuẩn bị toàn bộ bộ dữ liệu.
- Mốc lập kế hoạch ban đầu là 2.000 ảnh từ 20 video, 30 sự kiện mỗi loại và 30 đoạn bình thường. Đối chiếu ngày 24/11/2026: mục 7, PI 1.2 của đề cương hiện hành yêu cầu thống nhất quy mô với GVHD sau thử nghiệm ban đầu, tách theo nguồn và báo cáo số mẫu thực tế. PI 4.2 có yêu cầu định lượng riêng về ít nhất 20 ca kiểm thử và ít nhất 10 phút video.
- Nhãn tác giả được sử dụng có trích dẫn và provenance; thống kê riêng với nhãn sinh viên và gợi ý AI. Không gọi pretrained là mô hình đã fine-tune.

## Hai nhánh dữ liệu thực hiện song song

### A. Dữ liệu detector có nhãn tác giả

Chọn nguồn có `car` và nhãn xe máy xác định được, góc camera phù hợp, mã video/camera/phiên đủ để tránh rò rỉ. Tập ảnh và video sự kiện có thể khác nguồn; trong mỗi nhánh vẫn chia độc lập đúng nhóm và không dùng ảnh test để train.

Rà soát nguồn công khai mới ngày 18/11/2026:

| Nguồn | Bằng chứng đọc trực tiếp | Hướng sử dụng / việc còn thiếu |
|---|---|---|
| [FishEye8K chính chủ](https://github.com/MoyoG/FishEye8K) | README nêu 8.000 ảnh, khoảng 157K bbox, 18 camera; lớp Bus/Bike/Car/Pedestrian/Truck; dẫn gói cập nhật tháng 01/2024 và cảnh báo nhãn COCO bản cũ cần sửa | Ứng viên detector có nhãn tác giả. Cần tải bản đúng, kiểm tra nghĩa lớp Bike trước khi đổi sang motorcycle, lọc ban ngày, xác minh giấy phép và nhóm nguồn. 18 camera không tự chứng minh ≥20 video. Chưa tải bộ này trong lượt rà soát. |
| [UA-DETRAC, trang lab tác giả](https://detrac-db.rit.albany.edu/) | Trang chuyển đến lab UAlbany, mô tả video 25 FPS, 960×540, 24 địa điểm và nhãn xe | Ứng viên bổ sung car/nguồn video, không mặc định cung cấp nhãn motorcycle hoặc sự kiện. Cần link media/nhãn và điều kiện dùng hoạt động trước khi nhận. Chưa tải. |
| VnTraffic đã có trong dự án | Có video và nhãn tracking tác giả riêng, lô 30 ảnh chưa gán cho sinh viên | Bổ sung thực hành Việt Nam; cần đối chiếu schema/lớp trước chuyển nhãn tác giả. Chỉ một video nguồn, không chia ngẫu nhiên thành ba tập. |

Không ghép nhiều bộ theo tổng số ảnh công bố để nhận là đã đủ. Sau khi tải mới thống kê số ảnh/nguồn thực và chốt bộ chính. Chưa chọn FishEye8K hoặc UA-DETRAC thành bộ train chỉ từ README.

### B. Video đánh giá hai sự kiện

- Ưu tiên video công khai có diễn biến rõ, không bắt buộc Việt Nam. Hai loại sự kiện có thể dùng các camera khác nhau.
- Tận dụng FETV đã tải và các video bổ sung, chọn theo quan sát thực; nhãn tác giả giúp khoanh vùng tìm sự kiện, không tự thay nhãn thời điểm/vị trí/xe theo schema H02.
- Đã đọc lại [FETV chính chủ](https://github.com/MoyoG/FETV): vẫn mô tả JSON cấp clip; định nghĩa vượt đỏ có trường hợp suy từ xe xung quanh dù không thấy đèn. Các trường hợp đó không đáp ứng điều kiện đọc đèn thật của H02. JSON tác giả chưa có trong gói video cục bộ hiện tại.
- Việc xác minh/gán GT sự kiện thuộc quy trình triển khai, không mặc định yêu cầu sinh viên tự xem và gán toàn bộ hàng trăm clip. Các trường hợp nhập nhằng cần đối chiếu riêng, giữ uncertain.

## Thứ tự triển khai

1. Ưu tiên nhận bộ detector có nhãn tác giả, lưu nguồn/phiên bản và kiểm tra lớp; chuẩn bị ≥2.000 ảnh từ ≥20 video hợp lệ. Không chờ sinh viên tự gán xong toàn bộ mới khảo sát/chuẩn bị nhãn công khai.
2. Đồng thời chốt danh sách video sự kiện và kiểm kê số ca thực; không chờ detector fine-tune mới chuẩn bị GT.
3. Khóa nhóm train/val/test; chỉ chạy GPU sau kiểm tra dữ liệu. Fine-tune YOLOv8n/s cùng split và lưu cấu hình/log/checkpoint.
4. Chọn cấu hình bằng val; chấm test độc lập, phân tích ít nhất 10 ca khó, đo FPS toàn chuỗi và thử ít nhất 10 phút.
5. Tích hợp trọng số được chọn vào ứng dụng hiện có; hoàn thiện báo cáo ba chương, hướng dẫn và bàn giao. Ưu tiên bằng chứng dữ liệu/thực nghiệm trước tính năng mới.

## Đoạn video rà soát đã chuẩn bị

`data/review-clips/quangtrung-4ZowYH_5ohE-v1/review.mp4`: 30 giây, 900 frame, H264, giữ khung 1280×720; trích frame 450–1349 từ bản quay màn hình (giây 15–45), không crop/resize. `provenance.json` lưu hash/lệnh và ánh xạ `giây bản quay = giây clip + 15`. Đây không phải ánh xạ sang đồng hồ camera hoặc thời điểm trình phát YouTube.

Đã xem 30 mẫu cách nhau một giây và crop cụm đèn tại `output/archive/QuangTrung_Detail_20261118/`. Có xe đổi vị trí, tín hiệu quan sát chủ yếu đỏ sau mẫu đầu; chưa xác minh đèn–hướng hoặc GT. Phần đầu bản quay có desktop và dấu hiệu dừng YouTube nên không dùng toàn bản quay như luồng liên tục. Clip chuẩn bị chỉ phục vụ rà soát, chưa vào train/test và chưa xác nhận quyền media.

Nếu cần mở công cụ nhãn hiện có: chạy ứng dụng local theo README, mở `/annotate.html`, chọn tệp `review.mp4`, đặt mã `quangtrung-4ZowYH_5ohE-review-v1`. Lưu bản nháp cùng `provenance.json`; không xuất nhãn chuẩn khi còn chưa rõ đèn/hướng hoặc chưa xem hết.

**Liên hệ báo cáo:** provenance và chia nguồn thuộc PI 1.2; ánh xạ thời gian thuộc PI 1.3, Chương 2. Ví dụ sự kiện ở giây 5 của clip tương ứng giây 20 bản quay, không phải giây 20 YouTube. Các kết quả mAP/F1 vẫn chỉ ghi ở Chương 3 sau khi đo thật.

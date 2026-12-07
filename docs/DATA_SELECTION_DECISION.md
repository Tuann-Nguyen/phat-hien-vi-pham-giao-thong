# Quyết định chọn dữ liệu trước mô hình H02

## Chính sách hiện hành về dữ liệu & lô gán nhãn nhỏ (cập nhật 27/11/2026)

Theo chỉ dẫn chuẩn trong `AGENTS.md`: đồ án ưu tiên hoàn thiện đề cương H02 bằng các bộ dữ liệu công khai có sẵn nhãn tác giả kèm ghi công nguồn đầy đủ, **đồng thời giữ nguyên lô 30 ảnh Việt Nam tự gán nhãn (`data/annotation/vn-batch01/`)** làm phần thực hành bổ sung tách biệt (không tăng khối lượng gán nhãn thủ công của sinh viên khi chưa có bằng chứng lỗi từ `val`). Nhãn tự gán của sinh viên và nhãn tác giả được lưu tách riêng và không cộng dồn lẫn nhau.

## Ghi nhận lịch sử ngày 25/11/2026

Các ghi chú cũ ngày 25/11 từng phản ánh trạng thái tạm giữ `vn-batch01` ở mức tham khảo tùy chọn; phần này được giữ lại để truy vết lịch sử, không ghi đè chính sách hiện hành nêu trên.

## Chỉ đạo của sinh viên ngày 24/11/2026

Sinh viên chọn sử dụng TrafficCAM cho đồ án học thuật phi thương mại và yêu cầu tiếp tục huấn luyện, bỏ bước xác minh quyền sử dụng khỏi điều kiện chờ của công việc này. Giữ tên tác giả Math-ML-X / TrafficCAM và nguồn nhãn trong báo cáo. Đây là quyết định phạm vi sử dụng của sinh viên. Hồ sơ nguồn tiếp tục ghi đúng thông tin hiện có.

Chuẩn bị lượt so sánh YOLOv8n và YOLOv8s, mỗi mô hình 30 epoch, trên cùng tập pilot đã dùng. Gói gồm 2.045 ảnh train, 137 ảnh validation và 75 ảnh test chẩn đoán. Ngưỡng và mô hình được chọn bằng validation. Các kết quả trên nhóm test đã xem phục vụ phân tích nội bộ. Tập kiểm thử độc lập cho hai sự kiện vẫn cần hoàn thiện theo đề cương. Notebook chuẩn bị ở `output/archive/H02_Colab_30_epoch.ipynb`; trạng thái GPU và khả năng truy cập Drive cần được kiểm tra trong phiên Colab khi khởi chạy.

Ngày kiểm tra 18/11/2026. Căn cứ đề cương H02 hiện có: camera cố định, ban ngày, video ghi sẵn, car/motorcycle, nghi vượt đèn đỏ và nghi đi ngược chiều. Giữ nguyên mục 6, mục 8 và header. Ba vai trò senior dev, senior AI và senior data đã thực hiện rà soát riêng; đây là nhiệm vụ trong chat, không phải dịch vụ agent chạy thường trực.

## Kết luận hiện tại

**Rà soát 21/11:** FETV nhóm 001 có dải phân cách rõ và các quỹ đạo ở hai phía, dùng để giải thích việc tách vùng. Tệp JSON nhãn FETV vẫn chưa xuất hiện trong thư mục công khai hoặc ZIP đã kiểm tra. Hai video thử nghiệm đi ngược chiều của Usmankhujaev và cộng sự giải mã đủ nhưng còn thiếu quyền media, căn cứ hướng và ánh xạ nhãn; một tệp có timestamp lùi. Giữ ở mức khảo sát, chưa thêm GT. [Rà soát FETV](history/FETV_001_DIRECTION_20261121.md) · [Hai video bổ sung](history/WRONG_WAY_SOURCE_REVIEW_20261121.md).

**Cập nhật theo yêu cầu sinh viên 19/11:** không gửi/chờ thư tác giả; tiếp tục chuẩn bị dữ liệu nội bộ phục vụ đồ án. Thông tin nguồn/terms vẫn ghi đúng thực tế (`unknown` nếu chưa xác minh). TrafficCAM đã tải được 6 cặp trong lượt nhiều video, 72 cặp thất bại do mạng. QA chọn 5 ảnh/203 bbox train-only ở một nhóm cảnh, loại 1 ảnh có polygon tự giao; chưa đủ val/test hay bộ chính. Mapping provisional chỉ áp dụng mẫu đã xem. Xem [TRAFFICCAM_SAMPLE_REVIEW_20261119.md](history/TRAFFICCAM_SAMPLE_REVIEW_20261119.md). Không tự tăng yêu cầu thành mọi camera phải khác nhau: chia theo video/phiên theo đề cương; với sáu ảnh cùng bối cảnh chưa có căn cứ phiên độc lập thì giữ cùng nhóm.

**Điều chỉnh theo yêu cầu mới của sinh viên:** ưu tiên hoàn thiện H02 bằng dữ liệu công khai có nhãn tác giả; Việt Nam và lô tự gán nhỏ là bổ sung thực hành. Không yêu cầu toàn bộ dữ liệu phải Việt Nam hoặc sinh viên tự gán hàng nghìn ảnh. Chi tiết nguồn vừa rà soát và thứ tự triển khai: [PUBLIC_DATA_COMPLETION_PLAN.md](PUBLIC_DATA_COMPLETION_PLAN.md). Các ghi nhận nguồn bên dưới là kết quả khảo sát trước, không phải ràng buộc phải chọn dữ liệu Việt Nam làm tập chính.

**Đợt nhận mẫu công khai mới:** đã tải JSON nhãn tác giả AAU RainSnow và 22 ảnh RGB mẫu/22 chuỗi, chuyển 9 mẫu ban ngày sang YOLO ở staging (46 car + 1 motorcycle). AAU không được chọn làm bộ chính vì thiếu xe máy; FishEye8K không đổi trực tiếp Bike→motorcycle do gộp cả bicycle. Xem [PUBLIC_DATA_ACQUISITION_20261118.md](history/PUBLIC_DATA_ACQUISITION_20261118.md). Chưa đạt quy mô train/test H02, chưa fine-tune.

Chưa có bộ video Việt Nam được duyệt là đủ rõ và có nhãn độc lập cho cả hai sự kiện. Có dữ liệu phù hợp bắt đầu nhãn xe và một số clip ứng viên; chưa chốt train/val/test hoặc bắt đầu thí nghiệm mới. Chọn bằng cảnh thực tế và khả năng xác minh, không chọn theo tên dataset hay tổng dung lượng. Các 205 video đã kiểm kê tuần 1 vẫn là dữ liệu khảo sát; báo cáo tuần 1 giữ nguyên như một bản chốt tại thời điểm đó.

## Nguồn người dùng đưa và quyết định

| Nguồn | Bằng chứng đã kiểm tra | Có thể dùng cho phần nào | Việc cần giải quyết |
|---|---|---|---|
| Cổng TP.HCM | Root xem website khoảng 17:07 ngày 18/11: ba camera trang chủ báo IMAGE NOT AVAILABLE; yêu cầu ảnh đổi khoảng 15 giây. Bản đồ tải được lớp camera; chưa lấy được video liên tục đủ để duyệt | Ứng viên cảnh Việt Nam | Xem được mẫu thật và xác nhận cadence, đèn/vạch, điều kiện sử dụng. Ghép snapshot không tạo video tracking |
| camera.0511.vn | Trang demo, tám iframe YouTube; metadata iframe đầu là PTZ cửa hàng trang phục, chưa xác nhận nút giao | Chưa chọn | Cần camera giao thông vận hành thật và mẫu phù hợp, không tính iframe là feed đã thu thập |
| iHanoi | Hướng dẫn chính thức có tính năng camera và yêu cầu đăng nhập; người dùng đang tự xem các live camera | Ưu tiên kiểm tra mẫu ngắn do sinh viên ghi từ nguồn được phép | Quay thử theo VIDEO_CAPTURE_GUIDE.md; chưa nhận tệp nên chưa khẳng định chất lượng |
| LeNguyenGiaBao/vehicle_detection | README công bố 2.586 ảnh/16.753 object. Thực tải một video 5,4 giây 1280×720/10FPS, một JPG và CSV đếm; chưa có bộ nhãn bbox đầy đủ. Mã snapshot lấy theo chu kỳ khoảng 15 giây | Mẫu xe Việt Nam khá rõ để khảo sát detector | Đèn đúng hướng, vạch/hướng hợp lệ, quyền media và source mapping chưa được xác minh; chưa chốt train/test |
| UIT-VinaDeveS22 | Bài gốc có 1.364 ảnh từ sáu nguồn; link dữ liệu chính thức trả 404 | Tham khảo thiết kế bộ ảnh detector | Cần link/media license hoạt động; split train/val gốc cùng video không dùng nguyên trạng cho đề cương |
| Vietnam Vehicle Detection label-tfnxz | URL trả 403 trong lượt đọc | Chưa xác định | Cần bản export/version truy cập hợp lệ; không coi 403 là đã xóa dataset |
| Vietnam Traffic Light mxhuy0606 | Hai lớp Red/Green; overview 512 ảnh; version4 có 2.666 ảnh sau augmentation; đã xem một thumbnail | Ảnh đèn bổ trợ có điều kiện | Thiếu Yellow, chưa có quan hệ đèn–làn. 91,4% mAP là kết quả publisher, không phải đồ án |
| CCTV Đà Nẵng nhthau | Metadata hiện private=false, gated=auto, license=other, liệt kê 960 MP4; README/media yêu cầu quyền truy cập | Ứng viên đáng xem mẫu nếu sinh viên được quyền | Chưa tải media, chưa xem độ rõ hoặc chứng minh nhãn hai sự kiện; không tự chấp thuận điều kiện |
| FETV | Đã có 200 MP4/9 nguồn. Nhiều cảnh mắt cá, có nguồn đêm. README mô tả JSON cấp clip và bảy lớp; Drive hiện truy cập liệt kê một ZIP video, chưa tìm được JSON nhãn | Tham khảo phương pháp và pilot chọn lọc | Không mặc định đủ hai sự kiện. Muốn vượt đỏ phải thấy đèn thật đúng hướng. Nhãn clip/grid/thời gian đồng hồ chưa đủ schema GT của dự án |
| AI City | Track và định dạng đổi theo năm; 2024 Track3 là naturalistic driving, 2025 Track3 là warehouse, Track4 2024/25 là fisheye detection | Chỉ dùng track cụ thể khi phù hợp và xem được mẫu | Không coi mọi Track3/4 là benchmark sẵn hai vi phạm; chưa tải gói mới |
| NVIDIA Traffic Anomaly Reasoning | Card nói QA/VLM, nhãn training tự sinh; không phân phối video, phải lấy từ tám nguồn khác | Tài liệu tham khảo, chưa ưu tiên pipeline nhẹ | Không tải toàn bộ khoảng 150GB hoặc coi nhãn reasoning là bbox/GT sự kiện chuẩn |
| Uninova Traffic Red Light Violation | Tám lớp xe/đèn, không có nhãn sự kiện vượt đỏ theo thời gian | Ảnh detector bổ trợ | Cần export/nguồn camera/split; tên dự án không chứng minh GT sự kiện |
| Red Light Violation Segmentation xsiyy | Chín lớp gồm xe, đèn và stop_line; đã xem thumbnail | Ảnh xe/vạch/đèn bổ trợ sau kiểm tra | Không có bằng chứng temporal GT; chuyển polygon sang box cần rà soát và chuẩn hóa motobike |

Các con số publisher không được cộng thành ảnh dự án đã tải. Ba thumbnail Roboflow không phải ba ZIP dữ liệu. Một video mẫu Việt Nam mới được tải trong lần này, không phải toàn bộ bộ 2.586 ảnh.

## Điều kiện để một video được nhận

1. Có nguồn/camera/phiên, URL, ngày thu, quyền dùng và tệp gốc. Quan sát chuyển động liên tục, không dùng màn hình 30FPS để che việc nguồn chỉ đổi ảnh mỗi 15 giây.
2. Ban ngày và góc nhìn ổn định; xe đủ rõ tại vùng cần xét. Khuyến nghị nguồn thực khoảng 15–30FPS, tệp 720p/1080p nếu có; đây là tiêu chí chọn thuận tiện, không sửa yêu cầu đề cương hoặc suy ra chất lượng từ độ phân giải.
3. Vượt đèn đỏ phải thấy xe cắt vạch và tín hiệu liên quan cùng hướng, có diễn biến trước/sau. Chưa rõ liên hệ đèn–hướng thì ghi uncertain, không gán positive.
4. Ngược chiều phải có căn cứ về hướng hợp lệ như làn, dải phân cách, mũi tên/biển và bối cảnh đủ dài. Không chỉ so vector với đám đông; không nhầm quay đầu/rẽ hợp lệ.
5. Có cảnh đúng luật/không vi phạm để đo false positive. Cùng camera/phiên và các bản cắt của nguồn đó ở cùng nhóm split; các tệp khác hash vẫn có thể trùng nội dung.
6. Người phụ trách rà soát các trường hợp chưa rõ và chốt danh mục trước train. Cần tập video độc lập đáp ứng cả hai lớp sự kiện và thời lượng thử nghiệm theo đề cương; hiện chưa đạt bước này.

## Phần sinh viên tự gán nhãn

Giữ 30 ảnh VnTraffic đã chuẩn bị và công sức nhãn hiện có. Dự kiến chốt 30–50 ảnh rõ, hoặc tối đa 100 nếu cần đa dạng thêm; 30 ảnh đã nằm trong yêu cầu 10–100 của GVHD. Sau khi chọn camera mới, chỉ bổ sung ảnh khác biệt từ nguồn được phép và thuộc split đã chốt, không lấy hàng chục ảnh gần giống chỉ để đủ số. Không cần gán thêm hàng loạt trước khi rà soát một ảnh đầu.

Nhãn tự gán phải phân biệt với nhãn tác giả và gợi ý AI. Giữ car/motorcycle; nhãn vạch/đèn nếu cần được ghi riêng. Nhãn vi phạm video có loại, thời điểm nguồn, vị trí, căn cứ đèn/hướng và mức xác minh; là công việc riêng so với 10–100 ảnh detector. Phần tự gán bổ sung không tự chứng minh toàn bộ dữ liệu huấn luyện/kiểm thử đã đủ.

## Chi phí và bước chuyển sang mô hình

Roboflow dùng để gán thủ công và xuất dữ liệu. Ưu tiên fine-tune hai mô hình nhẹ bằng Colab Free vì sinh viên đã dùng; Kaggle là dự phòng. GPU/quota không được bảo đảm, kiểm tra khi chạy. Chuẩn bị/rà soát/chia tập trên laptop, chỉ bật GPU sau khi dữ liệu qua cổng kiểm tra; lưu checkpoint/log để tiếp tục. Chưa cần mua gói trả phí hoặc dùng API suy luận trả phí.

Giữ phương án ROI đèn/nhận màu đã có trong đề cương triển khai; chưa thêm mô hình đèn mới chỉ vì có dataset. Nếu video tốt cho thấy nhận màu chưa đủ thì đánh giá trên val trước khi cân nhắc. Mục tiêu chất lượng phải đo bằng dữ liệu dự án, không lấy mAP publisher làm số đạt của sinh viên.

## Tệp minh chứng và nguồn

- SENIOR_DATA_REVIEW.md, SENIOR_AI_DATA_REVIEW.md, SENIOR_DEV_CAMERA_REVIEW.md có URL và bằng chứng chi tiết.
- data/raw/lenguyengiabao_vehicle_detection_review/ có sample clip, ảnh, CSV đếm và source.json.
- data/raw/roboflow-review/ chỉ có ba thumbnail và metadata nguồn; chưa có ZIP nhãn.
- data/raw/fetv/drive-listing-review.json ghi danh sách tệp công khai đã kiểm tra trong thư mục tác giả; chỉ thấy ZIP video.
- data/raw/nhthau_cctv_danang_review/public_metadata.json là metadata public, không chứa video gated.

Nguồn chính: https://github.com/LeNguyenGiaBao/vehicle_detection ; https://github.com/MoyoG/FETV ; https://giaothong.hochiminhcity.gov.vn/ ; https://camera.0511.vn/camera.html ; https://huggingface.co/datasets/nhthau/CCTV-giao-thong-da-nang ; https://research.google.com/colaboratory/faq.html ; https://www.kaggle.com/docs/notebooks . Không thay đổi bản báo cáo tuần 1 đã bàn giao hoặc nguyên văn đề cương.

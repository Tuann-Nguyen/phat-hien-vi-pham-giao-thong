# Rà soát dữ liệu từ góc nhìn senior AI

Ngày kiểm tra: **18/11/2026**. Căn cứ: đề cương H02 hiện tại, AGENTS.md, OUTLINE_TRACEABILITY.md và DATASETS.md. Ưu tiên hoàn thiện dữ liệu trước mô hình/sản phẩm. Phạm vi vẫn là video camera cố định, ban ngày, ô tô con/xe máy, nghi vượt đèn đỏ và nghi đi ngược chiều. Không huấn luyện hoặc sửa ứng dụng trong lần rà soát này.

## Kết luận cho các nguồn Roboflow người dùng gửi

| Nguồn đúng URL được gửi | Bằng chứng đọc được từ trang gốc | Dùng được cho phần nào | Quyết định hiện tại |
|---|---|---|---|
| [Vietnam Vehicle Detection của label-tfnxz](https://universe.roboflow.com/label-tfnxz/vietnam-vehicle-detection-f4g7z) | Công cụ web không đọc được; yêu cầu HTTP trực tiếp trả 403. Chưa xác minh lớp, ảnh, giấy phép hoặc phiên bản. Không kết luận dự án đã bị xóa. | Chưa xác định. Không thay bằng một dự án cùng tên của tài khoản khác rồi coi là cùng dữ liệu. | Tạm chờ quyền truy cập hoặc ZIP/version do người dùng tải hợp lệ; chưa đưa vào số dữ liệu đã thu thập. |
| [Vietnam Traffic Light của mxhuy0606](https://universe.roboflow.com/mxhuy0606/vietnam-traffic-light) | Object Detection, CC BY 4.0, **2 lớp Red và Green**. Overview hiện 512 ảnh. [Version 4](https://universe.roboflow.com/mxhuy0606/vietnam-traffic-light/dataset/4) ghi 2.666 ảnh sau tạo version, resize stretch640×640 và augmentation 7 output/train-example; không phải 2.666 ảnh gốc độc lập. | Ứng viên nhận màu/khung đèn bổ trợ; không có Yellow và không có quan hệ đèn–làn/chuỗi sự kiện được xác minh. | Có thể nghiên cứu tiếp sau khi có video mục tiêu. Không bắt buộc thêm mô hình đèn vào đồ án hiện tại chỉ vì có dataset. |
| [Traffic Red Light Violation của Uninova](https://universe.roboflow.com/uninova/traffic-red-light-violation-izf63) | Object Detection, CC BY 4.0, overview2.912ảnh; **8 lớp car, truck, bus, motorcycle, van, green_light, red_light, yellow_light**. | Ứng viên nhãn xe/đèn. Tên dự án không biến các lớp đó thành nhãn thời điểm xe vượt vạch khi đỏ. | Không dùng trực tiếp làm ground truth sự kiện vượt đèn đỏ. Cần xem mẫu, nguồn camera và file nhãn trước khi chọn cho detector. |
| [Red light violation của Traffic violation detected](https://universe.roboflow.com/traffic-violation-detected/red-light-violation-xsiyy) | Instance Segmentation, CC BY 4.0, overview4.931ảnh; **9 lớp car, truck, bus, bicycle, green_light, motobike, red_light, stop_line, yellow_light**. [Version1](https://universe.roboflow.com/traffic-violation-detected/red-light-violation-xsiyy/dataset/1) ghi3.642ảnh, auto-orient/stretch640×640, không augmentation. | Có thể tham khảo nhãn xe/vạch/đèn và chuyển polygon sang bbox khi phù hợp. Không có bằng chứng file nhãn thời gian/quỹ đạo vi phạm từ các trang đã đọc. | Ứng viên ảnh bổ trợ; chuẩn hóa motobike→motorcycle, giữ nguồn và không lấy split sẵn làm bằng chứng đã tách theo video. |

**91,4% mAP@50** thực sự xuất hiện trên trang Vietnam Traffic Light, là số do bên công bố mô hình hiển thị. Chưa kiểm chứng độc lập và không phải kết quả của đồ án Nguyễn Đắc Tuấn. Không dùng để bảo đảm đọc đèn trên camera xa hoặc đạt F1 sự kiện. Số ảnh overview và version không được cộng thành tổng ảnh độc lập.

Các trang phiên bản có nút Download/định dạng YOLO, nhưng lần rà soát này chưa lấy được ZIP ảnh+nhãn qua các đường dẫn download. Chưa kiểm tra được nguồn camera/phiên ghi hình, chia tập theo nguồn, gần-trùng, kích thước đối tượng, số nhãn từng lớp hoặc quyền đối với media gốc. Giấy phép nêu trên là metadata trang công bố, không thay việc lưu provenance và attribution khi tải thực tế. Không đăng nhập thay người dùng, không yêu cầu API key và không upload dữ liệu cá nhân.

## Mẫu hình ảnh đã kiểm tra thực tế

Đã tải **ba thumbnail công khai** vào `data/raw/roboflow-review/`, khoảng45KB tổng; chúng chỉ là ảnh preview, **không phải dataset đã tải kèm nhãn**. URL thumbnail được lưu trong preview-source.json.

- Vietnam Traffic Light: mẫu xem được là đèn khá lớn trong ảnh nhìn từ gần mặt đường. Mẫu này không chứng minh độ phù hợp với đèn rất nhỏ trong CCTV trên cao, và không tự xác lập tín hiệu nào điều khiển làn nào.
- Uninova: mẫu là cận cảnh cụm đèn trên nền tòa nhà, không có bối cảnh xe vượt vạch. Cần tránh coi một tập ảnh cận cảnh đèn là tập sự kiện giao lộ.
- Red light segmentation: mẫu là đường nhìn từ camera trên cao, thấy vạch; trong thumbnail chưa quan sát được cụm đèn liên quan. Không thể xác nhận vượt đèn đỏ từ riêng mẫu này.

Nhận xét trên chỉ áp dụng các thumbnail đã xem, không khái quát toàn bộ dataset. Tên “Vietnam” chưa đủ chứng minh mọi ảnh là Việt Nam hoặc camera cố định.

## Điều kiện chọn video cho hai sự kiện

Đây là tiêu chí lựa chọn của dự án, không phải tuyên bố mọi nguồn đã đáp ứng:

1. **Camera và thời gian:** góc cố định, ban ngày, không zoom/pan/cắt cảnh trong đoạn đánh giá; diễn biến liên tục, thời điểm/FPS có thể kiểm chứng. Video xuất từ ảnh cập nhật định kỳ không tự trở thành video đủ theo dõi.
2. **Nhận xe:** thấy rõ ô tô/xe máy ở vùng quyết định; không chỉ có các chấm xa hoặc toàn bộ xe bị che. Kiểm tra chất lượng tại kích thước ảnh xử lý dự kiến, không chỉ xem bản gốc phóng to.
3. **Vượt đèn đỏ:** cùng đoạn hình phải xác minh được vạch dừng, trạng thái đèn **đúng hướng đi**, và xe trước/sau cắt vạch. Đèn phía giao cắt hoặc đèn quay lưng không hợp lệ. Pha chưa rõ phải là unknown, không suy thành red. Cần cả xe dừng đúng và tình huống chuyển pha để tránh chọn toàn ví dụ dễ.
4. **Ngược chiều:** biết hướng được phép theo vùng đường từ bối cảnh/biển báo hoặc xác nhận của người phụ trách; thấy quỹ đạo đủ lâu để phân biệt ngược chiều với rẽ/quay đầu. Không suy ra quy định chỉ từ một mũi tên do người làm tự vẽ.
5. **Nhãn độc lập:** xem toàn bộ clip và ghi thời gian/vị trí sự kiện; không chỉ duyệt những cảnh hệ thống đã phát hiện. Có cảnh bình thường để đếm false positive. Tên video/dataset không thay ground truth.
6. **Nguồn và chia tập:** lưu phiên/camera, bản gốc, phép cắt/resize và điều kiện sử dụng. Clip hoặc ảnh cùng recording/đoạn chồng lấn giữ cùng nhóm; hai góc camera cùng quan sát cùng phiên cần kiểm tra trước khi tách tập.

**Cổng qua giai đoạn dữ liệu:** chỉ bắt đầu thí nghiệm mô hình khi có danh mục nguồn, vài clip rõ cho từng quy tắc và cảnh bình thường, phương án nhãn xe + nhãn sự kiện, quyền dùng đã ghi và nhóm train/val/test độc lập. Chưa đủ thì báo phần thiếu; không thay bằng 200 clip chất lượng không rõ để đủ số lượng. Chỉ tiêu thử video/tập kiểm thử theo đề cương phải đo trên dữ liệu đã duyệt, không lấy tổng clip đã tải để thay thế.

## Phần sinh viên tự gán 10 đến 100 ảnh

Đề xuất bắt đầu **30 ảnh đã trích**, hoàn thiện1ảnh để rà soát rồi5ảnh, sau đó gán hết lô. Đây là số ảnh, không phải số bounding box. Một ảnh giao lộ có thể cần nhiều khung xe. Nếu GVHD đang tính “nhãn” theo số đối tượng thay vì số ảnh, cần thống nhất cách báo cáo; không đổi đơn vị ngầm.

Sau khi có camera mục tiêu chất lượng, có thể mở rộng tổng phần tự gán thành **50–80 ảnh** từ nhiều thời điểm/điều kiện quan sát trong phạm vi ban ngày, vẫn dưới100ảnh. Chọn theo đa dạng cảnh/xe/che khuất, tránh trích hàng chục frame kề nhau gần giống. Đây là phương án lựa chọn, chưa có thêm50–80ảnh hoặc nhãn đã hoàn tất.

Nhãn mới dùng `car`, `motorcycle`, mỗi xe một bbox; ảnh gốc chưa nhãn để ghi phần tự gán trung thực. Nếu dùng AI hỗ trợ rồi sửa tay, lưu lại cách làm và mức rà soát, không gọi toàn bộ là tự vẽ từ đầu. Nhãn tác giả giữ riêng. Xuất dữ liệu và kiểm tra toàn ảnh, bao gồm xe bị bỏ sót; không chỉ kiểm tra những khung đã có. Nhãn sự kiện video vẫn làm riêng theo thời gian và không tính là đã có chỉ vì đã gán30ảnh.

## Huấn luyện chi phí thấp sau khi dữ liệu đạt điều kiện

Ưu tiên **Colab Free** vì sinh viên đã sử dụng. [FAQ chính thức](https://research.google.com/colaboratory/faq.html) xác nhận có tài nguyên miễn phí nhưng GPU, timeout và giới hạn sử dụng biến động, không bảo đảm loại GPU hay một số giờ cố định. Chọn T4 trong menu chưa chứng minh runtime đã cấp GPU; xác nhận bằng nvidia-smi khi chạy. Dùng notebook cho training, không đặt dịch vụ web đồ án thường trực trên runtime miễn phí.

**Kaggle Notebooks** là phương án dự phòng miễn phí. [Tài liệu chính thức](https://www.kaggle.com/docs/notebooks) mô tả GPU miễn phí có thể phải xếp hàng; [trang tối ưu GPU chính thức](https://www.kaggle.com/page/GPU-tips-and-tricks) nêu quota và cách theo dõi. Các trang đang mô tả giới hạn phiên khác nhau; không hứa số giờ/GPU cố định. Kiểm tra quota/accelerator thật trong tài khoản ở thời điểm chạy, không dùng nhiều tài khoản để lách hạn mức.

Kế hoạch tiết kiệm của dự án: gán/rà soát/chia tập trên laptop CPU; chỉ bật GPU khi dữ liệu đã kiểm tra. Fine-tune hai model nhẹ YOLOv8n/s cùng split theo đề cương; chạy thí nghiệm nhỏ phát hiện lỗi dữ liệu trước khi chạy đầy đủ, lưu checkpoint/log để tiếp tục. Chuẩn bị dataset dạng ZIP, giải nén vào ổ cục bộ của VM để giảm I/O Drive, lưu checkpoint/manifest/cấu hình vào nơi bền vững. Không cần trả phí Roboflow training/API inference: Roboflow phục vụ annotation/export, mô hình và ứng dụng chạy với trọng số local. Đây là kế hoạch sau dữ liệu, chưa có phiên training hoặc số đo mới.

## Trạng thái bàn giao lần rà soát này

Đã đọc trang nguồn của ba dự án Roboflow, kiểm tra version/nhãn công bố và xem ba thumbnail. URL label-tfnxz trả403; không lấy ZIP nhãn nào. Đã kiểm tra tài liệu Colab/Kaggle. Không chỉnh đề cương, mô hình hoặc sản phẩm; không thay đổi CLO/PI/header/cấu trúc báo cáo. Các điểm dùng được/không dùng được trong tài liệu là quyết định về **độ phù hợp dữ liệu**, không phải kết quả chất lượng mô hình.

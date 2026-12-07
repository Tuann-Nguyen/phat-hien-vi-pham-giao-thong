# Dữ liệu cho hai loại vi phạm

Tra cứu ngày 17/11/2026. Đã tải và kiểm tra cục bộ FETV (200 clip) và VnTraffic (video Việt Nam 17 giây). Các nguồn còn lại là **ứng viên**; chưa có bộ kiểm thử hoàn chỉnh để báo cáo chất lượng mô hình. Việc xem được một dataset không bảo đảm nhãn đúng hoặc quyền đối với mọi ảnh gốc; lưu điều kiện sử dụng của phiên bản đã tải và trích dẫn tác giả.

## Có thể dùng Roboflow không?

Có. [Roboflow hỗ trợ xuất phiên bản dataset sang YOLO/COCO](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data). Dùng ảnh có nhãn `car`, `motorcycle` để tinh chỉnh phát hiện phương tiện. Nhãn màu đèn có thể hỗ trợ bài toán nhận đèn, nhưng ảnh tĩnh không xác lập xe cắt vạch lúc đỏ hoặc đi ngược chiều.

| Nguồn ứng viên | Thông tin được trang nguồn công bố | Cần kiểm tra trước khi dùng |
|---|---|---|
| [Traffic Dataset](https://universe.roboflow.com/traffic/traffic-dataset-z21ak) | Object detection; CC BY 4.0; có car/Car, motorcycle/Motorcycle và các lớp khác | Chuẩn hóa tên lớp; loại ảnh không hợp góc camera; kiểm tra ảnh trùng và nguồn gốc |
| [traffic](https://universe.roboflow.com/traffic-nuy3x/traffic-tgkz4) | CC BY 4.0; có car, motorcycle, red light, green light | Chất lượng nhãn, kích thước xe/đèn, nguồn các ảnh và phiên bản |
| [traffic lights](https://universe.roboflow.com/myworkspace-ik8na/traffic-lights-yw20f) | CC BY 4.0; nhãn Red, Green, Yellow | Tập nhỏ hay lớn không đủ để kết luận phù hợp; xem thủ công mẫu từng lớp |
| [FETV](https://github.com/MoyoG/FETV) | 200 clip mắt cá từ 9 video nguồn; nhãn theo clip gồm wrong_way/red_light/no_violation | Cần lọc clip thấy đèn/vạch; bổ sung khung bao, quỹ đạo, thời điểm. Một số nhãn đỏ suy luận dù không thấy đèn, không dùng để chứng minh đọc đèn thật. Chưa xác nhận giấy phép áp dụng cho toàn bộ media |
| Video camera được cung cấp hoặc tự thu thập hợp lệ | Có thể gần điều kiện thử nghiệm hơn | Cần cả vi phạm và không vi phạm; ghi camera/phiên, nguồn, sự cho phép; không dàn dựng hành vi nguy hiểm trên đường |

Không khẳng định ảnh Roboflow là dữ liệu giao thông Việt Nam khi chưa kiểm tra. Khi thiếu nhãn nguồn camera/phiên ghi hình, không thể khẳng định đã loại rò rỉ theo nguồn chỉ dựa vào split được xuất sẵn.

## Quy trình chọn dữ liệu trước huấn luyện

1. Chọn vài video ứng viên, xác nhận nhìn rõ hướng xe, vùng đường, vạch và đèn tương ứng. Với đường hai chiều, mỗi vùng có hướng riêng. Lưu clip bình thường bên cạnh clip có sự kiện.
2. Chạy mô hình pretrained để xem xe có được phát hiện và giữ ID không. Hiệu chỉnh camera; dữ liệu mô phỏng chỉ dùng kiểm tra logic.
3. Lưu dataset card: URL, tác giả, giấy phép, phiên bản, ngày tải, tên lớp, số ảnh/đối tượng, nguồn camera và điều kiện quan sát. Không công bố dữ liệu cá nhân chưa xử lý.
4. Gán nhãn ảnh và sự kiện. Dùng điểm đáy giữa khung bao làm quy ước xấp xỉ nhất quán; đây không phải vị trí đầu xe chính xác trong không gian thực. Đặc tả riêng các trường hợp chuyển pha, quay đầu và che khuất.
5. Tách train/val/test theo **video nguồn/phiên** trước khi trích khung hình hoặc tăng cường. Các clip FETV cùng video nguồn phải cùng tập. Chỉ augmentation train.
6. Lưu manifest theo `data/sources.example.csv`; chạy `python scripts/validate_dataset.py <manifest.csv> --data <data.yaml>`. Kiểm tra nhãn sai và gần-trùng bằng thủ công; công cụ chỉ bắt hash trùng chính xác và rò rỉ nhóm nguồn đã khai báo.

## Huấn luyện và kiểm chứng

Tải bản YOLO export về Drive, chuẩn hóa car/motorcycle và chỉnh đường dẫn `data.yaml`. Không đưa khóa API vào notebook. Làm theo `notebooks/train_colab.ipynb`; tinh chỉnh YOLOv8n và YOLOv8s cùng dữ liệu, lựa chọn bằng validation, lưu checkpoint định kỳ. Khóa cấu hình trước test.

Nhãn sự kiện kiểm thử JSON dùng `video_id`, `kind`, `timestamp` (giây video), `position` chuẩn hóa. Ghi nhãn người đánh giá độc lập; không dùng danh sách do hệ thống dự đoán làm ground truth. Đo cả dự đoán bị người dùng bác bỏ để không làm đẹp kết quả bằng thao tác duyệt.

`scripts/evaluate_events.py` ghép một-một theo nguồn, loại, thời gian và vị trí. Phải thống nhất ngưỡng không gian trên validation; phép ghép vị trí không chứng minh được định danh hoàn hảo trong đám đông. Kiểm tra tay các trường hợp nhập nhằng. Tính mAP bằng công cụ đánh giá detector trên tập ảnh test riêng.

Mục tiêu 0,80 trong đề cương là phấn đấu, chưa có kết quả thực nghiệm. Đã chuẩn bị lô 30 ảnh Việt Nam để sinh viên gán nhãn thủ công, xem LABELING_VIETNAM.md. Chưa có dataset huấn luyện/kiểm thử được duyệt hoặc mô hình do sinh viên tinh chỉnh; các lần chạy pretrained không thay thế điều đó.

## Kiểm tra nguồn đã tải

VnTraffic: https://zenodo.org/records/18195750. Metadata API ghi CC BY 4.0; checksum ZIP đã khớp bản công bố. Video nguyên bản 1920×1080, 30 FPS, 510 khung hình (17 giây), có bối cảnh Hà Nội. Đã tạo 30 ảnh chưa có nhãn cho lô thủ công; không mặc định clip có sự kiện vượt đèn đỏ/đi ngược chiều.

FETV: gói tải thực tế chỉ có 200 MP4, thiếu JSON nhãn mà README nhắc tới (upstream issue1 cũng ghi nhận). Hai pilot pretrained n/s trên002_014 đã xử lý video nhưng chưa sinh cảnh báo; chỉ là khảo sát, chưa phải kết quả đạt mục tiêu.

## Kiểm kê tuần 1 chốt ngày 18/11/2026

Đã kiểm kê 205 tệp video tải về, 1988,75 giây clip danh nghĩa (33 phút 09 giây làm tròn), cùng 30 ảnh VnTraffic cho nhãn thủ công. CSV/JSON và báo cáo tại output/archive/Tuan1_DuLieu. Không phải bộ test độc lập: hai bản ghi Traffic Evaluation là cảnh đêm/chạng vạng và đã loại khỏi phạm vi; video3.mp4 trùng phần đầu rlr_occasions.mp4. Không suy ra địa điểm/ban ngày từ tên tệp hoặc cơ quan tác giả. Chưa có nhãn sự kiện test đã duyệt. Xem Nguon_va_cach_su_dung.md để biết đường dẫn, nguồn, giấy phép khai báo và trạng thái sàng lọc.

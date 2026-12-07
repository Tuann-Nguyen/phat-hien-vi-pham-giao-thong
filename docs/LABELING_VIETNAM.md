# Tự gán nhãn dữ liệu giao thông Việt Nam

> **Cập nhật R6 (27/11/2026):** Đồ án ưu tiên hoàn thiện đề cương H02 bằng các bộ dữ liệu công khai có sẵn nhãn tác giả kèm ghi công nguồn đầy đủ, **đồng thời giữ nguyên lô 30 ảnh Việt Nam tự gán nhãn (`data/annotation/vn-batch01/`)** làm phần thực hành bổ sung tách biệt của sinh viên (không tăng thêm khối lượng gán nhãn thủ công khi chưa có bằng chứng lỗi từ `val`). Nhãn tự gán của sinh viên và nhãn tác giả được lưu tách riêng và không cộng dồn lẫn nhau. *(Ghi chú ngày 25/11/2026 trước đó chỉ phản ánh trạng thái tạm hoãn lịch sử.)*

Đề cương H02 có hai bài toán khác nhau: phát hiện xe trong ảnh và xác định sự kiện từ chuỗi video. Bạn sẽ tự gán nhãn một phần ảnh để tinh chỉnh detector, đồng thời kiểm tra độc lập sự kiện trong video. Không dùng nhãn mô hình tự sinh làm đáp án kiểm thử.

## Lô đầu tiên

Đã chuẩn bị 30 ảnh chưa gán nhãn tại `data/annotation/vn-batch01/images/train/`, lấy từ video VnTraffic 17 giây ở nút giao Quang Trung – Lê Trọng Tấn, Hà Nội. Gói `output/archive/VnTraffic_Manual_Label_Batch01.zip` chỉ gồm ảnh gốc trích video và thông tin nguồn, không có nhãn dự đoán. Nguồn Zenodo cấp CC BY 4.0; giữ phần ghi công khi sử dụng. Toàn bộ lô cùng một video nên chỉ là một nhóm nguồn train/pilot, chưa phải bộ train/val/test hoàn chỉnh.

Bắt đầu 30–50 ảnh từ nguồn Việt Nam đã kiểm tra, không phải số lượng bắt buộc để nghiệm thu. Gán 5 ảnh đầu trước để thống nhất quy ước, rồi mới làm tiếp. Bộ dữ liệu huấn luyện cuối cần đa dạng cảnh và đủ mẫu; 30–50 ảnh chỉ là lô học quy trình.

Tôi phụ trách nguồn video, kiểm tra góc camera, trích ảnh, lưu nguồn và chia tập theo video/phiên. Bạn phụ trách khoanh khung bao và sửa nhãn. Sau đó tôi kiểm tra file xuất, chuẩn bị `data.yaml`/manifest và notebook Colab.

## Tạo project Roboflow

1. Tự đăng nhập Roboflow bằng tài khoản của bạn.
2. Tạo project **Object Detection**, tên gợi ý `traffic-vn-vehicles`. Chế độ chia sẻ phải phù hợp với điều kiện sử dụng của nguồn ảnh; nguồn được tải công khai chưa tự chứng minh quyền tái công bố ảnh trên một project công khai.
3. Tạo hai lớp đúng chữ thường: `car` và `motorcycle`.
4. Chỉ tải lô ảnh đã chuẩn bị. Giữ tên ảnh để truy vết video nguồn. Không để ảnh từ cùng video bị trộn ngẫu nhiên vào train, validation và test.
5. Gán nhãn thủ công 5 ảnh trước, sau đó kiểm tra cùng tôi bằng ảnh chụp giao diện hoặc file xuất nhỏ.

Nếu nguồn không cho phép đưa lên dịch vụ ngoài, ta dùng công cụ gán nhãn local; đó là thay đổi công cụ, không thay đổi bài toán.

## Quy ước hai lớp của lô đầu

| Lớp | Đối tượng | Cách khoanh |
|---|---|---|
| `car` | Ô tô con/SUV/taxi có thể nhận dạng rõ | Khung bao sát phương tiện |
| `motorcycle` | Xe máy/xe tay ga | Khung bao thân xe; không cố ý mở rộng để ôm toàn bộ người lái |

Gán mọi xe thuộc hai lớp trong ảnh, kể cả xe đi đúng luật. Mỗi xe một khung, không khoanh cả đoàn xe. Không vẽ phỏng đoán phần xe bị che; tình huống mơ hồ cần ghi lại để thống nhất. Xe buýt/xe tải nằm ngoài lô hai lớp ban đầu, không đổi nhãn thành `car` cho tiện. Cần thống nhất lại phạm vi với GVHD nếu mở rộng các loại ô tô đó.

Không tạo lớp `vi_pham`, `vuot_den_do` hoặc `di_nguoc_chieu` trong project detector này. Với thiết kế hiện tại, trạng thái đèn lấy từ ROI; chưa cần gán lớp đèn trong lô xe. Khi nâng cấp mô hình nhận đèn, sẽ chuẩn bị tập nhãn riêng cho đỏ/vàng/xanh.

## Nhãn sự kiện trong video

Xem diễn biến trước và sau, ghi: video nguồn, xe nào, loại sự kiện, thời điểm theo giây trong video, vị trí/quỹ đạo và lý do. Với vượt đèn đỏ phải thấy đèn đúng hướng và vạch dừng. Với ngược chiều phải biết hướng được phép của vùng đường. Không rõ thì ghi `uncertain`, không đoán để khớp kết quả phần mềm.

## Xuất và huấn luyện

Sau khi tôi rà soát lô nhãn: tạo dataset version, chọn định dạng YOLO tương thích YOLOv8 và tải ZIP. Gửi file ZIP thay vì gửi mã download có khóa API. Lần đầu giữ ảnh gốc, chưa augmentation validation/test. Tôi đối chiếu tên lớp, ảnh/nhãn và nguồn trước khi cho chạy notebook trên T4.

Nguồn công cụ: [Roboflow Annotate](https://docs.roboflow.com/datasets/annotate/annotate), [Export dataset](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data).

## Nguồn Việt Nam đang được kiểm tra

- [VnTraffic trong Vehicle Tracking Dataset](https://zenodo.org/records/18195750): tác giả mô tả video giao thông Việt Nam lấy từ kênh chính thức của Đài Hà Nội, có xe máy và ô tô. Đã kiểm tra video gốc và metadata CC BY 4.0; đã trích lô ảnh thử. Nguồn có nhãn theo dõi của tác giả, được giữ riêng để đối chiếu, không tính là nhãn sinh viên tự tạo.
- [UIT-VinaDeveS22](https://uit-together.github.io/datasets/): dữ liệu từ camera giao thông Việt Nam, nhiều bối cảnh; tiếp tục kiểm tra video gốc và điều kiện truy cập.
- [UIT-ADrone](https://uit-together.github.io/datasets/UIT-ADrone/): có video Việt Nam nhưng góc drone có thể di chuyển; không mặc định phù hợp phần vi phạm camera cố định.

Nguồn để học phát hiện xe chưa chắc có cảnh vi phạm hoặc đèn nhìn rõ. Phải kiểm tra riêng trước khi dùng đánh giá hai chức năng của đồ án.

## Nhập nhãn và kiểm chứng sự kiện

Đọc [ROBOFLOW_IMPORT.md](history/ROBOFLOW_IMPORT.md) trước khi tạo version ZIP: giữ ảnh gốc, không resize/crop/letterbox/rotation/augmentation khi nhập lần đầu. Script gắn nhãn vào nguồn gốc và bỏ split ngẫu nhiên của Roboflow. Đọc [EVENT_ANNOTATION.md](EVENT_ANNOTATION.md) để dùng trang nhãn sự kiện; nhãn xe không thay nhãn vi phạm.

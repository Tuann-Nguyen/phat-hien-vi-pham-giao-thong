# Từ nhãn Roboflow đến dữ liệu Colab

Sinh viên gán nhãn thật trước; script không tự tạo nhãn từ trọng số pretrained. Giữ `sources.csv` đi cùng ảnh. Lô đầu tiên là một video Hà Nội, chỉ thuộc train; cần nguồn độc lập cho val/test.

## Chuẩn bị version xuất

Sau khi rà soát nhãn, xuất ZIP YOLO cho bài toán detection, đúng hai lớp `car` và `motorcycle`. Lần nhập đầu này yêu cầu **không áp dụng preprocessing hoặc augmentation làm thay đổi hình học**, gồm resize, letterbox, crop, rotate, flip, auto-orient. Giữ ảnh gốc. Nếu đã xuất bản có các phép đó, tạo version mới đúng điều kiện trước khi nhập; không chỉ bật cờ xác nhận cho qua lỗi.

Script đọc nhãn chuẩn hóa rồi gắn lại ảnh gốc theo tên. Nó nhận tên gốc và tên Roboflow dạng `_jpg.rf.<hash>`. Không đoán nhãn theo ảnh nhìn gần giống. Thứ tự ID lớp được đọc từ data.yaml và đổi về `0=car`, `1=motorcycle`. Split ngẫu nhiên trong ZIP được bỏ; split từ nguồn trong manifest được giữ.

## Nếu đã vẽ polygon bám theo hình xe

Không cần xóa nhãn cũ để bắt đầu lại. Kiểm tra định dạng ZIP trước: YOLO detection có 5 số mỗi dòng; YOLO segmentation có ID lớp rồi ít nhất 3 cặp tọa độ điểm. Có thể dùng `--polygon-to-box` để chuyển từng polygon YOLO thành khung chữ nhật nhỏ nhất chứa các đỉnh. Cờ này tường minh, mặc định tắt; script ghi số polygon đã chuyển trong `import-report.json`. Đây là chuyển định dạng nhãn, không sinh thêm xe hoặc tự xác minh nhãn đúng. Sau chuyển cần xem lại khung, đặc biệt polygon đã ôm cả người lái, gộp nhiều xe hoặc bỏ sót phần xe. ZIP COCO/mask/định dạng khác cần kiểm tra riêng, không đổi đuôi tệp thành YOLO.

Tên lớp `motobike` trong ảnh sinh viên gửi ngày 18/11 cần đổi thành `motorcycle` ở Roboflow; công cụ không tự đoán tên lớp lạ. Lớp không dùng có tên dự án không phải lớp phương tiện. Khi xuất, kiểm tra data.yaml chỉ có hai lớp đúng. Nhãn mới ưu tiên khung chữ nhật để tránh công chuyển định dạng không cần thiết.

Nguồn định dạng polygon: [Ultralytics YOLO segmentation](https://docs.ultralytics.com/datasets/segment/).

Ảnh âm tính phải có tệp `.txt` rỗng rõ ràng; thiếu nhãn không tự hiểu là ảnh không có xe. ZIP thừa/thiếu nhãn, ảnh augmentation trùng tên nguồn, lớp lạ, khung bao vượt ảnh, hash nguồn đổi, hoặc cùng nguồn video giữa nhiều tập đều bị từ chối.

```powershell
.venv\Scripts\python.exe scripts/import_roboflow.py --batch data/annotation/vn-batch01 --export data/roboflow/manual-v1.zip --output data/datasets/manual-v1 --confirm-untransformed
```

Đường dẫn ZIP là ví dụ: chỉ chạy sau khi đã tải ZIP có nhãn về. Chưa có ZIP nhãn thì không có dữ liệu huấn luyện do sinh viên tạo. Để gộp nhiều nguồn, lặp cặp `--batch ... --export ...` trong cùng lệnh và dùng thư mục output mới. Mỗi batch giữ source ID, source hash và split đã khóa; không đổi ID để lách kiểm tra rò rỉ.

## Kiểm tra và đưa lên Drive

```powershell
.venv\Scripts\python.exe scripts/validate_dataset.py data/datasets/manual-v1/sources.csv --data data/datasets/manual-v1/data.yaml
```

Lô đầu chỉ có train nên kiểm tra sẽ báo val/test trống, đúng với tình trạng dữ liệu. Không lấy vài ảnh cùng video chuyển sang val/test để làm lệnh đạt. Rà soát nhãn trực quan là bước riêng, script không chứng minh nhãn đúng.

Khi đủ nguồn độc lập, tải **toàn bộ** dataset đã ráp lên `MyDrive/traffic-thesis/dataset`, và **toàn bộ** thư mục scripts lên `MyDrive/traffic-thesis/scripts`. `train_colab.py` dùng thêm validate_training_labels.py và import_roboflow.py, không chỉ validate_dataset.py. Notebook ở notebooks/train_colab.ipynb sẽ kiểm tra manifest, nhãn và huấn luyện hai mô hình cùng split trên GPU được Colab cấp. Kết quả được lưu Drive, chưa có số đo cho tới khi thực sự chạy.

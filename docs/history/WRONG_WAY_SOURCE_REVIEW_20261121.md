# Hai video mẫu từ nghiên cứu phát hiện xe đi ngược chiều

Ngày 21/11/2026. Đã tải hai MP4 từ thư mục `test_videos` do tác giả công bố. Lưu tệp gốc và [danh mục SHA-256](../../data/raw/usmankhujaev-wrong-way-review/sources.csv) tại máy. Cả hai cho thấy cùng góc camera ban ngày, cọc tiêu và một nhánh đường ở phía trên ảnh. Giữ chung một nhóm nguồn trong khi chưa xác minh hai phiên quay. Quyền media chưa xác nhận. [Kho của tác giả](https://github.com/Usmankhujaev/Wrong-direction-drivers-detection) · [Thư mục video](https://drive.google.com/drive/folders/1WoP9Xcco_2v1zmcqh6fBnuWMZu3bdm9T).

| Tệp | Khung giải mã/khai báo | Thời lượng danh nghĩa | Quyết định |
|---|---:|---:|---|
| [car.mp4](../../output/archive/Wrong_Way_Source_Review_20261121/001.jpg) | 5.123/5.123 | 213,459 s | Cảnh đủ rõ để khảo sát vùng xe chạy. Ảnh mẫu cho thấy đường nhánh và cọc tiêu. Chưa xác định quy định theo làn hoặc tình huống đi ngược chiều trong tệp. |
| [car_person.mp4](../../output/archive/Wrong_Way_Source_Review_20261121/002.jpg) | 5.874/5.874 | 202,769 s | Có người mặc áo phản quang và xe rẽ vào nhánh. Cần đối chiếu điều kiện tổ chức giao thông. Timestamp decoder có 2 lần lặp, 8 lần lùi và 5.617 khung lệch quá ngưỡng kiểm tra, nên chưa dùng giờ danh nghĩa để gán sự kiện. |

Hai tệp có tổng thời lượng danh nghĩa 416,228 giây. Đã giải mã đủ 10.997 frame và xem sáu ảnh lấy theo tiến trình giải mã của mỗi tệp. Cần đối chiếu toàn bộ diễn biến, quyền sử dụng và hướng hợp lệ trước khi chọn đoạn cho tập kiểm thử. Sáu ảnh mẫu mỗi tệp cũng chưa đủ để xác nhận cảnh bình thường. [Báo cáo kỹ thuật](../../output/archive/Wrong_Way_Source_Review_20261121/technical-report.json).

Nghiên cứu của tác giả mô tả cả lượt chạy thực tế và thử nghiệm đi ngược chiều có chủ đích hoặc lật hình. Chưa có ánh xạ hai tên tệp tới từng thí nghiệm hoặc nhãn theo frame của tác giả. Xếp hai tệp ở mức khảo sát, chưa đưa vào GT, tập test hay tổng 10 phút nghiệm thu của H02. Không thấy đủ vạch dừng và đèn điều khiển trong các mẫu đã xem để xét vượt đỏ. [Phương pháp và dữ liệu của tác giả, mục 4](https://www.mdpi.com/2076-3417/10/7/2453#sec4-applsci-10-02453).

Lệnh kiểm tra từ thư mục dự án với đầu ra mới:

```powershell
.venv/Scripts/python.exe scripts/screen_videos.py --inventory data/raw/usmankhujaev-wrong-way-review/sources.csv --output output/archive/Wrong_Way_Source_Review_20261121
```

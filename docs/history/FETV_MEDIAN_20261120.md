# Rà soát hướng xe ở đầu dải phân cách FETV 006 — 20/11/2026

**Quyết định cho PI 1.2/1.3:** dùng `006_035` làm ví dụ thiết kế vùng cho Chương 2. Không đặt một hướng hợp lệ cho toàn giao lộ. Hai phía của đầu dải phân cách có xe đi ngược vector ảnh của nhau; chỉ riêng dấu của vector không xác định được vi phạm.

Đã mở các sheet 6 mẫu của `006_000/008/016/024/032/035` (cùng `FETV-source-006`), rồi lấy mẫu dày hai đoạn dưới đây. Chỉ số frame tính từ 0, giây là `frame / fps` của **tệp cắt**. Script đối chiếu SHA-256 với `output/archive/Video_Audit_All_20261118/review.csv` trước khi lấy ảnh tuần tự. URL nguồn: https://github.com/MoyoG/FETV ; quyền media chưa xác minh. Các clip cùng nhóm không được tách thành các nguồn test độc lập.

| Clip | Quan sát có thể kiểm tra lại | Quyết định |
|---|---|---|
| `006_000`, frame 95 → 101 → 107 (6,32 → 6,72 → 7,12 s) | Ô tô tối màu vào hình **bên phải đảo theo ảnh**, vượt qua vạch người đi bộ rồi đi xa camera. | Ví dụ hướng chuyển động phía phải. Vạch người đi bộ không tự xác lập vạch dừng hoặc pha đèn. |
| `006_035`, frame 77 → 83 → 89 → 95 (5,13 → 6,33 s) | Ô tô sáng màu ở **bên trái đảo** lớn dần và tiến về camera tới vạch người đi bộ. Đồng thời bên phải có xe đi xa camera. Đảo và vạch sơn cho phép phân biệt hai phía ở vùng gần; giữa giao lộ không còn đường phân cách tương tự. | Cửa sổ kiểm tra báo nhầm nếu áp cùng một vector cho hai phía. Chưa có bằng chứng một trong hai xe đi sai chiều. |

Minh chứng: [006_000](../../output/archive/FETV_Median_20261120/006_000.jpg) và [006_035](../../output/archive/FETV_Median_20261120/006_035.jpg). Lệnh tạo: `.venv/Scripts/python.exe -B work/review_fetv_median.py` (cần thư mục đích chưa tồn tại). Lấy mẫu cách 6 frame và thêm frame cuối cửa sổ, không phải xem hết mọi khung. Không xuất nhãn `normal` từ các ảnh mẫu này; **số GT đã xác minh tăng thêm: 0**.

**Ưu tiên lượt tiếp:** chuyển sang một nhóm FETV ban ngày khác có ký hiệu chiều lưu thông đọc được, thay vì đếm thêm các clip cùng góc 006. Khi có xe nghi sai chiều, cần ghi frame vào/ra cùng một vùng làn, căn cứ hướng hợp lệ và đối chiếu khả năng rẽ/quay đầu trước khi chốt loại, mã xe và thời điểm.

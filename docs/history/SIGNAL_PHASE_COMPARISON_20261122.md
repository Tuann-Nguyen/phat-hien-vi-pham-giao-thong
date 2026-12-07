# Đối chiếu màu đèn trên video thật ngày 22/11/2026

## Bổ sung bản ghi Jackson ngày 24/11/2026

Đã tải `video1.mp4` của Tiago Silva từ Zenodo, 69.414.870 byte, khớp MD5 công bố. Giải mã đủ 1.861 khung, 30 FPS, 62,033 giây. Đồng hồ trên ảnh bắt đầu 20/03/2024 12:33:45 PM, cảnh ban ngày cùng góc Jackson Town Square. Giữ cùng nhóm camera Jackson với các clip đã rà soát. Đã xem ảnh lấy mỗi ba giây trong toàn đoạn và phóng đầu đèn bên phải tại 15 mốc chọn lọc. [Kiểm tra tệp](../../output/archive/Zenodo_video1_20261124/audit.json) · [Ảnh 0–33 giây](../../output/archive/Zenodo_video1_20261124/sheet-00.jpg) · [Ảnh 36–60 giây](../../output/archive/Zenodo_video1_20261124/sheet-01.jpg).

Giữ nguyên ROI pixel (1234,274)–(1258,327) từ lượt Jackson trước và các ngưỡng HSV. Ghi màu bằng mắt trên ảnh gốc trước khi gọi bộ đọc. Trong 4 mốc đỏ, H02 trả đỏ cả 4. Trong 3 mốc vàng ở giây 18, 19, 20, H02 trả chưa xác định cả 3. Trong 8 mốc xanh, trả xanh 7 và chưa xác định 1. Các mẫu được chọn để kiểm tra pha, chưa đại diện mọi khung của toàn đoạn. Kết quả cho thấy cùng một cấu hình vẫn có thể bỏ sót màu khi ánh sáng thay đổi. [Ảnh đèn đã xem](../../work/jackson-march-lamps.png) · [Từng mốc](../../output/archive/Zenodo_video1_20261124/signal-colors.csv) · [Thống kê](../../output/archive/Zenodo_video1_20261124/signal-summary.json) · [Mã chạy](../../work/check_jackson_march.py).

Chưa gán sự kiện vượt đỏ hoặc đoạn âm tính từ lượt xem cách quãng. Để chấm sự kiện cần liên hệ đèn với đúng làn và kiểm tra xe cắt vạch theo thời gian. [Video cục bộ](../../data/raw/zenodo-14041920-followup/video1.mp4) · [Nguồn tác giả](https://zenodo.org/records/14041920).

Để giải thích vì sao bộ đọc có thể bỏ sót pha đỏ như ở TE03, nhóm chọn các video có cùng đầu đèn vật lý chuyển qua nhiều màu. Màu tham chiếu được ghi bằng mắt từ khung gốc trước khi chạy bộ đọc của H02. Mỗi hàng trong CSV tương ứng một thời điểm và một vùng ảnh cố định theo tệp. Khi phát lại, công cụ cắt đúng hộp pixel đã xem và gọi hàm của ứng dụng trên toàn vùng cắt. Ngưỡng HSV giữ nguyên.

| Nguồn | Màu quan sát | Số mốc | H02 trả đỏ | Trả vàng | Trả xanh | Chưa xác định |
|---|---|---:|---:|---:|---:|---:|
| Quang Trung | Đỏ | 30 | 30 | 0 | 0 | 0 |
| Quang Trung | Vàng | 3 | 0 | 0 | 0 | 3 |
| Quang Trung | Xanh | 14 | 0 | 0 | 14 | 0 |
| Quang Trung | Ngoài cảnh đèn | 8 | 0 | 1 | 0 | 7 |
| Jackson | Đỏ | 8 | 8 | 0 | 0 | 0 |
| Jackson | Vàng | 8 | 2 | 3 | 0 | 3 |
| Jackson | Xanh | 8 | 0 | 0 | 7 | 1 |

Ở bản ghi Jackson tháng 9, bóng giữa sáng vàng tại giây 88,0 và 89,5 nhưng H02 trả đỏ. Bóng trên sáng đỏ ở mốc 90,0. Hai lần nhầm màu trong cùng pha là rủi ro cho luật vượt đèn đỏ nếu đồng thời có xe cắt vạch đúng hướng. Phép thử chỉ đưa ảnh vùng đèn vào bộ đọc. [Ảnh pha đèn](../../output/archive/Signal_Phases_Jackson_20261122/transition-1.png) · [Kết quả 24 mốc](../../output/archive/Signal_Comparison_20261122/jackson.csv).

Tại Quang Trung, cả ba khung vàng 390, 420 và 450 có 0 pixel đạt đồng thời điều kiện sắc vàng, độ sáng và độ bão hòa hiện hành, dù bóng giữa hiện sáng trên ảnh. Ở giây 52,0, cảnh đã đổi nhưng màu nền trong hộp vẫn cho kết quả vàng. Bản ghi quay màn hình cần xác định khoảng cảnh hợp lệ cho cấu hình camera. [Ảnh 55 mốc](../../output/archive/Signal_Phases_QT_20261122/overview.png) · [Kết quả](../../output/archive/Signal_Comparison_20261122/qt.csv).

Ở 33 mốc rà riêng quanh chuyển pha Quang Trung, tám mẫu vàng trả chưa xác định. Một trong hai mẫu mắt người chưa phân biệt chắc chắn lại trả đỏ. Các mốc này có phần trùng với bảng chính, nên lưu riêng. [Ảnh chuyển pha](../../output/archive/Signal_Phases_QT_20261122/transitions.png) · [Bảng riêng](../../output/archive/Signal_Comparison_20261122/qt-transitions.csv).

Các khung trong một pha tương quan mạnh. Hai tệp Jackson cùng nhóm cảnh. Số đếm phục vụ chẩn đoán; quan hệ đèn–làn, quỹ đạo và thời điểm cắt vạch cần kiểm tra riêng để đánh giá sự kiện. Đề xuất cho thí nghiệm kế tiếp là so sánh bộ đọc hiện tại với phương án kiểm tra cả vị trí bóng sáng cho từng đầu đèn cố định, trên phiên quay dành riêng. Mốc chính cần theo dõi là vàng bị trả thành đỏ và đỏ bị trả thành chưa xác định. [Công cụ tái lập](../../work/compare_signal_samples.py) · [Ca TE03](../H02_EVENT_ACCEPTANCE_STATUS.md#đối-chiếu-bộ-đọc-đèn-với-te03-ngày-22112026).

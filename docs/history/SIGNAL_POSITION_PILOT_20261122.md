# Đọc tín hiệu theo vị trí bóng sáng

## Chuyển cấu hình sang đoạn quay khác ở Friant

Đã thử hai cấu hình cố định trên ba clip, kiểm tra hash nguồn và đọc đủ lần lượt 251, 536 và 266 khung cho video3, video4 và video6. Lấy một mốc mỗi giây từ đầu từng tệp. Cấu hình tháng 11 giữ nguyên tọa độ của video6. Cấu hình tháng 10 lấy hộp đèn nháp và tâm ba bóng trên khung 30 của video3. Video4 dùng để đối chiếu chuyển cấu hình; đồng hồ chèn trên video3 và video4 cho thấy cùng ngày 15/10/2022 nhưng khác thời điểm (13:23 so với 15:31). Các clip vẫn thuộc nhóm cảnh/tổng hợp đã khảo sát. Quyền sử dụng bản ghi gốc chưa xác minh. [Góc nhìn video3](../../output/archive/Friant_transfer_20261122/video3-view.jpg) · [Góc nhìn video4](../../output/archive/Friant_transfer_20261122/video4-view.jpg) · [Góc nhìn video6](../../output/archive/Friant_transfer_20261122/video6-view.jpg). Ô vàng trong các ảnh là vị trí cố định của cấu hình video6.

Đầu đèn tròn giữa có bóng trên sáng đỏ ở cả 18 mốc của video4. Cấu hình video6 lại đặt hộp lên nền cây và bầu trời; nó vẫn trả đỏ 13/18 mốc. Vì vậy một lần khớp tên màu có thể che lỗi chọn sai vị trí. Cấu hình video3 gần đúng đầu đèn hơn, cho 13 đỏ và 5 chưa xác định. [Ảnh nguồn của 18 mốc](../../output/archive/Friant_transfer_20261122/video4-strip.png).

Đã thử đối chiếu ảnh xám của đầu đèn với ảnh mẫu ở khung 30 bằng tương quan chuẩn hóa, ngưỡng khảo sát 0,75. Khi khóa vị trí, cả hai cấu hình trả chưa xác định ở đủ 18 mốc video4. Khi cho tìm độ dịch tối đa 8 pixel theo mỗi trục, cấu hình video3 tìm thấy dịch chuyển khoảng 3 pixel lên trên nhưng điểm khớp chỉ đạt 0,62–0,64. Cấu hình video6 đạt 0,24–0,26. Kiểm tra chặn được tín hiệu giả của nền nhưng cũng từ chối các mẫu có đèn thật. Kết quả cùng clip hiệu chỉnh (9/9 mốc đỏ ở mỗi clip video3 và video6) chỉ là kiểm tra thực thi, có bao gồm khung đặt mẫu.

Giữ thử nghiệm ngoài ứng dụng. Khi chuẩn bị demo, cần xem khung đầu để xác nhận tâm đúng bóng, dừng suy luận màu nếu cảnh thay đổi và hiệu chỉnh lại khi cần. Chưa điều chỉnh ngưỡng dựa theo video4. Còn thiếu phiên nguồn độc lập có chuyển qua nhiều màu để chọn và xác nhận điều kiện tái sử dụng cấu hình. [Số đo, độ dịch và kết quả từng khung](../../output/archive/Friant_transfer_20261122/predictions.csv) · [Mã tái lập](../../work/check_friant_transfer.py).

## Thử nghiệm trên các cảnh đã đặt tâm

Thử nghiệm nội bộ cho Chương 3, dùng các ROI đã rà bằng mắt trên 55 mốc Quang Trung, 24 mốc Jackson và 9 mốc cách nhau một giây của đầu đèn tròn giữa trong video Friant `video6.mp4`. Ở chín mốc Friant, bóng trên sáng đỏ; HSV trả vàng 6 lần và chưa xác định 3 lần. Video này cùng nhóm nguồn với bản tổng hợp TE04. Các mốc nêu trong tài liệu tính bằng khung và giây của tệp. [Ảnh Friant](../../output/archive/Signal_Position_Pilot_20261122/friant-round-head.png) · [Thử nghiệm HSV trước đó](SIGNAL_PHASE_COMPARISON_20261122.md).

**Thử nghiệm 1.** Nếu HSV trả đỏ thì yêu cầu hơn một nửa pixel thỏa ngưỡng đỏ phải nằm ở một phần ba phía trên hộp đèn. Giữ nguyên các đầu ra HSV còn lại. Đối chiếu đủ 88 mốc. Hai lần nhầm vàng thành đỏ ở Jackson chuyển thành chưa xác định, nhưng năm mốc đỏ đúng cũng chuyển thành chưa xác định. Trong tệp Jackson tháng 9, cả bốn mốc đỏ đã chọn đều bị chặn. Cách chia đều hộp không thích hợp làm mặc định. [Bảng 88 mốc](../../output/archive/Signal_Position_Pilot_20261122/comparison.csv).

**Thử nghiệm 2.** Đánh dấu thủ công tâm ba bóng trên từng góc nhìn. Trong vòng tròn bán kính 3 pixel quanh mỗi tâm, tính trung bình thành phần sáng nhất của mỗi pixel (V trên thang 0–255). Lấy màu theo vị trí tâm sáng nhất nếu điểm đạt 60 và cao hơn tâm đứng thứ hai ít nhất 28, còn lại trả chưa xác định. Đây là phép thử trên đầu đèn cố định ba bóng xếp dọc. Dùng 10 khung để đặt tâm, gồm khung đầu tiên của từng màu có mặt trong mỗi tệp. Loại toàn bộ 10 khung này khỏi bảng so sánh bên dưới.

| Nhãn quan sát | Số mốc còn lại | HSV khớp nhãn | Theo tâm bóng khớp nhãn |
|---|---:|---:|---:|
| Đỏ | 43 | 35 | 43 |
| Vàng | 8 | 3 | 8 |
| Xanh | 19 | 18 | 19 |
| Ngoài cảnh đèn | 8 | 7 | 8 |

Các mốc vẫn thuộc chính những cảnh đã dùng để đặt tâm và nhiều mẫu là các khung lân cận cùng pha. Kết quả mô tả khả năng phân biệt màu trong những cảnh đã hiệu chỉnh. Để kiểm tra riêng lúc chuyển pha, đã loại các khung trùng bảng chính khỏi chuỗi rà dày Quang Trung. Trong 27 mốc còn lại, phương án tâm bóng khớp 25 mốc có màu xác định; hai mốc người xem ghi chưa xác định cho kết quả một chưa xác định và một đỏ. Điều này vẫn có thể ảnh hưởng thời điểm bắt đầu pha đỏ. [Kết quả và điểm ba bóng](../../output/archive/Signal_Position_Pilot_20261122/calibrated-centers.csv) · [Các khung chuyển pha bổ sung](../../output/archive/Signal_Position_Pilot_20261122/qt-extra-transitions.csv).

**Quyết định:** giữ phương án tâm bóng ở mức thử nghiệm. Trước khi dùng làm đầu vào luật vượt đèn đỏ, cần khóa cấu hình và kiểm tra trên phiên khác, gồm bóng bị che, thay đổi khung nhìn và thời điểm chuyển pha. Vẫn cần xác minh đầu đèn điều khiển đúng làn. Tái lập hai phép thử bằng [script chia ba phần](../../work/compare_signal_position.py) rồi [script hiệu chỉnh tâm](../../work/compare_calibrated_lamps.py).

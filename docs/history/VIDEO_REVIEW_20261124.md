# Video xem lại ngày 24/11/2026

| Mục đích | Mở video trên máy | Mốc cần xem |
|---|---|---|
| Khảo sát ô tô nghi đi ngược chiều ở Monon và Elm | [MP4 Monon](../../output/OTA_Monon_review/Monon_Elm_wrong_way_review.mp4) | Nhãn tác giả bắt đầu ở khoảng giây 1,905 của cửa sổ nguồn và kéo dài 19,435 giây. Trong cảnh có hơn một xe. |
| Khảo sát ô tô nghi vượt đèn đỏ trên Friant Road | [MP4 giao lộ Friant](../../data/raw/zenodo-14041920/video3.mp4) | Xem từ đầu đến giây 3. Xe bạc tiến vào giao lộ khi có xe cắt ngang. |
| Kiểm tra vận hành dài | [Bản trích Idiap 10 phút](../../output/Idiap_source_20261123/first-600s-5fps.avi) | Từ 02:52 đến 03:32 có xe dừng quá vạch theo nhãn tác giả. |

**Monon.** Bản MP4 được tạo từ 233 ảnh gốc liên tiếp ở 320 × 180, phát ở tốc độ danh nghĩa 10 khung/giây, đã giải mã lại đủ 233 khung. Khi đo thời gian dùng bảng mili giây UTC gốc; khoảng giữa hai ảnh thực tế là 96–105 ms. Nguồn H. Lichtenberg / Starwit Technologies GmbH (2025), City of Carmel, phát hành theo CC BY-NC-SA 4.0. Bản trích giữ cùng giấy phép. [Nguồn OTA](https://huggingface.co/datasets/ssweetigrid/overhead-traffic-anomalies) · [Bảng thời gian gốc](../../output/OTA_Monon_review/window.json) · [Mã tạo clip](../../work/export_monon_review_video.py).

**Friant.** Hồ sơ Fresno County Civil Grand Jury xác nhận camera Friant Roulette đặt ở phía đông đường Friant và nhìn về bắc. Hình 12 phân biệt đèn mũi tên rẽ trái với các đèn tròn cho luồng đi thẳng. Hồ sơ cũng mô tả các thay đổi công trình năm 2026, trong khi khung hình clip mang ngày 15/10/2022. Vì vậy thông tin này xác nhận hướng nhìn và giúp nhận biết loại đèn; vị trí từng đầu đèn tại ngày quay vẫn phải được đối chiếu trên chính đoạn phim. [Hồ sơ hiện trường, trang 2 và hình 12](https://www.fresno.courts.ca.gov/system/files/general/intersection-friant-and-shepherd-accident-waiting-happen-again.pdf).

Đối chiếu thủ công trên bản 1280 × 720: ở khung 52–54, đáy hộp của xe bạc nằm gần vạch trắng đầu giao lộ; đến khung 57, đáy xe đã sang phía xa. Hai cặp khung 52/53 và 55/56 gần như trùng về tư thế xe, nên ghi khoảng 1,73–1,90 giây. Khoảng này dùng để rà soát trước/sau và so với kết quả đọc đèn. Clip đã dùng khi phân tích cấu hình, có lớp giao diện phát và chưa đủ căn cứ đưa vào tập test độc lập. Bản lưu của Tiago Silva ghi CC BY 4.0; lớp video của bên thứ ba cần kiểm tra trước khi phân phối lại. [Chuỗi ảnh chi tiết](../../work/friant-fine.jpg) · [Bản lưu Zenodo](https://zenodo.org/records/14041920).

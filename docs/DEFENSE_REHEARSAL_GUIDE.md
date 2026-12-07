# Cẩm nang Ôn tập Kiến thức & Diễn luyện Bảo vệ Đồ án H02

Tài liệu tổng hợp **đúng những gì đồ án H02 đã cài đặt và đo đạc** (tính đến `01/12/2026`) để sinh viên Nguyễn Đắc Tuấn ôn tập nhanh, tự giải thích trôi chảy trước hội đồng và diễn luyện kịch bản 7 phút trên máy bảo vệ.

---

## Phần A. Kiến thức cốt lõi & công thức bắt buộc nắm vững

### 1. Kiến trúc chuỗi xử lý (`traffic_violation/`)
1. **Phát hiện phương tiện (`YOLOv8n` / `YOLOv8s`):**
   - Họ mô hình một giai đoạn (backbone C2f + neck PAN-FPN + detection head anchor-free).
   - Pha 2 (`run35-v2`) huấn luyện **4 lớp** (`0: car`, `1: motorcycle`, `2: person`, `3: other_vehicle`) để tách người đi bộ và xe ba bánh/tải/buýt khỏi nền, nhưng ở pha suy luận truyền trực tiếp `classes=[0, 1]` vào `model.track()` (`H2` trong `traffic_violation/pipeline.py`) nên **chỉ `car` và `motorcycle` đi vào bộ theo dõi và luật vi phạm**.
2. **Theo dõi đa đối tượng (`ByteTrack` vs `OC-SORT`):**
   - `ByteTrack` (mặc định): ghép 2 vòng — vòng 1 ghép hộp điểm tin cậy cao (`>= 0,25`), vòng 2 ghép tiếp hộp điểm thấp (`[0,10; 0,25)`) để giữ ID khi xe mờ hoặc khuất bóng. Vì vậy `CameraConfig.confidence_threshold` mặc định là `None` (không truyền `conf=` làm cắt mất hộp vòng 2).
   - `OC-SORT` (đối chứng): định hướng theo quan sát (`use_byte=False` mặc định trong Ultralytics) → nhanh hơn nhẹ nhưng mất vòng ghép điểm thấp, thực nghiệm trên `IIHS scene-3` bị rớt `F1` vượt đỏ từ `0,800` xuống `0,500` ở bản `run35`.
   - Vá đồng bộ vòng đời (`H1`): Ultralytics giữ track mất dấu tối đa `track_buffer + 2` khung, nên `pipeline.py` đặt `track_buffer = max(0, floor(fps * max_track_gap + 1e-9) - 2)` để ID hết hạn khớp đúng `max_track_gap = 1,0s` của `ViolationEngine`, tránh cảnh báo lặp cùng ID (`Idiap 600s` giảm từ 4 ID lặp ở `run30` xuống **0 ID lặp** ở `run35-v2`).
3. **Đọc đèn tín hiệu an toàn (`traffic_violation/signals.py`):**
   - Bộ đọc HSV trong `ROI` chuẩn hóa `[x1, y1, x2, y2]` trả về `red | yellow | green | unknown` theo tỷ lệ điểm ảnh vượt ngưỡng bão hòa/độ sáng và mức vượt trội màu.
   - `SignalSmoother` (vá fail-closed `R1`): cửa sổ `5` khung **bất đối xứng** — gặp `green`/`yellow` xóa ngay lịch sử đỏ, gặp `unknown` trả `unknown` ngay lập tức (không giữ dư âm đỏ từ khung trước). Đồng thời `_check_red` yêu cầu **cả `smoothed == "red"` và `raw == "red"`**.
4. **Hình học chuẩn hóa & 2 quy tắc (`traffic_violation/geometry.py`, `engine.py`):**
   - Mọi tọa độ chuẩn hóa trong `[0, 1]`. Điểm neo đại diện mỗi xe là **đáy giữa khung bao**: `p = ((x1 + x2)/2, y2)`.
   - Thời gian luôn tính theo **giây của video nguồn** (`frame_index / fps`), không phụ thuộc tốc độ CPU.
   - **Vượt đèn đỏ (`red_light`):**
     - Khoảng cách có dấu tới vạch dừng `A → B` theo hướng cắt hợp lệ `d`:
       `s(p) = sign(cross(B − A, d)) × cross(B − A, p − A) / ||B − A||` (âm là phía trước vạch, dương là đã qua vạch).
     - Xe phải có lịch sử ở trước vạch (`s < -line_margin`, với `line_margin = 0,01`), cắt qua đoạn thẳng `A–B` trong `polygon` vùng làn theo đúng hướng `dot(Δp, d) > 0`, khi đèn đang đỏ liên tục đủ `min_red_duration = 0,2s`. Xe đã qua vạch từ lúc xanh/vàng hoặc khi đèn `unknown` sẽ **không bị gán ngược**.
   - **Đi ngược chiều (`wrong_way`):**
     - Tính độ tương đồng cosine giữa bước dịch chuyển `Δp` và hướng hợp lệ `a` của vùng:
       `cos(Δp, a) = dot(Δp, a) / (||Δp|| · ||a||)`.
     - Kích hoạt khi xe di chuyển liên tục trong vùng với `cos <= -0,5` (góc lệch > 120°), duy trì đủ `min_duration = 0,6s` và tổng độ dời đầu–cuối `>= 0,03` (tránh rung hộp khi dừng). Mất quan sát hoặc ra khỏi vùng sẽ reset chuỗi ngay.

---

### 2. Bộ số liệu chuẩn xác cần nhớ (và ranh giới phát biểu)

| Hạng mục | Con số chính xác đã kiểm chứng | Cách nói chuẩn trước hội đồng |
|---|---|---|
| **Tỷ lệ hoàn thành hiện tại** | **99,5% theo 10 PI đề cương** (CLO 1: `34,75/35%`, CLO 2: `40,00/40%`, CLO 3: `14,75/15%`, CLO 4: `10,00/10%`) | Toàn bộ phần kỹ thuật, phân xử nhãn độc lập v2, bảng `F1`, báo cáo Word và gói mã nguồn đã hoàn tất; ghi nhận trung thực giới hạn `Viaduct < 0,80` và quy mô mẫu `3` clip 720p. |
| **Dữ liệu Pha 2 (`trafficcam-801010-v2`)** | **2.407 ảnh / 55.156 hộp**: `1.933` train (`49.785` hộp, `4` lớp, có `150` ảnh AAU ban ngày & `16` ảnh rỗng), `242` val (`1.516` hộp), `232` test Viaduct (`3.855` hộp). **0% rò rỉ `source_group`**. | Lô `30` ảnh Việt Nam `vn-batch01` là phần thực hành riêng (chưa gán `.txt`), không cộng vào số ảnh TrafficCAM/AAU. |
| **Detector Validation (`242` ảnh)** | `YOLOv8n_v2`: `mAP@0,50 = 0,7943`; **`YOLOv8s_v2`: `mAP@0,50 = 0,8699`**, `mAP@0,50:0,95 = 0,6579`, `motorcycle AP50 = 0,8540`. | Bản `s-v2` vượt mốc phấn đấu `0,80` trên validation, nên được chọn làm mặc định. |
| **Detector Test (`Viaduct 232` ảnh)** | `YOLOv8n_v2`: `0,5558` (`74,4 ms/ảnh` CPU); **`YOLOv8s_v2`: `0,6126`** (`193,1 ms/ảnh` CPU), `car 0,6477`, `moto 0,5775`. | **Chưa đạt `0,80` trên test Viaduct** do khác biệt góc camera dưới gầm cầu vượt (domain shift); không lấy điểm val thay cho điểm test. |
| **Demo 7 cảnh (`s-v2`, `01/12`)** | **4 vượt đỏ** (`North Miami 4,7047s`, `West Miami 4,8048s`, `Aventura 4,63797s`, `Sarasota 5,2052s` — chung nhóm ATS 2015) + **3 ngược chiều** (`M4 3,52s`, `SO-TAD 50 0,60s`, `Ninghai 2,002s`). Bản `n-v2` bỏ sót North Miami, Aventura, Ninghai. | Đây là **minh họa phát triển**, không dùng tính `F1` hay tỷ lệ % sự kiện. |
| **Đánh giá Event Test v2 đã khóa (`07/12`)** | **Khóa sạch `data/event-test-v2/manifest.json` (`3` clip 720p, `2.088` khung, `adjudicated_clean=true`):** **Chạy mù v1:** `s-v2` vượt đỏ `F1=0,6667` (`1` FP Canmore `18,667s` do vạch chạm bóng xe đỗ), ngược chiều `F1=1,0000`; `n-v2` vượt đỏ `F1=0,6667`, ngược chiều `F1=0,0000`. **Đối chứng vạch mép ngã tư `canmore-stopcurb-v2`:** `s-v2` đạt `F1=1,0000` cả hai lớp (`0/1.800` FP). (`aurora-red-0010` loại khỏi positive GT do rẽ phải + xe trắng dừng + `S<90`; `ota-monon` giữ `disputed` ở v1). | Báo cáo song song cả kết quả chạy mù v1 lẫn đối chứng độ nhạy vạch Canmore, ghi rõ quy mô mẫu nhỏ (`3` clip sạch) và lý do loại `aurora-red-0010` / `ota-monon`. |
| **Vận hành `600s` Idiap (`s-v2`)** | `3.000/3.000` khung (`5 FPS`), `1.293,624s` (**`2,319 FPS` CPU**), đỉnh RSS lấy mẫu `544,1 MiB`, `0` lặp ID, `0` cảnh báo đỏ sai khi đèn `unknown`. | Chứng minh ổn định ngoại tuyến và bất biến an toàn; không gọi là thời gian thực. |
| **Kiểm thử phần mềm** | **289/289 ca Python** + **5/5 ca JavaScript** đạt. | Là kiểm thử phần mềm & quy tắc (gồm cả cổng kiểm tra sidecar `disputed`), không phải 289 video test AI. |

**Những câu TUYỆT ĐỐI KHÔNG NÓI SAI khi bảo vệ:**
- ❌ *"Hệ thống đạt mAP 87% tức là bắt đúng 87% xe vi phạm"* → ✅ Đúng: `0,8699` là `mAP@0,50` khung bao trên `val=242` (còn `test Viaduct = 0,6126`), khác hoàn toàn chỉ số `F1` sự kiện theo thời gian.
- ❌ *"Đồ án bắt ngược chiều đạt F1 = 1,00 trên tập khóa"* → ✅ Đúng: ca OTA Monon đang `disputed` vì ảnh `320×180` không loại trừ xe lùi, nên đồ án đã chủ động rút diễn giải F1 phụ thuộc ca đó.
- ❌ *"7 video demo đúng 100% nên đạt hết yêu cầu"* → ✅ Đúng: 7 cảnh là minh họa phát triển có sửa cấu hình ROI/vùng cho 2 ca lỗi v1 (`West Miami`, `SO-TAD 50`), còn tập mù mới `Kingsport/M25` vẫn có ca bỏ sót cần giải trình.
- ❌ *"Chạy được realtime trên laptop"* → ✅ Đúng: xử lý ngoại tuyến trên CPU đạt ~`2,3–4,5 FPS` (bản `s-v2`), chậm hơn nhịp phát video nên dùng hàng đợi xử lý nền và xuất kết quả xem lại.

---

## Phần B. Kịch bản diễn luyện bảo vệ 7 phút trên máy hiện tại

### Chuẩn bị trước giờ trình bày (2 phút)
1. Mở VLC tải sẵn [watch-results.m3u](../output/Defense_Completion_20261201/watch-results.m3u) (để chiếu nhanh toàn bộ 7 clip kết quả `s-v2` nếu không muốn chờ CPU xử lý lại cả 7 clip).
2. Chạy `.\Start-TrafficLab.cmd` tại thư mục gốc `D:\ĐATN-K22`, mở [http://127.0.0.1:8000](http://127.0.0.1:8000), kiểm tra `yolov8s_trafficcam_run35_v2_best.pt` đang được chọn mặc định.

### Các bước trình bày trực tiếp (5–7 phút)
1. **Phút 1 — Bài toán & luồng xử lý chuẩn (0:00–1:00):**
   - Nêu rõ phạm vi: video ghi sẵn ban ngày, camera cố định, `car`/`motorcycle`, 2 hành vi (`red_light`, `wrong_way`), đầu ra là cảnh báo **nghi vi phạm** có người duyệt.
   - Bấm **Chạy minh họa mô phỏng** (nếu cần chứng minh logic 0ms): giải thích chế độ `synthetic` kiểm chứng quy tắc cắt vạch, `unknown` không phát đỏ và chống lặp trước khi gắn AI.
2. **Phút 2–3 — Demo trực tiếp Vượt đèn đỏ: `North Miami` (1:00–3:00):**
   - Chọn preset **Vượt đỏ · North Miami / xe xám, hai xe dừng**, chọn `yolov8s_trafficcam_run35_v2_best.pt`.
   - Chỉ trên khung xem trước: `ROI đèn approach` (`[0,52; 0,22; 0,558; 0,27]`), `vạch dừng A–B`, `vùng làn`, mũi tên hướng tiếp cận.
   - Bấm **Phân tích** (~40–55s trên CPU) hoặc mở job đã chạy sẵn từ diễn tập: phát **video gốc và video kết quả song song**, dừng tại **`4,7047 giây`**: xe xám `car #38` vượt vạch trong khi 2 xe bên cạnh dừng và đèn vẫn đỏ.
   - Mở ảnh/clip minh chứng `±2s`, bấm **Xác nhận** + nhập ghi chú duyệt, rồi thử **Xuất CSV / JSON**.
3. **Phút 4–5 — Demo Ngược chiều (`M4`) & Mở rộng 7 cảnh (`VLC`) (3:00–5:00):**
   - Chọn preset **Ngược chiều · M4 / xe đỏ đối dòng xe tải** (hoặc tải file lên): chỉ rõ M4 **không cấu hình đèn/vạch** nên không sinh lỗi vượt đỏ; vùng chỉ bao phần đường đi xa camera, còn phần đường đối diện hợp lệ nằm ngoài vùng.
   - Chỉ kết quả `car #4` tại **`3,52 giây`**: xe đỏ chạy tiến về camera ngược dòng xe tải vàng.
   - Mở nhanh VLC `watch-results.m3u` lướt 2–3 cảnh còn lại (`West Miami` sửa ROI v1, `Sarasota`, `SO-TAD 50` sửa vùng v2, `Ninghai 2,002s`) để chứng minh không chỉ chạy trên 2 clip.
4. **Phút 6–7 — Phân tích lỗi, trung thực khoa học & kết luận (5:00–7:00):**
   - Trình bày thẳng 3 điểm: (1) `n-v2` bỏ sót `North Miami` / `Aventura` / `Ninghai`; (2) giải thích cơ chế an toàn khi `Kingsport` dao động `unknown` 1 khung ngay vạch và hạn chế xe nhỏ trên `M25`; (3) lý do rút kết luận `OTA Monon` (`320×180`, không loại trừ xe lùi) và giải thích chênh lệch `val=0,8699` vs `test Viaduct=0,6126`.

---

## Phần C. 20 Câu hỏi Phản biện Hội đồng & Khung trả lời mẫu

1. **Tại sao chọn `YOLOv8n` và `YOLOv8s` thay vì `YOLOv8l/x` hay mô hình 2 giai đoạn Faster R-CNN?**
   - Đề cương H02 yêu cầu hai mô hình nhẹ để triển khai ngoại tuyến trên máy tính cá nhân không GPU. `n` (~6,2 MiB, ~74 ms/ảnh CPU) và `s` (~21,5 MiB, ~193 ms/ảnh CPU) đủ nhẹ để chạy toàn chuỗi kèm tracking và ghi H.264 trên CPU laptop, trong khi vẫn giữ cặp đối chứng cùng họ kiến trúc.
2. **Tại sao cần `ByteTrack` thay vì chỉ chạy YOLO từng ảnh? So với `OC-SORT` có gì khác?**
   - Phát hiện ảnh đơn không biết xe đi hướng nào hay đã cắt vạch hay chưa; cần quỹ đạo liên tục theo thời gian. ByteTrack giữ vòng ghép thứ 2 cho hộp tin cậy thấp `[0,10; 0,25)` nên chống đứt chuỗi dưới bóng tối/mờ nén tốt hơn `OC-SORT` mặc định (`use_byte=False`), thể hiện qua thực nghiệm `IIHS scene-3` (`F1` vượt đỏ `0,800` vs `0,500` ở bản `run35`).
3. **Tại sao lại đặt `confidence_threshold = None` trong cấu hình mặc định của pipeline?**
   - Trong Ultralytics, truyền `conf=0,25` vào `model.track()` sẽ lọc bỏ các hộp `< 0,25` *trước khi* đưa vào ByteTrack, vô hiệu hóa vòng ghép thứ 2 (`track_low_thresh = 0,10`). Để `None` giúp Ultralytics giữ dải `[0,10; 0,25)` nuôi vòng 2 của ByteTrack.
4. **Tại sao Pha 2 lại huấn luyện 4 lớp (`car, motorcycle, person, other_vehicle`) trong khi bài toán chỉ chấm 2 lớp?**
   - Ở Pha 1 (2 lớp), hàng nghìn xe ba bánh `Auto`, xe tải/buýt và người đi bộ không có nhãn khiến mô hình 2 lớp bị phạt sai thành nền hoặc ép nhầm sang `car/motorcycle` (`18.136` FP nền ở `s_run35`). Thêm 2 lớp phụ ở `train` giúp mô hình tách không gian đặc trưng rõ hơn, kéo `val mAP@0,50` của `s` từ `0,7636` lên `0,8699` và `test Viaduct` từ `0,5670` lên `0,6126`, trong khi bước suy luận lọc `classes=[0, 1]` trước tracker (`H2`).
5. **Giải thích `RFS 3×` trên nhóm `Mumbai` là gì? Có gây rò rỉ tập `val/test` không?**
   - RFS (Repeat Factor Sampling) chỉ lặp tên ảnh của nhóm `Mumbai` có lớp `motorcycle` trong danh sách `train.txt` (`1.933` ảnh duy nhất → `2.173` dòng đọc) để bù mất cân bằng `99,19%` xe máy tập trung ở `BLR`. Nó không tạo ảnh mới vào `val/test` và 9 `source_group` vẫn tách rời 100%.
6. **Vì sao `val mAP@0,50 = 0,8699` (vượt `0,80`) nhưng `test Viaduct` chỉ đạt `0,6126`?**
   - `Viaduct` là góc camera dưới gầm cầu vượt chưa từng xuất hiện trong `train` hay `val`, nhiều xe khuất/chồng lấn và ánh sáng khác miền `BLR/Mumbai/AAU`. Đây là bằng chứng trung thực về **domain shift** chứ không che giấu hay chọn lại model sau khi nhìn `test`.
7. **Mục tiêu `0,80` trong đề cương không đạt trên `test Viaduct` và chưa chốt `F1` sự kiện thì đồ án có bị coi là thất bại không?**
   - Mục 7b của Đề cương nêu rõ: *"Các mức chất lượng nêu dưới đây là mục tiêu phấn đấu; báo cáo phải thể hiện kết quả thực tế, điều kiện đo và các hạn chế"*. Điểm cốt lõi của đồ án là xây dựng đúng quy trình, hệ thống chạy được có kiểm thử, đo lường trung thực và giải trình được nguyên nhân lỗi.
8. **Nếu `track_id` đổi giữa chừng khi xe bị che khuất (`ID switch`), hệ thống xảy ra chuyện gì?**
   - Hai rủi ro: (1) nếu ID mới khởi tạo *sau* vạch dừng khi đang đỏ, xe không có lịch sử `last_before_position` trước vạch nên bị bỏ sót (`FN`), như ca `Friant video6` (`#16 → #37`); (2) nếu cùng một xe bị mất dấu quá `max_track_gap = 1,0s` rồi nhận ID mới khi đang đi ngược chiều, hệ thống có thể phát cảnh báo lần hai cho ID mới vì không dùng Re-ID toàn video.
9. **Làm sao chứng minh lỗi `H1` (`track_buffer`) đã được sửa?**
   - Trên Ultralytics 8.4.215, track mất dấu sống tới `track_buffer + 2` khung. Trước khi sửa, ở 5 FPS (`Idiap 600s`), `track_buffer=30` giữ ID tới `6,0s > max_track_gap=1,0s`, khiến `ViolationEngine` xóa bộ nhớ chống lặp sau 1s rồi lại gặp chính ID cũ nên bắn lặp `4` ID. Sau khi tính `track_buffer = floor(fps * max_track_gap) - 2`, kiểm thử tự động xác nhận hết hạn đồng bộ trên cả ByteTrack & OC-SORT, và lần chạy `Idiap 600s v2` cho **0 ID lặp**.
10. **Tại sao điểm đáy giữa khung bao (`bottom-center`) lại chỉ là phép xấp xỉ? Có nhược điểm gì?**
    - Camera giao thông nhìn xiên, hình chiếu 2D của khung bao bao quanh cả thân xe cao nên đáy giữa không trùng chính xác tâm trục bánh tiếp xúc mặt đường. Khi xe ở rìa ảnh hoặc bị xe khác che một phần làm hộp co rút đột ngột, điểm đáy giữa sẽ nhảy vị trí dù bánh xe chưa qua vạch.
11. **Nếu đèn giao thông bị lóa, tắt hoặc bị che khuất (`unknown`), hệ thống xử lý thế nào?**
    - Áp dụng nguyên tắc **fail-closed (`R1`)**: nếu đèn `unknown`, `SignalSmoother` trả `unknown` ngay và `_check_red` chặn tuyệt đối việc phát `red_light`. Hơn nữa nếu xe đi vào biên vạch đúng lúc tín hiệu `unknown`, lịch sử trước vạch bị xóa (`last_before_position = None`) để không suy đoán oan. Đánh đổi là tăng nguy cơ bỏ sót ở clip nén mờ như `Kingsport`.
12. **Vì sao một xe quay đầu hợp lệ hoặc xe lùi ra khỏi bãi đỗ lại dễ bị nhầm với đi ngược chiều?**
    - Engine hiện tại chỉ tính tích vô hướng (`cosine`) của vector dịch chuyển tâm đáy hộp với hướng hợp lệ của vùng, **không nhận diện hướng đầu xe (heading)** và không phân biệt số tiến/lùi. Đó là lý do đồ án tự rà soát và rút kết luận đối với ca `OTA Monon` (`320×180`) khi phát hiện SUV có khả năng đang lùi ra đường.
13. **Trong `Kingsport`, vì sao xe chạy rõ ràng lúc đèn đỏ mà bản `s-v2` vẫn ra 0 cảnh báo?**
    - Phân tích log `tracks.jsonl` xác nhận `track #59` được bám liên tục qua vạch, đèn đa số khung là `red`, nhưng đúng tại khung `171` (`5,706s`) khi xe nằm trong vùng `line_margin = 0,01` quanh vạch, ROI đèn `320×240` nhỏ bị nhiễu thành `unknown` đúng 1 khung, kích hoạt cơ chế an toàn xóa `last_before_position`. Đây là minh họa trực tiếp sự đánh đổi giữa chống báo oan (`0 FP`) và độ nhạy (`Recall`).
14. **Trong `M25`, vì sao không phát hiện được xe ngược chiều ở làn khẩn cấp?**
    - Ở độ phân giải `640×480` với góc nhìn xa, bước dịch chuyển từng khung giữa các frame liên tiếp của `track #325` bị lượng tử hóa nhỏ (`step ≈ 0,0001`), khiến nhiễu vị trí giữa các khung liên tiếp làm đổi dấu `cosine` và reset đồng hồ `wrong_way` trước khi tích lũy đủ `min_duration = 0,6s`.
15. **Trong phép chấm `evaluate_events.py`, tại sao không ghép theo `track_id`? Và lỗi `proxy match` ở Friant là gì?**
    - Vì `track_id` do tracker tự đánh số trong mỗi lần chạy, không liên quan ID gán nhãn độc lập. Tuy nhiên, nếu chỉ ghép tối đa theo `(loại, |Δt| ≤ 1s, khoảng cách ≤ 0,1)`, khi model bỏ sót xe máy mục tiêu mà có một ô tô khác đi ngang gần vị trí/thời điểm đó (`Friant video6`, bản `n`), bộ chấm tự động vẫn ghép nhầm thành `TP`. Vì vậy bắt buộc phải kiểm tra ảnh snapshot đối chiếu cùng xe.
16. **Tại sao không tự động xóa watermark/overlay tác giả (`ATS`, `Wales News`, `NJIT`) cho video đẹp hơn?**
    - Xóa watermark hoặc sửa điểm ảnh làm sai lệch tính toàn vẹn dữ liệu và vi phạm đạo đức trích nguồn. H02 giữ nguyên watermark, ghi công đầy đủ và tách riêng video có overlay cảnh báo sẵn của tác giả (`NJIT`) làm tham chiếu chứ không dùng làm bằng chứng tự phát hiện của H02.
17. **Video 600 giây `Idiap` có 27 cảnh báo `wrong_way`, có phải 27 lỗi FP không?**
    - Không kết luận cả 27 là FP hay TP vì đoạn `Idiap` chưa có nhãn ground truth hai hành vi được duyệt độc lập. Qua kiểm tra trực quan, đường Rue de Lausanne có 2 chiều giao thông thực tế và ảnh `360×288` khiến một số người đi bộ tầm xa bị gán nhầm; giá trị chính của bài thử `600s` là chứng minh hệ thống chạy hết `3.000/3.000` khung ổn định, RAM `544,1 MiB`, `0` lặp ID và `0` báo nhầm đèn đỏ khi `unknown`.
18. **Tại sao dùng `SQLite` và chạy 1 worker tuần tự thay vì `PostgreSQL/Redis` như một số đồ án tham khảo?**
    - Đề cương H02 yêu cầu ứng dụng **xử lý ngoại tuyến trên máy cá nhân** cho một người dùng nghiên cứu/rà soát. Dùng `SQLite` (chế độ `WAL`) + hàng đợi 1 tiến trình tránh tranh chấp bộ nhớ mô hình trên CPU, không cần cài dịch vụ ngoài và dễ đóng gói bàn giao.
19. **So sánh điểm mạnh – điểm yếu của H02 so với 2 tài liệu tham khảo (Bách khoa 2024 & Group 3 SIC 2026)?**
    - H02 có phạm vi hẹp hơn (không làm OCR biển số như Bách khoa; chưa có bộ test sự kiện độc lập quy mô lớn và server đa người dùng như Group 3 báo cáo), nhưng có ưu điểm nổi bật về **kỷ luật chia tập không rò rỉ**, **bảo toàn lịch sử truy vết + hash**, **vá fail-closed `SignalSmoother`** và **công bố trung thực mọi ca sai/bỏ sót**.
20. **Kết quả cuối cùng trên bộ kiểm thử sự kiện độc lập v2 có ý nghĩa gì?**
    - Trên 3 clip 720p độc lập đã được con người phân xử và mở khóa qua `--strict-adjudication` (`data/event-test-v2/manifest.json`, `2.088` khung), **lượt chạy mù v1** cho thấy `s-v2` đạt `F1=1,0000` ngược chiều và `F1=0,6667` vượt đỏ (`1` FP ở bóng xe đỗ Canmore `18,667s`), còn khi chỉnh lại vạch Canmore đúng mép ngã tư (`canmore-stopcurb-v2`), `s-v2` đạt **`F1=1,0000`** ở cả hai lớp (`0/1.800` FP) trong khi `n-v2` bỏ sót `ninghai-wrong` (`F1=0,0000`). Đồ án nêu rõ đây là bộ mẫu nhỏ (`3` clip) nhằm kiểm chứng định lượng minh bạch sau khi loại bỏ các ca chưa đạt chuẩn (`ota-monon`, `aurora-red-0010`).

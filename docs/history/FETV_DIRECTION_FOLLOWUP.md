# FETV 004: kiểm tra hướng ô tô khi rẽ qua giao lộ

**Quyết định:** giữ `004_008`, frame 0–44 (0,000–2,933 s), làm ví dụ về nguy cơ báo nhầm khi áp một hướng cố định cho giữa giao lộ. Xe đổi hướng rõ, nhưng không đọc được biển hay mũi tên quy định chiều trên làn xe đi ra. Không gán nhãn `wrong_way` hoặc `normal`; **số GT đã xác minh tăng thêm: 0**.

Sau [lượt rà soát nhóm 006](FETV_MEDIAN_20261120.md), đã xem 5 bảng ảnh ban ngày của `FETV-source-004`: `067/075/083/091/099.jpg` trong `output/archive/Video_Audit_All_20261118/`, lần lượt ứng với `004_000/008/016/024/032`. Chọn [075.jpg](../../output/archive/Video_Audit_All_20261118/075.jpg) vì có thể theo một ô tô bạc từ vạch qua đường gần camera sang vạch ở nhánh bên phải ảnh. Hai vạch là mốc vị trí, không chỉ chiều lưu thông.

| Frame (từ 0) | Giây trong tệp cắt | Quan sát trên [bảng 12 ảnh, cách 4 frame](../../output/archive/FETV_Direction_Followup/004_008_f000-044.jpg) |
|---|---|---|
| 0 → 8 | 0,000 → 0,517 | Ngay đầu clip xe đã nằm trên vạch gần, sau đó đi lên và chếch phải, rời vạch. Không thấy đoạn tiếp cận trước đó. |
| 12 → 24 | 0,800 → 1,600 | Xe vòng sang phải trong vùng trống giữa hai vạch; ở frame 24 thân xe nằm trên vạch thứ hai. |
| 28 → 44 | 1,900 → 2,933 | Xe qua khỏi vạch, nhỏ dần về phía phải ảnh. Quỹ đạo phù hợp với động tác rẽ; không thấy xe quay ngược lại trong các mẫu. |

Để xác minh đi ngược chiều ở nhánh ra, cần thấy cả căn cứ chiều hợp lệ **và** xe chạy ngược chiều đó trong cùng làn sau khi rẽ. Cửa sổ này chỉ đủ xác định hướng chuyển động theo ảnh.

**Tái lập:** chạy `.venv/Scripts/python.exe -B work/review_fetv_direction.py` từ gốc dự án. [Script](../../work/review_fetv_direction.py) đã đối chiếu `data/raw/fetv/clips/004_008.mp4` với [sổ kiểm kê](../../output/archive/Video_Audit_All_20261118/review.csv): SHA-256 `0860f502dfa21d32f670206de63ca2dcfafcd48e538769b251b7aa5d0841a789`, nhóm `FETV-source-004`, [nguồn FETV](https://github.com/MoyoG/FETV), quyền media chưa xác minh. Giải mã tuần tự cả 45 frame: chỉ số khớp, thời gian bộ giải mã tăng và lệch không quá một chu kỳ khung so với `frame / 15,111111… fps`. Bảng dùng thời gian bộ giải mã, không dùng đồng hồ in trên hình.

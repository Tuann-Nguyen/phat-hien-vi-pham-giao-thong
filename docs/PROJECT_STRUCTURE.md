# Cấu trúc dự án sau rà soát 30/11/2026

Chỉ có một nhánh Git `main` và một worktree. Các thư mục nhiều cấp là mã nguồn, dữ liệu và lịch sử thực nghiệm; không phải các nhánh Git khác nhau.

## Đường đi thường dùng

1. Mở ứng dụng bằng `Start-TrafficLab.cmd` ở gốc.
2. Đọc [README tài liệu](README.md), [tiến độ](PROGRESS_SUMMARY.md) và [demo](DEMO_GUIDE.md).
3. Kết quả cặp demo hiện hành ở [Defense_Pair_20261130](../output/Defense_Pair_20261130/); video ứng viên ở [Defense_Videos_20261130](../output/Defense_Videos_20261130/).
4. Đề cương gốc và các bản Word ở `output/`. Bản hiện hành là `H02_Bao_cao_20261130.docx`; bản 29/11 được giữ làm lịch sử và không dùng cho kết luận hiện hành. Bản đối chiếu chất lượng hai tài liệu tham khảo được lưu riêng, không trộn vào kết quả H02.

## Vai trò các thư mục

- `traffic_violation/`: ứng dụng, engine, bộ đọc đèn, theo dõi, lưu trữ và giao diện; giữ tên package để không phá import.
- `tests/`: kiểm thử Python và JavaScript.
- `configs/`: cấu hình camera chuẩn hóa, gồm North Miami/M4.
- `scripts/`: các lệnh có thể tái sử dụng, gồm `run_defense_demo.py`, `install_defense_demos.py`, `package_source.py`; xem [chỉ mục lệnh](../scripts/README.md).
- `notebooks/`: notebook huấn luyện hiện hành; các notebook bản lưu cũ ở `output/archive/`.
- `docs/`: tài liệu đang áp dụng; `docs/history/` giữ 51 tài liệu lịch sử đã chuyển, không để lẫn với hướng dẫn hiện hành.
- `data/`: dữ liệu theo mục đích: `raw` gốc, `staging` train/val/test đã chuẩn bị, `real-pilots` input demo, `event-test` hồ sơ test khóa, `annotation` lô bổ sung. Không gộp các loại này thành một tập để tránh lẫn split/nhãn tác giả.
- `models/`: checkpoint cục bộ và metadata nguồn; không chuyển vị trí vì ứng dụng đang đọc ở đây.
- `runtime/`: dữ liệu ứng dụng tự tạo, job/upload/SQLite/cache; không phải kết quả test độc lập.
- `output/`: kết quả hiện hành và các nguồn đang được test khóa/model/demo tham chiếu trực tiếp. Đã gom 73 thư mục kết quả cũ vào `output/archive/`, giảm số thư mục trực tiếp từ 88 xuống 16 ngay sau lượt chuyển. Gói source kiểm chứng mới có thư mục riêng.
- `work/`: script khảo sát một lần và tệp làm việc; log cũ đã vào `work/logs/`, bản sao trước chỉnh cấu trúc ở `work/cleanup-backup-20261130/`. Script demo tái sử dụng đã đưa sang `scripts/`, không yêu cầu import helper từ `work/`.
- `team/skills/`: hướng dẫn vai trò của dự án; không phải dịch vụ hoặc agent chạy nền.
- `báo cáo tham khảo/`: tài liệu bên ngoài, không phải sản phẩm do sinh viên thực hiện.
- `.venv/` và `.git/`: môi trường Python và lịch sử Git; không gộp vào source/data hoặc xóa khi dọn.

## Truy vết và khôi phục

[RELOCATION_MAP.json](RELOCATION_MAP.json) ghi đường dẫn trước/sau và ngoại lệ. Không xóa dữ liệu, thí nghiệm hoặc lịch sử Git. 60 tệp đã có trong Git được chuyển vị trí vẫn còn đủ; `.gitignore` đã cập nhật để giữ các summary/biên nhận vốn được theo dõi. Không tạo commit hoặc xóa nhánh trong lượt này.

Đề cương, JSON test khóa, metadata và byte trọng số được kiểm tra hash giữ nguyên. Metadata JSON bên trong các thí nghiệm đã lưu trữ giữ nguyên nội dung lịch sử nên có thể ghi đường dẫn cũ; tra bản đồ khi cần mở lại. Tài liệu Markdown hiện hành/lịch sử và script đã cập nhật đường dẫn chạy/đọc. Hai ZIP bàn giao 25/11 và 27/11 ban đầu bị sandbox từ chối đọc; sau kiểm tra quyền đã xác minh CRC/hash và chuyển vào `output/archive/`, giữ nguyên nội dung. CRC/hash chỉ chứng minh tệp được giữ đúng, không xác nhận nội dung cũ đã cập nhật theo dự án hiện nay.

Không tiếp tục đổi tên thư mục cốt lõi chỉ để ít thư mục hơn: các tên đã nằm trong import, cấu hình, manifest và quy ước đề cương. Kết quả thử nghiệm cũ mới phát sinh nên được chuyển vào archive sau khi kiểm tra tham chiếu, không xóa để giảm số lượng.

# QA độc lập — TrafficCAM diagnostic ngày 19/11/2026

## Kết luận và phạm vi

**Xác nhận YOLOv8n và YOLOv8s đã hoàn tất huấn luyện thật, mỗi mô hình một epoch trên CPU**, dùng cùng dữ liệu diagnostic. Bằng chứng gồm receipt hoàn tất, CSV có epoch 1, cấu hình thực và checkpoint tải được trên CPU; không chỉ dựa vào trường `evidence_mode: actual_training`.

Đây là kiểm tra đường chạy fine-tune detector trên **7 ảnh**, không phải kết quả nghiệm thu H02 hay đánh giá hai loại vi phạm. Không chọn mô hình thắng hoặc đưa điểm tổng thể. QA chỉ đọc dữ liệu/checkpoint và tính hash; không chạy training, inference hay evaluation mới. Full test suite do coordinator thực hiện; báo cáo này không ghi nhận kết quả suite.

## Lệnh coordinator và môi trường

Lệnh tương ứng chính xác với tham số trong `experiment.json` và entry point hiện tại (receipt không lưu nguyên văn shell command/cwd):

```powershell
# Working directory của terminal: <workspace>/models
& "<workspace>/.venv/Scripts/python.exe" "<workspace>/scripts/train_colab.py" --data "<workspace>/data/staging/trafficcam-diverse-review-v1/data.yaml" --manifest "<workspace>/data/staging/trafficcam-diverse-review-v1/sources.csv" --output "<workspace>/output/archive/TrafficCAM_Diagnostic_20261119" --epochs 1 --batch 2 --device cpu
```

**Working directory `models` quan trọng:** script khởi tạo bằng tên tương đối `yolov8n.pt`, `yolov8s.pt`; cả hai pretrained file hiện có tại `models/`. Không thực thi lại lệnh trên trong QA; output đã có experiment plan nên không phải thư mục cho một fresh run mới. Receipt chưa ràng buộc SHA-256 của pretrained đầu vào, vì vậy không chứng nhận độc lập được chính xác byte pretrained đã dùng từ các receipt này.

Môi trường được ghi lúc chạy: Python 3.12.14, Ultralytics 8.4.215, Torch 2.15.0+cpu, torchvision 0.29.2+cpu; Windows 10, CPU Intel64 Family 6 Model 142, 8 logical CPU, CUDA không khả dụng. Cả hai: `imgsz=640`, `batch=2`, `seed=42`, `deterministic=true`, `epochs=1`, `device=cpu`, `resume=false`, validation `split=val`.

## Dữ liệu và split thực sự được dùng

Gốc: `data/staging/trafficcam-diverse-review-v1/`. Kiểm đếm file ảnh thực, manifest, nhãn và snapshot invocation thống nhất:

| Split | Hậu tố ảnh `trafficcam-diverse-v1_*.jpg` | Số ảnh | Box car / motorcycle | Nhóm nguồn theo manifest |
|---|---|---:|---:|---|
| train | 000001, 000002, 000005 | 3 | 34 / 21 | BLR cùng cảnh đã review; Mumbai Urse highway |
| val | 000003, 000006 | 2 | 6 / 9 | NoidaSW zebra junction |
| test | 000004, 000007 | 2 | 3 / 11 | UCF rural junction |

Tổng 84 box; 7 hash ảnh khác nhau. Bốn `source_group` trong manifest không giao split; đây là xác minh tính nhất quán nhóm đã ghi, không thay một cuộc rà soát gần trùng/camera độc lập mới. Nhãn tác giả được chuyển đổi, không phải nhãn sinh viên tự gán; không có temporal event ground truth trong gói này.

Cả hai `args.yaml` trỏ **cùng** `audited-data.yaml`; YAML này trỏ các danh sách đường dẫn tuyệt đối `train.txt`, `val.txt`, `test.txt` đã hash. Hai binding có dataset và snapshot artifacts giống hệt nhau. Train chỉ gồm 3 ảnh nêu trên, validation chỉ gồm 2 ảnh val; **không có ảnh test trong train/val**. Test được kiểm kê/hash trong preflight, không đồng nghĩa test được dùng tối ưu hay đánh giá. Không có kết quả held-out test được cung cấp bởi lượt chạy này.

## Artifact và tính toàn vẹn

Các đường dẫn sau tương đối với `output/archive/TrafficCAM_Diagnostic_20261119/`:

- `experiment-plan.json` liên kết hai binding.
- Invocation duy nhất: `invocations/20261119T052521Z-834c7532effe442a95c6b20979b89c37/`, chứa `experiment.json`, `audited-data.yaml`, ba danh sách split, `yolov8n-binding.json`, `yolov8s-binding.json` và hai file `*-binding-completed.json`.
- `experiment.json`: toàn phiên và hai model đều `completed`, không resume; bắt đầu `2026-11-19T05:25:21.933677+00:00`. Receipt n hoàn tất `05:25:49.240660+00:00`, s hoàn tất `05:26:05.241894+00:00` cùng ngày.
- Mỗi thư mục `yolov8n/`, `yolov8s/` có `args.yaml`, `results.csv`, biểu đồ/ảnh batch, `weights/{best,last,epoch0}.pt` và sidecar provenance.

QA dùng Python đọc byte, SHA-256 và `torch.load(..., map_location="cpu", weights_only=False)` trên sáu checkpoint local; không gọi `train()`/`val()`. **28 đường dẫn hash duy nhất khớp, 0 mismatch**: 2 binding, 4 snapshot artifacts, YAML/manifest nguồn, 14 file ảnh/nhãn và 6 checkpoint theo completion receipts. Digest tổng dataset được tính lại đúng `6b8b71af52868287af02b71178868be61dd61d635e48949bd7e8292cc50e5a69` và giống giữa hai binding/experiment.

| Checkpoint | SHA-256 hiện tại theo completion receipt, QA tính lại khớp |
|---|---|
| n best.pt = last.pt | `ec74f6f9b745fae4a5cad85f6f26ae543ff129a93b5fec4307fcbf199c64fa2b` |
| n epoch0.pt | `1d8d2c0a02da27b37a7d6392268b8a8a39148eff24b6875bc7a05d9add29d18f` |
| s best.pt = last.pt | `b369bd564d4fbf400b8583f37791fef98ca309dd013f0efdc12a8c22768953df` |
| s epoch0.pt | `81c5c8beb483e71c1f46765104bafc37b0fe88d5aa68e7e8039df8453bb6193b` |

**Điểm lệch provenance cần lưu ý:** sidecar `best.pt.provenance.json` và `last.pt.provenance.json` của cả hai mô hình vẫn ghi hash trước khi Ultralytics finalize, nên không khớp checkpoint cuối. Sidecar `epoch0.pt` vẫn khớp. Mã thư viện local `engine/trainer.py:1053–1070` và `utils/torch_utils.py:918–983` cho thấy finalize loại optimizer, đặt `epoch=-1` và ghi lại best/last; script dự án tạo completion receipt sau khi `train()` trả về. Vì vậy completion receipt là bằng chứng byte cuối ở đây; không dùng sidecar cũ để khẳng định best/last có thể resume. Kiểm tra tải thực xác nhận best/last có `epoch=-1`, không optimizer; epoch0 có `epoch=0` và optimizer. Đây không phải dấu hiệu receipt hoàn tất bị hỏng.

Cả sáu checkpoint đều có chính xác `{0: 'car', 1: 'motorcycle'}`. Ngoài ra `args.yaml` ghi cấu hình ban đầu `workers=8`, `optimizer=auto`; sidecar lúc lưu ghi cấu hình hiệu lực `workers=0`, `optimizer=AdamW`. Không diễn giải các giá trị ban đầu thành thực thi khác CPU.

## Chỉ số diagnostic đã ghi

Nguồn duy nhất của bảng: dòng **epoch 1** trong `yolov8n/results.csv` và `yolov8s/results.csv`; giữ nguyên số thập phân CSV, các chỉ số bbox ở thang 0–1.

| Mô hình | Train loss box / cls / dfl | Val loss box / cls / dfl | Precision / Recall | mAP50 / mAP50–95 |
|---|---|---|---|---|
| YOLOv8n | 1.38604 / 2.89176 / 0.96483 | 2.3526 / 47.8694 / 1.57154 | 0.23463 / 0.77778 | 0.40033 / 0.17057 |
| YOLOv8s | 1.26976 / 2.53187 / 0.93522 | 3.50751 / 55.0262 / 2.69288 | 0.66667 / 0.41667 | 0.17084 / 0.02476 |

CSV `time` lần lượt 4.44362 và 6.53332 giây là thời gian tích lũy tại lúc ghi dòng epoch; không phải thời gian toàn invocation, FPS inference hay benchmark tốc độ hai mô hình. Loss phân lớp val rất lớn và chỉ có 2 ảnh val, nên không dùng bảng để kết luận chất lượng tổng quát/chọn model cho H02.

`train_metrics` đọc từ checkpoint lưu lại chỉ số epoch tương ứng CSV (chênh làm tròn: val cls n 47.86936, s 55.02617). Ultralytics còn validation lại `best.pt` ở cuối `train()`; bước đó có thể cho số khác và không ghi đè dòng CSV trên. Không có bản số cuối best-val riêng trong các receipt đã xem (`experiment.json.metrics=null`); QA không suy ra kết quả lần validation cuối từ ảnh/biểu đồ, cũng không chạy lại để bổ sung. Các số trên phải được trích dẫn là **validation nội bộ tại epoch 1**, không gán nhãn “final best validation” hoặc test H02.

## Giới hạn đối với đề cương H02

Đợt này cung cấp bằng chứng chạy fine-tune hai detector và quản lý artifact ở quy mô diagnostic, hỗ trợ PI 2.2; chưa xác nhận hoàn thành PI hoặc đánh giá toàn chuỗi. H02 vẫn cần bộ hợp lệ **ít nhất 2.000 ảnh từ ít nhất 20 video**, test độc lập **ít nhất 30 sự kiện vượt đèn đỏ + 30 sự kiện ngược chiều + 30 đoạn bình thường**, đánh giá sự kiện/tracking và các yêu cầu hiệu năng theo đề cương. 7 ảnh/4 nhóm cảnh và nhãn đối tượng không chứng minh thời gian sự kiện, pha đèn đúng hướng hay chuyển động ngược chiều.

Manifest hiện ghi `license=unknown`; báo cáo này không xác nhận quyền từ nhà xuất bản và không đặt yêu cầu thư tác giả. Giữ attribution nhãn tác giả và trạng thái nguồn đúng bằng chứng hiện có. Không mở rộng lô tự gán 30 ảnh của sinh viên để bù quy mô diagnostic.
# Bổ sung coordinator: đánh giá lại checkpoint tốt nhất

Sau QA hồ sơ training, coordinator chạy `scripts/evaluate_detectors.py` với hai `best.pt`, `--split val --device cpu --batch 2`, cùng YAML/manifest của gói diverse. Cả hai completed. Hồ sơ: `output/archive/TrafficCAM_Diagnostic_Validation_20261119/20261119T053005Z-b17be9f0/comparison.json`.

Trên đúng 2 ảnh val, 6 car + 9 motorcycle: mAP@0.5 YOLOv8n **0,4197441823**, YOLOv8s **0,2285392710**. Đây là phép kiểm tra pipeline đánh giá thật sau finalize, khác hàng epoch CSV; chưa chấm test, chưa kết luận mô hình tốt hơn hoặc đạt mục tiêu H02. Timing validation không phải FPS chuỗi video. Bộ test phần mềm coordinator: **211/211 đạt trong 21,619 giây**.

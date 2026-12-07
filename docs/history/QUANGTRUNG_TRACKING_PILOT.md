# Quang Trung tracking pilot · 21 November 2026

Both offline app jobs completed on CPU using local pretrained `models/yolov8n.pt` and persistent ByteTrack (`imgsz=640`). The app retained car and motorcycle tracks. Each clip is six seconds at 1280×720, 30 FPS; the intervals below are recording time, not camera time.

| Annotated video | Recording interval | Decoded input / output frames | Car observations | Motorcycle observations | Total observations | Distinct tracker IDs | Job seconds | Processing FPS |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Play clip A](../../output/archive/QuangTrung_tracking_20261121_082627/jobs/A/annotated.mp4) | [21, 27) s | 180 / 180 | 1,078 | 320 | 1,398 | 41 | 32.500 | 5.538 |
| [Play clip B](../../output/archive/QuangTrung_tracking_20261121_082627/jobs/B/annotated.mp4) | [31, 37) s | 180 / 180 | 873 | 624 | 1,497 | 36 | 19.675 | 9.149 |

An observation is one tracked box in one frame. All 180 frames in each clip had at least one. IDs are local predictions, not verified vehicle counts. With `detection_only=true` and empty zones and signals, the Store recorded zero events by design; no violation or accuracy assessment was performed. Both clips belong to one unassigned recording group with unconfirmed rights; keep videos local.

**Verification.** Before inference, SHA-256 of the original recording and each review MP4 matched the corresponding kit provenance. After inference, both isolated Store records showed `completed`, progress `1.0`, and zero input frame delta. Each track log contained frames 0–179 in order. Both final H.264 MP4s (app transcode fallback) were decoded to EOF separately. [Run audit](../../output/archive/QuangTrung_tracking_20261121_082627/audit.json) includes full hashes, package versions and job records. Repository verification: 244 tests passed.

**Reproduce** from the project root with the original recording, labeling kit, local weights and project environment present:

```powershell
.\.venv\Scripts\python.exe work/quangtrung_tracking_pilot.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [runner](../../work/quangtrung_tracking_pilot.py) creates a fresh timestamped sibling of the kit under `output/`, with its own `jobs.sqlite`, per-job configs, track logs and annotated videos. It calls the app pipeline directly without starting a server.

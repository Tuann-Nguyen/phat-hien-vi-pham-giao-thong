# TrafficCAM six-pair visual/geometry review — 19 November 2026

## Decision

**Five frames are usable for provisional detector review staging; one entire frame is blocked by invalid author geometry.** All six show the same road/camera and belong to **one** source group, `trafficcam_blr_same_road_camera_review_20261119`, assigned **train only**. Different source-directory IDs are not independent cameras or independent evaluation sources.

Staging: `data/staging/trafficcam-six-review-v1/`. Actual import: **5 JPGs, 5 YOLO label files, 109 car boxes + 94 motorcycle boxes = 203 target boxes**. Validation/test have zero images/boxes. There are no negative images. This is not a training-ready dataset or event evaluation set.

## Evidence and method

- Read `AGENTS.md`, `team/skills/traffic-qa/SKILL.md`, `scripts/import_trafficcam.py`, source `acquisition.json`, geometry implementation and validators.
- Source root: `data/raw/trafficcam-multivideo-review-v1/`. Attribution: **TrafficCAM / Math-ML-X publisher annotations**. License recorded literally as `unknown`; public availability does not establish permission.
- Archive: <https://drive.usercontent.google.com/download?id=1h4oUqECDF05vSYMkYgz0aUc_RRzHlh3e&export=download>.
- Matched all 12 selected source-file hashes and byte lengths against acquisition records. All six external and embedded images and LabelMe dimensions are 1920×1080; all imagePath fields identify `frame0.jpg`.
- Called the importer's strict `polygon_box` on **every one of 295 shapes**, including excluded classes. This exercises numeric/finite coordinates, normalization/bounds, polygon type, vertex count/duplicates, nonzero area and self-intersection checks. **294 pass; 1 fails.** Of 237 target shapes, 236 pass; all 58 excluded-class shapes pass. Source annotations were neither repaired nor filtered.
- Generated six 1920×1890 review sheets. Each shows the full external image with author polygons, zero-based shape IDs/class labels and paired 2× road crops at identical coordinates for external/embedded images. Green = LMV, cyan = MotorBike, amber = excluded classes, red = invalid geometry. Dense horizon labels overlap; distant objects are a stated limitation rather than a claim of fine-subtype certainty.
- **Actually opened and inspected all six generated JPGs using the image-capable `read` tool**, before recording the explicit visual selections. Review is by the OpenCode agent, not a claim that the student or an independent human approved labels. `--finalize` records these fixed post-inspection decisions; it does not automatically select everything passing geometry.

## Per-frame findings

All paths below are `Fully_annotate/<ID>/frame0.{json,jpg}` under the source root.

| ID | All shapes | LMV | MotorBike | Decision and visual findings |
|---|---:|---:|---:|---|
| `BLR_1651660052.1477683` | 50 | 20 | 16 | Selected. Overcast daylight; foreground scooters, left sedan and red SUV align with polygons. Truck, buses, three-wheelers and right-side pedestrians remain separate excluded classes. |
| `BLR_1651660139.868193` | 49 | 24 | 16 | Selected. Foreground red scooter and white SUV align. Left bus hides most of two LMV cars; retain author visible-region extents, not inferred full-car boxes. |
| `BLR_1651660154.8345582` | 48 | 25 | 16 | Selected. Yellow-front car, near scooters and left cars align. Some cars are occluded in middle distance; excluded bus/LCV distinctions are not reclassified. |
| `BLR_1651660159.3116336` | 42 | 18 | 16 | **Blocked whole frame.** Daylight and image alignment look acceptable, but **LMV shape 30 (zero-based; 31st shape) self-intersects**. Expected strict valid polygon; actual `ValueError: author polygon must not self-intersect`. No shape dropped or repaired. |
| `BLR_1651660171.3260174` | 55 | 20 | 23 | Selected for review staging. Near white car, scooters and right pedestrians align. A tiny vehicle fragment at the bottom-left edge is not independently labeled; boundary completeness remains limited and requires attention before training acceptance. |
| `BLR_1651660175.7659187` | 51 | 20 | 23 | Selected. White car, blue SUV, red cars and scooters align. Left three-wheeler and right pedestrians are separately labeled; tiny horizon subtype certainty remains limited. |

Repeated blue/white retaining-wall geometry, center divider shrubs, lamp posts, billboard frame, sign and camera perspective support the common-source grouping. Vehicle positions differ between frames, but this is not independent scene diversity or proof of continuous source-video timing.

### Embedded/external comparison

All six pairs differ in both encoded bytes and decoded pixels. Mean absolute RGB differences on the 0–255 channel scale, in table order, are **1.858200, 1.790068, 1.856319, 1.826484, 1.772785, 1.773207**. These are image-comparison diagnostics, not model performance metrics. Exact hashes, dimensions and difference summaries are in `geometry_alignment_audit.json`.

Paired crop inspection shows corresponding cars, scooters, wall patterns and polygon positions with **no visible temporal/spatial displacement**. Differences look consistent with encoding/appearance differences; exact cause is not established. Equal dimensions or a small numerical difference alone were not treated as proof. The selected external JPG is authoritative and is preserved byte-for-byte. All five staged manifest rows correctly retain `embedded_matches_external=false`; visual correspondence does not turn this into byte equality.

### Mapping and annotation limitations

- Explicit **provisional LMV → car** applies only to the five selected frames, where visible examples are passenger cars/SUVs/MPVs. It is not a dataset-wide publisher taxonomy claim; small/occluded objects retain uncertainty.
- Explicit **MotorBike → motorcycle** applies to this selection. The author polygons often cover rider plus vehicle; derived boxes retain that extent. There are no invented tracking IDs.
- Staging excludes **50** non-target shapes: **Pedestrian 9, Truck 2, Bus 13, Auto 17, LCV 9**. All were validated before exclusion and remain in preserved author JSONs. No candidate LMV is silently excluded.
- Original author annotations remain attributed and are not student-created labels. Visible-region polygon bounding boxes, tiny horizon objects and incomplete image-edge coverage require consideration before any training acceptance.
- The six still images provide **no temporal violation ground truth**, measured frame cadence, trajectory continuity or event timestamps. No observable signal/stop-line association supports a red-light event label here. The divided road suggests opposing carriageways, but stills do not establish sustained wrong-way events or a lawful-direction review.

## Artifacts and verification

Under `output/archive/TrafficCAM_Six_Review_20261119/`:

- Six `<ID>_review.jpg` sheets opened during review.
- `geometry_alignment_audit.json`: every shape result/error, counts, acquisition verification, dimensions, hashes and alignment diagnostics.
- `visual_decisions.json`: six explicit visual findings and selected/blocked decisions.
- `selection.csv`: five importer-compatible rows, all with the same source group, split `train`, license `unknown`, and explicit review/mapping notes.
- `staging_validation.json`: manifest-bound label validation, source-file preservation check, CLI commands/output/exit codes and expected training-gate rejection.

Under `data/staging/trafficcam-six-review-v1/`:

- `images/train/`: five byte-identical copies of selected original JPGs.
- `labels/train/`: five converted label files, 203 boxes.
- Empty `images/{val,test}/` and `labels/{val,test}/`.
- `originals/annotations/`: five byte-identical author JSONs, retaining embedded images and excluded labels.
- `originals/selection.csv`, `sources.csv`, `data.yaml`, `import-report.json`.

Manifest-bound labels: **valid, 5 images, 203 boxes, no errors**. Standalone label CLI: exit **0**, 203 boxes. Selected original image/annotation byte-preservation check: **passed**. Five distinct external hashes, **one source group**; near-duplicates are deliberately not claimed independent.

Dataset/training gate: expected exit **1**, errors **`Tập val trống`** and **`Tập test trống`**, and no other reported errors. This is the correct rejection for a train-only review subset. Do not split these same-camera frames to manufacture validation/test coverage. Import report retains `ready_for_training=false`. No training or detector/event performance evaluation was run. The coordinator owns the full unittest suite; it was not run by this scoped reviewer.

## Exact commands

Executed from `<workspace>` (the first audit was rerun after recording the explicit visual decisions in the helper):

```powershell
.venv/Scripts/python.exe work/review_trafficcam_six.py
.venv/Scripts/python.exe work/review_trafficcam_six.py --finalize
.venv/Scripts/python.exe scripts/import_trafficcam.py --selection output/archive/TrafficCAM_Six_Review_20261119/selection.csv --source-root data/raw/trafficcam-multivideo-review-v1 --output data/staging/trafficcam-six-review-v1 --dataset-id trafficcam_six_review_v1 --map-motorbike --confirm-lmv-car
.venv/Scripts/python.exe work/review_trafficcam_six.py --verify-staging
```

The verification helper actually invoked these validator CLIs with absolute staging paths (exact argv/stdout/stderr saved in `staging_validation.json`):

```powershell
& "<workspace>/.venv/Scripts/python.exe" scripts/validate_training_labels.py "<workspace>/data/staging/trafficcam-six-review-v1/labels" --data "<workspace>/data/staging/trafficcam-six-review-v1/data.yaml"
& "<workspace>/.venv/Scripts/python.exe" scripts/validate_dataset.py "<workspace>/data/staging/trafficcam-six-review-v1/sources.csv" --data "<workspace>/data/staging/trafficcam-six-review-v1/data.yaml"
```

The importer intentionally refuses an existing output directory; its successful creation command is historical evidence, not an overwrite instruction. Re-run the read-only staging verification to inspect the current version. Geometry defect reproduction is included in the audit command and isolated to the specified blocked frame; the acquisition's earlier empty `geometry_issues` list is not a substitute for strict polygon validation.

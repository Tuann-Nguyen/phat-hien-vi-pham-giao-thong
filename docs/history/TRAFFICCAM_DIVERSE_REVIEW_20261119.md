# TrafficCAM diverse-frame review — 19 November 2026

## Delivered decision

Created **`data/staging/trafficcam-diverse-review-v1/`**, a source-scene-separated diagnostic detector package: **7 images, 84 boxes (43 car, 41 motorcycle)**. Both classes occur in every split. `ready_for_training` remains **false**: this tiny package supports a coordinator-run diagnostic experiment only, not H02 readiness, a final test set, or statistical performance conclusions. No training was performed in this review.

| Split | Visual camera scenes | Images | Car | Motorcycle |
|---|---|---:|---:|---:|
| train | BLR striped-wall underpass; Mumbai Urse highway | 3 | 34 | 21 |
| val | NoidaSW zebra junction | 2 | 6 | 9 |
| diagnostic test | UCF rural junction | 2 | 3 | 11 |
| Total | 4 scenes; 7 publisher video directories | 7 | 43 | 41 |

Prior five-image BLR staging is preserved separately, not merged. This package uses the identical BLR source-group ID and train assignment so a future merge must keep that whole scene in train. Repeated Mumbai, NoidaSW and UCF views stay together; no random frame splitting. The two `Nd_O2` / `Nd_O` samples show different roads (under viaduct versus open boulevard), and are distinct scene groups despite their similar prefixes. Neither was selected.

## Evidence actually examined

Source: `data/raw/trafficcam-diverse-review-v1/acquisition.json`, TrafficCAM / Math-ML-X publisher annotations, Fully_annotate archive linked in that manifest. Attribution remains author-provided annotations converted to boxes, **not student manual labels**. License recorded as `unknown`; public availability is not a license grant. Unknown terms are retained as a limitation, not an author-inquiry prerequisite for this internal review.

Opened both raw contact sheets first, then all **15 individual external/embedded comparison overlays**. Also opened native external overlays for both first BLR candidates and the car-containing UCF image to inspect dense labels and distant objects. The new script calls the existing `scripts/import_trafficcam.py:polygon_box` on **all 426 shapes**, including classes outside the mapping. It additionally checks exact repeated label/polygon pairs. No polygons were repaired, deduplicated, clipped, or silently removed to make a frame pass.

All 15 acquisition image/annotation hashes and byte lengths match their manifest; external, embedded and annotation dimensions match. All 15 embedded encodings differ from their external JPEG bytes/pixels; RGB mean absolute differences range approximately 1.14–3.69. Paired overlays show the same spatial scene and vehicle positions on visual inspection. Those numerical differences alone are not an alignment proof. Selected external JPEGs are authoritative, with original bytes preserved.

The selected-frame conversion is explicitly provisional: `LMV -> car` for reviewed passenger car/MPV instances and `MotorBike -> motorcycle`, including author rider/passenger extents. It is not universal approval of the publisher's LMV taxonomy. Mumbai images are only 352×288 and contain no motorcycles; they remain train-only. UCF's first selected frame has only motorcycles; its second supplies three car labels. Distant tiny vehicles and visible-region author extents limit label precision even in accepted images.

## Whole-frame exclusions

| Publisher video directory | Reason |
|---|---|
| `BLR_1651660364.1433756` | **50 duplicate polygon pairs**: shapes 50–99 exactly repeat 0–49. Overprinting discovered in overlay review; geometry alone passes. |
| `BLR_1651661629.6099823` | MotorBike shape **36** self-intersects. |
| `Noida_1650521289.1884022` | Pedestrian shape **1** self-intersects; also unannotated parked targets. Excluded even though invalid class is outside mapped targets. |
| `NITK4_1654023258.8787584` | Clearly visible parked motorcycle lower right lacks a polygon; parked car coverage questionable. |
| `NITK4_1654023715.0885038` | Same uncovered parked motorcycle and parked car coverage problem. |
| `Nd_O2_1654062120.812416` | Partial parked motorcycle lower left lacks annotation. |
| `Nd_O_1654057821.4534435` | Several parked passenger cars on right lack annotations; LMV van subtype also ambiguous. |
| `Noida_1650519000.2172463` | Parked passenger cars on right lack annotations. |

Thus **8 of 15 whole frames excluded**: 2 invalid geometry, 1 duplicate annotation frame, 5 additional coverage frames. All scenes are daylight; none excluded as night. Selected frames deliberately exclude 18 non-target author objects: Pedestrian 3, Auto 9, LCV 3, Bus 2, Truck 1. Their original polygons remain in preserved annotations. No selected image is an empty negative.

Decisions were made by the OpenCode agent through the image-reading tool; this is not a claim of independent student/advisor sign-off. `labels_reviewed=true` and `daylight_verified=true` occur only in the selected CSV rows following that review.

## Artifacts

- Review implementation: `work/review_trafficcam_diverse.py`.
- Evidence directory: `output/archive/TrafficCAM_Diverse_Review_20261119/`.
- **30 actual image artifacts**: `<video_id>_external.jpg` native polygon overlay and `<video_id>_comparison.jpg` external/embedded paired overlay for each of the 15 samples.
- Machine-readable per-shape results, hashes, dimension checks, differences and duplicates: `geometry_alignment_audit.json`.
- Recorded selection/exclusions: `visual_decisions.json`; import input: `selection.csv`.
- Post-import verification: `staging_validation.json`.
- Staged package: `images/{train,val,test}`, `labels/{train,val,test}`, `data.yaml`, `sources.csv`, `import-report.json`, `originals/selection.csv`, `originals/annotations/*.json`.

Example evidence links:

- [Accepted BLR overlay](../../output/archive/TrafficCAM_Diverse_Review_20261119/BLR_1651660179.8008435_external.jpg)
- [Duplicate-label BLR overlay](../../output/archive/TrafficCAM_Diverse_Review_20261119/BLR_1651660364.1433756_external.jpg)
- [Validation-scene paired overlay](../../output/archive/TrafficCAM_Diverse_Review_20261119/NoidaSW_1651002517.3058496_comparison.jpg)
- [Diagnostic-test overlay with both classes](../../output/archive/TrafficCAM_Diverse_Review_20261119/UCF_1651231637.4264545_external.jpg)

## Reproduction and actual checks

From repository root in PowerShell (the importer requires a **new** output directory on rerun):

```powershell
.venv/Scripts/python.exe work/review_trafficcam_diverse.py
.venv/Scripts/python.exe work/review_trafficcam_diverse.py --finalize
.venv/Scripts/python.exe scripts/import_trafficcam.py --selection output/archive/TrafficCAM_Diverse_Review_20261119/selection.csv --source-root data/raw/trafficcam-diverse-review-v1 --output data/staging/trafficcam-diverse-review-v1 --dataset-id trafficcam-diverse-v1 --map-motorbike --confirm-lmv-car
.venv/Scripts/python.exe work/review_trafficcam_diverse.py --verify-staging
.venv/Scripts/python.exe scripts/validate_training_labels.py data/staging/trafficcam-diverse-review-v1/labels --data data/staging/trafficcam-diverse-review-v1/data.yaml
$env:PYTHONIOENCODING='utf-8'
.venv/Scripts/python.exe scripts/validate_dataset.py data/staging/trafficcam-diverse-review-v1/sources.csv --data data/staging/trafficcam-diverse-review-v1/data.yaml
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Results on 19/11/2026:

- Import: successful; 7 images, 4 scene groups, all three splits nonempty.
- Manifest-aware label audit: `valid=true`, 7 images, 84 boxes, no errors.
- Label CLI: `valid=true`, 84 boxes, no errors.
- Dataset manifest/YAML validation (function and CLI): `valid=true`, no errors.
- All selected JPEGs and preserved annotations byte-identical to raw sources; 7 unique external hashes; no cross-split source-video or scene-group leakage. Related-looking repeated scenes were visually grouped. This is not an exhaustive perceptual duplicate search of the entire publisher dataset.
- Required software suite: **211 tests passed in 19.252 seconds**. Output included unavailable OpenH264 encoder attempts and a Starlette/httpx deprecation notice; the suite completed `OK`.

These are data/software checks, not detector mAP or temporal violation metrics. There are no tracking identities, temporal ground truth, signal-to-direction verification or violation timing in this frame-only package. It supports PI 1.2 provenance/split preparation and a diagnostic step toward PI 2.2, without establishing final PI completion. Coordinator may now use the delivered `data.yaml` for the separately assigned diagnostic experiment, labeling every resulting metric as diagnostic and keeping this reviewed test distinct from any future final held-out evaluation.

# TrafficCAM full image review — 19 November 2026

## Delivered package

**Built and validated `data/staging/trafficcam-full-review-v1/`: 1,277 image/YOLO pairs, 31,963 boxes — 17,172 car and 14,791 motorcycle.** This is an actual larger diagnostic detector package from the complete 2,340-pair acquisition. All original external images and author JSONs are preserved byte-for-byte. No training or performance evaluation was run.

| Split | Images | Car | Motorcycle | Publisher directories | Visual scene groups |
|---|---:|---:|---:|---:|---:|
| Train | 1,086 | 16,648 | 14,206 | 41 | 3 |
| Validation | 116 | 429 | 347 | 5 | 1 |
| Diagnostic test | 75 | 95 | 238 | 3 | 1 |
| **Total** | **1,277** | **17,172** | **14,791** | **49** | **5** |

The package has zero empty negative images. Its 8,832 deliberately unmapped non-target shapes after exact dedup are Pedestrian 1,940; Truck 848; Bus 1,281; Auto 3,238; LCV 982; e-Rickshaw 455; publisher spelling `Pesestrian` 88. They remain in original annotations and transformation provenance. No candidate target aliases are silently excluded in retained frames.

This increases the standalone image count by **1,140** versus the prior 137-image expanded package. It remains **723 short of 2,000 images**. There are 49 selected publisher directories, **not 49 verified independent original videos**. H02 requires at least 20 source **VIDEOS**, not 20 distinct camera scenes. Parent-video/session independence is still unverified.

## Scope, provenance and actual review

Read project `AGENTS.md`, the QA role skill, outline traceability, data-selection decision, video-capture guide, expanded review, bbox-recovery feasibility review, prior audit code, and the importer. Only this task's new review script, new evidence directory, new report and new staging package were edited. The coordinator's importer/tests were not modified.

Input: `data/raw/trafficcam-full-v1/Fully_annotate/`, **2,340 JPG/JSON pairs, 78 publisher directories, 30 pairs per directory**. Acquisition metadata reports complete download of a 2,020,305,572-byte archive, SHA-256 `e916eb21ca0371e967778249981baed17597553a2df47080f45ad28a6fa5d137`. The archive hash is recorded acquisition evidence; this review independently rechecked all **4,680 extracted member hashes and byte lengths**, rather than claiming a fresh whole-archive hash.

Source URL recorded by acquisition: `https://drive.usercontent.google.com/download?id=1h4oUqECDF05vSYMkYgz0aUc_RRzHlh3e&export=download&confirm=t`. Attribution: **TrafficCAM / Math-ML-X; author-provided annotations converted to detection boxes**. These are not student-created labels. License is **unknown**, retained accurately for internal academic preparation; no author-letter prerequisite is introduced.

Generated and opened **all 78 thirty-image polygon-overlay contact sheets**, covering all 2,340 thumbnail positions. Generated a native labeled representative for every directory and opened representatives covering all **eight visual scenes**. Also opened three selected external/embedded comparison panels, including the largest selected RGB difference. This is **OpenCode agent batch visual review plus complete automated geometric/integrity checks**, not independent human sign-off or exhaustive native-resolution review of every image/object. Thumbnail size limits small-object judgment; unresolved observed coverage/taxonomy issues produce whole-frame holds.

All reviewed sheets show daylight, including hazy/overcast scenes and shadow beneath viaducts; zero daylight exclusions. Actual image-reader calls, not filenames alone, support the scene assignments. `labels_reviewed=true` is limited to this explicit provisional agent review. The importer's generic “Human labels_reviewed” wording must not be treated as evidence of a human reviewer. Package `REVIEW_SCOPE.md` and manifest notes identify the real review level.

`LMV -> car` remains provisional for selected visible passenger-car/SUV/MPV examples. `MotorBike -> motorcycle` retains author rider/passenger extents. Occlusion, tiny horizon objects and author visible-region polygons remain quality limits. Mumbai is only 352×288. More frames cannot automatically fix missing parked-vehicle labels.

## Full integrity and geometry audit

New reproducible implementation: `work/review_trafficcam_full.py`. The all-pair audit loads and decodes external JPG and embedded image, verifies dimensions/imagePath/acquisition bytes, hashes images and annotations, and independently assesses strict polygons and min/max bbox extents for **every author shape**, including non-target classes.

| Actual dimensions | Images |
|---|---:|
| 1920×1080 | 1,530 |
| 352×288 | 300 |
| 1920×1088 | 360 |
| 1280×720 | 150 |
| **Total** | **2,340** |

All external/embedded/JSON dimensions match; all external images decode as JPEG; all acquisition hashes and lengths match. **Eight LabelMe imagePath basenames do not match their external same-stem files** and are excluded without renaming/repair:

- BLR `1651660201.6187055/frame10`, `1651660253.873296/frame2`, `1651660258.2833679/frame2`, `1651660334.5236144/frame30_` and `frame32_`, `1651660378.470399/frame2`.
- NITK4 `1654023258.8787584/frame52`, `1654023614.8573692/frame6`.

All 2,340 external/embedded pairs differ in bytes and decoded pixels. Raw RGB MAE ranges **1.09638–19.84904**; the selected maximum is **3.60774**. Selected high-difference panels show the same scene/vehicle positions with encoding differences; matching dimensions/MAE alone do not prove per-object alignment. The selected external JPG is authoritative and preserved unchanged. Full per-frame values remain in the audit.

### Strict topology versus bbox feasibility

There are **65,791 raw shape occurrences**. Strict validation fails **881 shapes in 585 frames**:

| First strict error | Shapes |
|---|---:|
| Self-intersection | 564 |
| Repeated vertices | 151 |
| Out-of-bounds coordinates | 165 |
| Fewer than three vertices | 1 |
| **Total** | **881** |

**715 strict-invalid shapes still have viable bbox extents.** The other **166 shapes in 136 frames** fail extent policy (165 bounds failures plus one insufficient-vertex shape). Strict-invalid segmentation does not automatically mean an invalid detection bbox. All failures/indices remain recorded in `geometry_alignment_audit.json` and `extent_failures.json`; no clipping/tolerance, point deletion/reordering or coordinate snapping was used, including tiny boundary excursions.

The importer became available with the required explicit opt-ins. It was called with **`bbox_extent_only=True, deduplicate_exact_shapes=True, map_motorbike=True, confirm_lmv_car=True`**. The local independent extent calculation requires an explicit polygon, at least three supplied numeric finite 2D vertices, every vertex within the continuous image boundary, and strictly positive min/max width/height. It normalizes by actual image dimensions. All author shapes must pass, even when their classes are unmapped. The default strict converter and application geometry were not relaxed by this task.

Selected frames contain **40,948 original shape occurrences**, including **251 strict-invalid shapes across 182 selected frames**. After exact duplicate removal and class selection, **31,787 emitted target boxes have strict-valid polygons; 176 emitted boxes are derived from strict-invalid extents**. **Zero boxes have altered coordinates**. Original segmentation is not marked repaired: strict errors, segmentation-valid flags, original classes, complete shapes, indices, policy, bbox values, review status and `clipped=false` remain in `transformations.json`.

### Exact duplicate labels and images

The raw audit found **400 repeated shape occurrences**. For this acquisition, equality of class plus complete ordered points and equality of the complete author record yield the same count. Actual conversion uses the more conservative **complete author record equality**, including flags/group_id/extensions. It does not dedup by IoU, bbox equality, proximity, or class alone.

Within selected frames, **153 redundant author shape records** were removed, including **127 target-box duplicates**. All duplicate source indices remain in sidecar representative attribution; original JSONs are unchanged. No synthetic track identity is inferred from `group_id`.

There are **2,338 unique raw external image hashes**: two exact repeated occurrences, both within the held NITK4 scene. The identical pairs are `frame14.jpg` and `frame16.jpg`, each shared between `NITK4_1654023258.8787584` and `NITK4_1654023614.8573692`. Both copies are excluded for unresolved coverage; zero duplicate-image occurrences remain in the package. No exact image duplicate crosses splits. `duplicate_images.json` records hashes and both paths. Near duplicates/adjacent frames are not claimed to be independent simply because hashes differ.

## Exclusion accounting and coverage

**1,063 raw frames are excluded.** Primary reasons below are mutually exclusive; integrity precedes bbox failure, then semantic holds.

| Primary outcome | Images |
|---|---:|
| Selected | 1,277 |
| ImagePath/integrity mismatch | 8 |
| Invalid bbox extent | 136 |
| Additional coverage/taxonomy holds | 919 |
| **Total** | **2,340** |

Overlapping exclusions: integrity **8**, bbox failure **136**, coverage/taxonomy **954**. Do not add these overlapping figures as a disjoint total. There are no daylight exclusions or selected exact-image duplicates. Strict topology defects alone do not exclude extent-valid reviewed frames.

Conservative holds include:

- All **150 NITK4 images**: uncovered parked motorcycle/right-side parked-car uncertainty.
- All **420 Noida yellow-fence images**: unresolved uncovered parked passenger cars.
- All **180 open-boulevard images** in six visually matched directories, including **`Nd_O2_1654064405.4669435`**: uncovered parked vehicles/subtype uncertainty. Its road geometry is the open boulevard despite the `Nd_O2` name; it is **not** mapped to the viaduct by prefix.
- All **30 `Nd_O2_1654062120.812416` images**: inherited lower-left parked-motorcycle boundary hold. No crop was produced.
- All **30 images each** in UCF `1651230088.9310012` (unlabelled parked Jeep) and `1651230985.391569` (uncovered parked motorcycle/questionable utility-Jeep LMV mapping).
- All **30 BLR `1651661613.5174093` images**: native representative shows LMV shape 14 on a motorcycle/rider; persistent directory taxonomy uncertainty held whole rather than relabelled.
- Later NoidaSW `1651003672.0879273` frames **12–58**: inherited upper-road motorcycle/taxonomy uncertainty extended to intermediate frames.
- Late Nd_O2 `1654062407.4655714` frames **36–58**: lower-left motorcycle coverage unresolved.
- UCF `1651229600.8278725` frames **50–58**, plus **8,18,20**: unresolved exiting boundary motorcycle/rider fragments.
- UCF `1651231637.4264545` frames **24,26,46**: rider or passenger-car exit fragments lack clear outline.
- New single-frame class/coverage concerns: Mumbai `1650527508.1937165/frame8`; NoidaSW `1651002517.3058496/frames30,34`, `1651002576.368026/frame38`, `1651002804.1195362/frame8`, `1651003277.5730705/frames28,30`.

The raw publisher taxonomy also contains **`Motor Bike` 714, `Moterbike` 3, `Bike` 287**. The current importer does not explicitly map these. All frames containing these possible target aliases/ambiguous bike classes are held whole; no automatic bicycle→motorcycle or spelling repair is made. This adds **29 exclusions** beyond the initial selection's other holds: 28 more BLR `1651661588.7697272` images and one viaduct image. The first unpublished 1,306-image conversion was rebuilt after this issue was detected; its import report is retained as **superseded**, not the delivery count. The current 1,277-image manifest and report contain no silently excluded bike aliases. Explicit alias mapping with visual verification could be a small future recovery; it was not implemented by this reviewer.

Every frame's reasons are in `visual_decisions.json`; directory-level evidence/holds and selected counts are in `directory_visual_review.json` and `directory_summary.json`. These are coverage concerns, not exhaustive object-error counts. No image crop, source edit, invented label, or enlargement of the student's manual workload was used.

## Visual source grouping and prior-package overlap

All 78 directories match eight known visual scenes; no new scene independence was invented. Fixed road geometry, walls, bridge pillars, fences, signs, median and framing support grouping. Sessions that cannot be proven independent remain together conservatively.

| Selected scene | Images | Car | Motorcycle | Directories | Assignment |
|---|---:|---:|---:|---:|---|
| BLR striped-wall underpass | 719 | 12,842 | 12,746 | 26 | Train |
| Mumbai Urse highway | 234 | 2,565 | 52 | 10 | Train |
| Nd_O2 viaduct | 133 | 1,241 | 1,408 | 5 | Train |
| NoidaSW zebra junction | 116 | 429 | 347 | 5 | Validation |
| UCF rural junction | 75 | 95 | 238 | 3 | Diagnostic test |

Exact `source_group` IDs and all existing split assignments are preserved. No selected directory/group/image hash crosses splits, including comparison with prior staging manifests. UCF remains **diagnostic**, already viewed during source selection, not a locked final H02 test.

Exact selected overlap with prior packages:

- Expanded package: **134 / 137**. The three formerly selected images now held after the larger visual review are UCF `1651229600.8278725/frame18`, NoidaSW `1651002576.368026/frame38`, and UCF `1651231637.4264545/frame24`; all have boundary-coverage concerns. Prior artifacts are unchanged.
- Diverse package: **7 / 7**.
- Six-sample package: **5 / 5**.
- Union overlap: **138** selected images; **1,139 are new relative to the union**. Overlap figures must not be summed or packages blindly concatenated.

Publisher directory IDs/frame numbers are identifiers, not verified parent-video IDs/source seconds. Camera clock overlays do not establish continuous source FPS/cadence, recording independence, tracking identities, legal motion direction, real signal-to-lane association, event timing, or red-light/wrong-way temporal ground truth. Those require a separate continuous-video review. The student's existing **30-image supplementary manual batch** remains separate; author labels do not count as student-created annotations.

## Artifacts and verification

- **Script:** `work/review_trafficcam_full.py`.
- **Evidence:** `output/archive/TrafficCAM_Full_Review_20261119/`: 78 contact sheets + 78 native labeled representatives + 12 selected alignment panels (**168 JPG evidence files**); `geometry_alignment_audit.json`, `audit_summary.json`, `directory_visual_review.json`, `visual_decisions.json`, `directory_summary.json`, `selection.csv`, `integrity_failures.json`, `extent_failures.json`, `duplicate_images.json`, `full_record_duplicate_shapes.json`, `evidence_summary.json`, `staging_validation.json`, and `superseded_initial_import_report.json`.
- **Delivered staging:** `data/staging/trafficcam-full-review-v1/`: `images/{train,val,test}`, `labels/{train,val,test}`, `data.yaml`, `sources.csv`, `import-report.json`, `transformations.json`, `originals/selection.csv`, `originals/annotations/*.json`, `REVIEW_SCOPE.md`.

Executed workflow (the audit was rerun after an initial timeout and correction for publisher stems such as `frame10_`; no fabricated successful first run):

```powershell
.venv/Scripts/python.exe -B work/review_trafficcam_full.py audit
.venv/Scripts/python.exe -B work/review_trafficcam_full.py record-reviews
.venv/Scripts/python.exe -B work/review_trafficcam_full.py finalize
.venv/Scripts/python.exe -B work/review_trafficcam_full.py import
.venv/Scripts/python.exe -B work/review_trafficcam_full.py verify
.venv/Scripts/python.exe -B work/review_trafficcam_full.py evidence
```

`finalize` and import were repeated to correct the alias-label hold after the initial unpublished conversion; only this task's generated staging was rebuilt. `import` normally refuses an existing destination and requires a new version for future publication. The initial superseded report is retained to explain the correction.

Final checks all pass:

1. Manifest-aware label validation: **valid=true, 1,277 images / 31,963 boxes / zero errors**.
2. Dataset manifest/YAML validation: **valid=true, train 1,086 / val 116 / test 75 / zero errors**.
3. Both validator CLIs: **exit 0**; actual commands/stdout/stderr retained in `staging_validation.json`.
4. **Every emitted YOLO line independently recomputed** from unchanged source vertices using the actual full-record dedup policy; count/order/class/numeric values agree within `1e-10`.
5. Every staged JPEG/JSON matches source bytes; exact selected hashes are unique; source-video/group/hash split assignments and prior-package assignments agree.
6. Transformation sidecars independently checked for image/annotation hashes, every original shape/index, unchanged author metadata, finite bbox values, no clipping/coordinate changes, and removed-duplicate representative attribution.

Per assignment, the **coordinator owns the full unittest suite**; this review makes no new full-suite-pass claim. Structural validation is not exhaustive semantic verification. `ready_for_training=false` retains provisional diagnostic acceptance: **no training, mAP, final-test or real-event metrics are reported**, and this package alone does not complete the H02 data/video requirements.

# TrafficCAM explicit alias review — 19 November 2026

## Decision and concrete recovery

**Propose recovering 28 additional train images with 708 author-derived target boxes: 337 car and 371 motorcycle.** These are `Fully_annotate/BLR_1651661588.7697272/frame4.jpg` through `frame58.jpg`, even frame numbers only. Each has usable geometry for **all** author shapes and no independent coverage hold in the full review. The exact paths, hashes, source group, split and per-image counts are in `output/archive/TrafficCAM_Alias_Review_20261119/recoverable_frames.json`.

The supported new mapping is **exact `Motor Bike` → motorcycle within the two reviewed BLR directories**, preserving the existing `MotorBike` rider/passenger-inclusive convention. Two individually reviewed `Moterbike` polygons also support motorcycle semantics, but their directory remains held for an independent LMV taxonomy error. The third `Moterbike` record is a single point over bare road and cannot supply a box. **Never map `Bike` wholesale:** actual crops show bicycles, a motorcycle and an auto-rickshaw under that same author label.

| Quantity | Images | Car boxes | Motorcycle boxes | Total target boxes |
|---|---:|---:|---:|---:|
| Existing full-review delivery | 1,277 | 17,172 | 14,791 | 31,963 |
| Proposed alias-only addition | **28** | **337** | **371** | **708** |
| Conditional combined package | **1,305** | **17,509** | **15,162** | **32,671** |

These are **potential counts, not a published/imported expansion**. The 28 images stay in `trafficcam_blr_same_road_camera_review_20261119`, train. They add one publisher directory to the delivery, no new scene or verified independent video. The conditional package remains 695 images short of 2,000. Annotation provenance remains **TrafficCAM / Math-ML-X, author-provided labels**.

## Review scope and evidence actually opened

Read project `AGENTS.md`, `team/skills/traffic-qa/SKILL.md`, outline traceability and `docs/history/TRAFFICCAM_FULL_REVIEW_20261119.md`; used its all-pair audit, visual decisions and separate directory coverage holds. The distinction matters: the full review's alias hold text overwrote some displayed coverage text, so an alias-bearing frame is not automatically excluded *only* for aliases.

Opened all **11 new crop sheets (`crops_01.jpg`–`crops_11.jpg`), 128 indexed clean/overlay crop pairs**:

- **All 3 `Moterbike` occurrences**, including the malformed one-point record.
- **32 representative `Motor Bike` occurrences**, 16 spread through each of its two source directories.
- **47 `Bike` examples covering all 11 Bike-bearing directories**, including larger examples and spread positions.
- **46 existing `MotorBike` controls**, spanning alias-bearing scenes and selected BLR, Mumbai, viaduct, NoidaSW and UCF examples.

Also opened the two existing BLR 30-frame contact sheets, all **six new native context overlays**, and the new clean/marked **single-point context panel**. `crop_index.json` records original annotation/image paths, zero-based shape indices, original vertices, extent validity and crop sheet/ID. Clean crops are next to their unchanged-author-polygon/bbox overlays; thumbnails do not upscale source detail. The single-point context explicitly uses 3× nearest-neighbor display, not super-resolution or a new annotation.

This is an **OpenCode agent visual review**, not independent human sign-off, and not exhaustive native-resolution semantic inspection of every object. Tiny horizon objects and author visible-region/occlusion choices retain the limits of the full review. The geometry/count audit covers all alias occurrences; semantic alias acceptance uses the representative evidence specified here.

## Actual taxonomy census and exact directories

The full raw acquisition contains **1,004 alias/ambiguous shape occurrences in 292 distinct images across 13 publisher directories**. `Motor Bike`: 714 in 58 images / 2 directories. `Moterbike`: 3 in 2 images / the same 2 directories. `Bike`: 287 in 234 images / 11 directories. Counts overlap for classes within a frame; do not add class-specific image counts to obtain distinct images.

There are four exact complete-record duplicate alias occurrences, all `Bike`. After removing those and excluding the single invalid `Moterbike` extent, **999 unique geometrically viable alias/ambiguous shapes** remain. Geometric viability does not establish motorcycle semantics or whole-frame annotation coverage. **282 of 292 affected frames** pass the inherited integrity and all-shape extent checks, before semantic/coverage decisions.

All directories below are relative to `data/raw/trafficcam-full-v1/Fully_annotate/`.

| Exact directory | Raw `Motor Bike` / `Moterbike` / `Bike` | Alias-bearing images | Integrity + all-shape extent valid images | Proposed new images | Semantic / coverage decision |
|---|---:|---:|---:|---:|---|
| `BLR_1651661588.7697272` | 384 / 1 / 0 | 29 | 28 | **28** | Accept scoped `Motor Bike`; hold `frame2` single-point record |
| `BLR_1651661613.5174093` | 330 / 2 / 0 | 29 | 29 | **0** | Alias semantics supported; all 30 directory frames remain held for LMV motorcycle misclassification |
| `NITK4_1654023258.8787584` | 0 / 0 / 13 | 13 | 12 | 0 | Bicycle examples; parked target-coverage hold |
| `NITK4_1654023406.8217447` | 0 / 0 / 47 | 30 | 30 | 0 | Bicycle examples; parked target-coverage hold |
| `NITK4_1654023614.8573692` | 0 / 0 / 3 | 3 | 3 | 0 | Tiny bicycle-like examples; parked target-coverage hold |
| `Nd_O2_1654062396.7039466` | 0 / 0 / 1 | 1 | 1 | **0** | `frame32`, shape 8 is an auto-rickshaw; retain frame hold |
| `Nd_O_1654056454.5787134` | 0 / 0 / 30 | 30 | 29 | 0 | Bicycle examples; uncovered parked target vehicles |
| `Nd_O_1654056498.0934737` | 0 / 0 / 27 | 26 | 21 | 0 | **Mixed bicycle and motorcycle**, plus parked-coverage hold |
| `Noida_1650519289.161247` | 0 / 0 / 15 | 14 | 12 | 0 | Occluded rider subtype unresolved; parked-car coverage hold |
| `Noida_1650519418.0944746` | 0 / 0 / 31 | 30 | 30 | 0 | Clear bicycle examples; parked-car coverage hold |
| `Noida_1650519918.915305` | 0 / 0 / 36 | 29 | 29 | 0 | Bicycle examples, including two riders; parked-car coverage hold |
| `Noida_1650520396.9300475` | 0 / 0 / 56 | 30 | 30 | 0 | Cargo-laden bicycle examples; parked-car coverage hold |
| `Noida_1650521289.1884022` | 0 / 0 / 28 | 28 | 28 | 0 | Clear bicycle examples; parked-car coverage hold |
| **Total** | **714 / 3 / 287** | **292** | **282** | **28** | |

`directory_counts.json` gives machine-readable counts, duplicates and independent holds. Zero recovery is attributed to parked-coverage resolution in this task; these holds were retained, not repaired or exhaustively re-audited.

## Visual findings supporting the explicit policy

### `Motor Bike`: compatible with existing `MotorBike`

- `crops_05.jpg` IDs **51–60**, `crops_06.jpg` IDs **61–66**: `BLR_1651661588.7697272` front/rear powered two-wheelers, scooters and riders. Examples include `frame10` shape 1 (rear scooter/rider), `frame12` shape 30 (front two-wheeler/rider), `frame30` shape 17 (front motorcycle/rider), and `frame58` shape 17. Distant examples provide weaker subtype detail but no contrary bicycle evidence in the reviewed sample.
- `crops_06.jpg` IDs **67–72**, `crops_07.jpg` IDs **73–82**: `BLR_1651661613.5174093` contains powered two-wheelers, including passenger-inclusive scooter/rear views and front motorcycles. The raw `Motor Bike` class occurs only in these two directories; no prefix-based extension is proposed.
- Compare existing `MotorBike` **IDs 83–85** (`crops_07`–`08`): BLR scooter and motorcycle polygons include rider head/body and vehicle. Other controls include viaduct **96–101**, Noida **111–125** and UCF **126–128**, including scooters/passengers and visible partial extents. The alias does not require trimming riders, expanding occluded vehicles, combining shapes, or changing coordinates.
- Context images `BLR_1651661588.7697272_frame0_context.jpg`, `_frame30_context.jpg`, `_frame58_context.jpg` show the same road and author annotation convention. Frame 0 already uses `MotorBike` and is already delivered; it is **not an additional image**.

### All three `Moterbike` shapes: two accepted semantics, one rejected geometry

| Exact annotation and zero-based shape | Visual finding | Policy |
|---|---|---|
| `BLR_1651661588.7697272/frame2.json`, **35** | One point `[781.9148936170212, 567.5531914893617]` on bare road; no object extent. ID 48 and `Moterbike_single_point_context.jpg`. | **Hold whole frame**; no spelling repair can create a valid author bbox |
| `BLR_1651661613.5174093/frame4.json`, **17** | Rear scooter/powered two-wheeler with riders, near left boundary; viable author polygon. ID 49, `crops_05.jpg`. | Exact shape alias to motorcycle is supported; independent directory hold remains |
| `BLR_1651661613.5174093/frame4.json`, **18** | Smaller rear powered two-wheeler with red-shirt rider; viable author polygon. ID 50, `crops_05.jpg`. | Same exact-shape decision; no image recovery |

The directory's separate error is directly visible in `BLR_1651661613.5174093_frame0_context.jpg`: **LMV shape 14 outlines a motorcycle/rider**, not a car. Accepting the two spelling aliases does not justify accepting or relabelling that LMV shape or releasing the directory.

### `Bike`: demonstrably heterogeneous; hold every Bike-bearing frame

- **Bicycle negatives:** NITK4 `1654023406.8217447/frame58`, shape 11 (**ID 6, crops_01**), shows bicycle wheels/frame and rider; Noida `1650519418.0944746/frame10`, shape 13 (**ID 28, crops_03**) clearly shows a bicycle beside parked cars. Noida `1650521289.1884022` **IDs 43–47, crops_04** also shows bicycles. These are non-motorcycle comparison objects, **not released empty negative frames**, because independent target coverage is held.
- **Within-directory mixture:** `Nd_O_1654056498.0934737/frame0`, shape 1 (**ID 20, crops_02**) clearly shows a front motorcycle, while `frame58` shape 24, `frame34` shape 22 and `frame8` shape 25 (**IDs 21–23**) show bicycles. Even a directory-wide `Bike` alias is unsafe here.
- **A different non-target class:** `Nd_O2_1654062396.7039466/frame32`, shape 8 (**ID 14, crops_02**) encloses the roof/windscreen/body of an auto-rickshaw at the bottom boundary. The native `_frame32_context.jpg` confirms that it is not the nearby motorcycle. This is not a usable motorcycle alias. Relabelling it `Auto` or ignoring it via a one-shape non-target override would be a separate coordinator decision; this review retains the hold and supplies **zero** recovery from that frame.
- **Occluded/ambiguous:** `Noida_1650519289.161247` **IDs 24–27, crops_02–03** reveal a rider above an occluding car but insufficient vehicle detail for an exact subtype decision. These remain ambiguous as well as independently coverage-held.

No individual `Bike` shape is remapped by the proposed policy, including the clearly motorcycle-like example; selective future review must also resolve whole-frame coverage.

## Reconciliation of the full review's 29 additional alias holds

The full review's **29 extra exclusions** comprise:

1. **28 BLR frames now proposed for recovery:** `BLR_1651661588.7697272/frame4,6,8,…,58`. They contain 371 `Motor Bike` shapes and 337 LMV shapes. Full-record dedup removes **zero** target records in these frames. The other 198 author shapes are Truck 31, Auto 80, Bus 27, Pedestrian 59 and LCV 1, all extent-valid and retained as original unmapped-class provenance.
2. **One viaduct frame still held:** `Nd_O2_1654062396.7039466/frame32`, because its sole `Bike` annotation is actually an auto-rickshaw rather than a supported motorcycle alias.

The BLR `frame2` one-point failure was already independently bbox-invalid; it was **not** one of the 28 alias-only additions. The second BLR directory was already independently taxonomy-held; it contributes **zero** additional images even though 330 `Motor Bike` and two valid `Moterbike` shapes support motorcycle semantics. Other Bike-bearing directories retain their existing parked-coverage holds. **714 + 3 raw spellings must not be reported as 717 newly importable motorcycle boxes.**

Independent recomputation checks every original shape in the 28 candidates: explicit polygon, at least three finite numeric 2D vertices, all coordinates within actual image bounds, positive min/max extent. No clipping or point alteration. **Six candidate target polygons fail the earlier strict topology test but have viable bbox extents**; acceptance therefore still requires the existing explicit bbox-extent-only option and preserved topology-error provenance. Original JSONs are not marked repaired.

Candidate image hashes match the prior full audit, are mutually unique, and have zero exact-hash overlap with the 1,277 selected images. Source JSON hashes for all 292 affected frames were checked against the full audit during build. This review reuses the earlier full acquisition/integrity evidence; it does not claim another whole-archive hash verification. Closely related/near-duplicate frames remain grouped, not independent videos.

## Coordinator-ready artifacts and executed verification

All new evidence is under **`output/archive/TrafficCAM_Alias_Review_20261119/`**:

- `explicit_alias_policy.json`: machine-readable **proposal**, exact two-directory `Motor Bike` rule, exact two-shape `Moterbike` rules, single-point hold, whole-directory holds, geometry/dedup constraints and exact additional-frame allowlist. Unknown labels hold whole frames; global aliases are forbidden. This is an integration input contract, **not a claim that the unchanged shared importer already consumes this schema**.
- `recoverable_frames.json`, `recovery_summary.json`: exact 28-frame/708-box accounting and conditional package totals.
- `all_alias_shapes.json`, `affected_frames.json`, `directory_counts.json`, `build_summary.json`: complete occurrence/geometry/duplicate accounting and independent holds.
- `crop_index.json`, `crops_01.jpg`–`crops_11.jpg`: 128 indexed visual comparisons. Six `*_context.jpg` native overlays plus `Moterbike_single_point_context.jpg` make **18 new JPG evidence files** total.
- Reproducer: **`work/review_trafficcam_aliases.py`**. Executed successfully:

```powershell
.venv/Scripts/python.exe -B work/review_trafficcam_aliases.py build
.venv/Scripts/python.exe -B work/review_trafficcam_aliases.py context
.venv/Scripts/python.exe -B work/review_trafficcam_aliases.py finalize
```

The assertions verify all-shape extent viability for the candidates, candidate image hashes, exact uniqueness and zero selected-image overlap. These are structural/count checks plus the stated visual review, not model evaluation. The coordinator owns importer integration and the full unittest suite; no suite-pass claim is made here. **No training, generated/relabelled ground truth, temporal event labels, mAP or event-quality results were produced.**

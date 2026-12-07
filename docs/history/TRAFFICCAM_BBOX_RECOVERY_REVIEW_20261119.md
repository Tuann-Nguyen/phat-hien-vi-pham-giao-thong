# TrafficCAM bbox recovery feasibility — 19 November 2026

## Recommendation and measured result

**Implement an explicit opt-in `bbox-extent-only` conversion policy, retaining `strict-polygon` as the default.** For detection, a self-intersecting contour can still supply a valid, visually appropriate axis-aligned extent. Failing polygon topology should not automatically imply failing bbox geometry. This is a recommendation for a subsequent converter change, backed by a read-only audit, not a new accepted dataset.

On the actual **300 raw pairs / 6,825 shapes**, **74 of the 90 strict-invalid shapes** satisfy the proposed finite, in-bounds, positive-extent bbox policy. However, some share frames with genuinely out-of-bounds shapes, and many frames have unresolved coverage/taxonomy issues. Keeping those holds gives **148 potential full-frame image candidates versus the existing 137: +11 images**, with **2,543 potential target boxes versus 2,273: +270** after exact annotation deduplication. These are research counts, not exported/approved labels or training results.

Two already-excluded recordings also merit documented ROI-crop review: **Nd_O2 viaduct** and **UCF rural junction**. Nine sampled frames across these recordings pass a conservative *existing-annotation crop-boundary* screen; this does not establish complete coverage inside the proposed crops. They are **not included in 148**.

## Evidence, execution and scope

Read `AGENTS.md`, `team/skills/traffic-qa/SKILL.md`, `docs/OUTLINE_TRACEABILITY.md`, `docs/DATA_SELECTION_DECISION.md`, `docs/VIDEO_CAPTURE_GUIDE.md`, `docs/history/TRAFFICCAM_EXPANDED_REVIEW_20261119.md`, `scripts/import_trafficcam.py`, `traffic_violation/geometry.py`, and `work/review_trafficcam_expanded.py`.

Actual inputs:

- `data/raw/trafficcam-expanded-300-v1/acquisition.json` and all 300 original LabelMe JSONs/JPGs under `Fully_annotate/`.
- `output/archive/TrafficCAM_Expanded_Review_20261119/geometry_alignment_audit.json`: earlier all-shape strict results and exact duplicate pairs.
- The same directory's `visual_decisions.json`: existing per-frame semantic holds and scene/split assignments. These are retained as evidence, not silently overridden by numeric feasibility.
- New reproducible reader: `work/trafficcam_bbox_recovery_audit.py`. It emits JSON **to stdout only**, including potential additions, duplicate attribution groups and crop-boundary checks; `--details` includes all 90 strict-invalid shape records and all 300 frame outcomes. Indices are **zero-based positions in the unchanged author JSON**, not object-track identities.

Reproduction commands (the default audit CLI and full test command were executed successfully; the detailed audit was executed in-process as described below):

```powershell
.venv/Scripts/python.exe -B work/trafficcam_bbox_recovery_audit.py
.venv/Scripts/python.exe -B work/trafficcam_bbox_recovery_audit.py --details
.venv/Scripts/python.exe -B -m unittest discover -s tests -v
```

The detailed audit was also invoked in-process with stdout captured in memory to inspect reason/class breakdowns, all out-of-bounds extents and all 58 affected frame outcomes. **600 acquisition hashes/byte lengths rechecked**, strict-invalid indices and duplicate pairs agree with the previous audit. For every strict-valid shape, the proposed normalized bbox equals the existing converter's output within `1e-12`. The full existing suite passed **220 tests in 25.812 seconds**, exit 0. Test output included missing OpenH264 encoder/fallback diagnostics and a Starlette deprecation warning; the suite still passed. This is software verification, not an inference/training experiment or a test of a newly implemented converter policy.

The first audit invocation stopped on an incorrect assumption that all candidate crop images were 1920×1080. The read-only script was corrected to use actual JSON dimensions: Nd_O2 is **1920×1088**, UCF is **1920×1080**. Successful results below use those dimensions.

## 1. Explicit extent-only policy

Proposed policy name: `bbox_extent_only_v1`; proposed CLI spelling: `--geometry-policy bbox-extent-only`. Requirements:

1. Preserve the external source JPEG and original JSON byte-for-byte, with source URL, image/annotation hashes, dimensions, author label and original shape index. Preserve original polygons even when they fail segmentation validation.
2. Require explicit polygon shape type and a list of at least three supplied 2D numeric vertices. Reject booleans, malformed points, NaN and infinity. Duplicate vertices or edge crossings do not by themselves invalidate the *extent*.
3. Require **every supplied vertex** within `[0,W] × [0,H]`, using continuous image-boundary coordinates. No clipping, rounding into bounds, deletion of inconvenient vertices, or point reordering. Validate all shapes, including unmapped classes, for the counts in this review.
4. Compute `left=min(x)`, `right=max(x)`, `top=min(y)`, `bottom=max(y)`; require `right>left` and `bottom>top`. Convert to YOLO `(cx/W, cy/H, (right-left)/W, (bottom-top)/H)`. A valid rectangle is a geometric fact, **not proof that its extrema match the intended object**.
5. Keep a sidecar record per derived box: policy/version, original shape indices, original class, target mapping, strict polygon result/error, `bbox_extent_derived=true`, `segmentation_valid=false` where applicable, `clipped=false`, and review status/evidence. Do not mark the original segmentation repaired or accepted. Keep class exclusions explicit.
6. Require visual extent and coverage/taxonomy review before accepting recovered frames. A crossing contour could join different objects or include a stray extremum; valid numbers cannot resolve that. `LMV -> car` and `MotorBike -> motorcycle` remain provisional reviewed mappings, with author rider/passenger extents retained.

Strict topology remains appropriate for segmentation and monitoring-zone polygons. Do not relax `traffic_violation.geometry.validate_polygon` globally: it protects camera/engine geometry too. The new policy belongs specifically at the dataset bbox conversion boundary. Keep default strict behavior and add separate provenance-aware exact-duplicate opt-in, e.g. `--deduplicate-exact-annotations`.

### Actual 90 failures: segmentation versus bbox

These are the strict validator's **first reported error**, not an exhaustive classification of every topology defect a shape might contain.

| Existing strict error | Shapes | Target classes | Other classes | Extent-only feasible |
|---|---:|---|---|---:|
| Self-intersection | 65 | LMV 15; MotorBike 20 | Pedestrian 23; Tractor 1; Bus 2; Auto 3; e-Rickshaw 1 | 65 |
| Duplicate vertices | 9 | LMV 3; MotorBike 5 | Bus 1 | 9 |
| Out-of-bounds coordinates | 16 | LMV 4; MotorBike 5 | Truck 1; Auto 1; LCV 2; Bus 3 | 0 |
| **Total** | **90** | **52 target occurrences** | **38 other occurrences** | **74** |

All actual shapes passed the proposed numeric/type/finite and positive-extent checks except for the 16 bounds failures. No additional NaN, infinity, malformed point or nonpositive-extent failures were found. Repeated vertices need not change min/max; segment intersections depend on point ordering whereas min/max does not. Thus **invalid segmentation is not equivalent to invalid detection bbox**.

Concrete author-shape examples, pixel extents `(left,top,right,bottom)` rounded here only for readability:

- `Mumbai_1650527303.6345055/frame6`, shape **11 LMV**, self-intersection: **(235.667, 188.219, 284.298, 261.333)** in 352×288. Raw JPG and its contact-sheet overlay show the foreground right-hand passenger car; bbox feasibility is credible despite the crossing contour.
- `BLR_1651660052.1477683/frame50`, shape **0 Bus**, repeated vertices: **(535.000, 679.661, 872.034, 1079.000)** in 1920×1080. This non-target annotation previously blocked the whole frame despite valid extent; frame also has feasible self-intersections at shapes 30 LMV and 45 MotorBike.
- `BLR_1651660263.6075234/frame50`, shape **9 LMV**, self-intersection: **(861.064, 457.580, 900.431, 488.525)**. Same frame also contains five exact repeated annotations, addressed separately below. Raw image and sheet were opened; the distant small-car bbox still warrants native per-object overlay review before acceptance.

### What remains genuinely rejected under this policy

There are **16 out-of-bounds shapes in 15 frames**. Their indices are auditable with `--details`; no tolerance or clipping is used even for subpixel excursions:

| Directory / frame | Shape indices and classes | Bounds issue (approximate excess) |
|---|---|---|
| `BLR_1651660052.1477683/frame24` | 0 MotorBike | bottom +0.790 px |
| `Mumbai_1650527353.472924/frame12` | 10 LMV | top −0.342 px |
| `BLR_1651660263.6075234/frame44` | 43 Truck | bottom +1.508 px |
| `NITK4_1654023496.6530554/frame38` | 1 Auto | bottom +0.617 px, **H=1088** |
| `BLR_1651661583.352623/frame18` | 0 LMV | bottom +0.144 px |
| `BLR_1651661583.352623/frame38` | 30 LCV | bottom +0.392 px |
| `Nd_O_1654057821.4534435/frame24` | 6, 9 MotorBike | bottom +0.013 / +0.266 px |
| `Nd_O_1654057821.4534435/frame44` | 23 MotorBike | bottom +1.237 px |
| `UCF_1651231637.4264545/frame18` | 4 MotorBike | bottom +0.967 px |
| `UCF_1651231637.4264545/frame32` | 4 LCV | left **−2.842170943040401e−14 px** |
| `BLR_1651661629.6099823/frame6` | 43 LMV | bottom +0.073 px |
| `Mumbai_1650527508.1937165/frame6` | 9 Bus | bottom +0.491 px |
| `Mumbai_1650527508.1937165/frame12` | 0 LMV | bottom +0.456 px |
| `Mumbai_1650527508.1937165/frame50` | 7 Bus | left −1.161 px |
| `Mumbai_1650527508.1937165/frame58` | 7 Bus | left −0.956 px |

The UCF frame32 LCV value looks like floating-point boundary noise, qualitatively different from a misplaced full pixel. It is still rejected by the stipulated all-in-bounds/no-silent-clipping policy. If separately considering epsilon snapping later, specify the threshold, source-space units and per-coordinate adjustment provenance explicitly, and rerun the audit; **do not count that extra frame in the present 148**. Similarly, ignoring invalid non-target classes would be a different policy and is not used to increase these counts.

## 2. Reconcile all 58 geometry-excluded frames

**43/58 frames** have no extent failure; **32 of those 43 still have coverage/taxonomy holds**, leaving **11** potential additions. **15/58 frames** still fail bounds; three of those also have semantic holds. This explains why 74 recoverable shape occurrences do not become 74 extra images.

All 58 affected frames are enumerated compactly below. “Pass” means all supplied shapes pass extent checks before semantic acceptance; “held pass” is a subset of pass.

| Publisher directory | Strict-invalid frame identifiers | Pass extent | Held pass | Potential additions |
|---|---|---:|---:|---:|
| `BLR_1651660052.1477683` | 24, 50 | 1 | 0 | 1 |
| `BLR_1651660263.6075234` | 6, 18, 44, 50 | 3 | 0 | 3 |
| `BLR_1651661583.352623` | 18, 38 | 0 | 0 | 0 |
| `BLR_1651661629.6099823` | 0, 6, 38 | 2 | 0 | 2 |
| `Mumbai_1650527303.6345055` | 6, 38, 44 | 3 | 0 | 3 |
| `Mumbai_1650527353.472924` | 12 | 0 | 0 | 0 |
| `Mumbai_1650527433.3939126` | 12 | 1 | 0 | 1 |
| `Mumbai_1650527508.1937165` | 6, 12, 50, 58 | 0 | 0 | 0 |
| `NITK4_1654023496.6530554` | 6, 18, 24, 32, 38 | 4 | 4 | 0 |
| `NITK4_1654023715.0885038` | 6, 12, 18, 24, 44, 50, 58 | 7 | 7 | 0 |
| `Nd_O2_1654062120.812416` | 18, 50 | 2 | 2 | 0 |
| `Nd_O_1654056454.5787134` | 38 | 1 | 1 | 0 |
| `Nd_O_1654057821.4534435` | 6, 24, 44 | 1 | 1 | 0 |
| `Noida_1650519000.2172463` | 6, 12, 18, 58 | 4 | 4 | 0 |
| `Noida_1650519918.915305` | 0, 18, 50, 58 | 4 | 4 | 0 |
| `Noida_1650520396.9300475` | 0, 6, 12, 32, 44 | 5 | 5 | 0 |
| `Noida_1650521289.1884022` | 0, 6, 18, 24 | 4 | 4 | 0 |
| `UCF_1651231637.4264545` | 18, 32, 38 | 1 | 0 | 1 |
| **Total** | **58 frames** | **43** | **32** | **11** |

## 3. Exact duplicates are a distinct issue

The narrow, reproducible deduplication key is **same frame + same author class + identical complete ordered vertex list**. This finds **69 redundant occurrences across five frames**, reducing all-shape occurrences from 6,825 to **6,756** if applied to the entire raw set. It does not detect every reordered/equivalent polygon, near-duplicate box or mislabeled object.

| Frame | Redundant occurrences | Target redundant occurrences | Result after exact dedup + extent checks |
|---|---:|---:|---|
| `Noida_1650519000.2172463/frame32` | 30 | 6 LMV + 8 MotorBike | Still coverage/taxonomy-held |
| `Noida_1650519000.2172463/frame44` | 30 | 5 LMV + 8 MotorBike | Still coverage/taxonomy-held |
| `BLR_1651660263.6075234/frame50` | 5 | 3 LMV + 1 MotorBike | Potential addition; geometry opt-in also needed |
| `Nd_O_1654056454.5787134/frame24` | 1 | 0 | Still coverage/taxonomy-held |
| `Noida_1650520396.9300475/frame58` | 3 | 1 LMV | Still coverage/taxonomy-held |

For BLR frame50 retain attribution groups **MotorBike [7,43], LMV [18,44], LMV [36,46], Bus [38,47], LMV [39,48]**, with the first index used as the derived representative. Reference each group through `annotation_sha256 + original index`, retaining publisher IDs/flags/group_id as source metadata where present. Source indices must not disappear merely because only one YOLO line is emitted.

**Do not deduplicate by IoU, bbox equality or same class alone.** Nearby riders, occluded cars and different polygons with overlapping/equal min/max rectangles may represent different objects. Keep them separate pending object-level review. Never merge different classes. For exact repeated annotation records, preserve all attribution IDs/indices and any differing metadata in the sidecar; do not invent track identities from `group_id`.

Of the 11 proposed additions, **10 need extent-only conversion alone**, and **one (BLR frame50) needs extent-only plus exact dedup**. Dedup alone adds **zero** semantically unheld frames in this acquisition.

## 4. Potential image/box totals, without clearing semantic holds

| Candidate set | Images | Car / LMV-mapped boxes | Motorcycle boxes | Total boxes |
|---|---:|---:|---:|---:|
| Existing diagnostic staging | 137 | 1,338 | 935 | 2,273 |
| Extent + exact-dedup additions | 11 | 157 | 113 | 270 |
| **Potential full-frame pool** | **148** | **1,495** | **1,048** | **2,543** |

Exact additional frame list and target counts:

| Directory | Frames | Additional car / motorcycle boxes |
|---|---|---:|
| `BLR_1651660052.1477683` | 50 | 20 / 14 |
| `BLR_1651660263.6075234` | 6, 18, 50 | 55 / 69 |
| `BLR_1651661629.6099823` | 0, 38 | 34 / 29 |
| `Mumbai_1650527303.6345055` | 6, 38, 44 | 31 / 0 |
| `Mumbai_1650527433.3939126` | 12 | 14 / 0 |
| `UCF_1651231637.4264545` | 38 | 3 / 1 |

Keep inherited splits: **train 100 / val 32 / diagnostic test 16**, still **17 directories / five visual scenes**. No new recording independence is established. Technical-only extent+dedup eligibility is **285/300**; calling all 285 usable would wrongly clear semantic concerns. Mutually exclusive final research accounting is **148 candidates + 137 extent-passing semantic holds + 15 extent-failing frames = 300**. There are **140 semantic holds overall**, including three of those 15 failures.

NITK4 parked motorcycles/cars, Noida parked cars, Nd_O missing parked targets/subtypes, later NoidaSW rider/taxonomy questions and other UCF boundary/utility-vehicle concerns remain unresolved. Recovered frames also inherit tiny-object/occlusion and provisional-taxonomy limits from the expanded review; absence of an existing hold is not independent exhaustive per-object approval.

## 5. Two concrete ROI salvage investigations

### A. Nd_O2 viaduct: remove the unlabelled lower-left parked motorcycle

Evidence actually opened: `output/archive/TrafficCAM_Expanded_Review_20261119/Nd_O2_1654062120.812416_representative.jpg`, its ten-frame `_sheet.jpg`, and raw `Fully_annotate/Nd_O2_1654062120.812416/frame0.jpg`. The shadowed parked motorcycle fragment sits on the extreme lower-left boundary, while the lane and labeled foreground van/rider are farther right. A **candidate crop `(192,0,1920,1088)`** removes the leftmost 10%, leaving **1728×1088**. This is a detector-image proposal; it is not approval to remove event-relevant context from video.

Automated checks against **all author extents in all ten sampled frames**:

- No existing annotated extent intersects the crop edge in frames **0, 18, 32, 38, 50, 58**: six low-complexity crop-review candidates. Frame0 retains all 20 author shapes wholly inside.
- Frame18 has a repeated-vertex MotorBike polygon; frame50 has a self-intersecting MotorBike polygon. Both pass bbox extent policy, so cropping alone is not their only required transformation.
- Frames **6,12** intersect **Auto shape 0**; frame **24** intersects **MotorBike shape 17**; frame **44** intersects **MotorBike shape 15**. Hold these under a no-partial-object crop policy until a deliberate truncation policy and visual review exist.
- Frame50 MotorBike **16** and frame58 MotorBike **14** lie fully outside the crop: record their intentional exclusion with original indices, not a claim that their original labels were erroneous.

The six candidate frames still need native-resolution cropped-view review for *all visible target coverage*, the parked fragment being completely outside, horizon/occlusion cases and LMV subtype mapping. Their geometry screen does not resolve those questions.

### B. UCF rural junction: remove the unlabelled right-shoulder white Jeep

Evidence actually opened: `UCF_1651230088.9310012_representative.jpg`, its ten-frame `_sheet.jpg`, and raw `Fully_annotate/UCF_1651230088.9310012/frame32.jpg`. The obvious white Jeep is parked on the right shoulder without a polygon; moving motorcycles occupy the remaining road. A **candidate crop `(0,0,1280,1080)`**, **1280×1080**, excludes that shoulder/Jeep while retaining useful left-hand road content.

- Frames **0,12,32** have no author extent intersecting x=1280: three low-complexity crop-review candidates. Frame0 keeps three shapes inside (two MotorBike and one LCV); frame32 keeps four MotorBike shapes inside. Wholly outside author objects must be listed as explicit crop exclusions.
- Frames **6,18,24** intersect a labeled MotorBike; frames **38,44,50,58** intersect a Truck. These seven fail the conservative all-shape boundary screen, even though Truck is unmapped. They should not be silently fixed by clipping/dropping boxes.
- The raw frame32 view makes this a particularly concrete first crop-review example: four moving motorcycles remain left of the proposed boundary, and the parked Jeep is farther right. Still inspect the complete crop at native resolution for uncovered targets and class semantics before approval.

These are **two recordings in existing scene groups**, not two new independent scenes. Start with Nd_O2 frame0 and UCF frame32; review the remaining seven simple candidates only if the proposed crops actually solve the observed coverage defect. **Zero crop images have been accepted or generated by this audit.** Do not add nine crops to the approved count or count both full-frame and crop variants as independent data.

### Required crop transformation/provenance

Use integer source-pixel crop rectangle `(x0,y0,x1,y1)` and output dimensions `W'=x1-x0`, `H'=y1-y0`. For wholly retained labels translate each original point to `(x-x0,y-y0)`, derive min/max there, then normalize with **W',H'**, not the old dimensions. Example for Nd_O2: `cx'=(cx_pixels-192)/1728`, `bw'=bw_pixels/1728`, with y normalized by 1088. For UCF use width 1280 and height 1080.

Keep the original image/JSON unchanged plus derived-image hash, parent hash, crop rectangle/dimensions, policy version, retained/excluded/partial original indices, transformed box values and visual-review evidence. Wholly outside labels are explicit crop exclusions. For this first pass **reject a crop candidate with any boundary-intersecting author extent**; do not leave a visible target fragment unlabelled or quietly retain an out-of-crop box. Any later partial-object policy needs explicit geometric intersection/box transformation and visual checks. Crops and their source frames/recordings stay in the same scene/source split; parent IDs/hashes must prevent variant leakage even though crop byte hashes differ. This is not automatic labeling of the missing parked vehicles.

## 6. Actionable handoff

1. Implement the narrowly scoped opt-in geometry and exact-annotation dedup policies with transformation sidecars and atomic new-version publication. Keep strict mode unchanged by default. Verify self-intersection/repeated vertices with unchanged correct extents, nonfinite/out-of-bounds/zero extents refusing publication, and duplicate attribution preservation without collapsing distinct overlapping objects. These are future acceptance checks, not claims that the converter is already changed.
2. Review native box overlays for the **11 listed full-frame additions**, including non-target causes and the small BLR car, and run the normal dataset/provenance validators before staging a new version. Do not fabricate acceptance from this feasibility pass.
3. Trial the two specified crops with complete label transforms and visual review; prioritize the nine simple boundary-screen candidates. Keep the rest held unless an explicit additional policy is justified.
4. For meaningful scale growth beyond +11, prioritize author-labeled frame sampling in verified-coverage recordings and additional verified original videos. The potential 148 still leaves **1,852 images** against the H02 2,000-image target. H02 requires **at least 20 source VIDEOS, not 20 scenes**; directory names alone do not establish original video/session independence. Preserve existing source grouping until parent/session relationships are verified.
5. Retain TrafficCAM / Math-ML-X author attribution and separate author-derived labels from the existing **30-image student manual batch**. This recovery requires no expansion of that student workload and no author-letter prerequisite; retain license terms as `unknown` where unverified rather than inventing permission.
6. Detection boxes/crops do not supply temporal event GT, FPS, source seconds, identity tracks, valid travel direction, or the real signal-to-lane association needed for red-light events. Verify those on continuous source video separately. No training, new metrics, accepted-label export, data edits or converter/shared-document edits were performed in this assignment; only this report and its read-only audit script were added.

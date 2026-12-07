# TrafficCAM source/session split decision — 19 November 2026

## Decision and practical recommendation

**Retain `data/staging/trafficcam-combined-review-v1/` (2,257 images) as the diagnostic pilot dataset, with its existing 2,045 / 137 / 75 split explicitly disclosed as a ratio exception. No `trafficcam-experiment-v1` package was created: new package count = 0.**

The requested target remains **70/15/15 by source video/session**. A scene-disjoint split is **not** a mandatory H02 condition. A camera can occur in different splits when demonstrably distinct source recordings/sessions support it. This investigation did not establish such a boundary within any selected camera family. The six groups below are conservative review-inferred leakage units; they are **not six recovered original session IDs**, nor proof that a camera has only ever had one session.

For a useful initial detector experiment, the recommended limited waiver is: use the existing grouped split, disclose **90.607% / 6.070% / 3.323%**, train the two proposed lightweight detectors with the same split, select settings on validation only, and report the reviewed test as **diagnostic**. This is a proposed pilot-use exception for the coordinator/student to record, **not approval already obtained, a modification of the proposal, or a claim that all dataset acceptance conditions are resolved**. Current `ready_for_training=false` status is preserved. This task ran no training.

Main/final evaluation still needs independently reserved source/session evidence and temporal event ground truth. Already inspected test imagery cannot be relabelled as an unseen final test. The student's existing 30-image supplementary manual batch stays separate; no additional manual-labeling workload is assigned here.

## Inputs and authoritative scope

- Read `AGENTS.md`, project development/QA skills, `docs/OUTLINE_TRACEABILITY.md`, `docs/DATA_SELECTION_DECISION.md`, `docs/VIDEO_CAPTURE_GUIDE.md`, and the latest `docs/history/TRAFFICCAM_FIRSTFRAME_REVIEW_20261119.md`.
- Read the actual proposal XML from `output/H02.DTC235200800.Nguyễn Đắc Tuấn.CN CNTTK22A.docx`; a read-only text snapshot is in the new review output. PI 1.2 requires source-video/recording-session separation; all cuts of one video stay together. The user-specified 70/15/15 target is retained. No change to CLO/PI, report structure or template headers.
- Current manifest: `data/staging/trafficcam-combined-review-v1/sources.csv`, **2,257 rows / 1,029 publisher directory IDs / 6 visual families**.
- Manifest SHA-256 before investigation: `08d4a8588a70c34c9d4e2e4cd45bdda996af0677fba64d752b78a1c112f67e47`. The decision step rechecked the same hash.
- Source roots: `data/raw/trafficcam-full-v1/Fully_annotate/` and `data/raw/trafficcam-firstframes-v1/FirstFrame_annotate/`. Author attribution remains TrafficCAM / Math-ML-X; license remains `unknown`.

## Actual source investigation

### Coverage and metadata

1. Inventoried **all 1,029 selected publisher directories** and opened **all 29 clock-strip sheets**, one representative original external JPG per directory, labelled with its inventory index/ID. These are media-derived camera overlays, not numeric suffixes interpreted as dates.
2. Opened **all six whole-frame scene sample panels**, each showing selected representative positions across its inventory. Their second column is the last selected manifest row of the same directory (lexical manifest order, **not** a claimed temporal endpoint).
3. Independently enumerated raw JPGs in **all 49 selected full-annotation directories**: **30 JPGs each**, with numeric frame indices saved in `full_clip_inventory.json`. Opened **all three endpoint sheets** showing the actual numeric-first/numeric-last raw image for each directory. Raw frames excluded from the detector selection remain excluded; endpoint inspection is grouping evidence only.
4. Inspected JPEG EXIF and top-level author JSON metadata for **all 2,257 selected images**. **Zero have EXIF metadata.** All author JSONs contain only `version`, `flags`, `shapes`, `imagePath`, `imageData`, `imageHeight`, `imageWidth`; all `flags={}`. No original parent-video/session identity, capture timestamp, source FPS or clip offset is supplied by these fields.
5. Screened selected images for visual similarity within each scene using 24×14 RGB mean absolute difference, then opened **15 actual side-by-side panels** spanning same-directory, cross-directory and full/first comparisons. The screen is an example finder, not a calibrated duplicate classifier or exhaustive near-duplicate clearance. For each left image only its eight nearest later images are retained before category selection; it does not guarantee a global nearest pair for every category.

All visual work is **OpenCode agent review**, not human sign-off, exhaustive object annotation review, or new temporal GT. Camera clocks are literal display evidence: calendar format, accuracy and timezone are not independently verified. Dates below are retained exactly as displayed rather than silently converting MM-DD/DD-MM conventions. All sample times are observed examples, not a claim to have transcribed every frame's clock or proven continuous recording coverage between them.

### Grouping evidence and decision

| Review-inferred leakage unit | Images | Publisher directories | Full directories | Observed clock/source evidence | Decision |
|---|---:|---:|---:|---|---|
| BLR blue-white underpass, undated source family | 867 | 174 | 26 | No visible clock in reviewed originals. Stable striped walls, framing and lighting. `near_pair_02.jpg` shows essentially the same traffic arrangement across differently named full/first directories. | Keep together because session boundaries are unavailable and source reuse is visible; not because every same-camera image must intrinsically share a split. |
| Mumbai Urse camera-day `11-05-2017 Sun` | 916 | 692 | 10 | Morning around 08–09h, afternoon around 14h, evening around 17h, all showing the same literal date. Full-directory endpoints include 17:00:29–17:04:05; differently named first-frame evening content overlaps it. | Keep camera-day together. Morning/afternoon/evening are observable temporal blocks, **not verified independent sessions/parent videos**. |
| Viaduct camera-day `04-03-2019 Wed` | 232 | 104 | 5 | Same viaduct geometry and Camera 01. Full 12:30:16 versus first 12:30:19 in `near_pair_08`; other first-frame IDs show 12:43:19 and 12:43:25. | Keep camera-day together; source intervals overlap/abut across releases and there is no supported session boundary. |
| NoidaSW zebra/yellow-mast undated source family | 137 | 26 | 5 | No visible date/clock. Full/first releases match geometry, lighting and haze; vehicle arrangements differ. | Keep source family together. Different traffic is not enough to infer a new recording session. |
| NT2 / NT4_O3 planted-median camera-day `05-06-2019 Mon` | 30 | 30 | 0 | Same Camera 01, median, lamps and trees. NT2 examples 10:39:03, 10:41:45, 10:45:10; NT4_O3 examples 10:52:27, 10:58:18. | Keep short morning camera-day block together despite prefix changes. |
| UCF rural-junction camera-day `03-03-2021 Wed` | 75 | 3 | 3 | Raw clip endpoints 08:50:38–08:50:40, 09:10:02–09:10:04, 09:15:55–09:15:57. | Keep three samples together; a roughly 25-minute spread does not establish independent recording sessions. |
| **Total** | **2,257** | **1,029** | **49** | | |

The table reports **selected** content, not all raw TrafficCAM media. `publisher_directory_inventory.csv` contains every exact ID, source directory, selected full/first counts, representative path and original split. `session_group_decisions.json` supplies the inferred group IDs and reasons. Original parent IDs remain explicitly `unknown`.

### Concrete reuse/adjacency evidence

Paths below are relative to `data/raw/`; panels are in `output/archive/TrafficCAM_Split_Review_20261119/`.

- **Mumbai full ↔ first source overlap (`near_pair_05.jpg`):**
  - `trafficcam-full-v1/Fully_annotate/Mumbai_1650527395.9128385/frame0.jpg`
  - `trafficcam-firstframes-v1/FirstFrame_annotate/MB_LR_EV1658806249.5732198/frame0.jpg`
  - Both show `11-05-2017 Sun 17:02:03` and the same Shalimar truck, red car and white-van arrangement. Different encoding/dimensions and byte hashes do not create an independent source.
- **BLR probable re-extracted overlap (`near_pair_02.jpg`):**
  - `trafficcam-full-v1/Fully_annotate/BLR_1651660179.8008435/frame58.jpg`
  - `trafficcam-firstframes-v1/FirstFrame_annotate/BLR_1651661705.5344117/frame0.jpg`
  - Essentially the same vehicle and pedestrian arrangement with no clock. This supports source reuse, without inventing an original parent ID or asserting exact pixel identity.
- **Viaduct temporally adjacent full ↔ first (`near_pair_08.jpg`):**
  - `trafficcam-full-v1/Fully_annotate/Nd_O2_1654062407.4655714/frame8.jpg`: `04-03-2019 Wed 12:30:16`.
  - `trafficcam-firstframes-v1/FirstFrame_annotate/ND_O3_1657254841.447545/frame0.jpg`: same date, `12:30:19`.
  - Same camera scene and nearby traffic sequence, despite very different publisher suffixes.
- **Within-clip adjacency:** BLR `frame32/frame34`, Mumbai `frame50/frame52`, viaduct `frame14/frame16` and UCF `frame6/frame8` show near-identical or slightly moved traffic. The 30 images per full directory are not 30 independent videos or sessions. Filename spacing does not supply source FPS or seconds.
- Cross-publisher panels 01, 04, 10, 11, 12, 14 also show why a static background alone is insufficient to declare duplicates: vehicles differ. Their exact observations are recorded in `near_duplicate_visual_review.json`.

## Why time-of-day labels do not resolve the split

Mumbai provides real evidence of separated **time blocks**, so this review does not lump it together merely because the camera is the same. However, it has no dated second session or original-video mapping: the blocks could be cuts from one day-long source. The evening full/first collision demonstrates that release paths and export IDs are not independent acquisition boundaries. Splitting at 09h/14h/17h would require a separate **temporal-block protocol waiver** acknowledging potential shared-parent recording, not a claim of compliance with the fixed source/session condition.

For the viaduct, planted median and UCF, observed within-day blocks are short and consistent with a common recording/day source. BLR/NoidaSW lack clocks; there is no positive evidence for a second session. This is uncertainty handled conservatively, **not proof that each family is one original recording**. A later verified different-day/session recording from one of these same scenes can be assigned across splits.

## Quantified ratio feasibility

Enumerated **all 729** train/val/test assignments of the six indivisible leakage units; **540** have all three splits nonempty. Count basis is selected images. `all_group_assignments.json` retains every nonempty assignment and its squared ratio error and maximum percentage-point deviation.

**No assignment is within ±5 percentage points of 70/15/15.** The minimum possible maximum deviation is **8.99867 percentage points**. The least-squared-error solutions are symmetric in validation/test:

| Split | One closest assignment | Images | Ratio |
|---|---|---:|---:|
| Train | BLR + Mumbai | 1,783 | 78.9987% |
| Validation | NoidaSW + planted median + UCF | 242 | 10.7222% |
| Diagnostic test | Viaduct | 232 | 10.2791% |

Swapping validation/test gives the same distance. This is a **calculated candidate, not an emitted dataset or recommended unseen test**. It moves previously reviewed train material into diagnostic test and the previous UCF test into validation. Six groups still provide weak uncertainty/generalization evidence. The two large groups alone contain **1,783/2,257 images**; moving either whole group to a 15% evaluation split overshoots severely. Exact integer equality to 70/15/15 is not the issue; practical approximation also fails with all current images retained.

### Practicable pilot exception and route to the target

- **Recommended now:** retain the conservative existing splits for an explicitly limited pilot. This preserves provenance and existing split history and allows useful detector preparation/experiments under the documented ratio exception. Both models must use identical manifests; report per-class boxes and group counts, and interpret metrics as diagnostic. The small UCF test and scene shift limit conclusions. No independent event-quality claim follows from image detection scores.
- **If coordinator chooses a more balanced diagnostic comparison:** the 1,783/242/232 candidate above is fully group-respecting but still requires a ratio exception and an explicit new version. This review has not emitted or silently activated it.
- **Concrete additive route without changing the current train membership:** adding **301 validation + 364 test = 665 independently sourced holdout images** gives **2,045 / 438 / 439 = 2,922** images, approximately 70/15/15. This is arithmetic planning, not acquired data or a guarantee that an image quota yields independent videos. Use author-provided labels and verifiable separate source sessions, possibly the same camera on independently established recordings/days; select diverse sources rather than padding adjacent frames. No increased student manual batch is implied.
- Preserve the 70/15/15 main-experiment target and disclose the pilot discrepancy rather than inventing capture dates, random-splitting correlated frames, duplicating images or discarding useful data merely to manufacture percentages.

## New deliverables and reproducibility

Owned paths only:

1. `work/review_trafficcam_split.py` — inventory, metadata/appearance investigation, exhaustive ratio calculation and executed checks.
2. `output/archive/TrafficCAM_Split_Review_20261119/`:
   - `input_snapshot.json`, `publisher_directory_inventory.csv`, `metadata_audit.json`, `full_clip_inventory.json`.
   - `clocks_01.jpg`–`clocks_29.jpg`; six `trafficcam_*_samples.jpg`; `full_endpoints_01.jpg`–`full_endpoints_03.jpg`.
   - `near_pair_00.jpg`–`near_pair_14.jpg`, `near_duplicate_candidates.json`, `near_duplicate_visual_review.json`.
   - `session_group_decisions.json`, **2,257-row `image_session_review_manifest.csv`**, `all_group_assignments.json`, `ratio_feasibility.json`, `review_validation.json`.
   - `proposal_text_snapshot.txt`, `executed_checks.json`.
3. This new decision document.

The review manifest retains all original source-manifest fields and adds explicit publisher-ID, review-inferred leakage-group, unknown original-parent/session, reviewed-evaluation and recommended-pilot-split fields. It is an **audit manifest**, not an imported experiment package or a relabeling of the original `source_group` as a known session. Images, labels, author annotations and existing manifests remain at their original paths.

Executed preparation commands:

```powershell
.venv/Scripts/python.exe -B work/review_trafficcam_split.py inventory
.venv/Scripts/python.exe -B work/review_trafficcam_split.py investigate
.venv/Scripts/python.exe -B work/review_trafficcam_split.py decision
.venv/Scripts/python.exe -B work/review_trafficcam_split.py checks
```

The first `investigate` attempt exceeded its 120-second tool timeout before producing investigation artifacts; a rerun with a 600-second allowance completed. All stages read source media and write only the new owned review directory. No acquisition, training, shared-script edit, image/label conversion or old manifest rewrite was performed.

Check results are recorded with exact commands/stdout/stderr in `executed_checks.json`; see the final check summary below. The decision's independent checks confirm 2,257 unique selected hashes and no source-directory/scene/hash leakage in the retained pilot assignment, and the original manifest hash remains unchanged. This is not a claim of exhaustive visual deduplication or temporal session independence.

### Final executed check summary

| Check | Actual result |
|---|---|
| YOLO label CLI on existing combined package | **Exit 0; valid=true; 43,807 boxes; zero errors** |
| Source manifest / YAML CLI | **Exit 0; valid=true; 2,045 / 137 / 75 images; zero errors** |
| `.venv/Scripts/python.exe -B -m unittest discover -s tests -v` | **Exit 0; 231 tests passed in 91.761 seconds** (98.599 seconds including subprocess overhead) |
| Original manifest hash after all checks | **Matches the input snapshot** |

The first checks invocation successfully ran both validators but stopped when Windows console encoding could not print Vietnamese validator prose. The review runner's console output was changed to ASCII-escaped JSON, then all checks completed. This was a reporting-wrapper failure, not a validator or application-test failure. The final complete run is retained in `executed_checks.json`.

Retained pilot counts, inherited from the unchanged source package and validated above:

| Split | Images | Car boxes | Motorcycle boxes | Review-inferred leakage groups |
|---|---:|---:|---:|---:|
| Train | 2,045 | 25,248 | 17,307 | 4 |
| Validation | 137 | 495 | 424 | 1 |
| Diagnostic test | 75 | 95 | 238 | 1 |
| **Total** | **2,257** | **25,838** | **17,969** | **6** |

These are available author-label counts, not model measurements. Neither the 1,029 directory IDs nor the six conservative groups establish the number of independent original source videos; neither image labels nor these clock examples establish red-light/wrong-way event GT, source cadence or event timestamps.

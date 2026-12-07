# TrafficCAM first-frame review and combined package — 19 November 2026

## Delivered result

**Built and validated `data/staging/trafficcam-combined-review-v1/`: 2,257 unique external image/YOLO pairs, 43,807 target boxes (25,838 car; 17,969 motorcycle).** All **1,277 prior full-review selections** are retained with the same annotation hashes, source groups and splits. **980 new images** contribute **8,666 car + 3,178 motorcycle boxes**. The image-count target of 2,000 is exceeded by **257**; the remaining numerical gap is **zero**.

This is provisional **agent-reviewed diagnostic staging**, with `ready_for_training=false`, not a final data acceptance or training result. No training or performance experiment was run. The coordinator owns the full unittest suite; this task ran both dataset validators and independent content checks below.

**Coordinator integration check:** full software suite passed **231/231 in 23.678 seconds**. The current 2,045/137/75 split is approximately **90.6%/6.1%/3.3%**, not the proposal's target 70/15/15. Source/session split finalization or additional evaluation sources remain required before the main experiment. Do not redistribute correlated frames randomly to manufacture the ratio. Meeting the image count does not complete every PI 1.2 requirement.

| Split | Prior images | New images | Combined images | Car boxes | Motorcycle boxes | Publisher directories | Grouping units |
|---|---:|---:|---:|---:|---:|---:|---:|
| Train | 1,086 | 959 | 2,045 | 25,248 | 17,307 | 1,000 | 4 |
| Validation | 116 | 21 | 137 | 495 | 424 | 26 | 1 |
| Diagnostic test | 75 | 0 | 75 | 95 | 238 | 3 | 1 |
| **Total** | **1,277** | **980** | **2,257** | **25,838** | **17,969** | **1,029** | **6** |

The import report's `source_videos=1029` is a count of **publisher directory identifiers**, not 1,029 verified independent original videos. H02's >=20-video condition concerns source **videos**, not camera scenes. Parent recording/session independence, continuous cadence and event ground truth remain separate unresolved gates. The student's 30-image supplementary manual batch is unchanged; author labels do not count as student work.

## Inputs, provenance and actual visual work

- New raw input: `data/raw/trafficcam-firstframes-v1/FirstFrame_annotate/`, **2,024 external JPG/LabelMe JSON pairs**, one first frame per directory. Actual dimension counts: 1,016 at 1920x1080; 704 at 1056x864; 225 at 1920x1088; 79 at 1280x720. The Mumbai first frames are 1056x864 encodings of visibly low-detail imagery; higher dimensions do not imply new native detail.
- Acquisition evidence: `acquisition.json`, `pair-plan.json`, and all 2,024 `pairs/*.json`. Three partition Drive URLs are retained per selection row and per audit record. Attribution: **TrafficCAM / Math-ML-X, original author annotations**. License stays **unknown**; this is internal academic preparation, without an author-letter prerequisite.
- Prior input: `output/archive/TrafficCAM_Full_Review_20261119/selection.csv` and the existing 1,277-row full staging manifest. Previous reviewed holds were reused as evidence; no prior selected image was removed or overridden.
- Generated and **opened all 57 polygon-overlay contact sheets**, 36 positions/page (last page eight), covering all **2,024 actual images**. Thumbnail cells are up to 384x216, arranged on 2304x1570 sheets; aspect ratios are retained.
- Generated native labeled external/embedded representatives for 30 indices. Opened native scene representatives covering every visual grouping and novel/questionable views; opened both sides for **all seven high-difference mismatches**, and the two largest-difference retained new pairs. The work is **OpenCode agent batch review, not human sign-off or exhaustive native object-by-object checking**. Small/distant and occluded objects remain review limits.
- The package scope note and all new manifest review notes explicitly describe that level. `labels_reviewed=true` means provisional agent review here. The importer's generic human-review prose must not be presented as proof of a human reviewer.

## Geometry, integrity and image alignment

All **4,048 new source files** were freshly hashed and length-checked against acquisition pair records. Every external image decodes as JPEG; external/embedded/JSON dimensions and `imagePath` basenames agree for **all 2,024** pairs. No integrity exclusions were needed.

Every author shape, including unmapped non-targets, was independently checked: **34,080 shapes**, **300 strict-invalid shapes in 239 images**, **48 extent-invalid shapes across 46 images**. The extent check requires an explicit polygon, >=3 numeric finite 2D points, every coordinate within the actual continuous image boundary, and positive min/max width and height. Strict-invalid but extent-valid polygons may supply detection boxes; they are not accepted as repaired segmentation. Complete author-record duplicate occurrences in the new raw input: **zero**.

Raw class occurrences: MotorBike 9,287; LMV 13,857; Bus 854; Auto 2,019; LCV 536; Pedestrian 4,133; Truck 1,367; Tractor 37; Bike 352; e-Rickshaw 1,638. **274 frames containing `Bike` are excluded whole**, including overlaps with other holds. `Motor Bike`/`Moterbike` do not occur in this new batch; prior alias holds remain preserved. No alias integration or silent target dropping was introduced.

External/embedded RGB MAE ranges **0.86850–31.96731**; retained new pairs range **0.87542–3.64678**. Native paired inspection of retained indices 1783 and 1825 shows matching vehicle positions with encoding differences. MAE is a screening measurement, not a general alignment proof.

**Seven genuine external-versus-embedded frame mismatches were visually confirmed and held whole**, even where geometry and dimensions pass:

| Audit index | Directory | Observed evidence |
|---:|---|---|
| 386 | DR_O2_1657777370.29187 | Truck/auto polygons lie on empty external road; embedded vehicles occupy them. |
| 722 | MB_LR_8am1658898650.488502 | External clock 08:39:26 versus embedded 08:38:25; car/truck positions differ. |
| 773 | MB_LR_EV1658806252.0059075 | External clock 17:01:22 versus embedded 17:01:00; foreground car polygons empty externally. |
| 1571 | NDO_night1658711916.0850766 | Night positions differ, including foreground auto; also fails daylight/coverage gates. |
| 1868 | NT4_O2_1657986882.6509311 | External 11:58:04 versus embedded 11:57:58; moving vehicles displaced. |
| 1872 | NT4_O2_1657986901.0381384 | External 11:58:28 versus embedded 11:58:22; empty-road target polygons. |
| 1995 | SW_O1_1656878713.271458 | Foreground target polygons do not coincide with external cars/motorcycles. |

No switch to embedded media, relabeling, polygon repair or original-file edits was performed. Conversion actually used the existing importer with **`bbox_extent_only=True`, `deduplicate_exact_shapes=True`, `map_motorbike=True`, `confirm_lmv_car=True`**. Original source bytes, complete shape metadata and transformation indices are preserved. Deduplication uses full author-record equality, not IoU, box equality or proximity.

## Exclusions and scene grouping

**1,044 of the 2,024 new images are excluded.** Primary outcomes are mutually exclusive, in script precedence order:

| Primary outcome | Images |
|---|---:|
| Selected new | 980 |
| Invalid bbox extent | 46 |
| Night/daylight uncertain | 115 |
| External/embedded frame mismatch after earlier gates | 6 |
| Unmapped possible target label | 217 |
| Coverage/taxonomy hold after earlier gates | 640 |
| Exact duplicate of an already selected image | 20 |
| **Total** | **2,024** |

Overlapping exclusions: extent 46; night/daylight 123; actual frame mismatches 7; unmapped Bike 274; coverage/taxonomy 942; selected-image duplicates 20. These overlap and must not be summed. Raw first frames have **2,020 unique byte hashes / four duplicate occurrences**. Existing selected full images take priority over identical first frames; remaining eligible first frames are deduplicated in deterministic image-path order. Final combined hashes are all unique.

Visual matching uses fixed road geometry, signs, median, fencing, buildings, trees and camera framing, **not city-prefix camera inference**:

| Grouping / visual evidence | New raw | New selected | Combined selected | Car | Motorcycle | Combined directories | Split |
|---|---:|---:|---:|---:|---:|---:|---|
| BLR blue-white striped-wall underpass | 166 | 148 | 867 | 15,412 | 14,970 | 174 | Train |
| Mumbai Urse divided highway | 704 | 682 | 916 | 7,931 | 123 | 692 | Train |
| Nd viaduct: parallel pillars, fence and right branches | 150 | 99 | 232 | 1,774 | 2,081 | 104 | Train |
| NoidaSW/SW zebra and yellow signal mast | 32 | 21 | 137 | 495 | 424 | 26 | Validation |
| NT2/NT4_O3 planted-median road and decorative lamps | 31 | 30 | 30 | 131 | 133 | 30 | Train |
| Existing UCF rural junction | 0 | 0 | 75 | 95 | 238 | 3 | Diagnostic test |
| DR/DaDr guardrail/shop road, conservative source family | 258 | 0 | 0 | — | — | — | Held/train grouping |
| NDO yellow-fence road | 560 | 0 | 0 | — | — | — | Held/train grouping |
| NT4_O2 shop/service-lane road | 91 | 0 | 0 | — | — | — | Held/train grouping |
| Nd open boulevard, including misleading Nd_O2 names | 32 | 0 | 0 | — | — | — | Held/train grouping |

Specific conservatism:

- NDO matches the prior Noida yellow-fence scene with persistent unlabelled parked passenger cars. All 560 remain held, including 119 actual night images.
- NT4_O2 matches prior NITK4 shop road with an uncovered parked motorcycle and uncertain parked-car coverage. All 91 remain held. NT4_O3 instead visually matches NT2's planted-median road and is grouped with NT2, not with the shop scene.
- The **Nd_O2** first-frame names change from viaduct to open boulevard at index **1960**. All 32 open-boulevard frames (1960–1991) inherit the uncovered parked-vehicle hold. Names alone would have misgrouped them. Finalization initially caught an incorrect range at the known prior-directory assertion; sheets 55/56 were reopened and corrected before any import.
- The DR/DaDr source family has unresolved unoutlined parked-car/roadside motorcycle coverage on the far shop shoulder. It is held whole, including four actual night views, rather than claiming native labels complete. DaDr index **417** additionally has a `MotorBike` triangle on empty road; no repair was attempted.
- The prior directory-specific viaduct boundary hold and prior BLR taxonomy hold remain inherited wherever the directory matches. New first frames with Bike aliases are held even if other geometry is valid.

The new planted-median camera family is assigned **train** conservatively. Existing source families retain train BLR/Mumbai/viaduct, val NoidaSW and diagnostic test UCF. All first-frame copies of a known directory/group agree with prior assignments. Camera framing changes do not create independent recording claims. Near duplicates and temporally adjacent source content remain grouped, not asserted independent because their hashes differ.

## Reproducibility and executed checks

New owned artifacts only:

- `work/review_trafficcam_firstframes.py`
- `output/archive/TrafficCAM_FirstFrame_Review_20261119/`: `audit.json`, `audit_summary.json`, 57 `sheet_*.jpg`, native/embedded evidence, `scene_review.json`, `visual_decisions.json`, `selection_summary.json`, `new_selection.csv`, combined `selection.csv`, `duplicate_images.json`, `validation.json`.
- `data/staging/trafficcam-combined-review-v1/`: images/labels for all splits, source manifest, import report, original selection CSV, preserved author JSONs, transformations, YAML and review scope.
- This report.

The combined CSV is rooted at **`data/raw`**, with prior paths prefixed **`trafficcam-full-v1/`** and new paths prefixed **`trafficcam-firstframes-v1/`**. Source originals and shared importer were not edited.

Executed:

```powershell
.venv/Scripts/python.exe -B work/review_trafficcam_firstframes.py audit
.venv/Scripts/python.exe -B work/review_trafficcam_firstframes.py representatives <recorded indices>
.venv/Scripts/python.exe -B work/review_trafficcam_firstframes.py finalize
.venv/Scripts/python.exe -B work/review_trafficcam_firstframes.py import
.venv/Scripts/python.exe -B work/review_trafficcam_firstframes.py verify
```

Representatives generated for indices: 0,166,212,386,414,417,420,424,425,650,722,773,1128,1404,1571,1688,1758,1828,1832,1854,1868,1872,1945,1954,1960,1991,1992,1995; then 1783,1825. Not every generated native file was opened; the all-image claim applies to the contact sheets.

Validation actually passed:

1. Manifest-aware label validator: **valid=true, 2,257 images / 43,807 boxes / zero errors**.
2. Dataset/YAML validator: **valid=true, train 2,045 / val 137 / test 75 / zero errors**.
3. Both validator CLIs: **exit code 0**, stdout/stderr retained in `validation.json`.
4. Independently recomputed **every emitted YOLO line** from unchanged source min/max vertices with full-record dedup: class/order/count/values agree within `1e-10`.
5. Every staged image/JSON equals raw source bytes and independently matches SHA-256; every transformation's original shape/index and bbox agree; no clipping or altered coordinates.
6. All prior **1,277** `(image hash, annotation hash, source group, split)` tuples retained; no combined source-directory/group/hash split leakage; no duplicate selected byte hashes.

The numerical image target is now met at diagnostic staging level. Remaining gate work is semantic sign-off at the stated review level, recording/session provenance, genuinely held-out final splits and continuous video review for real signal-to-direction association, event timing and both violation classes. No mAP, event F1, training readiness, human GT, or completed-video requirement is claimed.

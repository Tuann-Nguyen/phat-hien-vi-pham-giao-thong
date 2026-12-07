# TrafficCAM expanded image package — 19 November 2026

## Actual delivery

Built **`data/staging/trafficcam-expanded-review-v1/`** from the complete 300-pair acquisition, with **137 JPEG/YOLO-label pairs and 2,273 boxes: 1,338 car and 935 motorcycle**. This is a usable larger **diagnostic detector staging package**, with `data.yaml`, provenance manifest, preserved author JSONs and selection CSV. No training or performance measurements were performed. `ready_for_training=false` retains the existing diagnostic-review convention; structural validation passes, but this is not final H02 data acceptance.

| Split | Images | Car boxes | Motorcycle boxes | Directories | Visual scenes |
|---|---:|---:|---:|---:|---:|
| train | 90 | 1,186 | 787 | 11 | 3 |
| val | 32 | 133 | 84 | 4 | 1 |
| diagnostic test | 15 | 19 | 64 | 2 | 1 |
| **Total** | **137** | **1,338** | **935** | **17** | **5** |

There are no empty negative images. Deliberately unmapped non-target author shapes in retained frames total 750: Pedestrian 115, Truck 68, Bus 77, Auto 245, LCV 92, e-Rickshaw 53. These remain in preserved annotations. No candidate target was silently dropped to resolve an invalid shape, duplicate or uncertain mapping.

## Evidence and review level

Raw input: `data/raw/trafficcam-expanded-300-v1/`, acquisition status `complete`, 300 image/JSON pairs, 30 publisher directories with ten sampled frames each. Attribution: **TrafficCAM / Math-ML-X, author-provided annotations converted to boxes**, not student-created labels. Source archive URL and member-level SHA-256/byte lengths are retained in `acquisition.json`. License remains `unknown`; public availability does not establish permission. Unknown terms do not block this internal review or introduce an author-letter prerequisite.

Opened **all 30 newly generated contact sheets (all 300 polygon-overlay thumbnails)** using the image-reading tool. Also opened individual labeled native overlays or external/embedded comparisons representing **all eight visual road scenes**. Additional reads inspected the first viaduct recording and the NoidaSW/BLR sheets where coverage/duplicates were questionable. All 30 directories have native representative overlays and paired comparisons available, though not every individual representative was opened.

This is **OpenCode agent batch visual review plus automated full-shape validation**, not exhaustive native-resolution per-object inspection of 300 images, independent human annotation verification, student/advisor approval, or newly invented ground truth. `labels_reviewed=true` appears only on selected rows and means this documented provisional batch review. The existing importer's generic phrase “Human labels_reviewed” must not be interpreted as evidence of human sign-off here. Manifest `review_notes` and package `REVIEW_SCOPE.md` explicitly identify the actual review level.

`LMV -> car` is provisional for the selected visible passenger-car/SUV/MPV examples; `MotorBike -> motorcycle` retains author rider/passenger extents. Neither is universal approval of the publisher taxonomy. Tiny horizon objects, partial boundary objects, occlusions and visible-region polygons remain label-quality limits. Mumbai is only 352×288 and contains no mapped motorcycles in this selection.

## Strict technical audit

`work/review_trafficcam_expanded.py` called the existing `polygon_box` on **every one of 6,825 shapes**, including non-target classes. **90 invalid shapes occur in 58 frames (19.3% of all frames)**. Those whole frames were excluded. No polygon repair, clipping, point reordering, deduplication, or invalid non-target removal was performed.

Exact duplicate-label detection compares **label plus complete ordered polygon points within each frame**. It found 69 repeated shape occurrences across five frames:

| Directory / frame | Exact repeated occurrences |
|---|---:|
| `Noida_1650519000.2172463/frame32` | 30 |
| `Noida_1650519000.2172463/frame44` | 30 |
| `BLR_1651660263.6075234/frame50` | 5 |
| `Nd_O_1654056454.5787134/frame24` | 1 |
| `Noida_1650520396.9300475/frame58` | 3 |

All five whole frames are excluded; BLR frame50 also fails geometry. The earlier BLR all-50-shapes duplication example belongs to another recording, not this acquisition; it motivated the additional check but was not counted again. This exact ordered-point check does not claim to find every geometrically equivalent reordered polygon or every near-duplicate object.

All **600 image/annotation acquisition hashes and lengths match**, all external/embedded/JSON dimensions match, and all imagePath basenames identify their JPGs. All 300 external image byte hashes are unique. Embedded and external encodings differ in bytes and pixels for all 300; per-frame RGB MAE ranges **1.10996–3.74773**. Representative paired comparisons show matching scene/vehicle positions; MAE and matching dimensions alone do not prove alignment for each object in every frame. Selected external JPEG bytes are authoritative and preserved unchanged alongside byte-identical original JSONs.

### Exclusion accounting

| Mutually exclusive primary outcome | Frames |
|---|---:|
| Selected | 137 |
| Invalid geometry | 58 |
| Duplicate labels, after geometry exclusions | 4 |
| Additional coverage/taxonomy uncertainty | 101 |
| **Total** | **300** |

Thus **163 frames excluded**. Overlapping reasons are geometry 58, duplicate labels 5, coverage/taxonomy uncertainty 140; these must not be added as disjoint counts. No daylight exclusions, integrity failures or exact-image-duplicate exclusions were needed. Geometry is a substantial loss, explicitly reported rather than silently fixed.

Coverage/taxonomy exclusions are conservative whole-frame decisions:

- All 40 NITK4 views: uncovered lower-right parked motorcycle and questionable parked-car coverage.
- All 40 Noida yellow-fence views: uncovered parked cars on right; some also have invalid/duplicate polygons.
- All 20 `Nd_O` open-boulevard views: uncovered parked cars/motorcycles and uncertain vehicle subtypes.
- Ten `Nd_O2_1654062120.812416` views: uncovered partial parked motorcycle on lower-left boundary. The later recording `Nd_O2_1654062402.1171637` has no equivalent exposed parked target in the reviewed batch and supplies ten retained train images.
- Ten `UCF_1651230088.9310012` views: clearly visible parked white Jeep lacks polygon.
- Ten `UCF_1651230985.391569` views: uncovered roadside parked motorcycle; utility Jeep LMV mapping also questionable.
- Eight later `NoidaSW_1651003672.0879273` views, frames 12–58: unclear/uncovered upper-road motorcycle coverage, with a green LMV polygon on a rider in frame44. Only frames 0 and 6 retained from this directory.
- `UCF_1651229600.8278725`, frames 50 and 58: uncertain lower-left boundary motorcycle-fragment coverage.

Every frame's full reasons and selected status are in `visual_decisions.json`; `directory_summary.json` separates retained and excluded counts per directory. A coverage exclusion indicates either observed missing coverage or unresolved uncertainty, not a claim of exhaustive per-object error counting.

## Scene grouping and leakage

Actual visual review yields **eight raw scenes**, not 30 independent sources: striped-wall BLR underpass, Mumbai Urse highway, NITK4 divided shop road, Nd_O2 viaduct road, Nd_O open boulevard, Noida yellow-fence road, NoidaSW zebra junction, and UCF rural junction. Repeated road geometry, fixed structures, median/fence/pillars, camera framing and roadside features determine these groups; names/prefixes alone do not.

| Retained scene | Images | Directories | Assignment |
|---|---:|---:|---|
| BLR striped-wall underpass | 39 | 5 | train; same group ID as prior reviews |
| Mumbai Urse highway | 41 | 5 | train; same group ID as prior review |
| Nd_O2 viaduct road | 10 | 1 | train; first recording excluded for coverage |
| NoidaSW zebra junction | 32 | 4 | val; existing assignment preserved |
| UCF rural junction | 15 | 2 | **diagnostic test**, existing assignment preserved |

Related recordings with uncertain independence are conservatively kept in one scene group. `Nd_O` and `Nd_O2` are visibly different roads despite similar identifiers. No selected scene, directory or exact image hash crosses splits; assignments also agree with all existing TrafficCAM staging manifests. This package uses scene-separated splits to prevent these correlated samples leaking; it does not impose a universal requirement that every possible evaluation protocol use completely disjoint scenes. **UCF is not a locked final H02 test** and has already been visually reviewed for source selection.

### Overlap and scaling gap

- All seven earlier diverse-package images occur here, byte-identically and in matching splits.
- One of the earlier five selected BLR images occurs here, also in train.
- Union overlap: **8 images**; **129 selected images are new relative to those staged samples**. Do not concatenate packages and count 149 images without deduplication. The other four earlier BLR images are not automatically appended.
- Against the H02 **2,000 images / at least 20 source videos** requirement, this standalone package lacks **1,863 images**. It contains 17 selected publisher directories and five visual scenes; directory count does not by itself establish original recording independence. **H02 does not require 20 different camera scenes**, and no additional 15-scene requirement is imposed. These nearby frame samples remain temporally correlated.
- Acquire and review additional author-labeled recordings, then expand sampling in recordings with verified coverage; document parent-video/session relationships before counting the ≥20-video requirement. Retain scene groups as a practical leakage precaution when session independence is unknown. Keep the student's existing 30-image supplementary labeling batch; this review does not expand that workload.
- Frame numbers are retained as identifiers, not converted into invented source seconds. This sparse acquisition does not establish source FPS/cadence, tracking identities, signal-direction association, violation timing, or event ground truth. Temporal video acceptance is separate.

## Artifacts and actual verification

- New implementation: `work/review_trafficcam_expanded.py`.
- New evidence: `output/archive/TrafficCAM_Expanded_Review_20261119/`: **90 image artifacts** (30 ten-frame sheets, 30 native labeled representatives, 30 external/embedded comparisons); per-shape `geometry_alignment_audit.json`; `visual_decisions.json`; `selection.csv`; `directory_summary.json`; `duplicate_label_evidence.json`; `staging_validation.json`.
- Actual package: `data/staging/trafficcam-expanded-review-v1/`: `images/{train,val,test}`, `labels/{train,val,test}`, `data.yaml`, `sources.csv`, `import-report.json`, `originals/selection.csv`, `originals/annotations/*.json`, `REVIEW_SCOPE.md`.

Executed from project root:

```powershell
.venv/Scripts/python.exe work/review_trafficcam_expanded.py
.venv/Scripts/python.exe work/review_trafficcam_expanded.py --finalize
.venv/Scripts/python.exe work/review_trafficcam_expanded.py --import-selected
.venv/Scripts/python.exe work/review_trafficcam_expanded.py --verify-staging
```

Import uses the existing `assemble` with explicit selected-frame `map_motorbike=True` and `confirm_lmv_car=True`. A rerun of import requires a new output version. Verification actually invokes both functions and CLIs, with stdout/exit codes preserved:

1. Manifest-aware label audit: **valid=true, 137 images, 2,273 boxes, zero errors**.
2. Training-label CLI: **valid=true, 2,273 boxes, exit 0**.
3. Dataset manifest/YAML function and CLI: **valid=true, train 90 / val 32 / test 15, zero errors, exit 0**.
4. Byte-preservation and exact-hash uniqueness assertions pass; no cross-split source-video/group/hash leakage, including comparison with older staged selections.

Per this assignment, targeted data integrity checks were run; the coordinator owns the full `.venv/Scripts/python.exe -m unittest discover -s tests -v` run. No claim of a new full-suite result is made here. These checks establish conversion/provenance integrity, not semantic perfection, detector mAP, real violation F1, or final PI completion.

# TrafficCAM — acceptance evidence review, 19/11/2026

## Decision

**TrafficCAM remains CANDIDATE / NOT ACCEPTED; `ready_for_training=false`.** This review did not obtain an explicit license for the released images/annotations, an authoritative LMV class boundary, or a clip→camera/session/source-video mapping. Anonymous access, a paper describing research experiments, and a publicly visible repository do not close these evidence gaps.

New useful evidence from publisher history: the deleted `resources/readme.txt` was only a blank line; the initial download guide already contained the current video-directory structure but no licensing/class/provenance terms; its last inspected update changed the split download URL, not those terms. There is no recovered hidden guide in these inspected historical files.

Scope: independent source review, using primary web pages and existing local pilot metadata. Only this new document was authored. No author inquiry was sent. No dataset archive/media was downloaded in this review, no keys were used, and no training/pipeline changes were made. Full software tests belong to the coordinator; this is a documentation-only review.

## 1. Local evidence actually consulted

Read `AGENTS.md`, `team/skills/traffic-development/SKILL.md`, `docs/history/DATA_SOURCE_ACTION_20261119.md`, and the following existing files under `data/raw/trafficcam-review-20261119/`:

- `publisher-download.md`, `publisher-tree.json`, `acquisition.json`;
- `local-inspection.json`, `additional-inspection.json`.

The figures below are **existing pilot evidence**, not a fresh media/geometry audit in this review:

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| Pinned repo tree `5aafc6df5bd2a1eb64270a4043b59f550a36df8e`; download-guide blob `4f85d09153ab5621a71e01f54916fb848bd805a0` | Traceable publisher instructions | A license for data or an annotation manual |
| Fully annotated ZIP central-directory inventory: 2,340 JPG/JSON name pairs, 78 video directories, 30 pairs each | Remote member names and grouping | 2,340 accepted daylight images, distinct cameras, or 78 independent original recordings |
| Actual split inventory: supervised train 2,264 (240 fully + 2,024 first-frame); val 210; test 1,530; leave-out 360 | Released split paths; no shared video-directory names among these four lists | Camera/session independence or lack of visual duplicates |
| `Fully_annotate/BLR_1651660052.1477683/frame0.json` | LabelMe-style polygon shapes; 20 `LMV`, 16 `MotorBike`, other labels; 50 null `group_id` values | Class definitions or persistent tracking identities |
| Existing visual inspection records a daylight 1920×1080 sample, passenger-car/SUV-like LMV and MotorBike polygons including riders/scooters | One sample's observed appearance | Full-class semantics, general rider policy, footage cadence or stationary-camera verification over time |
| `license_guide_members=[]` in acquisition manifest; no guide/license in pinned repo tree | No matching document found in those inspected listings | Proof that no terms exist elsewhere, especially in uninspected first-frame archives |

Pilot sample identifiers for handoff: JSON SHA-256 `ee6e4815dc48cd9b71e2bf5acc42f3da648fa2749c4e8bd631544e28a293e84f`; external JPG SHA-256 `4dbe982900c482f76a2e5ac53b0f2c0ea2a9b1e2d6ecf58b8dc3a170489f739e`. The different embedded JPEG is not an extra independent sample. Hashes are read from the existing manifest, not recomputed here.

## 2. Rights: what primary sources actually say

The project site [S1], its HTML source [S2], and pinned download instructions [S3] provide the paper, Drive downloads, images, citation and acknowledgements. **None supplies an explicit data-use license or written permission covering the images and annotations.** Instructions saying the dataset “can be downloaded” establish distribution/access, not the requested scope of reuse and derivative annotations.

The arXiv record [S4] labels its license link **“Rights to this article”** and points to the arXiv nonexclusive-distribution license. The HTML paper [S5] likewise identifies an arXiv perpetual non-exclusive license. These statements concern the article; they are not evidence that the separately released CCTV frames/annotations are CC-licensed or licensed for H02 training, conversion, thesis figures, redistribution or model-weight release.

The live GitHub `/license` API request returned **403 in this review** [S12]. This is an access failure, not a new 404/no-license finding. The earlier action document records a prior `license=null`/404 observation; this review instead relies on the inspected tree/files and absence of an explicit grant in their contents. No code license was discovered or applied to the dataset.

The paper acknowledges **KritiKal and Christina Runkel for insightful discussion**. That acknowledgement does not identify the CCTV rights holder, establish ownership of footage, or grant downstream rights. Do not infer collection/redistribution authority from it.

**Concrete missing evidence:** an attributable publisher/rights-holder statement naming TrafficCAM release(s) and specifying terms separately for frames/source videos and annotations; permission for non-commercial academic training/evaluation, polygon→bbox derivatives and thesis illustrations; redistribution/derived-label/model conditions and required attribution. A URL/version or dated written response must be retained. If source footage carries separate restrictions, those need to be identified too.

## 3. LMV and annotation guide

Paper §3.2 [S5] lists Motor Bike, Bus, **LMV**, Auto, Bike, LCV, E-rickshaw, Tractor, Truck and Pedestrian. It does **not expand LMV or define which vehicle types belong to it**. Its sentence “The most common types of cars on Indian streets have been included under this category” follows a general category-selection discussion; it does not unambiguously define LMV and its exclusions. It is insufficient for approving `LMV→car`.

An external dictionary/legal expansion of LMV, even if “light motor vehicle” is plausible, would not establish this dataset's annotation convention. Preserve the original class string until author evidence resolves it.

The actual sample string `MotorBike` differs from the paper's display name “Motor Bike.” Existing visual evidence supports riders and motor scooters being included in some sample polygons, but no inspected primary text provides a dataset-wide rider/occlusion policy. `Bike` and `Motor Bike` are separate published categories; the local sample contains no `Bike` instance.

Paper §3.2 explicitly says annotations cover **“moving traffic vehicles and pedestrians on the main road.”** Thus full-frame exhaustive detection labels cannot be assumed. Needed clarifications:

- LMV inclusion/exclusion for passenger cars, taxis, SUVs/MPVs, vans/minivans, pickups and small commercial vehicles; distinction from LCV/Auto/Truck;
- whether MotorBike includes scooters/mopeds, rider and passengers, and how parked or riderless motorcycles are treated;
- visible-only versus amodal polygon extent, truncation/occlusion and tiny-object conventions;
- whether temporarily stopped/queued vehicles are included; how main-road/ignored regions and unlabelled visible objects are represented;
- which image rendition annotation geometry refers to when embedded `imageData` and external JPG differ.

Acceptance needs a publisher class guide or explicit answers plus a small cross-scene audit; one attractive sample cannot validate a whole-class remap. Coverage may require an explicit region/ignore policy before a detector experiment can be interpreted.

## 4. Provenance and time: confirmed versus missing

**Confirmed as publisher claims:** project abstract and paper §3.1 [S1, S5] describe stationary traffic cameras in eight Indian cities, varied resolutions and day/night/fog. Paper §3.1 says the benchmark split is at **video level**, preventing frames from the same video entering multiple splits. Download instructions [S3] organize frames under `<Video_ID>` and enumerate even filenames `frame0`…`frame58`.

**Not supplied by the inspected sources:** a stable camera/view ID per directory; recording-session or original parent-video ID; original recording date/time with timezone; source-video offsets/duration/FPS; extraction interval and treatment of dropped frames; an explanation of the numeric suffix or a guarantee that each directory is an independent acquisition.

For example, existing split metadata names `Mumbai_1650527402.451182` in test and `Mumbai_1650527391.6790254` in validation. This establishes two distinct path names with a shared city prefix only. Neither the nearby numbers nor the shared city proves overlap, independence, a Unix capture time, or different cameras. Do not parse those numbers as authoritative capture timestamps without a publisher key.

**Minimum useful author manifest:** `Video_ID, city, stable_camera_view_id, recording_session_id, original_video_id, clip_start_seconds, clip_end_seconds, source_fps, extracted_frame_index_or_timestamp`, with a naming/extraction explanation. Anonymous camera/session IDs suffice; precise public coordinates are unnecessary. A verified camera/session grouping can support detector splitting even if original videos cannot be shared, but original recording independence and temporal evidence must still be documented for any video/event claim.

Different Video_IDs can be fragments of one recording or repeat a camera/session. Group those together before an H02 split; keep the official benchmark split separately if reproducing the paper. Visual matching can suggest camera groups but cannot recover missing capture-session metadata conclusively. Even filenames separated by 2 do not establish a real sampling period or 30 FPS.

The existing 2,340 remote pairs and 78 directories do not prove the required accepted daylight volume or ≥20 valid original videos. Segmentation polygons also do not establish red-signal timing, signal→lane association, allowed travel direction or temporal violation ground truth.

## 5. Targeted publisher-history checks

GitHub HTML history [S6] was accessible when commits API [S11] returned 403. The visible history runs from the website creation in January 2023 to current head `5aafc6d` in June 2024. This review inspected specific patches, not every historical blob:

- **`9c122181…`, 11/01/2023 [S7]:** deletes `resources/readme.txt`; patch shows its entire content was a single empty line. No licensing/provenance/class text recovered.
- **`8b6baa73…`, 04/12/2023 [S8]:** adds the initial 121-line `TrafficCAM_download.md`; the same 78 fully annotated / 2,024 first-frame directory description and download instructions appear. No data license, LMV definition, camera key or cadence specification.
- **`f27dd2a7…`, 04/12/2023 [S9]:** changes `splits.zip` from a Drive folder URL to the current Drive file ID. No new terms or guide.
- **`5aafc6df…`, 14/06/2024 [S10]:** changes only `resources/logos.png`; not a data-release terms update.
- All-state issue query [S13] returned **0 results**, so there was no visible public issue clarification to use. This is the query result at inspection, not proof of all private/deleted discussions.

This targeted historical route adds evidence beyond repeating the project abstract, but does not close the acceptance blockers.

## 6. Concrete fallback, limited to the evidence advantage

**MIO-TCD Localization has better public license and class-name evidence**, freshly verified on its publisher's dataset page [S14]: explicit **CC BY-NC-SA 4.0**, 137,743 localization images, separate **Car / Motorcycle / Bicycle**, and bounding-box loading/saving tools. The page expressly defines `Motorized vehicle` as vehicles too small for a specific class; do not relabel that category as car/motorcycle. It asks citation of Luo et al., *MIO-TCD: A new benchmark dataset for vehicle classification and localization*, IEEE TIP 2018.

However, the inspected page does not provide image→camera/session/original-video identifiers, despite stating thousands of traffic cameras. Therefore MIO-TCD is a **documented rights/classes fallback**, not an accepted H02 MAIN replacement or proof of ≥20 traceable videos. No new source satisfying every gate was identified here. The next useful fallback action is obtaining its grouping evidence, not downloading a multi-GB TAR or random-splitting numbered images.

## 7. Ready-to-send author inquiry — NOT SENT

Suggested recipient: a TrafficCAM author through the author links on [S1] or the submitter contact mechanism on [S4]. No email address was guessed or contact initiated.

**Subject: TrafficCAM data-use terms, class guide and camera/session mapping for an undergraduate thesis**

> Dear TrafficCAM authors,
>
> I am preparing a non-commercial undergraduate thesis on car/motorcycle detection in recorded fixed-camera traffic video. Thank you for releasing TrafficCAM. We inspected the official download guide and a sample from `Fully_annotate/BLR_1651660052.1477683/frame0`, but could not find the following documentation:
>
> 1. What license/permission covers the released images/source footage and annotations? May we train/evaluate locally, derive bounding boxes from polygons, and include attributed example figures in a public thesis? Please specify conditions for sharing derived labels or trained weights and any third-party footage restrictions.
> 2. Could you share the class guide, especially LMV's included/excluded vehicle types versus LCV, and whether MotorBike polygons include scooters, riders/passengers? Are queued/stopped vehicles annotated, and are ignored/non-main-road areas documented? Which image rendition is authoritative when embedded JPEG and external JPG differ?
> 3. Is there an anonymous mapping from Video_ID to camera/view, recording session and original source video, with clip offsets, source FPS and extracted-frame timestamps/interval? We need leakage-safe grouped splits; city prefixes and frame filenames alone are insufficient.
>
> We would retain your original annotations and attribution separately from our small supplementary student-labeling exercise. A public documentation link or explicit written clarification would be very helpful.
>
> Kind regards,
> Nguyễn Đắc Tuấn — H02 undergraduate thesis

## 8. Exact web URLs inspected in this review

Access date: **19/11/2026**. Successful retrievals below are primary publisher/author sources; errors are stated explicitly. Drive links embedded in the guide were read as links, not fetched again by this reviewer.

| ID | Exact URL | Result/use |
|---|---|---|
| S1 | https://math-ml-x.github.io/TrafficCAM/ | Project page; no explicit data terms/class guide/mapping |
| S2 | https://raw.githubusercontent.com/Math-ML-X/TrafficCAM/main/index.html | HTML including comments/links; no additional guide or actual linked supplement beyond paper |
| S3 | https://raw.githubusercontent.com/Math-ML-X/TrafficCAM/5aafc6df5bd2a1eb64270a4043b59f550a36df8e/TrafficCAM-download.md | Pinned current guide; matches existing local guide content |
| S4 | https://arxiv.org/abs/2211.09620 | Only v1 listed; article-license scope and author contact route |
| S5 | https://arxiv.org/html/2211.09620v1 | §§3.1–3.2: stationary-camera collection, video split, classes and moving/main-road coverage |
| S6 | https://github.com/Math-ML-X/TrafficCAM/commits/main/ | Accessible HTML history; selected patches followed |
| S7 | https://github.com/Math-ML-X/TrafficCAM/commit/9c122181eb65bf4d36a1ce0a0c4b371ac7ecbcad.patch | Deleted README contained only blank line |
| S8 | https://github.com/Math-ML-X/TrafficCAM/commit/8b6baa737551004797691973811a30d5e47bbf50.patch | Original download-guide contents |
| S9 | https://github.com/Math-ML-X/TrafficCAM/commit/f27dd2a7f45f44554267076cfd046c6ce4a01200.patch | Split-link replacement only |
| S10 | https://github.com/Math-ML-X/TrafficCAM/commit/5aafc6df5bd2a1eb64270a4043b59f550a36df8e.patch | Header/file summary: logos binary only; binary diff not interpreted |
| S11 | https://api.github.com/repos/Math-ML-X/TrafficCAM/commits?per_page=100 | HTTP 403; no API history contents obtained |
| S12 | https://api.github.com/repos/Math-ML-X/TrafficCAM/license | HTTP 403; no license contents obtained |
| S13 | https://github.com/Math-ML-X/TrafficCAM/issues?q=is%3Aissue | Visible all-state query: 0 results |
| S14 | https://tcd.miovision.com/challenge/dataset.html | Publisher CC BY-NC-SA 4.0 and localization classes; no grouping manifest on page |

**Coordinator handoff:** request the three missing evidence packages (rights, class/coverage guide, provenance/time manifest). Reopen acceptance once attributable answers are retained; then perform bounded cross-camera/daylight sample review, deduplication and accepted-volume/source counts. No further generic web search or large archive acquisition is justified by the inspected history alone.

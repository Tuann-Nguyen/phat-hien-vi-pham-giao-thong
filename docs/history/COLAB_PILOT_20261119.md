# TrafficCAM portable Colab pilot — 19 November 2026

## Colab run and verification — updated 21 November 2026

The saved log in [DATN_K22A](https://colab.research.google.com/drive/1dXAPQTo8l0xX0suSruKIazhfRyHyG5j3?hl=vi#scrollTo=lg5KWexvHCFJ)
shows the three-epoch pilot on a Tesla T4 and ends with `PILOT_AND_VALIDATION_COMPLETE`.
The [verification cell](https://colab.research.google.com/drive/1dXAPQTo8l0xX0suSruKIazhfRyHyG5j3?hl=vi#scrollTo=RQb4_QgRyQ9Z)
read the completed comparison from Drive on 21 November and verified the SHA-256
of each evaluated checkpoint against the report.

| Detector | mAP@0.50 | mAP@0.50:0.95 |
|---|---:|---:|
| YOLOv8n | 0.9631 | 0.7790 |
| YOLOv8s | 0.9557 | 0.7975 |

Both detectors were evaluated on the same **137 validation images / 919 boxes**
for car and motorcycle. The table supports the detector comparison in Chapter 3.
YOLOv8n leads by 0.74 percentage points at IoU 0.50. YOLOv8s leads by 1.85
points when averaging over IoUs from 0.50 to 0.95. The ranking depends on the
metric, so retain both checkpoints for the comparison on a locked test set.
The official independent test split, event-level evaluation and final model choice remain open.

Drive report: `MyDrive/traffic-thesis/experiments/pilot-20261119-01-validation/20261119T152523Z-fc61c568/comparison.json`.
The reproducibility instructions below document the original package and pilot setup.

## Status and experiment boundary

The original package contains **2,257 images**, split **2,045 /
137 / 75** (approximately **90.6 / 6.1 / 3.3%**). This is an explicit diagnostic
exception, **not the official 70/15/15 split and not a final test**. The UCF test
images were viewed during selection. Do not describe a pilot test score as held-out
final performance. The >=2,000-image requirement is met numerically only.

Six visually grouped source families stay in one split. Source directory IDs are
not proof of 1,029 independent continuous videos. Provenance verification,
near-duplicate review, temporal event GT, video coverage and the official final
split remain open. `dataset/import-report.json` retains `ready_for_training=false`;
this package does not promote staging to official acceptance. A pilot invocation
is an explicit diagnostic exception under this scope.

Author: TrafficCAM / Math-ML-X; author-provided annotations converted to YOLO,
**not student-created annotations**. Mapping is provisional LMV→car and
MotorBike→motorcycle, retaining rider extents. See the preserved review scope and
conversion report. Unknown license remains unknown. This artifact is for the
current local academic workflow; it does not establish redistribution permission.
Keep the existing 30-image supplementary student-labeling activity separate.

## Contents and reproducibility

Unzip directly into a project directory, yielding `scripts/`, `traffic_violation/`,
`dataset/`, `notebooks/`, `docs/` and `pyproject.toml` at its root. All top-level
Python scripts and application Python modules are included so their local imports
resolve; Python package initialization does not start the web application.
The dataset includes images, explicit labels (including negatives), `sources.csv`,
portable relative `data.yaml`, original `import-report.json`, `REVIEW_SCOPE.md`
and `transformations.json`. Original author JSON is unnecessary for training:
retain it locally in the staging dataset's `originals/annotations/`, along with
acquisition archives and selection records. Manifest annotation/archive paths
remain **local provenance references**, not missing training dependencies.
`LOCAL_REFERENCE_HASHES.json` records the reference annotation hashes/byte counts.

`PACKAGE_REPORT.json` contains manifest/label audits, actual image-hash checks and
full image decodes, both video-ID and source-group leakage checks, provenance
summary and conversion/input hashes. Exact duplicates across splits are rejected;
near-duplicates require further review. `PACKAGE_INVENTORY.json` binds every other
ZIP member to SHA-256 and byte count; the external receipt binds the ZIP itself.
CRC, exact member list, all hashes and manifest image/label coverage are read back
before atomic publication. The source YAML is unchanged; only the bundled YAML
is generated. No runtime, raw acquisition ZIP, model weights or prior experiment
outputs are selected. The notebook must have no saved execution outputs.

`ENVIRONMENT.json` records installed package versions from the packaging host,
not an asserted Colab environment. `pyproject.toml` records project version 0.1.0,
Python >=3.10 and dependency ranges. Record Colab's actual versions and GPU during
the experiment; `train_colab.py` writes these into the invocation record. Package
creation neither installs dependencies nor imports a GPU training runtime.

## Exact Colab setup

1. Upload `trafficcam-colab-pilot.zip` to `MyDrive`. Open the included
   `notebooks/train_colab.ipynb` in Colab. Choose a GPU runtime if available.
2. Run this setup cell first (fresh target only; refuses existing project):

```python
from google.colab import drive
drive.mount('/content/drive')
from pathlib import Path
import zipfile
PROJECT = Path('/content/drive/MyDrive/traffic-thesis')
assert PROJECT.parent.is_dir()
assert not PROJECT.exists(), 'Use a fresh target; do not overwrite a prior experiment'
with zipfile.ZipFile('/content/drive/MyDrive/trafficcam-colab-pilot.zip') as z:
    assert z.testzip() is None
    assert all(not n.startswith(('/', '\\')) and '\\' not in n and ':' not in n
               and '..' not in Path(n).parts for n in z.namelist())
    PROJECT.mkdir()
    z.extractall(PROJECT)
```

3. Manually run the notebook's install/GPU cell. Its `PROJECT` already matches
   `/content/drive/MyDrive/traffic-thesis`; keep that directory stable for resume.
   In the project setup cell, use **`OUTPUT = PROJECT / 'experiments/pilot-20261119-01'`**
   instead of the generic `run-01`. The notebook's old generic wording about a
   dataset not being included in the repository does not describe this ZIP;
   `dataset/` is included here. Use the pilot scope in this document.
4. Verify the uploaded ZIP and extracted dataset before training:

```python
import subprocess, sys
subprocess.run([sys.executable, str(PROJECT/'scripts/package_training.py'),
               '--verify', '/content/drive/MyDrive/trafficcam-colab-pilot.zip'], check=True)
sys.path.insert(0, str(PROJECT))
from scripts.package_training import audit_dataset
_, _, _, audit = audit_dataset(PROJECT/'dataset')
print(audit['split_images'], audit['group_assignments'])
```

5. For a low-cost first smoke pilot, replace the training cell with this command
   (runs both YOLOv8n and YOLOv8s; pretrained weights are acquired by Ultralytics
   only when you explicitly start training, subject to connectivity):

```python
DATA = PROJECT/'dataset/data.yaml'
MANIFEST = PROJECT/'dataset/sources.csv'
OUTPUT = PROJECT/'experiments/pilot-20261119-01'
subprocess.run([sys.executable, str(PROJECT/'scripts/train_colab.py'),
    '--data', str(DATA), '--manifest', str(MANIFEST), '--output', str(OUTPUT),
    '--epochs', '3', '--batch', '8', '--device', '0'], check=True)
```

No GPU was started by packaging. If unavailable, postpone the pilot or explicitly
choose `--device cpu`; do not claim GPU speed. For a longer diagnostic comparison,
use a **new** output directory and an explicitly recorded equal epoch budget for
both models (the original notebook uses 50). Keep imgsz=640, seed=42 and the same
split, batch, hardware and evaluation procedure. If batch must change, start a new
output, rather than changing a recorded run.

## Experiment plan and evidence to retain

- First verify complete labels, nonempty splits and signal-independent detector
  scope. Review errors and label examples at native resolution, particularly
  provisional car taxonomy and motorcycle/rider extents.
- Run the three-epoch smoke pilot, inspect logs, label plots, generated records
  and actual checkpoints. Three epochs establish execution feasibility, not model
  adequacy. No loss, AP, FPS or completed training is prefilled in this package.
- Use the notebook's detector evaluation cell with `--split val` for both actual
  `best.pt` files. Report AP per class, sample/box counts, environment and weight
  sizes. Reserve the current diagnostic test for an explicitly labeled diagnostic
  analysis only. Establish a new independent official split before final claims.
- Keep `experiments/.../experiment-plan.json`, invocation JSON, audited lists/YAML,
  bindings, completion receipts, logs, checkpoints and `.pt.provenance.json`
  sidecars together on Drive. Resume using the same absolute data/output paths:

```python
subprocess.run([sys.executable, str(PROJECT/'scripts/train_colab.py'),
    '--data', str(DATA), '--manifest', str(MANIFEST), '--output', str(OUTPUT),
    '--resume', str(OUTPUT/'yolov8n/weights/last.pt')], check=True)
```

Choose the actual interrupted checkpoint (n or s). The recorded plan skips
verified completed baselines and resumes/starts pending ones. Missing provenance,
changed dataset or no resumable first checkpoint requires a new output; do not
fabricate recovery. Do not run two invocations against one output concurrently.

Detector AP does not measure red-light or wrong-way event F1, and detector timing
is not full-pipeline FPS. Independent continuous recorded videos, verified
signal-to-direction association and temporal event annotations remain necessary.
Unknown signal cannot establish a red-light event. This work supports PI 1.2
(data audit) and 2.2 (reproducible preparation), without claiming those PI complete
or changing the proposal's fixed CLO/PI, structure or headers.

## Local build and verification

### Training curves from recorded epochs

The notebook now includes a cell that plots each model's actual `results.csv`
using `scripts/plot_training.py`. Keep `OUTPUT` set to the run being inspected.
This cell reads existing logs and does not start training. It displays loss and
validation mAP, including isolated points for one-epoch runs. Run histories start
at completed epoch 1 unless an initial evaluation was explicitly recorded.

```powershell
.venv/Scripts/python.exe scripts/plot_training.py --results output/archive/trafficcam-local30-20261121-083433/yolov8n/results.csv --output output/archive/Training_Plots_20261124/local30-yolov8n
```

The local `local30` directory has a recorded budget of 30 CPU epochs but only
one completed epoch in its CSV at the 24 November check. Its chart contains
one epoch. The verified three-epoch Colab pilot is a separate experiment.

From the project root, with an existing `output/` parent and a new output target:

```powershell
.venv/Scripts/python.exe scripts/package_training.py --dataset data/staging/trafficcam-combined-review-v1 --output output/archive/TrafficCAM_Colab_Pilot_20261119
.venv/Scripts/python.exe scripts/package_training.py --verify output/archive/TrafficCAM_Colab_Pilot_20261119/trafficcam-colab-pilot.zip
.venv/Scripts/python.exe -m unittest discover -s tests -p test_training_package.py -v
```

The build refuses an existing output directory. Store later builds under a new
directory, retaining the receipt and inventory of each artifact.

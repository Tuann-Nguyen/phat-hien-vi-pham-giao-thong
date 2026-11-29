# H02 independent event test manifest

This directory stores the temporal test gate only. The `manifest.json` is
initially unlocked and contains candidate media, not verified events.

Rules:

- Do not add model output to this gate.
- Do not mark a video `accepted` from preview images, titles or author labels.
- Red-light labels require observable signal-to-lane association and stop-line
  crossing at a verified red phase.
- Wrong-way labels require observable permitted direction and sustained motion.
- Normal-video labels require full-video review.
- All cuts from one source compilation remain under the same `source_group`.
- The manifest is locked only after independent verified review drafts exist
  for both event classes and normal traffic.

Run:

```powershell
.venv\Scripts\python.exe scripts/validate_event_test_manifest.py data/event-test/manifest.json
```

---
name: traffic-development
description: Build or extend the local H02 traffic-violation thesis application while preserving its proposal scope, source-video semantics and separation of synthetic versus measured results.
---

Read the current proposal and `docs/OUTLINE_TRACEABILITY.md` before changing scope. Implement car/motorcycle detection, persistent tracks, camera-specific signal/line and wrong-way rules, offline jobs and reviewable evidence. Plate OCR, speed enforcement and live deployment are outside the mandatory scope.

Use normalized coordinates for config and source-frame timestamps for temporal rules. Unknown signal is not red. Do not substitute inference confidence for event probability. Keep model inference replaceable without changing rule semantics; retain identical detector evaluation splits for model comparisons.

Before changing temporal logic, discuss relevant failure cases with the QA role or run its tests. Before claiming model quality, require independently annotated real videos and an experiment manifest; mock/replay tests only verify software behavior. Maintain package/version records and local model paths. Explain each major change in terms of its PI and teachable limitation using the tutor role.

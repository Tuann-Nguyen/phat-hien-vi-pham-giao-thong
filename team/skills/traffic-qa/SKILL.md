---
name: traffic-qa
description: Review and test this traffic-violation thesis implementation against its H02 outline; distinguish rule tests, application integration and real-video model evaluation. Use for quality checks and release readiness in this project.
---

# Traffic thesis quality assurance

Read the current requirements in `docs/OUTLINE_TRACEABILITY.md` and the retained outline before defining a release claim. Keep CLO/PI and report structure unchanged.

Test these high-risk behaviors with independent input sequences:

- A red-light event requires the signal linked to the movement, correct line-crossing direction and a stable known red phase. A different approach's red signal must not qualify. A vehicle already beyond the line before red must not become a new crossing.
- Wrong-way motion must remain opposite the direction of the occupied region for the configured duration and displacement. Standstill jitter, a single noisy frame, missing observations and track gaps must not count as sustained motion.
- Use source-video timestamps. Normalize coordinates consistently. Predicted tracker IDs are not ground-truth identities; event matching needs spatial and temporal agreement and must be one-to-one.
- Prevent duplicate incidents for a tracked vehicle while preserving evidence retrieval and manual review status. Reject malformed configuration, unreadable video and unknown detector modes with clear errors.

Keep evidence levels explicit in `docs/QUALITY_REPORT.md`:

1. Synthetic tracks: rule/geometry behavior only.
2. Synthetic video: application workflow and artifact generation only.
3. Real held-out video: actual detection, tracking and incident quality.

Never derive mAP, real-event F1 or a deployment claim from levels 1 or 2. Record actual commands, run date, test count, failures and unresolved limits. Real evaluation must cover both incident classes and normal traffic, use source-grouped splits, and report TP/FP/FN and source counts. A source paper's or GitHub author's result is not this project's result.

For defects, give a minimal reproducer, expected result, actual result and affected PI. Review fixes with the reproducer. Do not broaden thesis scope by adding license-plate recognition, speed enforcement or night/live-camera requirements.

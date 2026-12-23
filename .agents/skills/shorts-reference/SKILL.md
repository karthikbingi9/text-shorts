---
name: shorts-reference
description: "Use to calibrate a brief or challenge a style claim in the text-shorts project."
---

# Reference

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to calibrate a brief or challenge a style claim.

1. Start with authorized samples and docs/reference.json.
2. Compare one recent, one middle and one high-view item per channel. Separate cover observations from timestamped playback. Feed the file to batch --reference.
3. Deliver reference.json with units, evidence type and unknowns. Hand off to `shorts-analytics` when applicable.

**Acceptance check**
A timing claim needs playable evidence and timestamps. Counts need denominators.

**Calibration**
Keep “four stills show a dark panel”. Reject “all videos run at sixty fps because a cover looks crisp”.

**Recovery**
If the check fails, keep missing measurements null and use labeled defaults. Record the unresolved issue if it persists.

## V3 route only

Read prompts/01-reference.md and references/style.md. Prefer accessible authorized samples in inputs/references/. Use the same sample windows for the reference and the output. Inspect the first 3 seconds, first reversal, evidence, volley, switch to verse, concession and cut. A poster is useful for geometry only.

Measure inside the vertical picture. Exclude player bars, ambient blur and platform controls. Record width, horizontal alignment, top edge for short and dense stacks, visible message count, image reveal time and the interval from the last spoken syllable to the cut. Use normalized times for comparisons across unequal durations.

Write reference.json inside the batch with observations, units, source IDs, confidence, unavailable fields and the chosen defaults. Revisit it during QC. Never claim voice identity, exact cuts, native cadence or sound design from a transcript or thumbnail. Keep all reference media out of production and version control.

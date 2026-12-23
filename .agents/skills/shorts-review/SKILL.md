---
name: shorts-review
description: "Use to decide the disposition of a candidate in the text-shorts project."
---

# Review

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to decide the disposition of a candidate.

1. Start with decoded checks, reference notes and actual video.
2. Watch silently, listen separately and compare together. Explain all nine ratings. Check plot, permissions and repetition against history. Resume to apply the review.
3. Deliver hash-bound review.json and qa.json. Hand off to `shorts-auto-repair` when applicable.

**Acceptance check**
All six checks must be true and score at least 90. A missing check stays in review.

**Calibration**
Keep “a measured file with reasoned deductions”. Reject “automatic approval after encode”.

**Recovery**
If the check fails, record time and symptom, request targeted repair, and review changed bytes afresh. Record the unresolved issue if it persists.

## V3 route only

Read prompts/10-review.md and prompts/RESUME.md. Run `python3 -m shorts qc SLOT` and `python3 -m shorts audit BATCH`. Review actual rendered frames and speech. Compare against reference.json, then apply the complete seven-part rubric in SHORTS_FACTORY_V3.md.

Keep automation results separate from subjective observations. A successful decode or render never establishes VERIFIED by itself. Record defects with locations, the fix attempted and follow-up evidence. Revisit the failed stage up to three times and preserve working slots.

Only after all required checks and a genuine score of at least 90, promote review.mp4 to final_video.mp4 without replacing an existing verified release. Keep unresolved candidates marked REVIEW and missing candidates BLOCKED. Update history once per slot. Zip permitted files, verify the archive and share actual paths with measured runtime and status.

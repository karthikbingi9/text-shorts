---
name: shorts-review
description: "Review rendered text Shorts, repair failures, check the entire batch for repetition, then package valid files with honest QC statuses."
---

# Shorts Review

Read prompts/10-review.md and prompts/RESUME.md. Run `python3 -m shorts qc SLOT` and `python3 -m shorts audit BATCH`. Review actual rendered frames and speech. Compare against reference.json, then apply the complete seven-part rubric in SHORTS_FACTORY_V3.md.

Keep automation results separate from subjective observations. A successful decode or render never establishes VERIFIED by itself. Record defects with locations, the fix attempted and follow-up evidence. Revisit the failed stage up to three times and preserve working slots.

Only after all required checks and a genuine score of at least 90, promote review.mp4 to final_video.mp4 without replacing an existing verified release. Keep unresolved candidates marked REVIEW and missing candidates BLOCKED. Update history once per slot. Zip permitted files, verify the archive and share actual paths with measured runtime and status.

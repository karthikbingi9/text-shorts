---
name: shorts-analytics
description: "Use to interpret user-supplied outcomes in the text-shorts project."
---

# Analytics

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to interpret user-supplied outcomes.

1. Start with an array of measured episode records.
2. Match ids to history, run analytics with the file, then compare grouped means with sample sizes. Give writers one experiment holding genre fixed.
3. Deliver runs/performance.json and analysis.json. Hand off to `shorts-story` when applicable.

**Acceptance check**
Unknown ids, negative counts and duplicate imports must never inflate evidence.

**Calibration**
Keep “two observations justify a follow-up test”. Reject “one view count proves an editing change worked”.

**Recovery**
If the check fails, omit analytics if absent and compare creative mechanisms only. Record the unresolved issue if it persists.

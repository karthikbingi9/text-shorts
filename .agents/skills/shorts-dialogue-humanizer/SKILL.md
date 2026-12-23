---
name: shorts-dialogue-humanizer
description: "Use to remove exposition or repair a stiff performance in the text-shorts project."
---

# Dialogue Humanizer

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to remove exposition or repair a stiff performance.

1. Start with draft messages and actor traits.
2. Delete the first clause of explanatory replies. Restore only information the next speaker needs. Expand an acronym for speech if needed.
3. Deliver trimmed text and optional spoken pronunciations. Hand off to `shorts-loop-designer` when applicable.

**Acceptance check**
Read the display and pronunciation together. Facts, currency and names must agree.

**Calibration**
Keep “Wait. Both keys?”. Reject “It is necessary to clarify my previous statement”.

**Recovery**
If the check fails, undo a shortening that destroys the clue. Record the unresolved issue if it persists.

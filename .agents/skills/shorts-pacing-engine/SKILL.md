---
name: shorts-pacing-engine
description: "Use to align processed speech and reveal timing in the text-shorts project."
---

# Pacing Engine

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to align processed speech and reveal timing.

1. Start with takes.json and messages.
2. Calculate the next onset from measured speech, reserve reading time, then inspect the shortest reply, the longest line and the payoff.
3. Deliver timeline.json with integer frames and sample offsets. Hand off to `shorts-gameplay` when applicable.

**Acceptance check**
Each start sample equals frame times 48000 divided by fps. No overlap. V4 must run 25–60 seconds.

**Calibration**
Keep “two short replies followed by a held receipt”. Reject “an estimated clock that cuts off the last word”.

**Recovery**
If the check fails, edit a low-value exchange, regenerate changed takes and rebuild the cut. Record the unresolved issue if it persists.

---
name: shorts-render-optimizer
description: "Use to size a run for the host in the text-shorts project."
---

# Render Optimizer

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to size a run for the host.

1. Start with doctor results, disk and job count.
2. Measure one slot, compare CPU availability with threads per worker and increase jobs only with headroom. Reuse matching takes and cached overlays.
3. Deliver profile and events.jsonl timing comparison. Hand off to `shorts-retention-engine` when applicable.

**Acceptance check**
Reserve at least 300 MiB per worker plus room for all outputs. Compare output hashes after an unchanged resume.

**Calibration**
Keep “two slots with a bounded thread count”. Reject “ten encoders competing for two cores”.

**Recovery**
If the check fails, use lite and one worker for a fresh low-memory run. Record the unresolved issue if it persists.

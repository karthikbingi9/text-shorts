---
name: shorts-auto-repair
description: "Use to recover an interrupted or rejected stage in the text-shorts project."
---

# Auto Repair

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to recover an interrupted or rejected stage.

1. Start with report.json, state.json and events.jsonl.
2. Identify the earliest failed input, correct it in the affected slot, then run repair on the batch. Inspect stage hashes and recheck the affected transitions.
3. Deliver a repaired slot or precise blocker. Hand off to `shorts-director` when applicable.

**Acceptance check**
Never overwrite a verified file. Unchanged slots should keep identical digests. Retry transient failures at most three times.

**Calibration**
Keep “regenerate one missing take then rebuild its mix”. Reject “erase the run and start over”.

**Recovery**
If the check fails, stop deterministic retries, preserve the log and report the required asset or edit. Record the unresolved issue if it persists.

---
name: shorts-director
description: "Use to coordinate a new run or restart in the text-shorts project."
---

# Director

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to coordinate a new run or restart.

1. Start with brief and runs/production_history.json.
2. Run doctor. Choose profile and seed, reserve a new id, run batch, then reconcile each requested slot against the report.
3. Deliver batch.json and report.json. Hand off to `shorts-reference` when applicable.

**Acceptance check**
Require the requested count, zero shortfall and one result per slot. A blocked neighbor must not remove a good render.

**Calibration**
Keep “three separate hashes and three statuses”. Reject “a single success banner after two failures”.

**Recovery**
If the check fails, resume the same batch and inspect the first error in events.jsonl. Record the unresolved issue if it persists.

## V3 route only

Start at the project root. Read SHORTS_FACTORY_V3.md for the editorial and delivery requirements, then prompts/IMPLEMENT.md for first-time setup or prompts/RUN_BATCH.md for a normal run. Treat the master document’s start command as active only for an explicit production request.

1. Run `python3 -m shorts doctor`. Inventory SCRIPT.txt and inputs/ without printing secrets. Keep the data under runs/ and select a dated batch in Asia/Kolkata. Reuse an unfinished matching batch on retry. Record each slot's state and last valid artifact.
2. Follow the actual SKILL.md files in this order. Use shorts-reference once, shorts-story across the batch, then shorts-dialogue, shorts-images and shorts-voices per slot. Use shorts-gameplay and shorts-sound after measured timing, shorts-compositor to render, shorts-review to verify and deliver.
3. Use the input and output conventions in CONTRACT.md. Fix the earliest broken input. Invalidate dependent artifacts and leave successful independent work intact. Apply the V3 retry budget. Record missing resources precisely, including the affected slot.
4. Finish with the three statuses and real links or paths. Never publish, schedule, spend outside authorized limits, or commit private inputs. A successful test clip demonstrates the renderer only.

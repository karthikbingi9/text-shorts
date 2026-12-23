---
name: shorts-gameplay
description: "Use to choose a clean or moving background in the text-shorts project."
---

# Gameplay

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to choose a clean or moving background.

1. Start with profile, timeline and footage declarations.
2. Compare the crop during a landing with the chat area. Review HUD, static marks, cadence, motion and prior ranges. Keep the source muted.
3. Deliver background choice and interval in provenance.json. Hand off to `shorts-sound` when applicable.

**Acceptance check**
Use complete disjoint half-open intervals. Footage requires reviewed native 60 and a short edge of at least 720 pixels.

**Calibration**
Keep “an uninterrupted owned recording”. Reject “a low-resolution repost with an erased logo”.

**Recovery**
If the check fails, try another licensed segment or use a fresh skyline batch. Record the unresolved issue if it persists.

## V3 route only

Read prompts/07-gameplay.md and CONTRACT.md. Locate the original file and authorization before cutting. Record a stable source_id that persists across copies and transcodes. Use measured frames from timeline.json.

Inspect motion across the proposed interval. Track cuts, HUD, deaths, watermarks, accidental loops, camera jumps and whether the vertical center crop retains landings. Review actual frame cadence and source provenance independently. If action leaves the crop, choose another interval or prepare a properly reframed source and preserve its original interval identity.

Write gameplay.json. Run `python3 -m shorts audit BATCH` with other slots and history present. Do not mark a source native based on its export header alone. If missing, report the minimum usable duration per slot and continue independent work.

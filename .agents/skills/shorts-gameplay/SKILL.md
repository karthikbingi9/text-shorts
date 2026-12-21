---
name: shorts-gameplay
description: "Select continuous licensed first-person parkour clips, verify source properties and prevent reused gameplay intervals across Shorts."
---

# Gameplay Selection

Read prompts/07-gameplay.md and CONTRACT.md. Locate the original file and authorization before cutting. Record a stable source_id that persists across copies and transcodes. Use measured frames from timeline.json.

Inspect motion across the proposed interval. Track cuts, HUD, deaths, watermarks, accidental loops, camera jumps and whether the vertical center crop retains landings. Review actual frame cadence and source provenance independently. If action leaves the crop, choose another interval or prepare a properly reframed source and preserve its original interval identity.

Write gameplay.json. Run `python3 -m shorts audit BATCH` with other slots and history present. Do not mark a source native based on its export header alone. If missing, report the minimum usable duration per slot and continue independent work.

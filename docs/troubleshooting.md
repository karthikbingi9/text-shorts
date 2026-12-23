# Recover an unfinished batch

Read report.json first, then the relevant VIDEO_NN/events.jsonl. Find the earliest failing stage and preserve unaffected slots. After correcting the cause run `python3 -m shorts repair runs/first --jobs 1 --retries 2`. Resume and repair use the same idempotent checkpoint engine. Transient faults get bounded retries. Invalid inputs, missing paths and missing imports require a correction.

| Symptom | Recovery |
| --- | --- |
| Doctor passes but Kokoro is false | Activate the voice environment. Install requirements-voice.txt and run the checksum-verified setup script. Doctor's ready flag covers the base renderer. Check the separate provider field. |
| Unknown voice, noisy or clipped take | Verify the voice exists for this provider. Check the pronunciation override and rate. Try more natural punctuation or recast the character in the affected story. Listen to every changed turn. |
| Short or long episode | Inspect the measured turns. Add a real complication or cut redundant lines. Running the same draft again cannot fix duration. |
| Missing font, glyph or overflow | Install DejaVu Sans regular and bold. Use SHORTS_FONT for body type and SHORTS_EMOJI for a compatible color font. Use individual space-separated emoji or a short reaction. Shorten an unbroken word, name or card. |
| Gameplay rejected | Verify native 60 fps, minimum 720-pixel short edge, interval, rights, HUD and watermark review. Choose another source or range for a false positive. Never erase the ledger to reuse footage. |
| Clipping, sync or missing speech | Check the take at the reported offset and source text. Remove an intrusive music bed. Re-run repair and verify decoded metrics and listening. |
| Duplicate or shortfall | Inspect the selection log and earlier plot mechanisms. Supply a new candidate pool for the missing count. For an existing blocked slot, rewrite its private story before repair. A rejected entire pool creates no run. |
| Interrupted output | Restore missing private inputs and resume the same ID. Bad cached bytes are regenerated where source material is available. Back up state first if repairing JSON manually. |
| Invalid history | Stop writes. Compare the last valid snapshot with recent slot IDs, revisions and accepted hashes. Restore a reconciled backup without discarding newer work. |
| REVIEW persists | Inspect qa.json for stale hash, missing evidence, low score or Flite. Review changed media from scratch. The technical report alone never grants release. |
| Verified release changed | Restore the exact release and metadata from backup. Do not force a replacement. Preserve the history and use a separate original episode for new work. |
| Memory pressure | Use one worker and lite for a new batch. Reclaim only regenerable cache or backed-up testing files. A fresh ID cannot reuse reserved material. |

A failed media test containing “moov atom not found” during the deliberately damaged MP4 unit test is expected only when that test reports ok. For a real export it is a failure.

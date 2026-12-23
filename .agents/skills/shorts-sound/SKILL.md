---
name: shorts-sound
description: "Use to mix approved speech and story accents in the text-shorts project."
---

# Sound

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to mix approved speech and story accents.

1. Start with takes, timeline and optional cleared music.
2. Place distinct incoming and outgoing sweeps, quiet typing and one final impact. Duck an optional bed around the speech. Listen for competing transients.
3. Deliver mix.wav and decoded measurements. Hand off to `shorts-visual-director` when applicable.

**Acceptance check**
Check decoded −15 to −13 LUFS, peak at most −1 dBTP and every line correlation above .60.

**Calibration**
Keep “a single low hit under a reveal”. Reject “a loud effect masking the answer”.

**Recovery**
If the check fails, lower the bed, replace a clipped take and remeasure after encoding. Record the unresolved issue if it persists.

## V3 route only

Read prompts/08-sound.md. Follow CONTRACT.md. Inspect the processed audio sample range of each masked word. Store start-inclusive and end-exclusive offsets in cues.json. Keep the matching IMESSAGE_POP on every bubble and IMAGE_POP on each reveal. Inspect the five finale impacts for double hits.

Supply authorized assets/music.wav long enough from the signature to the end. Use cleared accent WAVs when available or the built-in original synthesized cues. Set the music gain and gameplay level against actual speech. Run `python3 -m shorts plan SLOT` after any audio changes. The compositor mixes during render.

Listen for obscured syllables and cut tails. Review decoded AAC measurements, address gain or peak failures in the mix and render again. Save the final measurements and flag absent listening evidence.

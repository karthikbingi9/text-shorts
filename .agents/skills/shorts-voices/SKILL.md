---
name: shorts-voices
description: "Use to synthesize or regenerate dialogue in the text-shorts project."
---

# Voices

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to synthesize or regenerate dialogue.

1. Start with approved characters, messages and local voice model.
2. Confirm catalog availability, lock identity per speaker and listen for clipped attacks. Regenerate only changed cache keys. Compare the measured take to the display.
3. Deliver takes.json and voiceovers/NNN.wav. Hand off to `shorts-images` when applicable.

**Acceptance check**
One mono 48 kHz PCM16 take per message, correct speaker and nonzero energy.

**Calibration**
Keep “two consistent actors with different rates”. Reject “a single narrator reading both labels”.

**Recovery**
If the check fails, restore the configured model, then resume. Flite is explicitly a rehearsal option. Record the unresolved issue if it persists.

## V3 route only

Read prompts/06-voices.md and CONTRACT.md. Resolve available voices from the authorized provider. Lock Blue for all slots. Keep Gray distinct in each. Listen to a reversal and a volley before generating the rest, when supported.

Write one mono PCM16 48 kHz WAV per message in voiceovers/ using one-based zero-padded names. Do not send stage directions to speech synthesis. Track voice ID, input text, speed and model for cache invalidation. Preserve the final consonant. Apply speed once, before measuring.

Set image and bleep offsets against the processed WAVs. Run `python3 -m shorts plan SLOT`. If runtime misses the permitted range, edit the least useful exchanges and regenerate changed lines. Save evidence of substitutions and missing listening checks. Never treat synthetic test tones as speech.

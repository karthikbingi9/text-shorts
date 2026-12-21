---
name: shorts-voices
description: "Direct and synthesize contrasting voice performances for a message Short. Use for casting, pronunciation, pacing and per-line WAV preparation."
---

# Voice Direction

Read prompts/06-voices.md and CONTRACT.md. Resolve available voices from the authorized provider. Lock Blue for all slots. Keep Gray distinct in each. Listen to a reversal and a volley before generating the rest, when supported.

Write one mono PCM16 48 kHz WAV per message in voiceovers/ using one-based zero-padded names. Do not send stage directions to speech synthesis. Track voice ID, input text, speed and model for cache invalidation. Preserve the final consonant. Apply speed once, before measuring.

Set image and bleep offsets against the processed WAVs. Run `python3 -m shorts plan SLOT`. If runtime misses the permitted range, edit the least useful exchanges and regenerate changed lines. Save evidence of substitutions and missing listening checks. Never treat synthetic test tones as speech.

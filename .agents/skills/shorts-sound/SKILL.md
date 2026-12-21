---
name: shorts-sound
description: "Synchronize pops, booms, censored words and a bass bed to the measured voice timeline. Use for audio repair and loudness checks."
---

# Sound Editing

Read prompts/08-sound.md. Follow CONTRACT.md. Inspect the processed audio sample range of each masked word. Store start-inclusive and end-exclusive offsets in cues.json. Keep the matching IMESSAGE_POP on every bubble and IMAGE_POP on each reveal. Inspect the five finale impacts for double hits.

Supply authorized assets/music.wav long enough from the signature to the end. Use cleared accent WAVs when available or the built-in original synthesized cues. Set the music gain and gameplay level against actual speech. Run `python3 -m shorts plan SLOT` after any audio changes. The compositor mixes during render.

Listen for obscured syllables and cut tails. Review decoded AAC measurements, address gain or peak failures in the mix and render again. Save the final measurements and flag absent listening evidence.

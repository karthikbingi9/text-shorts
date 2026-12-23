# Production benchmark · 23 December 2026

Private run V4_Benchmark used three original agent-authored drafts, a daily skyline profile, seed 44, two workers, six local Kokoro voices and generated evidence and sound. No music or third-party gameplay. The demonstration had one chosen script per brief, with revisions during review. The separate example deck and planning tests exercised larger candidate pools. No service fees, uploads, publication, scheduling or channel data imports.

## Measured results

| Slot and brief | Seconds | Frames | LUFS | dBTP | Lowest decoded line correlation | Editorial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 01 · suspense | 39.833 | 1195 | −14.12 | −1.29 | 0.992 | 93 |
| 02 · roast | 29.367 | 881 | −14.01 | −2.82 | 0.990 | 94 |
| 03 · misunderstanding | 30.667 | 920 | −14.02 | −2.95 | 0.988 | 92 |

All 2,996 frames and 50 voice cues passed the technical checks. The exports are 1080 × 1920, CFR 30 fps, H.264 yuv420p, AAC stereo 48 kHz. Full audio was reviewed with phone-size frame sampling, muted readability checks and focused rechecks of scrolling and endings. This was agent review, with no audience panel. Each private qa.json contains the export digest, nine subratings, reasons, review checks and technical evidence. Scores are subjective, out of 100, and cannot predict retention.

- **Suspense** earned its payoff by bringing back a precise early sound. The first spoken exchange ran longer than the 2.5 s advisory. Keeping the problem legible on frame zero preserved the quieter delivery.
- **Roast** had the strongest verbal callbacks. The initial consonants were quick. The ending stayed on screen long enough to connect the earlier location with the final evidence.
- **Misunderstanding** had a familiar first pun. A rewritten closing line restored both meanings and improved the payoff. Fifteen earlier takes and both other candidates kept their hashes in the single-line repair. Later layout corrections intentionally re-rendered all three.

Inspection led to more headroom before PCM conversion, clearance above a reaction and a layout fix after a cropped entrance near 23.6 s. The renderer now reserves the full incoming bubble and removes complete older rows. Revised transitions and endings were sampled again before release. Final render-stage logs recorded 31.329, 24.942 and 20.836 s respectively, with overlap. The unchanged three-slot resume took 0.606 s including package creation on this host.

## Regression evidence

| Check | Observed |
| --- | --- |
| Base doctor and optional voice environment | Core checks passed. 27 roles. Kokoro available in voice environment. CPU libx264 used. |
| Unit tests | 14 before, 36 passing after. Includes all requested planning counts, malformed records, revised scripts, cache integrity, isolated failures, timing and QA rejection. |
| Classic example lint | 49 bubbles, 256 words, zero warnings. |
| Classic demo | 240 frames, 4 s, −14.20 LUFS and −8.67 dBTP before and after. |
| Classic full render | 4,286 frames, 71.433 s at 60 fps, −13.99 LUFS and −7.35 dBTP before and after. Wall times 112.139 and 86.435 s. A single pair on a shared host cannot establish a speedup. |
| V4 recovery fixture | 1,898 frames, 31.633 s at 60 fps, Flite rehearsal, −14.05 LUFS and −3.15 dBTP. Deliberate corruption repaired to the original hash. Another resume retained the modification time. Stayed REVIEW. |
| V4 background and music fixture | 120 frames, 2 s at 60 fps, −14.03 LUFS and −10.61 dBTP. The music frequency amplitude under speech was below 45% of the uncovered amplitude. Synthetic chart and tones only. |
| Local example deck | Synthesized all 16 examples with Kokoro at seed 44. Derived 30 fps durations were 25.00–28.73 s. This tested timing, without approving the examples for release. |

Run the commands in [the README](../README.md) and [production guide](../SHORTS_FACTORY_V4.md). Baseline tests used charts and tones. There was no earlier completed episode for a fair artistic A/B comparison. The V4 fixtures demonstrate actual integration and the three private episodes demonstrate original spoken comedy. Neither establishes superiority to a reference channel.

## Boundaries

The local writer interface was exercised with injected output. No licensed GGUF was installed or benchmarked. No hardware encoder was available or implemented. The optional footage route was tested with a generated chart. The reference player did not yield reliable playback. Watermark and similarity checks are heuristics. Voice direction is approximate. A 10-slot plan was tested, while the full creative benchmark used three. No real world viewer outcomes were supplied. See [reference comparison](references.md), [audit](audit.md) and [architecture](architecture.md).

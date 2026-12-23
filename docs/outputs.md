# V4 data and release contract

The canonical input is a JSON array of story objects. [Example](../examples/story-pool.json) and [validator](../shorts/editor.py) define the same shape. This is a separate contract from V3. Use trusted local paths relative to the repository root.

| Field | Meaning and constraints |
| --- | --- |
| title, genre, topic | Nonempty strings. Title up to 85 characters. Topic is a single tag word. Genre roast enables shorter gaps. |
| premise, clue, twist | Concrete conflict, early hint, actual reversal. Premise also appears in the description, so avoid spoilers. |
| characters | Exactly GRAY and BLUE, each with distinct name, trait and voice, plus numeric speed 0.85–1.25. Use a supported local model voice. |
| messages | 7–40 ordered objects. Both speakers must appear. Unique printable text up to 108 characters with at most ten words in the hook. Measured duration still governs. |
| speaker, text, delivery | GRAY or BLUE, visible dialogue and one key from DIRECTION in shorts/speech.py. |
| spoken | Optional pronunciation override. Check meaning and every audible word on review. |
| reply, reaction, read | Optional one-based earlier message, one of HA / !! / ? / ♥, or true on a BLUE message. |
| card | Optional pair of short strings for a generated evidence image. Pixel fitting is enforced. Keep each under 18 characters where possible. |
| theme | Optional blueberry, lagoon or iris. Without an override themes rotate by slot. |
| music | Optional object with path and rights. Supply enough licensed audio for the entire cut. |
| gameplay | Required for gameplay profile. Object with path, source_id, rights, nonnegative start_frame, and true native_60_verified, hud_free and watermark_free. Never alias a reused source. |

## Private run layout

| File under runs/ | Contents |
| --- | --- |
| production_history.json | Array with stable batch/slot id, keys, optional gameplay interval, status, story hash, cast, genre, date, prior revisions and available output details. Existing V3 records can be shorter. |
| performance.json | Optional imported array. Each row contains id, nonnegative integer views and numeric average_percent_viewed. Replays can exceed 100. Identical rows are skipped. Latest distinct entry per episode is used for genre means. |
| cache/ | Per-line WAV files and checksums. Treat this as private speech. |
| ID/batch.json | Requested count, selected count, creation date, seed, provider, profile, settings and prior history count. |
| ID/reference.json, selection.json, analysis.json | Snapshot, shuffled candidate log with titles and reasons, and descriptive metrics if supplied. |
| ID/history.json, report.json, delivery.zip | Ledger snapshot, slot results with shortfall and flags, and validated private package for non-plan runs. The archive includes scripts and may contain local path information. |
| ID/VIDEO_NN/story.json, renderer.json, script.txt | Editable story before approval, display rows and named transcript. |
| takes.json, voiceovers/, timeline.json | One voice identity, text, speed, digest and measured sample count per row. Timeline has fps, frames, sample_rate and events with zero-based frame, voice_sample, samples, voice, speaker, delivery and sfx sample map. Optional image and image_frame. |
| assets/, mix.wav, provenance.json | Generated PNGs, stereo PCM, art digests, model identity, original sound and optional source declarations. |
| state.json, events.jsonl | Content keys and file digests, append-only stage status, timing, error and attempt data. |
| review.mp4, cover.png, technical.json | H.264/AAC candidate, still from 0.5 s, timing, decode, loudness, peak, per-line correlation and SHA-256. Technical status stays REVIEW. |
| review.json, qa.json, metadata.json, result.json | Editorial input, combined disposition and diagnostic notes, title/description/hashtags/cast/profile, slot summary. |
| final_video.mp4 | Created only on verification. The release and its packaged files are protected on subsequent resumes. |

## Editorial input

After actual review, write a JSON object to review.json in the slot. Copy sha256 from technical.json. Use integers in scores and specific observations in reasons under each of these same keys. The total is computed. Never populate blindly.

| Key | Max | What to inspect |
| --- | ---: | --- |
| hook | 15 | First-frame conflict, initial clarity and curiosity |
| story | 15 | Escalation, character motives, change of stakes |
| comedy | 15 | Specific jokes and a second laugh |
| dialogue | 10 | Distinct, believable rhythms and reactions |
| twist | 15 | Surprise, logical clue and satisfying final line |
| voice | 10 | Audibility, pronunciation, contrast, performance |
| pacing | 10 | Measured gaps, momentum, rewatch value |
| media | 5 | Readability, framing, timing and mix |
| originality | 5 | Premise, jokes, cast and ending against prior work |

All six Boolean checks listened, muted, sync, rights, plot and original must be true for verification. A placeholder review is unnecessary. Missing or stale review, Flite, score below 90 or unresolved checks leave REVIEW. Schema errors can block a slot. The cut must pass decoded technical tests. Only QA and result report the combined decision. A score is an internal judgment with no promised audience outcome.

PLANNED reserves a concept. BLOCKED includes the reason. A batch with complete=true processed all requested slots through its current step. Only ready=true means all requested slots reached VERIFIED. A shortfall or blocked slot exits nonzero. On repair, the package retains successful slots and excludes blocked ones. Keep the working directory for resumption. The delivery ZIP omits model weights, master ledger, raw sources, intermediate audio, caches and working state.

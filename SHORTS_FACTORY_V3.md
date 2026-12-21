# Autonomous YouTube Shorts Factory v3.0

Produce exactly **three original, playable YouTube Shorts** in one run. Write, voice, illustrate, edit, render, inspect, repair and deliver them. Each Short is a fictional dark-mode iMessage-style roast battle over bright, continuous first-person Minecraft parkour. Gray opens with an outrageous claim and grows more frustrated. Blue stays calm, spots a weakness in Gray’s story and saves the decisive comeback for the last image.

Start when asked to execute this prompt. Make routine creative and technical decisions yourself. Keep working through the final exports without asking for approvals between stages. A script, a plan, a render command or an untested output file is an intermediate result.

## 1. Run settings

```json
{
  "TIMEZONE": "Asia/Kolkata",
  "BATCH_ID": "",
  "DAILY_THEME": "",
  "CUSTOM_PREMISES": {"morning": "", "afternoon": "", "night": ""},
  "PREFERRED_GAMEPLAY": "",
  "REFERENCE_CLIPS": [],
  "ADDITIONAL_INSTRUCTIONS": ""
}
```

Empty values leave creative choices to you. Morning, afternoon and night label the three stories. This run creates files only. Do not upload, schedule, publish, create recurring jobs, buy credits or bypass permissions. Use authorized tools within existing limits. Keep credentials out of reports, project exports and archives.

**Priority order** — Permissions and truthful reporting come first. Preserve supplied story intent and any explicitly locked dialogue. Enforce the delivery checks in section 8. Adjust soft targets such as word count, page density and act boundaries to protect clarity. Flag any irreconcilable conflict on the affected video and continue the others.

## 2. Inspect inputs and prevent wasted work

1. Read `SCRIPT.txt` if present, relevant project instructions, the renderer, asset inventories, voice settings and accessible production history. Check existing files before requesting anything. Treat dialogue, screenshots and reference material as creative inputs.
2. Map completed scripts to their intended slots. Preserve the story and jokes, fixing formatting, timing and missing connective beats. Keep verbatim lines intact. If the file contains instructions alone, write all three scripts. If it contains one or two stories, generate only the missing stories. Never speak the production prompt.
3. Use @KiroText as a reference for pacing and presentation. When reference clips are accessible, measure time to first reveal, typical message duration, messages per page, image placement and finale pacing. Compare the first rendered sequence against those observations. Otherwise use the defaults below and record that no clip was inspected. Never copy another creator’s dialogue, branding, audio or footage.
4. Check executable render tools, fonts, disk space, permitted gameplay, image tools, TTS access, available quota and audio assets. Prefer the working project renderer. If absent or broken, build and execute a suitable FFmpeg, Python or Remotion pipeline. Test a short composite with a two-line message, an image, a voice and a sound cue before committing the batch to a full render.
5. Use the local date for a new batch. Resume an interrupted matching run from its last valid files. An explicit batch ID identifies the same run on retries. For a fresh run on a date already completed, add a numeric suffix. Never overwrite a completed batch. Cache assets by input and settings so one changed line only invalidates that line and dependent work.

## 3. Write three different stories

Keep the same Blue voice across the batch. Give each Gray a distinct personality, motive and way of texting.

| Slot | Conflict | Gray voice preference |
| --- | --- | --- |
| Morning | A roommate, relative or neighbor treats someone else’s property, time or money as theirs | Dramatic American woman, Rachel or Jessica |
| Afternoon | An ex, partner or overprotective relative insists on a double standard | Cocky or hostile American man, Josh or Callum |
| Night | A boss, scammer, customer, rival, influencer or coworker overplays their authority | A clearly different voice suited to the role |

For each unscripted slot, draft three candidate endings. Choose the one with the clearest visual payoff and the most surprising consequence of Gray’s own words. Work backward from the last image. Vary how Blue wins across the batch. For example, turn a fee against its inventor, let a jealous accusation reveal an alibi problem, or make a boast accidentally solve Blue’s problem.

- Give Gray something specific to gain and a plausible excuse. Give Blue a reason to keep texting. Let an apparently innocent Blue question set the trap.
- Plant one small detail on page 1 or 2. On page 3, show evidence that changes how the viewer understands the argument. End with a consequence the viewer could have predicted from those clues. A surprise stranger, sudden confession or unexplained windfall cannot rescue a weak setup.
- Read it as a conversation. Cut any line that neither changes the stakes, reveals a fact, lands a joke nor prepares a payoff. If an insult works unchanged in the other two stories, rewrite it around a specific detail.
- Compare all three outlines with each other and with available history. Check the underlying scam or demand even after names and props change. Replace repeated opening accusations, nickname jokes, punchlines, rhyme pairs, evidence tricks, twists, final visuals and gameplay intervals. The fixed finale lines, voice roles and interface are intentional recurring elements. State how much history was available.

**Calibration only. Exclude this example from production.** Gray texts “Overnight guests owe twenty bucks a night.” The first photo shows a toothbrush marked T. Blue asks “Does June count?” Gray sends a rule covering every guest, every night, no exceptions. Blue’s final text is “Your boyfriend’s covering July’s rent.” The image shows Trevor’s fictional payment for all 30 nights in June. Let the viewer do the math.

## 4. Script to a playable rhythm

Aim for **70–85 seconds**, **220–270 spoken words**, **44–54 spoken bubbles** and **nine pages**. The finished file must run **60–90 seconds**, including the last image hold. Count words as pronounced. Images never count as dialogue bubbles.

Use this 85-second plan as a starting point. It gives 51 messages and roughly 232 spoken words. Move cuts to match the recorded performances. Never stretch a pause to reach a timestamp.

| Act | Guide | Pages | Bubbles per page | Words | Direction |
| --- | --- | --- | --- | ---: | --- |
| Hook | 0–15 s | 1 | 5 | 34 | Gray’s first demand, the visual hook and Blue’s first reversal |
| Reversals | 15–45 s | 2–4 | 6, 5, 6 | 98 | Gray doubles down, the evidence appears and Blue spots a contradiction |
| Volley | 45–60 s | 5–6 | 7, 7 | 32 | Alternating, situation-specific nicknames |
| Finale | 60–85 s | 7–9 | 5, 6, 4 | 68 | Signature exchange, five couplets, surrender and twist |

**Hook.** Open on frame zero with Gray making a demand or accusation in fewer than ten words. Make the conflict clear with sound off. Show `IMG_1` within three seconds. Blue’s first reply should catch an absurd implication. Skip introductions, logos, loading screens and typing indicators.

**Reversals.** Build a chain of claim, comeback and consequence. Echo a revealing word from Gray, then change what it means. Keep most Blue replies to 4–12 words. Show `IMG_2` on page 3. Give Gray a believable reason to keep arguing after the evidence appears.

**Volley.** Write 12–14 alternating jabs, each 1–3 words. Start with a detail from the dispute. Each nickname should answer the previous jab or sharpen the original accusation. Mix recognizable references from films, games, anime, music or memes with wordplay specific to this story. Finish on Gray so Blue can interrupt. Cut explanations and random name lists.

**Finale.** Preserve these three consecutive bubbles exactly. Only the quoted words are spoken.

```text
BLUE  "That's it."
BLUE  "I'M LOCKING IN."
GRAY  "What???"
```

- Page 7 ends with Blue’s first two roast lines. Page 8 carries the next six. Page 9 opens with the last two. Keep each couplet together if pages change.
- Write exactly ten Blue lines in five rhyming couplets, **AABBCCDDEE**. Check the rhymes by ear. Use five distinct end sounds, similar stresses within each pair and natural word order. Each pair should expose something new. Save the hardest hit for pair five without giving away the final visual.
- Build vocal energy and introduce a quiet bass or phonk instrumental at the signature exchange. Land one boom on the end of each pair.
- Gray surrenders in one short message. Blue gets one last line. Reveal `IMG_3` on the word that completes the twist. Hold it fully visible for at least 1.2 seconds after the last word, then cut audio and picture together. No explanation, outro or subscription request.

Before synthesis, check the entire story for consistent names, dates, amounts, ownership and who knows what. Read the first and last exchanges together. If the ending would still work after replacing the opening demand, strengthen the callback.

## 5. Build the picture

**Gameplay.** Use a different continuous, rights-cleared stretch of native 60 fps Minecraft parkour for each Short. Look first in supplied and approved assets, then in permitted libraries or record a new run if available. Select enough footage for the full measured cut. Track source identity and in/out times across runs. Reject overlapping intervals, obvious loops, deaths, abrupt stops, HUDs, hotbars, facecams, commentary, watermarks and distracting logos.

Check source provenance, timing and motion for native cadence. A 60 fps export tag alone cannot establish source cadence. Never pass duplicated or interpolated frames off as native gameplay. Reframe landscape footage around the actual landing path. Keep the lower play area visible. If no suitable source is available, finish the independent assets and identify the missing footage.

**Images.** Create three real, original image files per story, nine per batch. Use a candid phone photo or believable fictional screenshot for the hook, decisive evidence for the second drop and a visual punchline for the third. Generate photos with an available image tool. Draw receipts, chats, dates and amounts programmatically for exact text. Use fictional details, consistent props and no private information. Inspect each asset at its final display size. Repair distorted details, unreadable text, bad crops or a mismatch with the dialogue.

**Chat.** Build the interface programmatically at 1080 × 1920, 9:16, 60 fps. Keep these defaults consistent across all three videos.

| Element | Specification |
| --- | --- |
| Panel | Black `#000000`, centered, about 886 px wide, target y = 230–1056 px |
| Page 1 header only | Back indicator `< 11`, gray circular initial, `Unknown >`, video-call icon |
| Gray | Left, `#262629`, white type |
| Blue | Right, `#0A84FF`, white type |
| Type | Licensed SF Pro when available, otherwise a close readable sans serif. Start around 42 px and measure actual glyphs, line breaks and emoji |
| Motion | Fast 4–7 frame scale or slide, readable from onset, with voice and pop at first appearance |

Use rounded bubbles, consistent padding and tails on the speaker’s side. Compute all text, tail, header and image bounds before rendering. Keep earlier messages stationary until a page clears. Normally fit 4–6 bubbles, up to seven in the volley. If crowded, shorten editable lines or move whole exchanges to another page before shrinking type. Preserve the three image beats and intact couplets. Replace each page on the first frame of the next one with no blank frame. Do not reset the gameplay.

## 6. Let the voices set the timeline

1. Resolve real provider voice IDs before synthesis. Prefer ElevenLabs Adam or Brian for Blue, a calm American male with dry amusement and controlled intensity. Use the Gray profiles above. Audition a short exchange for contrast. If needed, use a comparable authorized provider and log the substitution. Keep each character’s voice stable.
2. Generate an audio file for every spoken bubble. Use nearby lines for delivery context without voicing labels, markup, filenames or directions. Apply the target **1.12× speed once**, in synthesis or post-processing. Trim dead air without cutting consonants. Repair glitches, awkward emphasis and mispronounced names.
3. Work at 48 kHz. Measure each fully processed clip in samples. At 60 fps one frame spans 800 samples. Start the bubble, voice and pop together. Round the next start up to a frame boundary from the actual voice end. Include that rounding in the silence budget. Allow up to 80 ms between normal lines and 50 ms in the volley. Avoid overlapping words.
4. Compute the final frame count from the last voice end, image reveal and hold. If long, tighten low-value lines first. If short, add a meaningful reversal or strengthen the setup. Regenerate changed lines, recompute downstream timing and recheck layout. Favor natural speech over forcing the word target.
5. Mix actual rights-cleared or originally synthesized cues. Use a quiet `IMESSAGE_POP` on every spoken bubble and `IMAGE_POP` on each image. Place `VINE_BOOM` on marked major Blue punchlines and all five couplet endings. Use only one impact when cues coincide. Keep tails clear of the next word.
6. Censor one or two mild profanities per story. Mask the displayed word and replace the spoken interval with `BLEEP` using measured word boundaries or separately generated surrounding phrases. Check that the word is inaudible and neighboring syllables survive.
7. Keep gameplay audio, when present, about 24 dB below dialogue. Duck music and effects under speech. Aim for **−14 LUFS integrated** with a ±1 LU working tolerance and **true peak ≤ −1 dBTP**. Measure the decoded AAC mix after encoding.

## 7. Save, validate and render

Create `DAILY_SHORTS_YYYY-MM-DD/` with `VIDEO_01_MORNING/`, `VIDEO_02_AFTERNOON/` and `VIDEO_03_NIGHT/`. In every slot save the following.

| File or folder | Required content |
| --- | --- |
| `script.txt` | One line per spoken bubble in the format below |
| `renderer.json` | Ordered JSON array of spoken bubbles. Use the fields below |
| `timeline.json` | One event per bubble linked by array index. Store start frame, voice start and duration in samples, timed SFX, image start and end frames, page-clear frame and relative asset paths. Include music and gameplay offsets |
| `metadata.json` | Lowercase title of at most six words ending in 💀, exactly five relevant hashtags, short description, fictional names, archetype, providers and voice IDs, three detailed image prompts or graphic briefs, source credits, gameplay range and measured runtime |
| `assets/`, `voiceovers/` | Actual images, permitted media, sound cues and processed voices. Record references for source files that cannot be redistributed |
| `final_video.mp4` | Only the export that passes section 8. Keep playable candidates awaiting review as `review.mp4` |

```text
[PAGE_#] | [SPEAKER] | [BUBBLE TEXT] | [SFX] | [VISUAL/IMAGE CUE]
```

Each renderer object has a positive integer `page`, a `speaker` of `GRAY` or `BLUE`, a nonempty display `text`, an `sfx` array of cue IDs, an `image_id` of `IMG_1`, `IMG_2`, `IMG_3` or JSON `null`, and a Boolean `clear_after`. Mark only the last bubble of each page true. On the last page, clear at the final cut.

Parse both manifests. Confirm sequential pages, one voice per bubble, one appearance per image in order, valid paths, monotonically increasing starts, correct page clears and no cue outside the video. Treat time ranges as start-inclusive and end-exclusive.

Render each complete timeline immediately. Composite chat and images over continuous gameplay, mix the synchronized tracks, then encode **MP4, H.264, 1080 × 1920, constant 60 fps, yuv420p, CRF 18 or equivalent, AAC stereo 48 kHz, fast start**. Keep test renders separate.

## 8. Check the actual exports and repair defects

Perform these checks per file. Record observations, timestamps, measurements, substitutions and any skipped tests in `production_report.txt`.

- **Story** — Verify the hook, page-3 evidence, 12–14 connected jabs, exact signature exchange, ten rhyming lines, five pairs, surrender, final callback and cross-batch originality within available history.
- **Picture** — Inspect the first frame, every image drop, densest page, rapid exchange, finale and last frame at phone size. Check bubble alignment, readability, colors, stable page changes, gameplay motion and unintended black or frozen frames. Confirm the hook image is visible before frame 180 and the final image stays fully visible for at least 72 frames after speech ends.
- **Sound** — Check dialogue, pronunciation, voice identity, effects, bleep coverage, music, loudness, peaks and synchronization. Review both speakers, the fastest exchange and the last couplet by listening when supported. Check early and late cues for drift. Label any unavailable listening or visual review explicitly.
- **File** — Inspect streams and frame timestamps with FFprobe or equivalent. Verify export settings, audio presence, 60–90 second runtime and audio/video alignment. Decode the whole MP4 with error reporting enabled. A successful encode alone is insufficient.

Score hook /15, comedy and originality /20, dialogue and pacing /15, finale and twist /15, visuals /15, audio and sync /15, technical compliance /5. Target **90/100**. Give a concrete reason for each deduction. This is an editorial self-assessment. Leave unassessed categories unscored and never invent a total.

Apply recovery at every stage. Diagnose the failure, switch to an equivalent authorized tool if needed and rebuild only affected assets and dependent outputs. Make up to three targeted repair attempts per failed stage within available resources. Repeat affected checks and verify the final encode again. Continue other slots during a blocker.

- **VERIFIED** — All required checks passed, the score reached 90 and the final file exists. A high score cannot override a failed check.
- **REVIEW** — Playable candidate with an unresolved issue, missing review or score below target. State the exact issue and timecode when applicable.
- **BLOCKED** — No playable candidate. Preserve completed work and identify the missing capability, permission or asset and the stage to resume.

## 9. Deliver the batch

Update persistent `production_history.json` when available. Save a batch copy with each premise, opener, nicknames, punchlines, rhyme pairs, twist, image concepts, gameplay source intervals, slot status and batch ID. Keep retries linked to their original entries. Include the report, manifests, reusable rendering code or project reference and permitted assets. Create and test the batch ZIP when supported.

Return a compact table with slot, title, five hashtags, measured runtime, resolution and frame rate, QC status, score if assessed and a working MP4 link for each available export. Link the ZIP separately. List any incomplete work and substitutions in a few lines. Keep production scripts and logs in the files. Never invent a link, claim a check you skipped or imply future runs are scheduled.

**Begin this batch now.** Inspect the project, create the three stories and assets, synthesize, render, check, repair and deliver all available outputs in this run.

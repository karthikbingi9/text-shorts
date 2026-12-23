# Shared contract

Keep credentials, inputs, generated runs and production history private. Run from the repository root. Reserve a stable ID per episode. Never overwrite a verified file. Preserve the [iSpoof credit](ui/ispoof/NOTICE.md). No paid access, external publishing or scheduling.

## V4

Use the [V4 data and release contract](docs/outputs.md) and [production guide](SHORTS_FACTORY_V4.md). A V4 batch has batch.json and numbered VIDEO_NN slots. Work with batch, resume, repair and analytics. Choose 1, 3, 5 or 10 slots at 30 or 60 fps. Use 48 kHz sample positions relative to program start. The inspection gate is separate from scored editorial review. Never run the classic lint, plan, render, qc or audit on a V4 slot.

## Classic V3 only

### Production files and commands

Run commands from the repository root. Replace SLOT with a slot directory and BATCH with its parent. Use the same paths on retries.

## Inputs and state

- Keep optional SCRIPT.txt at the project root. Store local references, cleared footage, audio, and fonts under inputs/. Keep provider credentials in the environment. Keep credentials, generated media and production history out of version control.
- Set SHORTS_FONT to a licensed local font path when needed. Default to DejaVu Sans. The font must cover all displayed glyphs. Check emoji support before using emoji inside a message.
- For a new run create runs/DAILY_SHORTS_YYYY-MM-DD/ using Asia/Kolkata and one directory each named VIDEO_01_MORNING, VIDEO_02_AFTERNOON and VIDEO_03_NIGHT. Append a suffix for a separate completed-day rerun. Never overwrite a verified slot.
- Keep reference.json, production_report.txt and a copy of the updated history at batch level. Each slot gets story.json, renderer.json, script.txt, metadata.json, cues.json, timeline.json, gameplay.json, assets/, voiceovers/, technical.json and the actual candidate or final. Record partial state in the report. Put persistent production_history.json in runs/.

## Message data

Start with the structure in [examples/renderer.json](examples/renderer.json). Use fresh dialogue. Rows are in display order. Each has page (integer), speaker (GRAY or BLUE), text (display version), sfx (unique list), image_id (IMG_1, IMG_2, IMG_3 or null) and clear_after (Boolean). Mark the last bubble per page true. The helper implements the nine-page V3 template. Reflow within those pages. For an explicitly locked exception, adapt the validator and timing together or report a conflict.

Use [examples/metadata.json](examples/metadata.json) for the editorial fields. Add provider, model, voice ID and speed per speaker, actual runtime_seconds after encoding, source credits, QC status and substitutions. Specify five distinct hashtags. Use unique premise, receipt, twist and final_visual descriptions. The audit compares normalized strings. Review equivalent jokes and reused plots manually.

## Voice timing and artwork

Place processed mono PCM16 WAVs at 48,000 Hz in voiceovers/001.wav, 002.wav and so forth. Apply speed once. Use a local one-based bubble number as the bleep key. Offsets are integer samples relative to the beginning of that processed line. Use start-inclusive, end-exclusive bleep intervals. Every marked BLEEP has exactly one matching offset pair.

For example, an image arriving 0.25 s into its associated line and a bleep between 0.30 and 0.45 s on line 19 give this shape. Replace every offset with the actual measurement.

```json
{
  "images": {"IMG_1": 12000, "IMG_2": 0, "IMG_3": 38400},
  "bleeps": {"19": [14400, 21600]}
}
```

Save this structure as cues.json. The timeline uses zero-based start frames and absolute audio samples, with 800 samples per frame. Each image persists to the end of its page. The last remains fully visible for at least 72 frames after the last word. Mark times against the processed audio, never against an untrimmed take.

Place the three real PNGs in assets/IMG_1.png through assets/IMG_3.png and supply assets/music.wav for the full finale. Optional assets/IMESSAGE_POP.wav, IMAGE_POP.wav and VINE_BOOM.wav replace synthesized accents. Use licensed sound. Keep private uncensored takes out of shareable files.

## Gameplay

Save gameplay.json using a real source path relative to the slot, or a local absolute path. These example declarations are deliberately unverified. Supply truthful values only after inspection.

```json
{
  "path": "../../../inputs/gameplay/route-a.mp4",
  "source_id": "route-a-original",
  "start_frame": 120,
  "rights": "",
  "native_60_verified": false,
  "hud_free": false,
  "use_audio": true
}
```

Keep the same source_id and frame origin across copies of one recording. The renderer checks declared clearance, stream rates and available duration. Only visual review plus reliable provenance can justify native 60. If commentary is present, select a clean recording.

## Command reference

| Command | Effect |
| --- | --- |
| python3 -m shorts doctor | Check local Python, FFmpeg, fonts and dependencies. Does not contact providers |
| python3 -m shorts demo | Render and inspect a marked four-second layout test under build/ |
| python3 -m shorts lint SLOT | Validate the dialogue. A direct renderer.json path also works |
| python3 -m shorts audit BATCH | Compare all three scripts with each other and prior history. Write history_candidates.json. Review any gameplay_pending entries before delivery |
| python3 -m shorts plan SLOT | Read all WAVs and cues.json, then write timeline.json and script.txt. Run before choosing gameplay |
| python3 -m shorts render SLOT | Replan, add gameplay and music offsets, mix, composite and decode. Write review.mp4 and technical.json. Existing verified files are protected |
| python3 -m shorts qc SLOT | Check timing and fully decode review.mp4 or final_video.mp4. The technical result stays REVIEW pending editorial assessment |

Do not rerun plan after render without rebuilding the candidate. If any input changes, regenerate all dependent outputs even when duration is unchanged. Keep earlier candidates separate during repairs.

Audit may run before audio exists. After all gameplay is selected, rerun and require an empty gameplay_pending list. Merge accepted rows from history_candidates.json into the persistent JSON array by id, preserving earlier rows. A row stores id, keys and gameplay as [source_id, first_frame, exclusive_end_frame]. Do not reserve abandoned drafts as releases. Update the report and verify the batch ZIP independently.

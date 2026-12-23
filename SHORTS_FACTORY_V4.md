# Text Shorts Factory V4

## Production request for a coding agent

> Use the V4 director and [production route](prompts/V4.md) to create a private batch of three original American English chat comedies. Read [the contract](CONTRACT.md), the latest allowed reference snapshot and the local history. Write and compare at least three pitches per open slot. Use fresh dialogue, one small visible clue, distinctive fictional speakers and an ending that changes what we think happened. Finish the actual renders, inspect with and without sound, repair weak spots, score honestly and package only the completed material. Keep unresolved slots visible. Use no paid resources, uploads or scheduling.

Replace the count, brief, voices or supported profile as needed. The agent handles research, editorial choices, rights checks and the last review. The command line can run unattended from story selection through technical QA, then pause safely at REVIEW. A machine without a reviewer must leave that status intact.

## Start a run

Follow [setup](README.md) first. Run from the project root inside the environment. Keep the project ledger between sessions. Use one of these paths for a fresh batch.

```bash
python3 -m shorts batch --count 1 --profile clean --id solo
python3 -m shorts batch --count 3 --profile smooth --id trio --jobs 2
python3 -m shorts batch --count 5 --profile lite --stories inputs/five.json --id five
python3 -m shorts batch --count 10 --profile daily --stories inputs/new.json --id ten --jobs 2 --plan-only
python3 -m shorts resume runs/ten --jobs 2
```

- No story flag selects from 16 finite demonstration concepts with competing openings, directed lines and casting. Use this to check setup. Repeated batches will exhaust the deck. Production drafts belong in private JSON arrays following [the field example](examples/story-pool.json). For ten episodes supply about 30 genuinely distinct drafts. The example itself is public test material.
- For an optional local language model install `python3 -m pip install llama-cpp-python` with the build tools for your platform. Run `python3 -m shorts batch --count 3 --writer-model inputs/models/writer.gguf --id local` with a properly licensed, chat-capable local GGUF supporting an 8192-token context and JSON output. No model is downloaded automatically. The writer uses [the author brief](prompts/AUTHOR.md), prior premises, recent validation feedback, reference defaults and observed analytics. It attempts up to four drafts per slot, targeting three eligible alternatives per slot. Hardware and output quality vary. This optional backend was tested with an injected generator only.
- For an offline rehearsal with FFmpeg libflite, use `python3 -m shorts batch --count 1 --provider flite --profile lite --id rehearsal`. This reserves the concept. Flite cannot be promoted. Never switch a real batch silently to a different voice.
- Supply `--reference inputs/research.json` to replace the offline evidence snapshot. The runner records it. Research is a separate agent pass. The author can consume defaults, while code-owned safety and timing limits remain fixed.
- Batch IDs default to the Kolkata date with a suffix if needed. An explicit existing ID is refused. Use `--seed 44` to control story selection given the same pool, ledger and runtime. A plan reserves entries, then resume renders them. A shortfall is explicit and returns a failing exit code. Use new stories and a new ID for the missing count.
- Run `python3 -m shorts analytics inputs/results.json` only with supplied results, then `python3 -m shorts analytics` to read the summary. No channel login or automated telemetry is used.

| Profile | FPS | Background | Encoder |
| --- | ---: | --- | --- |
| daily | 30 | generated scrolling skyline | veryfast, four threads |
| smooth | 60 | generated scrolling skyline | veryfast, four threads |
| clean | 30 | dark solid | veryfast, three threads |
| lite | 30 | dark solid | ultrafast, two threads |
| gameplay | 60 | approved local footage | veryfast, four threads |

## Direct the episode

1. Start with the final consequence. Ask what small detail would make it inevitable in retrospect. Write a visible problem, an objection, a second consequence, a moment of relief and the reversal. Combine beats when a shorter exchange works. Vary the speaker who wins. A second message from one character can land harder than a mechanical alternation.
2. Read only the first two bubbles on a phone. Aim for the problem within two seconds. Strip greetings, interchangeable burns and requests to explain the joke. The last turn should change the meaning of a prior object or decision. End there. Build the loop through recognition on replay.
3. Compare premises and endings against history and source notes. Rank candidates across genres. Inspect selection.json for exclusions. Confirm who knows what, the logic of any card and whether both people sound like themselves. Rehearse contractions and names. Resolve unclear dates and abbreviations in spoken fields.
4. Choose occasional meaningful reaction, quote or receipt cues. A fictional two-line card is strongest when it contradicts a claim. Let performance carry the joke when a graphic would give away the turn. Keep external media local and cleared. Use a quiet background without music by default.
5. Read report.json and inspect each review.mp4. Check the hook, every entrance around a scroll, cards, final hold, audio attacks, diction and sync. Use qa.json and technical.json to localize problems. For any defect, edit only the affected story.json or restore its missing input, then run `python3 -m shorts repair runs/ten --jobs 2 --retries 2`. Verify the result. Never recycle a score across changed bytes.
6. Fill review.json using [the output contract](docs/outputs.md) after actual listening and viewing. Run `python3 -m shorts resume runs/ten` to evaluate the report, protect passing files, refresh the ZIP and persist history. Compare all statuses with the request. Deliver the actual final files, QA and any remaining blockers. No public actions.

See [troubleshooting](docs/troubleshooting.md) for failed or interrupted work and [migration](docs/migration.md) for the classic workflow.

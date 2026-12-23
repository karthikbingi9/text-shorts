# Text Shorts Factory V4

Create private fictional two-person chat comedies locally. The default V4 workflow scores candidate scripts, casts two synthetic voices, measures each line, renders a scrolling iSpoof chat and checks the decoded 1080 × 1920 H.264/AAC video. An editing agent or reviewer must listen, check the muted cut and document the verdict before promotion. No upload, scheduling, paid API or background job.

## Quick start for Linux

Use Python 3.10+ with venv, FFmpeg 6+ with ffprobe, libx264, AAC and loudnorm, DejaVu Sans regular and bold, curl and sha256sum. Tested on Python 3.12. The optional voice download uses the [Kokoro v1.0 release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) and verifies both files. See the [model card](https://huggingface.co/hexgrad/Kokoro-82M). Review the terms for your use. Runtime is offline.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-voice.txt
bash scripts/setup-voices.sh
python3 -m shorts doctor
python3 -m shorts batch --count 3 --profile daily --id first --jobs 2
python3 -m shorts resume runs/first
```

For a first rehearsal the included 16 example concepts work offline. For a real series use fresh drafts with `--stories inputs/new.json` or the optional local writer. Read the [production guide](SHORTS_FACTORY_V4.md) for agent instructions, output paths, review and other profiles. Run `bash scripts/check.sh` for local checks, or add `--with-flite` for a disposable 60 fps damage and recovery test with FFmpeg libflite. The [V4 route](prompts/V4.md) maps all 27 skills to their inputs and outputs.

| Find | Read |
| --- | --- |
| Input fields, review and status | [Contract](CONTRACT.md) · [Output schema](docs/outputs.md) |
| Engineering | [Architecture](docs/architecture.md) · [Migration](docs/migration.md) · [Troubleshooting](docs/troubleshooting.md) |
| Evidence | [Audit](docs/audit.md) · [Reference comparison](docs/references.md) · [Benchmark](docs/benchmark.md) · [Changes](CHANGELOG.md) |

# Classic V3 workflow

Create three original fictional text-message Shorts with an agent, a dark-mode [iSpoof](ui/ispoof/NOTICE.md) chat display and a local FFmpeg renderer. The opening claim, evidence image and final visual are linked by one story. Gray appears on the left. Blue answers on the right.

<img src="docs/chat-preview.png" alt="Four messages about charging for stairs, rendered by the iSpoof video adapter" width="440">

## Start in your coding agent

Open this repository as the workspace in Antigravity, Gemini CLI or Codex. Paste the following request.

```text
Read AGENTS.md and execute prompts/IMPLEMENT.md in full.
Use SHORTS_FACTORY_V3.md and all ten project skills.
Keep the iSpoof UI connected to the actual video render.
Implement and test missing integrations, then produce one three-video batch.
Report any real blockers and preserve resumable work. Never publish or schedule.
```

| Task | Prompt |
| --- | --- |
| First setup and implementation | [IMPLEMENT.md](prompts/IMPLEMENT.md) |
| Master production brief | [SHORTS_FACTORY_V3.md](SHORTS_FACTORY_V3.md) |
| New batch | [RUN_BATCH.md](prompts/RUN_BATCH.md) |
| Repair or resume | [RESUME.md](prompts/RESUME.md) |
| Original V3 launch text | [LAUNCH_V3.txt](prompts/LAUNCH_V3.txt) |

**What runs locally** — Dialogue validation, literal duplicate and interval checks, measured voice timing, iSpoof chat layout, sound effects, music mixing, H.264 export, full decode, frame timing and loudness checks. The example is an original 49-message conversation. Tests use a marked video chart and tones.

**What the agent supplies** — Original writing, image generation, authorized speech synthesis, cleared gameplay and music, listening and visual review, history updates and ZIP delivery. The first-run prompt directs the agent to connect missing providers and automate these steps in your environment. There are no API keys, channel credentials, upload jobs or automatic purchases in this project.

## Skills and prompt library

| Skill | Task prompt |
| --- | --- |
| [Director](.agents/skills/shorts-director/SKILL.md) | [Coordinate the three slots](prompts/RUN_BATCH.md) |
| [Reference](.agents/skills/shorts-reference/SKILL.md) | [Compare pacing and framing](prompts/01-reference.md) |
| [Story](.agents/skills/shorts-story/SKILL.md) | [Design three different consequences](prompts/02-stories.md) |
| [Dialogue](.agents/skills/shorts-dialogue/SKILL.md) | [Write the exchanges](prompts/03-dialogue.md) and [finish the five couplets](prompts/04-finale.md) |
| [Images](.agents/skills/shorts-images/SKILL.md) | [Make the three visual drops](prompts/05-images.md) |
| [Voices](.agents/skills/shorts-voices/SKILL.md) | [Cast and synthesize each character](prompts/06-voices.md) |
| [Gameplay](.agents/skills/shorts-gameplay/SKILL.md) | [Select nonoverlapping parkour intervals](prompts/07-gameplay.md) |
| [Sound](.agents/skills/shorts-sound/SKILL.md) | [Place effects and mix speech](prompts/08-sound.md) |
| [Compositor](.agents/skills/shorts-compositor/SKILL.md) | [Animate the iSpoof chat](prompts/09-composite.md) |
| [Review](.agents/skills/shorts-review/SKILL.md) | [Verify and package exports](prompts/10-review.md) |

The [reference notes](.agents/skills/shorts-reference/references/style.md) separate public KiroText preview observations from creative defaults. Add authorized reference files under inputs/references/ for a closer timing comparison. Use original dialogue, fictional evidence and independent voices.

## Local verification

Use Python 3.10 or later, FFmpeg 6 or later with ffprobe, libx264, AAC and loudnorm, and the DejaVu Sans font or a compatible local typeface. On Linux, run from the repository root.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m shorts doctor
python3 -m unittest discover -s tests -v
python3 -m shorts lint examples/renderer.json
python3 -m shorts demo
```

The short test lands in build/layout-test.mp4. For all nine pages, run `python3 tests/full_render.py` and inspect build/nine-pages-test.mp4. These checks use no network service or paid credits.

Read [CONTRACT.md](CONTRACT.md) for real asset paths, timing units, review commands and the history format. Keep private work under inputs/ and runs/. Only reviewed outputs can become final_video.mp4. A technical pass alone leaves the candidate at REVIEW.

## Chat UI

The renderer reads the adapted [iSpoof stylesheet](ui/ispoof/chat.css) for every process. [The video adapter](shorts/visual.py) draws the sender-specific corners, contact header and attachment layout using the same rules. The dark overrides are separate from the upstream styles. See [attribution and changes](ui/ispoof/NOTICE.md) and the [Apache 2.0 license](ui/ispoof/LICENSE). This project is independent of the reference channel and iSpoof.

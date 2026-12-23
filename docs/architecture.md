# V4 production architecture

## Execution boundary

The coding agent directs the project roles in [route order](../prompts/V4.md). A role is a set of instructions with a concrete artifact and acceptance test. The Python CLI does not spawn 27 model processes. The editor supplies rights decisions and creative review. All rendering, checks, caches, archives and history updates run locally. Nothing monitors the channel or starts automatically.

| Path | Responsibility |
| --- | --- |
| .agents/skills, prompts | Role activation, agent manifests, examples, specialist decisions, V3 compatibility and the V4 author prompt |
| examples, profiles.json | Public fixtures, seed material and five encoding profiles |
| shorts/__main__.py, contract.py | CLI dispatch, health checks, classic schema and atomic JSON replacement |
| shorts/editor.py, writer.py | Candidate ranking, critique, content memory, optional GGUF generation, metadata and rubric |
| shorts/factory.py | Batch reservation, workers, retries, checkpoints, packaging and analytics |
| shorts/speech.py | Local Kokoro and Flite adapters, sample measurement, per-line cache |
| shorts/visual.py, stage.py, ui/ispoof | CSS geometry and colors, card drawing, safe chat area, typing, scroll and frame streaming |
| shorts/cut.py, media.py | 48 kHz clock, background preflight, mix, encode, stream inspection and decoded speech comparison |
| tests, scripts, docs | Regression and media fixtures, setup, operational guidance and measured results |

## Planning and reuse

The author or seed deck proposes stories. A deterministic shuffle breaks ties. Nine script checks give actionable notes. Eligibility requires at least six checks and no conflict. Prefer new genres and penalize recent repetitions by 0.25 per occurrence in the previous 30 ledger rows. Compare normalized fields, salient word sets with a small synonym map and sequence similarity against current and prior versions. Vocabulary overlap uses a 0.72 Jaccard threshold with at least three concepts per story field. Sequence matching starts at 16 characters and 0.85 similarity. This can miss paraphrases and flag common lines. A separate reviewer compares the mechanism and ending against any authorized references. No embeddings service or channel-wide originality guarantee.

One Linux file lock protects reservation, replaced JSON files and performance history. New work reserves the story before media creation. A changed script retains prior keys. Existing slots keep their identities. V4 workers share a line cache protected during synthesis. The content key includes spoken text, voice, rate, direction, model identity and the speech implementation. A cache sidecar detects damaged audio. Stage checkpoints include inputs and hashes of each output. Replacing a missing or changed artifact rebuilds dependent work when their keys change. Timeline and metadata are cheap to recompute. A failed slot is recorded separately. The encoder uses a temporary path, then moves the completed candidate into place. Verified exports use a create-only hard link and stored file hashes. Delivery archives are reread for CRC errors before replacement.

## Timing and sound

At 30 fps each frame spans 1,600 samples. At 60 fps it spans 800. Every speech start lands exactly on its bubble frame. Measured speech plus a pause, reading time and a minimum hold compete for the longest duration. A short draft can gain at most about 0.24 s per message to reach 25 s. Longer deficits require rewriting. Evidence arrives about 65% through its take. The final beat has a 1.24 s extra hold. Direction uses casting, writing, punctuation, rate, whisper gain and timing. A label alone cannot produce authentic laughter or guarantee an emotion.

The panel is 886 pixels wide at x=68, y=236 on a 1080 × 1920 canvas. Full older rows leave before the next bubble enters. The header, effects, quoted messages and read indicators have reserved space. Repeated frames reuse PNG data. A procedural skyline pans behind the panel, or a solid background reduces work. Gameplay is serialized to prevent interval races. Native cadence and rights require a person or agent to review the source. A grayscale motion test flags stalls, jumps and some bright stationary corner graphics. The check can miss subtle marks.

Messages use synthesized sweeps, typing, evidence and a final bass accent. Optional music ducks under voice. The master uses gain chosen from measured loudness and available true-peak headroom. Final checks include timestamps for every frame, full decode, stereo 48 kHz AAC, end drift below 50 ms, scaled-frame contrast and integrated −15 to −13 LUFS with peak at most −1 dBTP. Every decoded line must correlate above 0.60 with its timed original. This detects many missing or shifted takes. Only listening can establish diction, meaning and comic timing.

## Resource envelope

Use one worker on small machines. Parallelism is capped at four workers, and voices are serialized to avoid concurrent model loads. The disk preflight requires over 300 MiB free per worker. Allow extra space for the full batch and cache. The renderer uses libx264 on CPU. Device indicators are diagnostic only. No hardware encoding backend is enabled. Source, model and package versions can change rendered bytes. The same-host repair fixture checks digest stability.

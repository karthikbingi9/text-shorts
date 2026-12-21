---
name: shorts-director
description: "Coordinate a three-slot run of original text-message Shorts. Use for a new daily batch, production setup or resuming unfinished slots in text-shorts."
---

# Shorts Director

Start at the project root. Read SHORTS_FACTORY_V3.md for the editorial and delivery requirements, then prompts/IMPLEMENT.md for first-time setup or prompts/RUN_BATCH.md for a normal run. Treat the master document’s start command as active only for an explicit production request.

1. Run `python3 -m shorts doctor`. Inventory SCRIPT.txt and inputs/ without printing secrets. Keep the data under runs/ and select a dated batch in Asia/Kolkata. Reuse an unfinished matching batch on retry. Record each slot's state and last valid artifact.
2. Follow the actual SKILL.md files in this order. Use shorts-reference once, shorts-story across the batch, then shorts-dialogue, shorts-images and shorts-voices per slot. Use shorts-gameplay and shorts-sound after measured timing, shorts-compositor to render, shorts-review to verify and deliver.
3. Use the input and output conventions in CONTRACT.md. Fix the earliest broken input. Invalidate dependent artifacts and leave successful independent work intact. Apply the V3 retry budget. Record missing resources precisely, including the affected slot.
4. Finish with the three statuses and real links or paths. Never publish, schedule, spend outside authorized limits, or commit private inputs. A successful test clip demonstrates the renderer only.

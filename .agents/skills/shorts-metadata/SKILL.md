---
name: shorts-metadata
description: "Use to package the story without a spoiler in the text-shorts project."
---

# Metadata

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to package the story without a spoiler.

1. Start with premise, topic, genre and finished video.
2. Write a short title naming the tension. Check the first frame supports it. Read the automatically derived description aloud and compare with the actual conflict.
3. Deliver metadata.json with title, description and tags. Hand off to `shorts-review` when applicable.

**Acceptance check**
Keep the last fact out of the title, five distinct relevant tags and no invented audience claims.

**Calibration**
Keep “the vanishing rehearsal”. Reject “you will never believe what happens”.

**Recovery**
If the check fails, tighten the title or revise topic and regenerate metadata. Record the unresolved issue if it persists.

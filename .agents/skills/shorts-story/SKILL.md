---
name: shorts-story
description: "Use to develop candidates before casting in the text-shorts project."
---

# Story

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to develop candidates before casting.

1. Start with brief, reference.json and prior premise keys.
2. Draft three consequences per open slot. Write backward to a small visible clue, then change who benefits and compare outcomes.
3. Deliver story pool following examples/story-pool.json. Hand off to `shorts-character-engine` when applicable.

**Acceptance check**
Both characters need a motive and the consequence must follow without narration.

**Calibration**
Keep “an umbrella deposit rewards the thief for returning it”. Reject “a stranger appears with prize money”.

**Recovery**
If the check fails, replace an interchangeable premise before recording. Record the unresolved issue if it persists.

## V3 route only

Read prompts/02-stories.md and the slot constraints in SHORTS_FACTORY_V3.md. Start with the last image and the tiny fact that makes it inevitable. Keep supplied dialogue intact when locked.

For each empty slot compare three endings. Pick one that changes the cost of an earlier line, gives the quieter character a decision and can be communicated by a single object. Reject premises that merely change the antagonist's job. Rotate the comic mechanism, evidence format and what Gray risks.

Check against the other slots and production_history.json. Save the selected beats to story.json in the slot and fill the editorial fields of metadata.json using CONTRACT.md. Hand the writer specific words to reverse, a prop continuity note and a clear reason for Gray to concede. Avoid recycling any of the examples.

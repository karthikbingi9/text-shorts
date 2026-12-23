---
name: shorts-dialogue
description: "Use to turn beats into spoken messages in the text-shorts project."
---

# Dialogue

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to turn beats into spoken messages.

1. Start with selected premise and cast.
2. Write in American English, alternate attack and deflection, then read the exchange with speaker labels removed. Preserve locked words.
3. Deliver ordered messages and generated script.txt. Hand off to `shorts-dialogue-humanizer` when applicable.

**Acceptance check**
Every message must add a fact, joke or setup. Check both speakers appear and no duplicate normalized line.

**Calibration**
Keep “You laminated the apology?”. Reject “I am messaging you regarding this issue”.

**Recovery**
If the check fails, split a long sentence at a change of thought and retime. Record the unresolved issue if it persists.

## V3 route only

Read prompts/03-dialogue.md and prompts/04-finale.md. Work from story.json, the evidence and any locked script. Use the exact speaker and cue fields in CONTRACT.md. Refer to examples/renderer.json only for shape and pacing.

Give the second message a reversal. Change Gray's tactic when Blue proves a point. Break long comebacks at a meaningful pause. Make the volley escalate through the situation's own nouns. Keep the signature once, then write ten Blue lines. Speak the end words aloud in pairs. Keep the final reveal out of pair five.

Run `python3 -m shorts lint SLOT` for each slot and `python3 -m shorts audit BATCH` before spending voice credits. Resolve warnings with an actual read-through. The validator cannot hear rhymes or judge a joke. Regenerate script.txt via the plan command once voices exist.

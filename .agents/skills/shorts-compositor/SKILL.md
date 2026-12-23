---
name: shorts-compositor
description: "Use to build and inspect the animated cut in the text-shorts project."
---

# Compositor

## V4

Use [the shared contract](../../../CONTRACT.md) and [stage order](../../../prompts/V4.md). Apply this pass when asked to build and inspect the animated cut.

1. Start with profile, CSS, timeline, art and mix.
2. Keep the actual CSS adapter connected, compare left and right alignment, then inspect first frame, transitions and image hold. Watch for an old bubble stranded under the header.
3. Deliver review.mp4 and cover.png. Hand off to `shorts-render-optimizer` when applicable.

**Acceptance check**
Check H.264 1080 × 1920 yuv420p, constant selected cadence and continuous readable arrivals.

**Calibration**
Keep “old messages retire as whole turns”. Reject “a static full conversation shown from frame zero”.

**Recovery**
If the check fails, reflow the failed turn or shorten the attachment and resume. Record the unresolved issue if it persists.

## V3 route only

Read prompts/09-composite.md and CONTRACT.md. Preserve the iSpoof chat UI in ui/ispoof/chat.css and shorts/visual.py, including the attribution in ui/ispoof/NOTICE.md. Keep the upstream message rules and the dark overrides separate. Run `python3 -m shorts demo` to check the local encoder after a setup change. Confirm source selection and asset paths before a production render.

Run `python3 -m shorts render SLOT`. This replans from WAVs and writes a review candidate, never a verified release. Keep current letters and images inside the chat bounds. Compare the opening, shortest stack, longest page and verse to reference.json. If the layout cannot fit, reflow whole exchanges, preserve evidence on page 3 and keep each couplet together. Regenerate only affected speech and cues.

Inspect the result at phone size, including the crop during a jump and both sides of page changes. Keep the iSpoof adapter active through the final export, including on retries. Send the reviewed candidate to shorts-review.

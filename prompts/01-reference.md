# Calibrate the cut

Act as the reference editor. Read .agents/skills/shorts-reference/references/style.md. Use permitted clips in inputs/references/ and any explicitly supplied reference URLs. Do not download or extract source dialogue, music, voices, images or gameplay for production.

1. Isolate the vertical picture from any player background. For the first page, a normal exchange, the volley, a solo stack and the end, record panel width divided by picture width, top and bottom as fractions of picture height, bubble count, line counts, corner shapes and attachment position. Distinguish the cover from frame zero.
2. Mark the hook, second speaker, first reversal, evidence, first volley jab, start of verse, concession and last image in seconds. Measure ordinary and volley intervals separately. Note when the turn changes and when the same speaker sends a second bubble.
3. Listen only when actual audio is available. Identify contrast, pacing, punctuation, accent placement and music onset. Do not infer voice identities or imitate a real person's voice.
4. Save reference.json at the batch root. For each source include source_id, evidence_type, observed, unavailable and confidence. Use null for unknown measurements. Keep a separate defaults object. With only public previews, use the documented baseline and label it preview-based.
5. Compare the first draft with the same windows. Recommend up to three concrete changes ranked by effect on readability and comic timing. Apply fixes within V3. Keep the iSpoof display, independent stories and source rights intact.

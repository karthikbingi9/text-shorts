> Classic V3 workflow. For a V4 batch or a folder containing batch.json, follow [V4](V4.md) and [the production guide](../SHORTS_FACTORY_V4.md) instead.

# Repair or resume a batch

Locate the requested run in runs/ or the latest matching unfinished one. Read its report, the V3 checks, CONTRACT.md and the relevant project skills. Leave every verified release untouched. Identify the earliest changed input or missing artifact for each unfinished slot.

- Changed story or page boundaries require lint, duplicate audit and a fresh review of visuals, pronunciation and speaker order.
- Changed text, voice or speed requires regenerating that voice file, checking its sample offsets, rebuilding the timeline and confirming the source interval still fits.
- Changed footage or music requires rechecking rights, lengths, overlaps and the mix. Changed CSS requires checking the whole layout again.
- Changed cues, inputs or renderer require a new composite and a complete decode. Never certify an old candidate against new inputs.

Attempt up to three targeted repairs per failed stage within the authorized limits. Continue all unaffected work. Rerun the final audit, update history by slot id, inspect the ZIP and report actual statuses. Never spend new funds, schedule or publish.

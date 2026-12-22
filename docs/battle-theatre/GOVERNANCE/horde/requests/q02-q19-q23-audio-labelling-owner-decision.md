# Owner decision request: audio labelling and tiers of the audio classes (Q02, Q19, Q23)

From: workstream Q02-Q19-Q23 triage (tools/bt/q02_triage.py, q19_triage.py, q23_triage.py), 2026-12-04. Claude did not change anything described here: audio labelling is an owner decision (DEC-001, with DEC-002..005 around it).

## What the gates find

- Q23.4 (`Q23/Q23.4/audio-manifest`): entries of the audio asset manifest do not carry the "modern reconstruction" / "modern recording" mark.
- Q02.2 (`data.audio_sources`, 42 members), Q23.2 (same 42), Q19.4 (`no tier and no flag`, 42): the recordings ledger (`app/data/audio3d/sources.json`) states no tier for any of its 42 entries.
- Q02.2/Q02.4/Q02.5/Q19.2/Q19.4 over `data.audio_calls` (1), `data.audio_commands` (38: 30 members with no extract and a source id in no manifest, 8 plausible-procedural with no procedural block or register id), `data.audio_woods` (1): no reasoning, no premise claim ids, no claim ids.

## What the record says

`decision_log.md`: DEC-001 is listed OPEN (PDF Section S, C.10 and gate Q23 require synthesised or modern-reconstruction content to be marked and forbid calling it period sound; the owner's chat of 2026-10-19 wants no "synthesized" label on the sound). DEC-DELEG-G (2026-11-11, delegated and reversible by the owner) took option (a): disclosure in the what-you-are-seeing panel and the provenance overlay, tier marking stays; the log's own later entry says DEC-001 "stays OPEN and is not picked" and that the product carries one switch, `AUDIO_CONFIG.labelMode` in `app/src/audio3d/provenance.mjs`, default `'pdf'`. The gate reads the PDF wording (mark on the manifest entries), so it fails while the delegated option (a) is the working rule.

## Owner choices (nothing is picked here)

1. Confirm option (a) for DEC-001: then the owner (or a recorded decision) says how Q23.4 is to be read for the audio manifest (the mark in the panel and overlay instead of on every manifest entry), and the gate text is changed only by that recorded decision, never to pass.
2. Choose option (b), the PDF label everywhere: the manifest entries get the mark and `labelMode` default stays `'pdf'`.
3. Say which tier a recording of the right weapon type but not of the 1863 weapon carries (a stand-in, `weaponMatch: type`), and a synthesised command voice (the log says plausible-procedural, marked reconstruction): once stated, the 42 ledger entries and the 38 commands are filled by a builder with `--check`.

Until then the items stay FAIL and the audio ledger entries stay marked as stand-ins in the sound panel; no tier is assigned by Claude.

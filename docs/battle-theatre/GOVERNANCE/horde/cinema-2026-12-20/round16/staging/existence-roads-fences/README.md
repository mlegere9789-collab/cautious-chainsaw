# R16-9 (first half): existence research for 19 roads/lanes and 27 fence lines (Cinema round 16, written 2026-12-23)

Staged patch for the coordinator's one frozen commit. **Nothing keyed was edited**: `structures/structures.json` and `docs/basemap1863/**` are read here and only *proposed* changes are written (`registry_patch_proposal.json`). Governing text: CLAUDE.md "The Law" (cl. 3, 4, 7, 8). Gate under test: `tools/bt/gates/q03_structures.py` `start_basis` (l.106-139) and `HEDGE` (l.14): the start check passes on a record with `preexisting`, a `built` year <= 1863 or "pre-1863", or a registry note that mentions 1863/July/June and contains none of the HEDGE words.

## Result (46 items)

| | roads and lanes (19, register EG-0964) | fence lines (27, register EG-0961) |
|---|---|---|
| **documented** (the source prints the claim) | **12**: RD-004, 005, 009, 010 (Official Records reports); RD-008, RD-024, LN-001w (published narratives); RD-011, 012, 031, LN-001e, LN-004 (NPS reports only) | 0 |
| **inferred** (a stated reading, basis written out) | **5**: RD-013, RD-018, RD-030, RD-032, LN-010 | **1**: FN-0193 (type worm; line assigned by farm and length) |
| **dated negative** | **2**: RD-019, RD-029 | **26** |

`index.json` lists every item with its tier and evidence class; `items/<ID>.json` holds the records (source id, locator, verbatim quote, event date, what it supports, tier) or the dated negative (what was searched, what was found, what was not read). Every quote segment (43) is re-checked by `verify_quotes.py` (exit 0 = all found where stated; run `python3 -I verify_quotes.py`). OCR is quoted as held (e.g. "Karly Corps", "divi sion"); no letter is repaired.

## What the 12 documented items need (apply in the frozen commit)

`registry_patch_proposal.json` has one patch per documented item: the target file (`roads.geojson` / `lanes.geojson` in `docs/basemap1863/features/roads-rail-water/`, KEYED), the new `period_note` (the old text plus a dated sentence with the source id and page), `built` where the source dates the object before 1863 (RD-011, RD-012: "pre-1863"), and a `gate_start_check_after` that **I ran**: `start_basis` on the patched properties returns a basis and no problem for all 12.
Two items need more than an appended sentence, both stated in the patch:
* **LN-001e**: the gate failed it on the word "uncertain" in `notes` ("the woodlot section (2238,3646)-(2320,3520) is read along the edge of the wood and is uncertain"). That sentence is about where two vertices were read on the plate, not about existence. The patch moves it to a new field `geometry_note` (the sentence stays in the product) and removes it from `notes`. If the coordinator prefers to keep `notes` untouched, the item stays failing on that text, not on evidence.
* **RD-031**: the old `period_note` ("present on the 1868-69 survey; standing in July 1863 is probable ... not independently confirmed") is replaced, because the record below it now documents the lane.

Not touched by this work and still false for all 46 items: the gate's `schedule` check (no `structures.json` record / `state_schedule.json` row) belongs to R16-3 and the owner decision it needs. These 12 would clear only the *start* (existence) check of Q03.3.

## Tier rules used (Law cl. 4 and 8)

* **documented**: a held, non-lead source prints exactly the claim (a road named in a participant's report of a July 1863 event; a dated NPS statement). Each record carries `source_kind`; the 12 are of three strengths: 4 on Official Records reports, 3 on published narratives (state commissions, a 1900 recollection, Toombs 1888), 5 on NPS cultural-landscape reports that cite documents not held. If the owner does not want NPS secondary reports to carry "documented", strike RD-011, 012, 031, LN-001e, LN-004 back to inferred; nothing else depends on them.
* **inferred**: a stated reading; **no clearing text is proposed** for these 6 (the gate asks for a dated statement; whether an inferred, marked statement may stand is the coordinator's and the owner's call, Law cl. 6 and 8). Each has `inference` (the basis) and, where useful, `proposed_marking`.
* **negative**: nothing held supports the claim; the item carries a dated search record, leads, and `not_read`.
* No build date, fence type or road was invented. FN-0193 is the only fence line given a type, and its record says the assignment is by farm (98 m) and length (1,470 ft against the 1,476 ft the Record of Treatment prints for the worm fence on the south and west boundaries of Henry Spangler Fields 2 and 3; one of 87 installations with a stated length agrees to 1 %); if that is not accepted it reverts to negative.

## Why 26 fence lines stay negative

The fence types of 1863 are documented per field in NPS-CLR-ROT-V1/V2 (215 installation headings parsed into `rot_fence_installations.json`: GIS IDs, pdf pages, stated lengths, the sentences naming the 1863 evidence, usually "documented as a wooden fence in the 1863 Bachelder Map and as a worm / post and rail fence in the 1868 Warren Map"). But the Record of Treatment names installations by field and GIS ID, and the table GIS ID to OSM way is not held. Length alone does not identify a line (20 of the 27 lines agree to 3 % with two or more of the 87 installations that state a length). Per item, `rot_candidates_same_farm` lists the installations of the nearest farms with their types and lengths: a lead for whoever can tie a line to an installation. **Route to clear more**: the vector drawings 1A-25A / 1B-25B of the ROT (pdf p. 438-471+ of Vol. I; Vol. II) draw the rebuilt fences by symbol (worm, post and rail, wire, stone); georeferencing a drawing to the OSM lines (labelled farm buildings give the control) would type many of the 26. That was not done in this pass and is recorded as **not read**, not as searched.

## Items worth the owner's eye

* **RD-029** (unnamed TIGER edge on the Warfield Ridge / Rose side): NPS-CLR-ROT-V2 pdf p. 90 prints "Rose Farm Lane and Slyder Farm Lane extending southeast from Emmitsburg Road to their respective farm complexes". That is a *candidate identity* for the edge; nothing held ties the edge to it, so the item is negative and the name is not applied.
* **RD-008**: no Official Records report places the "Carlisle road" north of the borough unambiguously (Calef OR27-1-R374 pp. 1030-1032 prints "Carlisle road" and "Carlisle pike" for the road on which Hill's corps was reported advancing about 3 miles from town; it is unclear which road he names, so it is not used). The record rests on two published narratives.
* **RD-004, RD-010**: the records cover the road outside the borough; Washington Street and West Middle Street inside it are not addressed (stated in `scope_note`).
* **RD-019** stays open: only "Willoughby's Run" (a stream) is in the Official Records; the registry's own source NPS-TREAT-2004 p. 80 note 15 is not held.

## Files

* `items/*.json` (46), `index.json`, `registry_patch_proposal.json` (12 patches), `rot_fence_installations.json`.
* `existence_data.py` (the hand-read records, the one place to correct a quote), `build_patch.py` (regenerates items, index and patch from it plus the registry and the held texts), `verify_quotes.py`, `search_log_run.py` (writes the dated search logs).
* Outside this folder (committed with it): `../../../../register/search_logs/EG-0964.json` and `EG-0961.json` (dated search logs, GATE-SPEC 1.4), `../../../../register/proposed/cinema16/exist-roads-lanes.md` and `exist-fences.md` (proposed updates of the open entries EG-0964 and EG-0961; the entries in `register/` are not edited here), and DEC-CIN16-EXIST-1..3 at the end of `decision_log.md`.

## Apply and check (coordinator)

1. In the frozen tree, apply `registry_patch_proposal.json` to the three registry files (keyed: it changes the behaviour-cache key, so do it with the other keyed edits). A small script is enough: for each patch, load the target file, find `properties.id == feature_id`, set the keys in `set`.
2. `python3 -I verify_quotes.py` (43 quote segments, exit 0) and `python3 -I build_patch.py` (idempotent) from this folder.
3. `python3 -I tools/bt/gates/q03_anachronism.py` and `item-diff.py` against round 15: expect up to 12 Q03.3 items to lose the "existence in July 1863 is not established / no statement that it stood" reason; their `schedule` reason remains until R16-3. The 34 other items must not change.
4. `python3 tools/bt/check_governance.py`.

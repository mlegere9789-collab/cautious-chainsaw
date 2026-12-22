# Request to the structures, town and basemap owners: the Q03.3 classes after the 2026-12-04 triage

> **RESOLVED BY DELEGATION (DEC-DELEG-K, 2026-12-04; DELEGATED DECISION, reversible, not an owner decision).** Owner order: "there are no owner decisions. you have your orders and you are on auto." EG-0963 (K5): a building stands throughout only if PDF B.7.3 names it (B.7.3 names walls, fences and the railroad grade, no building); otherwise it appears on its first documented date, and where none is recorded it stays a marked gap with no row invented. The gate items stay FAIL until sourced rows exist. See decision_log.md, DEC-DELEG-K.

Workstream bt-gates, 2026-12-04. Source: `horde/Q03-TRIAGE.md`; supersedes nothing in `bt-gates-q03-structures-existence-data.md` (the 2026-11-16 request, still the exact description of what an item needs). Register entries: EG-0960, EG-0961, EG-0962, EG-0963, EG-0964, EG-0957, EG-0959.

## Closed in the product by this task
* Two drawn buildings were the outlines of later buildings (`STR-SPANGLER_H-BARN1`, the barn of 1935 on the old foundation; `STR-TOWN-PRESBYTERIAN_CHURCH`, rebuilt after the battle). `app/tools/build-structures3d.mjs` now lists such a footprint as not drawn (inventory group `later building`, reason stating the 1863 footprint is undocumented), keeping the record and its schedule; nothing is invented. Test: `tests/structures3d.test.mjs`. The 1863 structure is a marked gap (EG-0959): HABS drawings or 1863 descriptions would give a footprint.

## Owner decision (one question covers 83 items, EG-0963)
The plan (B.8.7) prints schedule rows for transitions only. Items whose existence is stated but which no row names (markers 32, roads 10, buildings 12 with a record and 5 without, fence/road/building records 24): may a pre-existing building with no printed transition be scheduled as **standing throughout**, marked inferred (as the S-078/S-079 rows already treat the later fires out of scope)? Until decided the gate item stays FAIL: a row is new content and is not added by the checker. The 5 buildings without a record (`STR-TOWN-DOBBIN_HOUSE`, `STR-TOWN-GARLACH_HOUSE`, `STR-TOWN-SCHULTZ_HOUSE`, `STR-TOWN-SHEADS_HOUSE`, `STR-JWEIKERT-HOUSE1`) also need a `structures.json` record with built year and source.

## Research owed (existence in July 1863 not established)
* 229 borough masses (EG-0960): date each building from the Hopkins map of 1858, the 1863 newspapers and the Warren/Bachelder notes, or decide the town stays a marked schematic mass.
* 75 markers (EG-0962), 27 fence lines (EG-0961, the period sheet confirms a fence but not its type), 19 roads and lanes (EG-0964).
* 14 hospital sites without a setup or closing time (EG-0957): the medical sources.
* 1 railroad record that does not say the structure existed before the battle (EG-0963).

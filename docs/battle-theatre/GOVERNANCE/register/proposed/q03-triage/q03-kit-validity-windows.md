# q03-kit-validity-windows: K.9: kit items without valid_from and valid_to

| Field | Content |
|---|---|
| ID | q03-kit-validity-windows |
| Requirement IDs | R10, R17 |
| Category | evidence missing (dates of validity) |
| Description | 248 of 249 kit items (catalogue items, weapons, artillery pieces) carry no valid_from and valid_to; by kind: artillery piece 11, item 14 (the census lists the first 25 members; the rest are in the stored set of the gate record). The one that states a date is the Spencer (valid_from 1863-07-03). |
| Why literal 100% is not possible or blocked | K.9 (p. 135) wants a valid_from and valid_to for every item so the build can reject an item outside July 1863. The sources the kit cites give production years for some weapons (for example the Springfield armory output from January 1861) but not a window of use by Union or Confederate units; a date is written only where a non-lead source supports exactly that claim (Law cl.4). |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | None applied: no date is guessed. The validator already reads valid_from, valid_to and only_on of spec entries, and the census stays FAIL until every item states its window. |
| Strongest evidence-based reconstruction | The strongest statement the repository supports is the item's kind and the army that used it; windows are written item by item as a source is read. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The census item names the missing members; the kit card marks an item without a window. |
| How it would be closed | For each item: a dated source (a manual edition, an Ordnance report, a clothing regulation, a patent or contract date with evidence of issue) giving the first and last date of use; recorded through tools/bt/build_kit_data.py with validity_source_keys and a tier. |
| Owner decision requested | Whether an item whose window no source gives may carry an open window (valid_to open) marked plausible-procedural, or stays failing the census until a source is read. |
| Status | open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed |

# q14-emplacement-guns: Gun emplacements G-01 to G-18: rows the machine record cannot settle (battery not in the roster, guns not drawn, membership not named, nothing comparable)

| Field | Content |
|---|---|
| ID | q14-emplacement-guns |
| Requirement IDs | R13 |
| Category | evidence missing (units of the emplacement not in the roster, counts not found, membership not named in the plan) |
| Description | kit/emplacement_guns.json (tools/bt/kit_emplacements.py) records what the plan prints for each emplacement (batteries, guns, types, dates) with every printed string checked against structures.json, and gate Q14.5 compares it with the layer. Open rows (G-01, G-02, G-04, G-08, G-11, G-13, G-14, G-15, G-16, G-17, G-18): G-01, G-04 and G-16 name batteries that the plan's own kit table lists and the roster lacks (2nd US A; Chesapeake, Alleghany, 1st Maryland; Hurt's guns); G-03 names Ricketts' F and G, one consolidated battery (Hunt, p. 234, prints one entry of six guns; the Pennsylvania volume says "consolidated Battery F & G"): the layer shares the entry's six between the two roster units, so the product draws six (register entry q14-consolidated-entry-split) and G-03 passes on the sum of the two units; G-08 and G-15 name batteries the product draws no guns for; G-14 prints a count for the whole Confederate line that the drawn guns do not reach; G-02, G-11, G-13 and G-18 print totals and do not name the members; G-17 prints nothing comparable. |
| Why literal 100% is not possible or blocked | The plan's own sources for these rows are weak (Stone Sentinels, forums) and the roster and counts of the missing batteries are record work that the Official Records and battery histories must settle; the plan does not name the members of the assembled lines. |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | None: the rows stay FAIL or BLOCKED-INPUT; nothing is added to the roster and no membership is chosen. |
| Strongest evidence-based reconstruction | The emplacement is drawn as the plan prints it, tier as in structures.json. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | The structure card shows the printed description and the tier. |
| How it would be closed | Roster entries (owner decision on the roster) for the batteries the plan's table lists; counts found for batteries without one (q14-battery-guns-gap, q14-guns-by-date); a source naming the members of the assembled lines (Official Records: Hunt's Artillery Reserve, the corps brigades); counts the plan does not print stay gaps. |
| Owner decision requested | The roster additions are the owner's (request bt-q14-targets-and-per-date-guns.md). |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

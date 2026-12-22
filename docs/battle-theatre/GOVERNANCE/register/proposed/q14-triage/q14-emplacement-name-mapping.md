# q14-emplacement-name-mapping: Emplacement rows map to roster units by designation and commander: the mapping is inferred

| Field | Content |
|---|---|
| ID | q14-emplacement-name-mapping |
| Requirement IDs | R13 |
| Category | identification inferred (plan row to roster unit) |
| Description | The plan prints each emplacement's batteries as text (designation and commander); the roster has ids. The gate derives the identity of a plan row to a roster unit per run from two anchors that must both agree where both are printed (designation against the unit name; commander surname against the verified commanders of the unit); an ambiguous or absent match is never guessed (BLOCKED-INPUT) and a battery the plan's own kit table lists but the roster lacks is a FAIL. The identity is not a sourced list: every Q14.5 emplacement item that rests on it says so (mapping_tier inferred). |
| Why literal 100% is not possible or blocked | No source states "this plan row is this roster unit": the mapping is the checker's reading of two printed anchors. It is stored nowhere, so no stale mapping can underlie a later PASS. |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | None: the tier of the mapping is marked inferred in every item; a PASS names the anchors it used per reference and says `single anchor` where a row printed only one. |
| Strongest evidence-based reconstruction | Designation and commander as printed, both required where both are printed, the commander only from the Official Records (the plan's own printed list is no second record), ambiguity blocks. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | Items name the anchors; tier inferred. |
| How it would be closed | Where the roster and the kit carry an explicit link (app/data/battery-guns.json links history ids and kit ids for the matched batteries), a sourced id link could replace the derived anchors; not available for 2nd US A and Hurt's guns. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

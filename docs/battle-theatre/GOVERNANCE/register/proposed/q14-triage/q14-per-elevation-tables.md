# q14-per-elevation-tables: No documented per-elevation range table for the 10-pdr and 20-pdr Parrott, the 3-inch ordnance rifle and the 14-pdr James rifle (plan W.1)

| Field | Content |
|---|---|
| ID | q14-per-elevation-tables |
| Requirement IDs | R13 |
| Category | evidence missing (no per-elevation table in the manuals read) |
| Description | The product draws batteries of 10pdr_parrott, 14pdr_james_rifle, 20pdr_parrott, 24pdr_howitzer, 3inch_ordnance_rifle, and the manuals read for this project print no per-elevation range table for them (gate Q14.2; the plan's W.1 gap). The 24-pdr howitzer, which the gate also listed, has its table in Gibbon 1860 and now stands in the product's range table. |
| Why literal 100% is not possible or blocked | The Ordnance Manual of 1861, Gibbon 1860 and the Instruction for Field Artillery 1863 name no Parrott, no 3-inch ordnance rifle and no James rifle (drill/ordnance_tables.json negative_findings, and the search log). Their range tables are in later or other documents not read. |
| Evidence searched | A real search of the pinned manual texts was run by tools/bt/q14_search_logs.py (dated, regexes and counts in register/search_logs/<id>.json). The search is of the manuals read for this project (Hardee, Casey, Gibbon 1860, the Ordnance Manual 1861, the Instruction for Field Artillery 1863); the Official Records and battery histories were not searched for this entry. |
| Autonomous substitute applied | The product has no per-elevation table for these pieces: it emits no impact for them (the range table returns nothing beyond a documented point). No range is derived from another piece. |
| Strongest evidence-based reconstruction | The pieces are drawn and their fire is shown without a computed impact; the card says no table is documented. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The card of a battery with these pieces states that no range table is documented. |
| How it would be closed | A primary table of ranges for each piece (Parrott's and the Ordnance Department's tables of 1862-63, a battery report that states a range at an elevation), read and quoted under 15 words. |
| Owner decision requested | Whether a calibrated model labelled inferred may stand in for a missing table (the gate allows it only if its output at each documented point equals the figure). |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

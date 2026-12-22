# q14-battery-guns-gap: Batteries of the roster with no verified gun count (status gap or unverified in the verified battery table)

| Field | Content |
|---|---|
| ID | q14-battery-guns-gap |
| Requirement IDs | R03, R13 |
| Category | evidence missing (gun count not found) |
| Description | 14 battery(ies) of the roster have status `gap` or `unverified` in kit/verified_batteries.json: no non-lead source read for the table states their guns (gate Q14.5): cs-1c-res-art-alexander-ashland, cs-1c-res-art-alexander-bedford, cs-1c-res-art-alexander-brookssc, cs-1c-res-art-alexander-richmond, us-1c-art-1nye, us-6c-art-1maa, us-6c-art-1ric, us-6c-art-1rig, us-6c-art-2usd, us-6c-art-2usg, us-6c-art-3ny, us-6c-art-5usf, us-art-reserve-taft-1ctheavy-b, us-art-reserve-taft-1ctheavy-m. The kit evidence pass records its searches as `gap` lines in kit/evidence (for example us-art-corps:0311 for the VI Corps batteries). |
| Why literal 100% is not possible or blocked | The Official Records (vol. 27) and the state volumes read by the kit evidence pass name these batteries without a count of guns. |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. The kit evidence pass's own searches are in its gap lines (kit/evidence/*.jsonl, type gap); they carry no date, so they are not copied into a dated log here. |
| Autonomous substitute applied | The layer draws no guns for them and says so on the card; the plan's 4-gun Confederate default is a total check only and is never applied. |
| Strongest evidence-based reconstruction | The battery is drawn without guns and marked: the count is an open gap. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Card: gun count not stated. |
| How it would be closed | Battery histories, the state volumes (New York at Gettysburg, Pennsylvania at Gettysburg), Hunt's report tables or the Union artillery returns of 30 June or 30 July 1863, each read and quoted. |
| Owner decision requested | None: a count found by research. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

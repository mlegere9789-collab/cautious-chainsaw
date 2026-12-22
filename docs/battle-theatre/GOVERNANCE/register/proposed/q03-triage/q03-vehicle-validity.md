# q03-vehicle-validity: Artillery train vehicles: no valid_from, valid_to or army on the type records

| Field | Content |
|---|---|
| ID | q03-vehicle-validity |
| Requirement IDs | R04, R17 |
| Category | evidence missing (validity of the vehicle types) |
| Description | 4 Q03.7 item(s): the train draws confederate, union for both armies; those type records of app/data/artillery-train.json carry no valid_from, valid_to or army. The limber and caisson were given their window and army by DEC-DELEG-K6 (valid_from 1860-03-06, the date the Union Instruction for Field Artillery was approved, documented; valid_to open, plausible-procedural; Confederate use inferred) and pass; the battery wagon and forge rest on forum quotes (weak), no non-lead source has been read, so no window is written. |
| Why literal 100% is not possible or blocked | The approval date of the manual shows the limber and caisson types were in the Union's book from 1860 but states no last date of use and nothing about the Confederate army; no source read gives the battery wagon or forge types, nor any Confederate vehicle source. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | DEC-DELEG-K6: limber and caisson carry valid_from (documented), an open end marked plausible-procedural and army union (documented) plus confederate (inferred). The battery wagon and forge get no window without a source. |
| Strongest evidence-based reconstruction | The battery wagon and forge are drawn from the manual's rules, marked inferred; the army is not stated. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | The vehicle type is marked inferred on the battery card. |
| How it would be closed | A non-lead source for the battery wagon and forge (the Ordnance Manual of the United States, or equivalent) and an ordnance source of the Confederate States for the Confederate vehicles. |
| Owner decision requested | Open only for the battery wagon, the forge and a Confederate source: the Union-only type may be drawn for the Confederate army, marked inferred (DEC-DELEG-K6). |
| Status | open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed |

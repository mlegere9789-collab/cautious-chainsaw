# q03-structures-no-schedule: Pre-existing structures with no printed state schedule (B.8.7 prints rows only for the transitions)

| Field | Content |
|---|---|
| ID | q03-structures-no-schedule |
| Requirement IDs | R02, R13 |
| Category | owner decision (reading of the schedule requirement) |
| Description | Q03.3 asks for a state schedule for every drawn building, fence, wall, work, road, bridge and hospital. Items whose existence is stated but which no row of state_schedule.json names: marker-no-schedule 32, road-no-schedule 10, building-no-schedule-row 12, building-no-record 5, record-no-schedule-row 24, record-existence-unstated 1. The plan (B.8.7) prints rows for transitions only, and "initial state unspecified in B.8.7" is what the engine answers for the rest. |
| Why literal 100% is not possible or blocked | A schedule row for an object the plan leaves out would be new content; a pre-existing building with no printed transition could be read as standing throughout (a single state), but the plan does not say so. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The engine answers "no scheduled state, initial state unspecified in B.8.7"; the object is drawn in its standing state and the card says the state is unscheduled. |
| Strongest evidence-based reconstruction | Standing throughout from the first frame, no construction (a pre-existing feature is never given one). |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | The card says the state is unscheduled. |
| How it would be closed | An owner decision on the reading, then rows (or a single-state convention) added through tools/bt/structures_data_schedule.py; records for the unlinked buildings from their sources (built year and source). |
| Owner decision requested | May a pre-existing building with no printed transition be scheduled as standing throughout, marked inferred? Or must each such object wait for a dated source? |
| Status | open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed |

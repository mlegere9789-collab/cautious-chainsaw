# q03-hospital-use-windows: Hospital sites without a setup or a closing time

| Field | Content |
|---|---|
| ID | q03-hospital-use-windows |
| Requirement IDs | R08, R13 |
| Category | evidence missing (use interval) |
| Description | 14 hospital site(s) with no setup window or no closing window in hospitals.json: H-02, H-04, H-05, H-12, H-13, H-14, H-15, H-16, H-17, H-18, H-19, H-20, H-21, H-22. |
| Why literal 100% is not possible or blocked | The record prints a place and a day but not when the site set up or closed; the medical sources have not been read for those times. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The site is shown only where the record states a window; the open end is marked. |
| Strongest evidence-based reconstruction | An open interval marked plausible-procedural. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The hospital card marks the open end. |
| How it would be closed | Set-up and closing times from the medical records and the hospital reports of the Corps medical directors. |
| Owner decision requested | Whether an open end may be drawn to a stated bound (for example the last printed day) marked plausible-procedural. |
| Status | open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed |

# EG-CIN-BLASTSHAKE: camera jolt from a nearby gun report

| Field | Content |
|---|---|
| ID | EG-CIN-BLASTSHAKE |
| Requirement IDs | R01, R03 |
| Category | procedural presentation; no record exists |
| Description | In the cinema view, a gun report that reaches the camera starts a short damped jolt of the camera (about 0.18 degree at 25 m, falling as 1/distance, none beyond about 670 m). Its start is the planner's arrival time, tFire + distance / c, with c from the weather temperature (Q13). |
| Why literal 100% is not possible or blocked | No source gives a camera, a lens or an overpressure at a viewpoint; the amplitude, frequency (9 Hz) and decay (0.16 s) are a director's choice. |
| Evidence searched | docs/battle-theatre/BIBLE/plan-clean.txt Part F (camera, sound delay); no source for blast effect on a viewpoint was sought because none can exist for a free camera. |
| Autonomous substitute applied | Deterministic damped jolt from the audio plans (app/src/blast-shake.mjs); stateless, so a seek gives the same frame. |
| Strongest evidence-based reconstruction | - (arrival time is physics; amplitude is not evidence-based) |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Settings: a labelled switch, "director's effect, not a measurement"; off under reduced motion; applies only in the cinema view with sound on and the clock playing at 8x or less. |
| Visual and audio impact | Camera only; no unit, mark, gap or sound is added or removed. |
| Review status | internal review only (DEC-006); numbers unit-tested, look not judged on a real display |
| Owner decision requested | None needed now |
| Agent recommendation | Judge the strength on a real display with sound (open item: a human eye and ear). |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

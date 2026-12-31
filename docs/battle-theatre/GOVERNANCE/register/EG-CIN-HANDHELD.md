# EG-CIN-HANDHELD: handheld drift of the cinema camera

| Field | Content |
|---|---|
| ID | EG-CIN-HANDHELD |
| Requirement IDs | R01 |
| Category | procedural presentation; no record exists |
| Description | In the cinema view the draw camera is moved by a very slight deterministic sway (at most about 0.04 degree of aim, 0.03 degree of tilt and 1.5 cm of height; three partials of 0.23, 0.61 and 1.7 Hz per axis, phases from an integer hash of the shot number). It is a pure function of the battle second and the shot, so a seek or replay gives the same frame (Q12). |
| Why literal 100% is not possible or blocked | No source gives a camera, an operator or a hand; amplitude and frequencies are a director's choice. |
| Evidence searched | docs/battle-theatre/BIBLE/plan-clean.txt Part F (camera, lens); no source for a viewpoint's lens or camera motion can exist for a free camera. |
| Autonomous substitute applied | Deterministic sum of sines (app/src/cinema-fx.mjs handheldOffset); applied to the draw camera for one frame and removed again, so the director's and the controls' camera is never altered. |
| Strongest evidence-based reconstruction | - (none; presentation only) |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Settings: a labelled switch, "director's effect, not a measurement"; off under reduced motion and at faster than real time; cinema view only. |
| Visual and audio impact | Camera or overlay only; no unit, mark, gap or sound is added or removed. |
| Review status | internal review only (DEC-006); numbers unit-tested, look not judged on a real display |
| Owner decision requested | None needed now |
| Agent recommendation | Judge the amount on a real display (open item: a human eye); lower HANDHELD.amp* if too much. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

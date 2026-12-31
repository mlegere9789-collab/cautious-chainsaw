# EG-CIN-FRINGE: chromatic fringe at the edge of the cinema frame

| Field | Content |
|---|---|
| ID | EG-CIN-FRINGE |
| Requirement IDs | R01, R15 |
| Category | procedural presentation; no record exists |
| Description | A faint red and blue-green tint at the edge of the frame (alpha at most 0.10), standing for a lens's lateral colour. This is an edge tint, not a per-pixel channel shift: a true channel offset needs a post-pass shader (fringeOffsetPx gives the figure, 1.4 px at the corner of a 1080 px picture, growing as radius squared). |
| Why literal 100% is not possible or blocked | No lens exists to measure; the look is a director's choice. |
| Evidence searched | docs/battle-theatre/BIBLE/plan-clean.txt Part F (camera, lens); no source for a viewpoint's lens or camera motion can exist for a free camera. |
| Autonomous substitute applied | CSS radial-gradient overlay (app/src/cinema-fx.mjs fringeCSS). |
| Strongest evidence-based reconstruction | - (none; presentation only) |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Settings: a labelled switch, "director's effect, not a measurement"; off under reduced motion; cinema view only. |
| Visual and audio impact | Camera or overlay only; no unit, mark, gap or sound is added or removed. |
| Review status | internal review only (DEC-006); numbers unit-tested, look not judged on a real display |
| Owner decision requested | None needed now |
| Agent recommendation | Open item: a real-GPU shader pass using fringeOffsetPx; judge strength on a real display. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

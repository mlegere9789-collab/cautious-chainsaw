# EG-ANIM-21: Gear spring parameters (frequency, damping, mass) of the ten secondary-motion bones

| Field | Content |
|---|---|
| ID | EG-ANIM-21 (animation gap G-ANIM-21) |
| Requirement IDs | R04, R17 |
| Category | evidence-gap (animation) |
| Description | skeleton.json gives each gear bone a spring frequency (3.2-7.5 Hz), damping ratio (0.3-0.55) and relative mass; the values are those of the rig author, not measured on period equipment (render/PLAN.md G7 asks for measurement). The deterministic spring solve is implemented (springs.mjs); no measured data exists to calibrate it. No clip in data/anim3d/clips.json carries G-ANIM-21 in its gap field (it is named in docs ANIM3D-NOTES.md and drill-timing.json). |
| Why literal 100% is not possible or blocked | The acquired primary texts (Hardee 1861, Casey 1862, Gibbon 1860, Light Artillery Board 1863, Ordnance Manual 1861) do not state it; no footage or motion capture exists for 1863. |
| Evidence searched | drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, the plan Section M and G9 (render/PLAN.md), app/src/anim3d. No lookup of an outside text was run for this entry; none is claimed. |
| Autonomous substitute applied | Spring frequency, damping and relative mass per gear bone as set by the rig author in skeleton.json; pendulum lengths authored in springs.mjs |
| Strongest evidence-based reconstruction | See docs ANIM3D-NOTES.md, section "Gaps" |
| Confidence tier | plausible-procedural |
| Competing values | Ranges are carried, no default is chosen against a source; see drill-tables.mjs |
| Product marking | Clips carry their tier in data/anim3d/clips.json; the card of a drawn unit shows the tier of its animation basis |
| Visual and audio impact | Secondary motion of equipment on every drawn man |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none; a default view is the owner's (Law 6) |
| Agent recommendation | keep the range; narrow it only from a source |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

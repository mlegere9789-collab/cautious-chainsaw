# EG-ANIM-25: The lying load is performed in the prone chest frame

| Field | Content |
|---|---|
| ID | EG-ANIM-25 (animation gap G-ANIM-25) |
| Requirement IDs | R04, R17 |
| Category | evidence-gap (animation) |
| Description | The drill says the lying soldier throws himself on his back to load (INF-LYING-02) and raises the piece vertically to prime (INF-LYING-03). The loading keys of the lying cycle are the standing keys in the chest frame, clamped above the ground plane: the lowest point of hands, piece and ramrod over the cycle is -0.495 m (the ramrod tip during the draw; was -1.01 m). The supine load (roll about the body's long axis, loading keys in the world frame) is open work. No clip in data/anim3d/clips.json carries G-ANIM-25 in its gap field (it is named in docs ANIM3D-NOTES.md and drill-timing.json). |
| Why literal 100% is not possible or blocked | The acquired primary texts (Hardee 1861, Casey 1862, Gibbon 1860, Light Artillery Board 1863, Ordnance Manual 1861) do not state it; no footage or motion capture exists for 1863. |
| Evidence searched | drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, the plan Section M and G9 (render/PLAN.md), app/src/anim3d. No lookup of an outside text was run for this entry; none is claimed. |
| Autonomous substitute applied | The lying load is performed in the prone chest frame with the piece clamped above the ground plane; the documented load on the back (INF-LYING-02, INF-LYING-03) is not authored |
| Strongest evidence-based reconstruction | See docs ANIM3D-NOTES.md, section "Gaps" |
| Confidence tier | plausible-procedural |
| Competing values | Ranges are carried, no default is chosen against a source; see drill-tables.mjs |
| Product marking | Clips carry their tier in data/anim3d/clips.json; the card of a drawn unit shows the tier of its animation basis |
| Visual and audio impact | The lying soldier who loads |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none; a default view is the owner's (Law 6) |
| Agent recommendation | keep the range; narrow it only from a source |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

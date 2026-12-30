# EG-ANIM-22: Terrain test surface is the modern bare-earth DEM

| Field | Content |
|---|---|
| ID | EG-ANIM-22 (animation gap G-ANIM-22) |
| Requirement IDs | R04, R17 |
| Category | evidence-gap (animation) |
| Description | The foot-planting measurements use the own application heightfield (render/prototype/data/height.bin, USGS 3DEP bare earth at about 4 m, modern ground, not the 1863 landscape). The 1863 reconstruction is a separate layer; the planter takes any ground(x, z) function. No clip in data/anim3d/clips.json carries G-ANIM-22 in its gap field (it is named in docs ANIM3D-NOTES.md and drill-timing.json). |
| Why literal 100% is not possible or blocked | The acquired primary texts (Hardee 1861, Casey 1862, Gibbon 1860, Light Artillery Board 1863, Ordnance Manual 1861) do not state it; no footage or motion capture exists for 1863. |
| Evidence searched | drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, the plan Section M and G9 (render/PLAN.md), app/src/anim3d. No lookup of an outside text was run for this entry; none is claimed. |
| Autonomous substitute applied | The foot-planting measurements run on the application heightfield (modern bare earth); the planter accepts any ground function, so the 1863 surface can replace it |
| Strongest evidence-based reconstruction | See docs ANIM3D-NOTES.md, section "Gaps" |
| Confidence tier | inferred |
| Competing values | Ranges are carried, no default is chosen against a source; see drill-tables.mjs |
| Product marking | Clips carry their tier in data/anim3d/clips.json; the card of a drawn unit shows the tier of its animation basis |
| Visual and audio impact | Where the figure feet are tested on slopes |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none; a default view is the owner's (Law 6) |
| Agent recommendation | keep the range; narrow it only from a source |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

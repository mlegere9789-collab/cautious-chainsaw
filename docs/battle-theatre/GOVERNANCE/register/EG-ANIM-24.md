# EG-ANIM-24: Steep ground: step-up behaviour, lean, slope classes and speed cap

| Field | Content |
|---|---|
| ID | EG-ANIM-24 (animation gap G-ANIM-24) |
| Requirement IDs | R04, R17 |
| Category | evidence-gap (animation) |
| Description | No acquired text gives a marching or scrambling limit on a slope. Above 28 degrees the foot planter limits the stagger between the feet to 0.30 m (half a stair each side of the hip), leans the body into the hill about the hip (0.5 degree per degree, up to 30), tilts the foot onto the face and places the pelvis so that both legs are inside the knee's reach; classes walk / steep_walk (to 50) / scramble (to 60) / climb, and a speed factor (1 to 28 degrees, 0.5 at 50, 0.15 at 80) for the formation layer. Contact error 4.05 cm at worst up to the DEM's 80.4 degrees. No climbing clip, no hand contacts; the ankle is not clamped on faces steeper than it can take. No clip in data/anim3d/clips.json carries G-ANIM-24 in its gap field (it is named in docs ANIM3D-NOTES.md and drill-timing.json). |
| Why literal 100% is not possible or blocked | The acquired primary texts (Hardee 1861, Casey 1862, Gibbon 1860, Light Artillery Board 1863, Ordnance Manual 1861) do not state it; no footage or motion capture exists for 1863. |
| Evidence searched | drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, the plan Section M and G9 (render/PLAN.md), app/src/anim3d. No lookup of an outside text was run for this entry; none is claimed. |
| Autonomous substitute applied | Foot-planter step-up, lean, slope classes and speed factor (terrain.mjs SLOPE): fixed rule values, no random draw, no acquired text for a marching limit on a slope |
| Strongest evidence-based reconstruction | See docs ANIM3D-NOTES.md, section "Gaps" |
| Confidence tier | plausible-procedural |
| Competing values | Ranges are carried, no default is chosen against a source; see drill-tables.mjs |
| Product marking | Clips carry their tier in data/anim3d/clips.json; the card of a drawn unit shows the tier of its animation basis |
| Visual and audio impact | Men on steep ground (Little Round Top, Culp's Hill) |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none; a default view is the owner's (Law 6) |
| Agent recommendation | keep the range; narrow it only from a source |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

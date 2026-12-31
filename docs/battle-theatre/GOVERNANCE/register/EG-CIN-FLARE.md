# EG-CIN-FLARE: sun lens flare in the cinema view

| Field | Content |
|---|---|
| ID | EG-CIN-FLARE |
| Requirement IDs | R01, R15 |
| Category | procedural presentation; no record exists |
| Description | When the sun is above 2 degrees, in front of the camera, inside the picture (or just outside its edge), not hidden by the terrain along the sun ray and not under thick cloud, a soft glare and four ghosts on the sun-to-centre axis are drawn as an overlay (screen blend). Sun altitude and azimuth come from the ephemeris sample; cloud from the weather record. |
| Why literal 100% is not possible or blocked | No lens, glass or photograph of the viewpoint exists; the look of a flare is a director's choice. The sun's position and the cloud reading are record and physics; the glare is not. |
| Evidence searched | docs/battle-theatre/BIBLE/plan-clean.txt Part F (camera, lens); no source for a viewpoint's lens or camera motion can exist for a free camera. |
| Autonomous substitute applied | Deterministic layout (app/src/cinema-fx.mjs flareLayout, sunOccluded) turned into CSS radial gradients; no state, no random source. |
| Strongest evidence-based reconstruction | - (none; presentation only) |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Settings: a labelled switch, "director's effect, not a measurement"; off under reduced motion; cinema view only. |
| Visual and audio impact | Camera or overlay only; no unit, mark, gap or sound is added or removed. |
| Review status | internal review only (DEC-006); numbers unit-tested, look not judged on a real display |
| Owner decision requested | None needed now |
| Agent recommendation | Judge on a real display with the sun in frame (2 July afternoon facing west); adjust FLARE.maxAlpha. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

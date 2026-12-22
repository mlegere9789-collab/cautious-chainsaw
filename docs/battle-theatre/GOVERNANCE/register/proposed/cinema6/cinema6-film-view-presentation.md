# cinema6-film-view-presentation: How the trampled ground, the depth of field, the film's own labels and the closing camera rigs are drawn (render parameters, plausible-procedural), and the render-quality gaps the round-6 critique found that need data or art, not invention

| Field | Content |
|---|---|
| ID | cinema6-film-view-presentation |
| Requirement IDs | R18, R20 (trampling follows documented troop movement: unchanged), R03 |
| Category | plausible-procedural presentation parameters (render of ground edges, lens, label placement, camera); no historical claim |
| Description | (1) `visitSoft` reads the table of first visits (8 m cells, `ext/vegetation/plan.mjs`) with a cubic blend of four cells after a bend of the lattice by up to 4.5 m; the table, the minute of each first visit and the 25 minute ramp are unchanged, so which ground is trampled when is exactly the record-driven table. (2) The post pass's depth of field gathers by depth (12 probes, 12 taps, cover and 1 / area weights); strength, focus and cap unchanged; cinema view only. (3) In the film view the caption, legend and notice are claimed first by the label placer; the open-gap tray is one line with the same first sentence. (4) The closing rigs of five director shots are 110 to 190 m from the aim point (were 170 to 300 m). |
| Why literal 100% is not possible or blocked | Not applicable to (1) to (4): they are render parameters with no historical content. The gaps below are the ones the critique found that cannot be closed by rendering alone. |
| Evidence searched | `GOVERNANCE/horde/cinema-2026-12-20/round6/` (before and after frames, 82 re-measured night minutes, Q03, Q23, Q10 runs). |
| Autonomous substitute applied | (1) to (4) as built. Reversal of each: one line (DEC-CIN6). |
| Strongest evidence-based reconstruction | For (1): the first-visit table itself (already record-driven). For the gaps: G1 a measured 1863 land cover at a resolution finer than 3 m (none is in the product); G2 measured tree forms and species mixes of the 1863 woodlots (the vegetation layer places trees by seeded scatter and a few crown shapes, which read as faceted blobs at 20 to 60 m); G3 gun counts and mounts at the cannonade (the smoke is one soft cloud per battery because few mounts are placed; the rest are open gaps). |
| Confidence tier | plausible-procedural (for (1) to (4)) |
| Competing values | none |
| Product marking | The Settings and About text already say the picture is a modern look; the tier pill of the vegetation notice; the caption of every film shot states the camera is the director's choice. |
| Visual and audio impact | Trampled fields have ragged edges instead of 8 m squares; blurred foreground crowns have soft edges and no dark ring; labels no longer print over the caption; the gap tray is smaller; five shots show the lines nearer. Real-GPU frames are owed. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | (a) May the per-man plausible-procedural mark be thinner or fainter in the film view, while still on every man (it hides the 3D crowd at 100 to 200 m)? (b) Confirm or retune the bend (4.5 m), the DOF probe rings and the closing rigs. |
| Agent recommendation | Keep as built; (a) yes, at 2 px and 40 percent fill in the film view only, if the owner agrees that the mark's pattern, colour and count stay. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

Render-quality gaps found by the round-6 critique (not closed here; each needs data or art, none is filled with invented content):
- **G1 ground albedo.** The ground colour is the 2022 NAIP aerial at about 3 m a texel (`render/prototype/data/terrain.json`: "modern ground, not the 1863 landscape"): soft close to the camera, with modern pavement and roofs in the picture it carries. Large flat dark patches show in some frames (`before/3jul-angle-1525.jpg`, `before/1jul-mcpherson-0900.jpg`); whether each is in the aerial or is a vegetation unit's colour was not traced. The vegetation layer paints the 1863 crops over the aerial where it has units.
- **G2 trees.** Faceted blob crowns of a few shapes (`before-film/film-0-0.7.jpg`, `after-film/film-6-0.95.jpg`); no branch structure at 20 to 60 m.
- **G3 smoke.** One soft grey cloud per battery (`before-film/film-5-0.7.jpg`); no bank, no rolling; the model is physical and tied to the guns placed.
- **G4 first-day ground extent.** The terrain ends in a cliff on 1 July (`before/1jul-mcpherson-0900.jpg`); entry `cinema3-terrain-extent-first-day`.
- **G5 4 July fog.** Rain and haze wash the picture to near white beyond 150 m (`before/4jul-seminary-1400.jpg`).
- **G6 November shadows.** Hard polygon shadow edges at low sun in the epilogue (`before/epilogue-1119.jpg`).

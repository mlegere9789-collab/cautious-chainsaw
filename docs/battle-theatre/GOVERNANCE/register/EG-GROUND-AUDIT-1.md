# EG-GROUND-AUDIT-1: The ground audit records modern features in the loaded ground and no correction of them

| Field | Content |
|---|---|
| ID | EG-GROUND-AUDIT-1 |
| Requirement IDs | R02, R12 |
| Category | evidence missing (reconstructed) |
| Description | GOVERNANCE/ground_audit/audit.json (generator tools/bt/ground_audit.py) classifies the layers the page loads by era and counts the modern features of the held inventory inside the ground box: 15,183 inventory features of 25,246 (14,021 of classes the held base-map build marks post-1863), 371 de-modernization polygons, 287 terrain-change candidates. The loaded aerial.jpg (NAIP 2022) and height.bin (3DEP 2017) are unchanged, so every feature is recorded with action none. |
| Why literal 100% is not possible or blocked | No 1863 aerial exists. The 1863 ground must be reconstructed from Warren (1868-69), Bachelder and the 1863 layers; the Warren-derived surface covers about 10 percent of the prototype box with a level and none of East Cavalry Field, and a per-pixel classification of the 2022 photograph is not held. Acquisition steps (3DEP, NAIP) are network steps not taken. |
| Evidence searched | The files named in the audit with their sha256; docs/basemap1863/modern/MODERN-FEATURES.md; terrain/elev1863/ELEV-NOTES.md; terrain/terrain_pipeline_status.md. A dated search log is owed (GATE-SPEC 1.4). |
| Autonomous substitute applied | The ground note discloses that the ground is the modern landscape; the 1863 structures, roads and fences are drawn on it from the 1863 layers (RECONSTRUCTED, not documented). |
| Strongest evidence-based reconstruction | Paint out or replace each classified modern feature of the aerial from the 1863 layers, apply the de-modernization polygons to the height where Warren coverage exists and mark the rest, and write the corrected files and their hashes into the audit. |
| Confidence tier | plausible-procedural |
| Competing values | none |
| Product marking | GROUND_NOTE states the reconstruction and what is not corrected (see EG-GROUND-CORRECT-1). |
| Visual and audio impact | none yet |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (see EG-0956 for the scope question on correcting the aerial) |
| Agent recommendation | Do the correction work in the terrain lane; re-run tools/bt/ground_audit.py afterwards. |
| Status | open (superseded by EG-GROUND-CORRECT-1 and DEC-GROUND-CORRECT-2: the audit lists the corrected features, lists the 192 features wholly in the derived strips apart as not applicable (measured), lists the open Warren conflicts, and counts 0 unhandled; the limits in open_gaps and what_remains stay) |
| Owner decision and date | (filled only from the Decision Log; see DEC-GROUND-AUDIT-1) |

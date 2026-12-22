# q03-ground-modern-landscape: The ground is the modern landscape (2022 aerial photograph, 2017 lidar bare earth), with no ground audit

| Field | Content |
|---|---|
| ID | q03-ground-modern-landscape |
| Requirement IDs | R02, R12 |
| Category | physics against record (the ground of 1863 is not recorded as a raster) |
| Description | Q03.4(b) asks for an audit that classifies the terrain and aerial layers and records every modern feature removed, painted out or replaced by the 1863 reconstruction layer (G.3, p. 134); a disclosure that the ground is the modern landscape is not a pass (A-33, X-11). The product states the ground is modern (app/src/config.mjs GROUND_NOTE); the audit file GOVERNANCE/ground_audit/audit.json does not exist. |
| Why literal 100% is not possible or blocked | No 1863 aerial exists; the 1863 ground must be reconstructed from the period maps (Warren 1868-69, Bachelder) and the 1863 vegetation and roads layers, and every modern feature of the aerial and the terrain classified and corrected with a record. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The ground note discloses that the ground is modern, and the 1863 structures, roads and fences are drawn on it from the 1863 layers. |
| Strongest evidence-based reconstruction | The terrain with its modern features classified and corrected layer by layer (the terrain workstream). |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The ground note stays on screen until the audit passes. |
| How it would be closed | The terrain workstream produces the audit (contract: requests/bt-gates-q03-ground-audit-contract.md) and the corrected layers; the audit is then the gate input. |
| Owner decision requested | Whether the correction of the aerial (painting out modern roads, parking and buildings) is in scope and by which method. |
| Status | open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed |

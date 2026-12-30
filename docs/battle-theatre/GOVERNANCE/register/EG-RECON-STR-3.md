# EG-RECON-STR-3: Units left without a reconstructed strength: too few peers, no battery count, or a formation total that does not fit

| Field | Content |
|---|---|
| ID | EG-RECON-STR-3 |
| Requirement IDs | R04, R10 |
| Category | evidence missing |
| Description | 21 unit(s) are not reconstructed: blocked parent total: 7; no battery count: 3; no peer set: 11. Units: cs-1c-art, cs-1c-mclaws-kershaw-3scbn, cs-3c-anderson-cutts, cs-3c-anderson-wright-2gabn, cs-3c-heth-archer-5albn, cs-3c-heth-brockenbrough-22vabn, cs-3c-pender-poague, cs-3c-pender-scales-13nc, cs-3c-pender-scales-16nc, cs-3c-pender-scales-22nc, cs-3c-pender-scales-34nc, cs-3c-pender-scales-38nc, cs-anv-hq, cs-cav-flee-1mdbn, cs-cav-jenkins-34vabn, cs-cav-jenkins-36vabn, us-2c-2d-1comass, us-2c-3d-smyth-10nybn, us-5c-1d-tilton-18ma, us-5c-1d-tilton-22ma, us-aop-hq. |
| Why literal 100% is not possible or blocked | no_peer_set: fewer than three units of the same army, level and arm hold an adopted strength (small battalions, headquarters); no_battery_count: the verified table lists no battery under the artillery group, so the number of batteries is not in the record; blocked_parent_total: the total of the formation and the documented siblings leave less than half the lower quartile of the peers, so the total and the siblings do not fit the peers and a range that small would claim a precision the record lacks. |
| Evidence searched | 2026-12-30 the table rows, the peer sets and the totals (tools/bt/oob_reconstruct.py --report); each unit's record `strength_reconstruction_open` says which of the three it is and why. |
| Autonomous substitute applied | The unit keeps the layer's procedural share (tier plausible-procedural, equal share of the figure of the nearest figured ancestor); no figure is added. |
| Strongest evidence-based reconstruction | The procedural share is the strongest statement the record supports for these units. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Unit card: the procedural share and its basis; this id in the unit record. |
| Visual and audio impact | 21 unit(s) keep their equal share. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | Whether a headquarters is to carry a staff figure, and whether the weak PDF totals of the brigades concerned may give way to the documented sibling figures. |
| Agent recommendation | Leave them as they are until a source prints the figure. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

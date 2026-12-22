# q14-weapons-gap-rows: Weapons the product can fire whose weapons-table row is a gap or a placeholder

| Field | Content |
|---|---|
| ID | q14-weapons-gap-rows |
| Requirement IDs | R10, R17 |
| Category | evidence missing (weapons table rows without sources) |
| Description | 24 weapon id(s) of the FX catalogue or of a drawn battery have a row of kit/weapons.json that is a gap (tier gap, gap id G17, G13, G1 or G2) or a placeholder, so the weapon the product fires has no sourced table row (gate Q14.1). Weapons: 3inch_navy_rifle, ames_rifled_bronze_napoleon, blakely_12pdr, colt_36_unconfirmed, colt_navy_1851, colt_pocket_revolver, enfield_musketoon, field_finds_any_arm, gallager_carbine, imported_arms_not_covered, kerr_rifle, lorenz_m1854, merrill_carbine, other_revolvers_gap, p1856_58_enfield_short, revolver_unspecified, revolving_and_other_breechloaders_gap, richmond_rifle, scoped_target_rifle, sharps_hankins_carbine, sharps_unspecified_pattern, smith_carbine, smoothbore_69_musket_unspecified, springfield_model_unspecified. |
| Why literal 100% is not possible or blocked | No source read for the kit table gives the specification, issue window or numbers of these arms; the table rows say so themselves (gap ids of kit/weapons.json). The row is the kit pipeline's (kit_*.py modules and kit/overrides), not edited by this task. |
| Evidence searched | A real search of the pinned manual texts was run by tools/bt/q14_search_logs.py (dated, regexes and counts in register/search_logs/<id>.json). The search is of the manuals read for this project (Hardee, Casey, Gibbon 1860, the Ordnance Manual 1861, the Instruction for Field Artillery 1863); the Official Records and battery histories were not searched for this entry. |
| Autonomous substitute applied | The product draws the unspecified weapon marked as a gap (the kit card names the gap id); no specification is invented for it. |
| Strongest evidence-based reconstruction | Each weapon is a gap row until a non-lead source for its specification and window is read; the generic stand-in is shown as plausible-procedural where the table says so. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The kit card shows the weapon with its gap id; the manifest carries the flag. |
| How it would be closed | A non-lead source (an ordnance return, a manual, an arms-purchase record) per weapon for its model, calibre and issue window, or the owner's decision to drop the weapon from the catalogue the product can fire. |
| Owner decision requested | Whether a weapon with no sourced row stays in the FX catalogue as a marked gap, or is withdrawn until it has a source. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

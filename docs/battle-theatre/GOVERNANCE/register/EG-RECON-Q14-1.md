# EG-RECON-Q14-1: Specifications of 24 weapons the product fires that no held source prints: drawn as a named class with the parameters of a modelled stand-in row

| Field | Content |
|---|---|
| ID | EG-RECON-Q14-1 |
| Requirement IDs | R04, R12 |
| Category | evidence missing (reconstructed) |
| Description | Gate Q14.1 reads a weapon row that is a gap (tier gap, gap id G1/G2/G13/G17) or a placeholder as a failure: the product fires an arm the table cannot source. 24 rows were in that state: kerr_rifle, lorenz_m1854, richmond_rifle, p1856_58_enfield_short, enfield_musketoon, gallager_carbine, smith_carbine, merrill_carbine, sharps_hankins_carbine, colt_navy_1851, colt_36_unconfirmed, colt_pocket_revolver, revolver_unspecified, other_revolvers_gap, revolving_and_other_breechloaders_gap, sharps_unspecified_pattern, springfield_model_unspecified, smoothbore_69_musket_unspecified, scoped_target_rifle, field_finds_any_arm, imported_arms_not_covered, blakely_12pdr, ames_rifled_bronze_napoleon, 3inch_navy_rifle. Rule RQ-WPN (tools/bt/recon_q14_weapons.py) gives each a reconstruction block: the class the row's own label or printed text names, the nearest row of that class that the table models (the stand-in), and a statement beginning "RECONSTRUCTED, not documented". The original gap ids stay on the row (gap_ids_origin), a placeholder stays marked (placeholder_origin). |
| Why literal 100% is not possible or blocked | No held text prints the specifications of these arms (barrel, weight, rate, range): the scan of the held texts finds mentions of use in unit histories only, which are leads and not specifications. Two further conflicts (CONF-JAMES-MATERIAL, CONF-SPENCER-RATE) are carried with one position each and the held texts hold no second position; they are NOT closed by this entry. |
| Evidence searched | 2026-12-30 Scripted scan of the held OCR texts (tmp/library) for the arm names: see register/search_logs/EG-RECON-Q14-1.json; nothing that prints a specification was found. Earlier passes: EG-0978, EG-0979. |
| Autonomous substitute applied | The product draws each arm as the class with the parameters of the stand-in row; every row carries reconstruction.id, rule RQ-WPN, class, stand_in, basis and statement; a row with no source key inherits the keys of its stand-in (marked source_keys_inherited_from; they support the class, not the arm). |
| Strongest evidence-based reconstruction | Rule RQ-WPN: class from the row's own label or printed text, stand-in = the nearest modelled row of the class. Tier plausible-procedural (a row that was inferred stays inferred). No row becomes documented; no specification, date or quote is added. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Weapon row fields reconstruction.statement ("RECONSTRUCTED, not documented ..."), tier, gap_ids_origin, placeholder_origin; the kit card shows the tier of the row. |
| Visual and audio impact | None on the field: the arms were drawn as before; the row now states how. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | Whether a class stand-in may stand for an arm whose own specifications are not held (delegated decision DEC-RECON-Q14-1, reversible: remove the reconstruction blocks by re-running build_kit_data.py). |
| Agent recommendation | Keep the marked reconstruction until a non-lead source prints the specification of the arm. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |

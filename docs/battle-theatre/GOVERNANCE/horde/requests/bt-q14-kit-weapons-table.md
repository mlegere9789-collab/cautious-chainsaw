# Request to the kit data owner: the weapons table rows behind gate Q14.1

> **RESOLVED BY DELEGATION (DEC-DELEG-K, 2026-12-04; DELEGATED DECISION, reversible, not an owner decision).** Owner order: "there are no owner decisions. you have your orders and you are on auto." K7: for each row a non-lead source read and quoted, or the tier lowered to what the evidence carries; the gate is not lowered. See decision_log.md, DEC-DELEG-K.

Written 2026-12-04 by the Q14 triage (tools/bt/q14_triage.py). kit/weapons.json is built by tools/bt/build_kit_data.py from the kit_*.py modules and the evidence overrides (tools/bt/kit_overrides.py); it was not edited by hand and not rebuilt in this task (another workstream is hardening the kit evidence).

## Rows (Q14.1, 32 items; register entries EG-0977, EG-0978, EG-0979)

* Gap or placeholder rows the product can fire (24 weapons): 3inch_navy_rifle, ames_rifled_bronze_napoleon, blakely_12pdr, colt_36_unconfirmed, colt_navy_1851, colt_pocket_revolver, enfield_musketoon, field_finds_any_arm, imported_arms_not_covered, lorenz_m1854, other_revolvers_gap, p1856_58_enfield_short, revolving_and_other_breechloaders_gap, scoped_target_rifle, sharps_unspecified_pattern, smoothbore_69_musket_unspecified, springfield_model_unspecified, gallager_carbine, kerr_rifle, merrill_carbine, revolver_unspecified, richmond_rifle, sharps_hankins_carbine, smith_carbine. Gap ids G17 (weapons with tier gap or spec gaps), G13, G1, G2.
* Rows that say `documented` while `claim_support_verified` is false and no manual item confirms them (6 weapons): buck_and_ball_load, m1861_springfield, richmond_carbine, sharps_carbine, sharps_rifle_m1859, whitworth_rifle. Their sources are Wikipedia, society sites or the plan's own source list; Law 4 says nothing is documented without a non-lead source for exactly the claim. A real search of the manual texts (register/search_logs/EG-0978.json) found the names of some of these arms (Colt, Burnside, musketoon and others) in Gibbon 1860 and the Ordnance Manual of 1861; whether a passage supports a row's claim was not read.
* Two conflicts carried with one position (CONF-JAMES-MATERIAL, CONF-SPENCER-RATE).

## What is needed

For each row either a non-lead source for the claim, read and quoted under 15 words in the kit evidence pass, or the tier shown lowered to what the evidence carries (inferred, weak source). The gate is not lowered in the meantime. The 24-pdr howitzer, listed earlier under Q14.2 as having no table, has its range table in Gibbon 1860 p. 42 (ORD-RNG-GB-24HOW) and the product now carries it.

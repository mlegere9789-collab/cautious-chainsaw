# q14-weapons-documented-tier-unsupported: Weapons-table rows that say documented on sources that are not non-lead (claim support not verified)

| Field | Content |
|---|---|
| ID | q14-weapons-documented-tier-unsupported |
| Requirement IDs | R10, R17 |
| Category | tier above its evidence (kit table) |
| Description | 13 weapons-table row(s) are marked tier `documented` with `claim_support_verified` false: their sources are Wikipedia, society sites or the plan's own source list and no manual item of drill/*.json confirms the claim (gate Q14.1). Weapons: buck_and_ball_load, gallager_carbine, kerr_rifle, m1861_springfield, merrill_carbine, revolver_unspecified, richmond_carbine, richmond_rifle, sharps_carbine, sharps_hankins_carbine, sharps_rifle_m1859, smith_carbine, whitworth_rifle. |
| Why literal 100% is not possible or blocked | CLAUDE.md Law 4: nothing is documented without a non-lead source that supports exactly that claim; Wikipedia, forums and society sites are leads. No non-lead source has been read for these rows. |
| Evidence searched | A real search of the pinned manual texts was run by tools/bt/q14_search_logs.py (dated, regexes and counts in register/search_logs/<id>.json). The search is of the manuals read for this project (Hardee, Casey, Gibbon 1860, the Ordnance Manual 1861, the Instruction for Field Artillery 1863); the Official Records and battery histories were not searched for this entry. The search found passages that name some arms of the list (Colt, Burnside, musketoon and others) in Gibbon 1860 and the Ordnance Manual of 1861, which are non-lead printed sources; whether any supports the specific claim of a row (calibre, rate, dates) was not read for this entry. |
| Autonomous substitute applied | None applied here: the tier is the kit pipeline's to show as inferred until a non-lead source is read (tools/bt/kit_overrides.py carries evidence into the table). |
| Strongest evidence-based reconstruction | Each row shows the tier its evidence carries: inferred, weak source, until a non-lead source supports the claim. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | The kit card shows the tier and the weak-source mark. |
| How it would be closed | A non-lead source per row, read and quoted (under 15 words) in the kit evidence pass, or the kit pipeline owner lowers the tier shown. |
| Owner decision requested | None: this is the Law, not a choice. The kit owner decides how the rows are corrected. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |

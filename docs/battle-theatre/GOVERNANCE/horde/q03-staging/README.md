# Q03.1 "class 6, digest differs" for 66 drawn cavalry units: cause, evidence, staged gate change (2026-12-31)

Status: STAGED, NOT APPLIED. `tools/bt/gates/q03*`, thresholds and `gate_results` were not edited (Law cl. 8; the gate's owner applies it). Not an owner decision; no reconstruction is involved, so no EG-* entry. Recorded in `decision_log.md` as DEC-Q03-STAFF-1.

## Cause (gate-side only)
`app/tools/export-figures.mjs` exports, per unit, `bearers` (colour guard roles) and `staff` (the commander and the trumpeter of a cavalry unit, DEC-RECON-Q20-1). The shell's digest (`digest`, `variant_digests`) is of manifests made with the staff figures' rank and role and then `staffMarks` (bugle, no-long-arm officer item, flags). `tools/bt/check_figures.py` reads `staff`, passes the staff rank and role to `manifest_for` and applies `staff_marks`. `drawn_figures` in `tools/bt/gates/q03_anachronism.py` (l. ~414) reads `bearers` only: every figure is made at `exp['rank']` / `exp['role']` with no marks, so any unit with a staff figure gets another digest and Q03.1 reports "class 6: 1 of 1 regenerated manifests differ from the first (not reproducible)". Nothing is stale or mis-serialised on the product side.

## Evidence (this tree, 541f4ed8, export run once; `probe_digest_cause.py`)
- 625 drawn units, 66 of them with staff figures (132 figures).
- Digest as the gate makes it (no staff map): 66 units differ, exactly the 66 staff units; no unit without staff differs; no staff unit matches.
- Digest as `check_figures.py` makes it (staff rank, role and `staff_marks`): 0 differ. `check_figures.py --export`: OK (FAIL 0, 625 of 625 equal).
- 63 units earlier (DEC-RECON-Q20-1) plus 3 cavalry companies (DEC-RECON-Q20-3) = 66.

## Why it is not worked around on the product side
The only product-side ways to make the gate's call agree would be to export the staff figures as `bearers` roles or to move `staff_marks` into `check_kit.manifest_for` with a rank argument the gate does not pass: both would bend the export or the reference generator to fit what the gate omits, and would hide that the gate does not mirror the shell. The product and `check_figures.py` agree; the gate is the one that does not read a field the export documents.

## Minimal proposed gate change: `q03-staff-map.patch` (22 lines, `git apply --check` clean on 541f4ed8)
In `drawn_figures`: `import check_figures as CF`; per figure read `(u.get('staff') or {}).get(str(k))`; if present make the manifest with its rank and role and call `CF.staff_marks(m, u)` after `manifest_for`, exactly as `check_figures.py` does. No threshold, check or expected value changes; the validator still runs on every figure (check_figures: 0 FAIL on the marked figures). Expected effect: the class-6 item fails of the 66 units clear (Q03 FAIL 69 to the items that fail for other reasons; the gate must be run to count them: not run here, ~7 GB of RAM are held by another pipeline, so the full gate was not measured).
Apply: `git apply docs/battle-theatre/GOVERNANCE/horde/q03-staging/q03-staff-map.patch`, then run the gate and `tests/governance/test_q03_staff_staging.py`.

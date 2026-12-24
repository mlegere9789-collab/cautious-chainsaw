# Q05.5 judge branch (DEC-CIN16-Q055, option A): staged, tested, NOT applied (freeze rehearsal, 2026-12-24)

Four patches, `git apply -p1` from the repository root, in any order:

| patch | file | what |
|---|---|---|
| `q05_speed.patch` | `tools/bt/gates/q05_speed.py` | `TEAM_DRAWN`; for limber, caisson, wagon-forge, gun-piece the bound is `doc['team']['upper'] * FACTOR` (printed horse speeds, FA 1863 p. 47, 6.096 m/s) once `cover()` says the open entry is complete and has a dated search log, else the foot range as before; the cavalry mount keeps the foot range; the evidence carries `bound_ms` and `bound_basis`; COVERED at best |
| `test_q05.patch` | `tests/governance/gates/test_q05.py` | class `TeamDrawnRange`, four tests: between the foot bound and the team range COVERED with an entry and FAIL without; 6.2 m/s FAILs for all four classes; exact to the 1.0001 factor; the cavalry mount keeps the foot bound and no PASS is possible |
| `mutation_check_q456.patch` | `tests/governance/gates/mutation_check_q456.py` | three Q05.5 mutations and the new class in the harness's list for `test_q05` (without it two mutants were not caught) |
| `GATE-SPEC.patch` | `docs/battle-theatre/GOVERNANCE/gate_results/GATE-SPEC.md` | the amendment under Q05.5 and in A-32 |

Run on a clean tree (`1cc141e7`): `python3 -m pytest tests/governance/gates/test_q05.py` 50 passed (about 100 s); `python3 tests/governance/gates/mutation_check_q456.py Q05.5` caught 5 of 5.

**Nothing changes until the entries exist**: `Q05_5_ENTRIES` names no entry for limber, caisson, wagon-forge or gun-piece (and `register/search_logs/` has no log for them; `EG-ANIM-07` has its log). Writing the four entries (ids are the integrator's) with dated logs from `register/proposed/cinema15/` is the missing step; then map them in `Q05_5_ENTRIES` and re-run `q05_speed.py --scenarios default`. Gibbon 1860 p. 393 stays a recorded witness, not a bound. The verdict stays INCOMPLETE (K3).

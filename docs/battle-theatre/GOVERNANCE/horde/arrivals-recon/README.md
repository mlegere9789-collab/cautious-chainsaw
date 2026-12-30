# arrivals-recon (DEC-RECON-ARRIVALS-1, 2026-12-30)

Reconstruction of the arrivals classes of gate Q01.5 and of the Q06 default FAILs. What was applied, how to re-run it, what is still open.

## Re-run

`python3 -I docs/battle-theatre/GOVERNANCE/horde/arrivals-recon/apply_staged_routes.py` is idempotent. Part A appends the two second-read ledger rows of the routes bundle (Howard 1907 for the Third Division of the Eleventh Corps, Bachelder 1904 for the First Cavalry Division; `staging/routes/ledger-rows-r16.jsonl`, second reading DEC-CIN16-LEDGERREAD-9) to `history/positions/positions_E.jsonl` (with `source_kind` book) and their curation rows to `app/data/claim-curation.json` (CRLF kept). Part B adds two rows to `positions_B.jsonl` (Humphreys, OR27-1-R158 p. 531, carried to Brewster's and Carr's brigades) and their curation rows.

Then the derived builders, in this order (each reads what the one before wrote): `python3 -I app/tools/scan_record_roads.py`; `node app/tools/build-claim-placement.mjs`; `python3 -I app/tools/verify_claim_phrases.py`; `node app/tools/build-sibling-approach.mjs`; `node app/tools/build-reconstructions.mjs`; `node app/tools/approach-audit.mjs`; `node app/tools/history-notes.mjs`. Gates: `python3 tools/bt/gates/q01_oob.py`, `python3 tools/bt/gates/q06_path.py --scenarios default` (output copied to `gates/Q06-default.json.gz`), `python3 tools/bt/gates/q23_marking.py`; then `python3 -I tools/bt/q01_triage.py`.

## Result (measured on the tip c91c561d and on this tree, same machine)

| class | before | after |
|---|---|---|
| Q01.5 `arrivals-no-road` | 57 | 39 |
| Q01.5 `arrivals-no-leaf-route` | 19 | 12 |
| Q01.5 `arrivals-road-off-ground` | 12 | 0 |
| Q01.5 `arrivals-open-gap` | 4 | 4 |
| Q01.5 `unclassified` | 2 | 2 |
| Q01.5 total | 94 | 57 |
| Q01.2 `roster-missing` | 78 | 78 (not started, see below) |
| Q06 default FAIL | 96 (the round-16 note says 97) | 69 |
| Q01 PASS / FAIL | 3002 / 292 | 3039 / 255 |
| Q23 | FAIL 1, NOT-RUN 2 | unchanged |

After the merge with the strengths and existence lanes (origin tip 90f142f8) Q01 reads PASS 3042, FAIL 252; the Q01.5 and Q06 counts are unchanged by that merge. Two literals of `tests/ledgerE.test.mjs` (the 84th Pennsylvania's share 249 to 354, the number of changed shares 18 to 6) fail on the merged tree because of the strengths lane's figures, not because of this change; they were not edited here.

The 30 units drawn by a road of their own: the Third Division of the Eleventh Corps (10 regiments, Taneytown Road, inferred), the First Cavalry Division's Devin and Gamble brigades (8 regiments, Emmitsburg Road, inferred), Brewster's and Carr's brigades of the Third Corps' Second Division (12 regiments, Emmitsburg Road, inferred).

## What is open, with the reason and the specified work

See `DEC-RECON-ARRIVALS-1` in `GOVERNANCE/decision_log.md` and `register/proposed/arrivals-recon/`.

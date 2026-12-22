# Round 13 evidence (2026-12-22)

Software GL (SwiftShader, system Chrome headless), 1440 x 900, thresholds unchanged, nothing deployed. The machine was shared with other lanes (evidence checkers, OCR; load 7 to 9 on 4 vCPUs): every frame took 1 to 3 minutes, the cache fill 51 minutes. Real-GPU confirmation and the listening review are owed. Decisions DEC-CIN13-1 to DEC-CIN13-9 (`decision_log.md`), critique `../../CINEMA-CRITIQUE-2026-12-20.md` "Round 13", register proposal `../../../register/proposed/cinema13/`.

## What is in the folders

- `gates/`: `run-gates13.sh` (the order), `pipeline.log`, `warm0.log`, `warm0r.log`, `warm1.log` (the behaviour cache fill), `q03|q23|q06|q05|q04/` (the gate outputs, `--out`: the committed `gate_results` are never written), `q10-sky-spec.log`, `item-diff.txt` (verdicts against round 11; the dense Q04 against round 9's, the last complete one), `mem/gates.jsonl` (peak memory and time of every job, from `tools/horde/memcap.py`), `equiv/` (old library against new on the same scenarios: `q06-equiv.txt`, `q04-equiv.txt`), `equiv13.py`, `node-suite13.py` and `node-suite13.jsonl` (the node suite in chunks, one process per test file), `finish13.sh`.
- `critique/`: 16 frames (the charge from behind the line, from the Union line, wide, at the wall; the mass shots; night; the round-10 list: day close, dusk, night, rain, wide, smoke, Culp's Hill, firing line) with `render.log`; `critique/*-nooverlay.jpg` is the same frame with the 2D overlay hidden.
- `webgpu/`: the WebGPU attempt (`pk-1507-from-seminary.jpg`: no 3D; `B/`, `D/` stats of two other flag sets, their frames were identical and deleted), `probe-flagsets.mjs`, `stats.json`.
- `night/`: the scan continued: `night-dark13.jsonl` (the 200 minutes predicted darkest and not yet measured, measured at full resolution), `night-dark13b.jsonl` (the next chunk), `model13.json` (refit), `dark-list-*.txt`, `run-night-r13.sh`, `driver-*.log`, `scan.log`, `mem.jsonl`.
- `mutate13.py`, `mutation13.log`: 11 mutants of the Round 13 code and tests, 11 killed.

## Results

@RESULTS@

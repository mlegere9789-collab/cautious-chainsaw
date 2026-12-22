# Round 5 evidence (2026-12-20)
Software GL (SwiftShader), open camera, thresholds unchanged. Real-GPU confirmation owed.
- `scan-every-minute.jsonl` (one line per minute, 4,917: mean, p5, p50, p95, dark share, Michelson, light state), `scan-analysis.txt` (summary and the pure-function check), `analyze.py`, `verify-scan.mjs`, `changed.mjs` (which minutes were re-measured after the dawn floor); tool: `app/tests/night-scan.mjs`.
- `q10-run.log`, `results-sky.json`: gate Q10, 7 of 7. `q23-before-HEAD.json`, `q23-after-with-round5.json`: Q23 item by item (0 differences). `q03.log`.
- `mutate5.py`, `mutation5.log`: mutation check (34 mutants, 33 killed; the survivor is not distinguishable).
- `frames/`, `sheet1-3.jpg`, `dawn1-2.jpg`: pictures, all looked at. `sheet2.jpg` shows 9 Jul 03:30 as it was before the dawn floor; `dawn1.jpg` shows the final dawn minutes. `frames-stats.jsonl`: their statistics (the first 18 rows predate the dawn floor where the minute is in a dawn window).
- `pure-scan.mjs`, `exp-scan.mjs`, `keydiff.mjs`: pure-function scans (key turn, exposure step, key difference against the Round 4 build; they need the earlier `environment.mjs` copied beside the source to compare).

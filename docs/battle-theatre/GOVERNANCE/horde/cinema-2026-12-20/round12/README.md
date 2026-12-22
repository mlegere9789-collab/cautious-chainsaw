# Round 12 evidence (2026-12-21 and 22)

Software GL (SwiftShader, system Chrome headless), deviceScaleFactor 1 (1440 x 900), thresholds unchanged. Real-GPU confirmation and the listening review are owed. Pictures are JPEG (quality 88), every one looked at; the ones not kept were deleted for disk. The machine was shared with other lanes (three evidence checkers of 2 to 3 GB each, load 8 to 11 on 4 vCPUs, the kernel killed a browser of this round twice): every frame took 2 to 5 minutes.

- `pickett/`: Pickett's division (DEC-CIN12-1): marching in on the Chambersburg Pike and standing at the first line (`pk-1215-ridge`, `pk-1459-ridge-from-behind`), the step-off seen from behind the line (`pk-1507-from-seminary`), from the Union line (`pk-1512-from-angle`), the wall (`pk-1520-wall`) and a wide shot (`pk-1507-wide`).
- `colours/`: the men's colours at 90, 260 and 600 m with the 2D overlay shown and hidden (`col-cs-*`, `col-us-*`, `-nooverlay`) (DEC-CIN12-2).
- `mass/`: the mass framing (DEC-CIN12-3): the charge, the Wheatfield, Cemetery Ridge, the first-day Chambersburg Pike.
- `guidon/`: a cavalry guidon bearer at 25 and 8 m (DEC-CIN12-6).
- `apron/`: the apron's field parcels (DEC-CIN12-8).
- `night/`: the 5 and 9 July nights and the darkest minute; the scan (`run-night-r12.sh`, `night-model.py`, `model.json` with the leave-one-out bound, `night-calib.jsonl` (the calibration sample of 120 minutes measured at full resolution), `night-dark.jsonl` (the minutes measured in the order of the model's prediction, darkest first), `dark-list-all.txt`, `scan.log`, `mem.jsonl`, `driver-*.log`).
- `critique/`: the round-10 list that the changes touch (day, dusk, night, rain, smoke, close and wide shots, the film view).
- `unplaced/`: `UNPLACED-108.md` and `unplaced-108.json`: the 108 leaf units with no place, why, one by one.
- `gates/`: `run-gates.sh`, `pipeline.log`, `q03|q06|q05|q04|q23/` (the gate outputs, `--out`), `item-diff.txt` (verdicts against round 10 and 11), `mem/gates.jsonl`.
- `mutate12.py` and `mutation12.log`: the mutation check of the new Round 11 and 12 tests.
- `stats.json` of each batch: the vegetation layer's far and near crowns, the far cloth, the frame time of each frame.

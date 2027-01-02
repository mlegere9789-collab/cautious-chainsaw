# Turn on arrival (DEC-TURN-1): staged, NOT applied

Three files, to be applied together in ONE keyed commit by the lane that owns the gate run:
- `stage-turn-on-arrival.patch` (docs/battle-theatre/app/src/stage.mjs, 3 lines: the leg's speed is no longer given to a turn dated at the END of that leg).
- `q05-speedat-end-exclusive.patch` (tools/bt/gates/q05_speed.mjs, 1 line: `speedAt` reads the speed of a leg at the instants before its end, as the stage now does). Gate file NOT edited here (owner's rule).
- `turn-on-arrival.test.mjs.staged` (copy to docs/battle-theatre/app/tests/ with the stage patch; 2 tests: every arrival turn within 2x max(wheel, edge) and under 600 s; Graham PO-04 and Cutts A-C finished within 5 min and not overlapping; red on the old stage: 'us-3c-1d-graham-105pa turns 765 s').
Applying the stage patch alone makes Q05.3 FAIL (measured: 8 of 8 units tested). `git apply --check` of both patches passes on the tip 50da97d2.

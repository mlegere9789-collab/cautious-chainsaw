# Smoke banks (DEC-SMOKE-BANK-1): software-GL frames of the 3 July 13:20 cannonade, before and after

Written 2027-01-02. Software GL (SwiftShader, 1440 x 900 page, film view), NOT a real GPU: a real-GPU look is still owed. The frames are a look at the reconstruction, not a validation (the banks are RECONSTRUCTED, not documented; gap FX-G17).

How they were taken: `docs/battle-theatre/app/tests/smoke-bank-shots.mjs` (derived from cinema15-shots.mjs), the scenario choice `CF-GUN-WASH-3JUL = one_pm` (the batteries of the signal guns fire from 13:00; with the layer's rule `range_end` of that conflict no battery fires before 14:00 and there is nothing to draw at 13:20), every animator built before the shot (the product builds six milliseconds a frame: at 3 s a frame here that would take an hour). `before/` = `?smokebank=off` (the smoke of before the change, the same code path), `after/` = the default. Same camera, same clock (13:20:00), same wind (`Very gentle S to SSW`).

| frame | camera | before (banks off) | after |
|---|---|---|---|
| `cannonade-1320-120m.jpg` | 120 m from the Washington Artillery's first company, 10 m up, behind the guns | clear air, guns and horses sharp, a few grey puffs | the whole field is in a grey bank: guns, horses and the tree line are faded into it, the near trees stand out of it |
| `cannonade-1320-650m.jpg` | 650 m, 70 m up, from the front, fov 40 | small separate white puffs over the Peach Orchard road | a solid white bank over the battery line, wider and denser than the puffs |
| `cannonade-1320-650m-behind.jpg` | 650 m, 70 m up, from behind the battery line | faint wisps over the wood | a rolling white bank standing over and beyond the trees at the guns |

Numbers (`stats.json` of each folder; software-GL run, not a timing): guns' and banks' events in the store before / after: GUN 290 / 240 puffs, FOG 149 / 495 (346 bank deposits, 172 kg of bank smoke in the replay window), live events 970 / 1,266, sprites asked for at the three frames 907, 1,611, 368 / 1,051, 1,866, 414 (plus 16 percent; the desktop cap is 181,818). Soldiers are not touched (the same men are drawn).

What is not in them: only 19 batteries serve guns in the layer at 13:20 (the others stand: a placement and record matter, not smoke), so the bank at the 650 m frames is a few banks, not the continuous cover over both ridges the accounts describe; the small-arms volley banks are not modelled.

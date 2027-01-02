# The epilogue scene of 19 November 1863 (R22, PDF B.12, gate Q28)

What is drawn, what it stands on, and what is open. The record of the run is `GOVERNANCE/progress.md` and `GOVERNANCE/decision_log.md` (DEC-R22-EPILOGUE-IMPL-1).

## Files
| file | what |
|---|---|
| `app/data/epilogue-scene.json` | the scene data. Built by `tools/bt/build_epilogue_scene.py` from the evidence ledger; `--check` re-finds every quotation and the three printings of the remarks in the held texts. |
| `app/src/epilogue-scene.mjs` | pure functions: validation, choices, crowd composition and layout, programme on the clock, wording, actors, stand frame, front-row view, sound delay. No DOM, no GL, no random number. |
| `app/src/ext/epilogue/index.mjs` | the added layer: panel, switch, hook, note on the picture, swirl, cameras, time-skip. `?epi=off` keeps it out of a visit. |
| `app/src/ext/epilogue/gl.mjs` | the WebGL2 drawing: figures (instanced, one to a person), deck, chairs, lectern, graves. WebGL2 only. |
| `app/src/ext/epilogue/panel.mjs` | the HTML of the panel and the note; every row and state with its tier mark. |
| `app/src/ext/epilogue/swirl.mjs` | the swirl, labelled as a device. |
| `app/tests/epilogue-scene.test.mjs` | unit tests and 34 mutation cases. |
| `app/tests/epilogue-scene-browser.mjs` | browser harness on software GL; writes pictures. |

## Rules the scene keeps
- **No default.** Twelve sets of sources that conflict (`scenarios`); every option has `default: false`. Until the viewer chooses, the picture uses the set's `display_start` (the option with a non-lead source that the plan row lists first) and the note and the panel say "display start, not a chosen default". The conflicts are also in `GOVERNANCE/conflicts/epilogue-scenarios.json` (EC-01 to EC-12), beside the 47 of `conflict_register.json`.
- **One figure to a person.** The crowd is the chosen figure (15,000, 20,000 or 40,000), all of it uploaded and drawn; nothing thins it. The named groups carry their documented counts (50 wounded, 120 cavalry, 250 and 100 Odd Fellows); the remainder is split by procedural shares that are parameters of the drawing, not counts (`RECONSTRUCTED, not documented`).
- **Nobody before his time.** Every figure walks in from the edge of the grounds between 09:00 and the start of the exercises; nobody is on the grounds before 09:00. No July unit is drawn.
- **Lincoln is a marked stand-in.** Clothing, likeness, height, gait and voice are not established in any held source; the figure is the generic civilian class; no voice is produced.
- **Sound** from the lectern: distance over the speed of sound (`audio3d/physics.mjs`), given as a range over the air temperature (the temperature of the day is not established).
- **The swirl** says "time jump (a presentation device, not history)" and lists the documented changes S-080 to S-085; it draws none of them.

## Open (each with its register entry)
WebGPU drawing of the scene; weather scenarios are shown but do not drive the sky; intelligibility at the front row is not computed; photographs not held (photo-match not run); page-image read of the 1863 newspapers; layout of the plots (S-082) not drawn; the crowd casts no shadows (shadow pass over tens of thousands of figures not drawn); frame time on a real GPU not measured (the harness is software GL).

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
| `app/data/epilogue-dress.json` | phase C: the dress of every person, baked by `app/tools/build-epilogue-dress.mjs` from the kit manifests (`tests/epilogue-dress.test.mjs` pins it to the tool); read by `ext/epilogue` and drawn by `gl.mjs`. |
| `kit/epilogue_kit.json` | phase B: the kit units and items that dress the people of the scene (`kit_unit` on each dress class), built by `tools/bt/build_epilogue_kit.py`; see `kit/KIT-NOTES.md` section 10. |
| `app/tests/epilogue-kit.test.mjs` | the JS port, the scene's `kit_unit` links and the export of the epilogue units. |

## Rules the scene keeps
- **No default.** Twelve sets of sources that conflict (`scenarios`); every option has `default: false`. Until the viewer chooses, the picture uses the set's `display_start` (the option with a non-lead source that the plan row lists first) and the note and the panel say "display start, not a chosen default". The conflicts are also in `GOVERNANCE/conflicts/epilogue-scenarios.json` (EC-01 to EC-12), beside the 47 of `conflict_register.json`.
- **One figure to a person.** The crowd is the chosen figure (15,000, 20,000 or 40,000), all of it uploaded and drawn; nothing thins it. The named groups carry their documented counts (50 wounded, 120 cavalry, 250 and 100 Odd Fellows); the remainder is split by procedural shares that are parameters of the drawing, not counts (`RECONSTRUCTED, not documented`).
- **Nobody before his time.** Every figure walks in from the edge of the grounds between 09:00 and the start of the exercises; nobody is on the grounds before 09:00. No July unit is drawn.
- **Lincoln is a marked stand-in.** Clothing, likeness, height, gait and voice are not established in any held source; the figure is the generic civilian class; no voice is produced.
- **Sound** from the lectern: distance over the speed of sound (`audio3d/physics.mjs`), given as a range over the air temperature (the temperature of the day is not established).
- **The swirl** says "time jump (a presentation device, not history)" and lists the documented changes S-080 to S-085; it draws none of them.

## Open (each with its register entry)
WebGPU drawing of the scene; weather scenarios are shown but do not drive the sky; intelligibility at the front row is not computed; photographs not held (photo-match not run); page-image read of the 1863 newspapers; layout of the plots (S-082) not drawn; the crowd casts no shadows (shadow pass over tens of thousands of figures not drawn); frame time on a real GPU not measured (the harness is software GL).

## Kit (phase B)
Every dress class names a kit unit (`kit_unit`); `app/tools/export-figures.mjs` emits one record per kit unit the scene draws (dated 1863-11-19, first drawn minute 09:00, figures = the most persons of the class at the largest crowd figure, plus the five platform figures for the generic civilian class), so that the gate Q03.2 for 18 and 19 November has a domain and `tools/bt/check_figures.py` validates every manifest. The marshals have a kit unit and no count in any held source: not drawn, no export record. The scene's `dc-marshal` card says `documented` (phase A: a prescription quoted from the 1863 Sentinel); the kit unit says `inferred` (OCR text layer, page image not read): the kit's tier is the stricter and the difference is open (the card is phase A's file).

## Dress (phase C, DEC-R22-EPILOGUE-DRESS-1)
The crowd is no longer drawn by class. Person k of a kit unit is the manifest `${unit}:${k:04}` (seed 1863, 19 November 1863, rank private: the manifests `check_figures.py` validates); `build-epilogue-dress.mjs` resolves it with `variantFromManifest` (`figures3d/variants.mjs`) and the visuals table (`figures3d/visuals.mjs`, `EPILOGUE_ITEM_VISUALS`: the 27 epilogue items beside the battle's 192, 219 in all) and interns the result into one 6-texel row per distinct appearance (`figures3d/epilogue-dress.mjs`). `layoutCrowd(..., { dress })` gives every figure the row of its own manifest, the first indices of each unit first (a smaller crowd draws the first persons); the code of a figure is kind (bits 0-3), dress row (4-8 and 11-22), sitting 512, on the deck 1024 (`packCode`). The shader (`gl.mjs`) reads coat and its length, trousers or the long skirt, the headwear and its form (felt hat, bonnet, bonnet with veil, cap, kepi, wide-brimmed hat), shoes, a shawl, a cloak, an overcoat, a sling, a crutch (a seventh mesh part), gloves, belt, cartridge box, and (marshals) scarf and rosette from the row. Every colour is a tuning value and a garment the generators lack is a marked stand-in (a bonnet is the straw hat form, a dress the frock-coat bodice with a long skirt): the panel lists every item of every class with its tier, its number of persons, what the figure shows of it and its register entry.
- **The platform figures** are persons 0 to 4 of `EPI.CIV.GENERIC` (dark frock coat, dark trousers, round felt hat): clothing not established, the commonly cited costume is not used.
- **The marshals** have a table row in the kit and no person is drawn (no count in any held source); their scarf and rosette are in the shader and have not been looked at.
- **Open (register EG-1000, EG-0999):** garment forms that are stand-ins; colours; no hands or hair or face features; the soldiers' arms.
- **Performance:** only software-GL times exist (SwiftShader, the harness of `tests/epilogue-scene-browser.mjs`): they are not a GPU measurement. See the numbers in DEC-R22-EPILOGUE-DRESS-1.

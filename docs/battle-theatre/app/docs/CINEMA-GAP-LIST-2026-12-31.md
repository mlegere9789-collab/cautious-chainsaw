# Cinema gap list against PDF Part F (2026-12-31)

Scope: visuals, animation, sound, camera, UI of `docs/battle-theatre/app`. Checked by reading the source and tests in a software-only container; nothing here was seen or heard on a real display.

| Req / gate | What exists | What is missing | Needs |
|---|---|---|---|
| R01 camera | Director shots, rack focus, framing, free flight, DOF, motion blur (`director.mjs`, `lens-focus.mjs`, `theatre.mjs`) | Blast jolt of a near gun (now `blast-shake.mjs`, EG-CIN-BLASTSHAKE); no handheld drift, no lens flare, no chromatic fringe | handheld/flare/fringe: GPU look; owner taste |
| R03/Q13 sound delay | `audio3d/physics.mjs` speedOfSound from temperature, moving-air travel time, plans carry tArrive; tests in audio-host / audio3d | Human-ear review of mix, reverb, echo; three third-party recordings fail the audio audit (handoff 3.4) | human ear; third-party audio |
| R15 smoke/dust | `fx3d` (dust, fog, fire, wind), D4-D7 staged | Real-GPU look of plume and ~16,000-sprite overdraw; CPU spike after a seek | real GPU (`tools/accept/real_gpu_kit.*`) |
| R18/Q10 night | Luminance floor, night adaptation, `night.test.mjs`, floor sweeps, grade `NIGHT_KEEP` | Gate Q10 on a real display, moon/stars look | real display |
| R15 weather | `weather3d` WebGL2 complete | WebGPU draw path and timings (EG-W3D-G08) | real GPU |
| UI | Cinema chrome, captions, legend, Settings (floor, adapt, DOF, blur, now blast jolt) | Real-browser pass of the new Settings line | headed browser |
| Q12 scrub | Stateless effects pattern | The jolt is stateless by construction (tested) | - |

Open items with exact steps: (1) with sound on, in the cinema view at a battery (e.g. 2 July afternoon), judge the jolt strength; adjust `BLAST.refAmpRad` if too strong. (2) Real-GPU run of `tools/accept/real_gpu_kit.*` for D4, D6, D7, plume look.

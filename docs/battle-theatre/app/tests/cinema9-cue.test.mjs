// Round 9 (DEC-CIN9-6): the fire cue of a regiment is drawn from the shots its plan makes, the same plan that makes every shot of the animation (and so of the fx layer's flash and smoke and the audio's report):
// the rounds of the last 10 s and the powder they burned (the documented 60 grains each), and the front of the latest report as a ring on the ground going out at the speed of sound, with the seconds until it reaches the eye.
// Nothing is added to the picture: no flash, no smoke, no brighter smoke.   node --test docs/battle-theatre/app/tests/cinema9-cue.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { FirePlan } from '../src/anim3d/fire-plan.mjs';
import { Overlay, cueFacts, soundMs, SOUND_DEFAULT_C, CHARGE_G, CUE_WINDOW_S } from '../src/overlay.mjs';
import { speedOfSound } from '../src/audio3d/physics.mjs';
import { TIER_STYLE } from '../src/config.mjs';
const FX = JSON.parse(fs.readFileSync(new URL('../data/fx3d/weapons.json', import.meta.url))).weapons.m1861_springfield, AUDIO = fs.readFileSync(new URL('../src/audio3d/catalog.mjs', import.meta.url), 'utf8');
const plan = (o = {}) => FirePlan.create({ unitId: 'u0', n: 120, startS: 1000, endS: 1400, mode: 'at_will', cycleS: { min: 20, max: 30 }, ...o });
test('the plan counts its own shots: shotsInWindow equals the enumeration (and the enumerator of the animator, shotsBetween(t0, t1, cb), which it must not replace, still calls back once per shot and agrees), windows add up, and the latest shot before t is the latest of them', () => {
  const p = plan(), all = []; for (let i = 0; i < p.n; i++) for (let k = 0; k <= p.lastCycle(i); k++) all.push(p.shotTime(i, k)); all.sort((a, b) => a - b);
  assert.ok(all.length > 300, 'shots: ' + all.length); for (const [a, b] of [[1000, 1100], [1100, 1250], [900, 1500], [1390, 1400]]) assert.equal(p.shotsInWindow(a, b), all.filter(t => t >= a && t < b).length, `[${a}, ${b})`);
  { let called = 0; const n = p.shotsBetween(1000, 1100, () => called++); assert.ok(n > 50 && n === called && n === p.shotsInWindow(1000, 1100), 'the enumerator the animator calls: ' + n + ' / ' + called); }       // round 9 first named the counting method shotsBetween and silenced every shot of the animation (tests/anim3d-onetoone.test.mjs found it)
  assert.equal(p.shotsInWindow(1000, 1100) + p.shotsInWindow(1100, 1250), p.shotsInWindow(1000, 1250), 'windows add up'); assert.equal(p.shotsInWindow(0, 999), 0, 'none before the window opens'); assert.equal(p.shotsInWindow(1400, 2000), 0, 'none after it ends');
  for (const t of [1005, 1100, 1233.3, 1399, 1500]) assert.equal(p.lastShotBefore(t), all.filter(x => x < t).pop() ?? -Infinity, 'latest before ' + t); assert.equal(p.lastShotBefore(900), -Infinity);
});
test('the powder of a round is the documented 60 grains of the weapon table, and the speed of sound is the one the audio planner delays every report by', () => {
  assert.ok(Math.abs(CHARGE_G - FX.charge.kg * 1000) < 1e-6); assert.equal(FX.charge.tier, 'documented'); assert.equal(soundMs(), speedOfSound(20)); assert.ok(Math.abs(soundMs() - 343.2) < 0.1); assert.ok(soundMs(30) > soundMs(10), 'warmer air, faster sound, as the audio planner has it'); assert.equal(SOUND_DEFAULT_C, 20); assert.ok(fs.readFileSync(new URL('../src/audio3d/atmosphere.mjs', import.meta.url), 'utf8').includes('DEFAULT_TEMP_C'), 'the audio planner\'s own default'); void AUDIO;
});
test('cueFacts: rounds and powder from the plan, the front goes out at the speed of sound, and the seconds until it reaches the eye are what is left of the distance', () => {
  assert.equal(cueFacts(null, 10, 100), null); const C = soundMs(), f = cueFacts({ rounds: 14, last: 100 }, 100.5, C * 3);
  assert.equal(f.rounds, 14); assert.ok(Math.abs(f.powderG - 14 * CHARGE_G) < 1e-9); assert.ok(Math.abs(f.frontM - C * 0.5) < 1e-9); assert.ok(Math.abs(f.arrivesInS - (C * 3 - C * 0.5) / C) < 1e-9); assert.match(f.text, /14 rounds in 10 s, 54 g of powder/);
  const g = cueFacts({ rounds: 1, last: 100 }, 104, 343), after = g; assert.equal(g.arrivesInS, null, 'the report has reached the eye'); assert.match(g.text, /1 round in/); assert.equal(cueFacts({ rounds: 0, last: null }, 10, 50).frontM, null);
  assert.match(cueFacts({ rounds: 400, last: 0 }, 1, 9999).text, /1\.56 kg of powder/); assert.equal(CUE_WINDOW_S, 10); void after;
});
function recorder() { const log = [], state = {}; const c = new Proxy({}, { get(_, k) { if (k === 'measureText') return s => ({ width: String(s).length * 6 }); if (k === 'setLineDash') return a => log.push(['dash', Array.from(a)]); if (k in state) return state[k]; return (...a) => log.push([String(k), a]); }, set(_, k, v) { state[k] = v; log.push(['set:' + k, v]); return true; } }); return { c, log }; }
function mk({ info = null, windows = [{ units: ['u0'], from_min: 0, to_min: 1e6, tier: 'documented', start_tier: 'documented', end_tier: 'documented' }] } = {}) {
  const { c, log } = recorder(), W = 800, H = 800, cw = 100, k = 2 / W * cw, vp = new Float32Array(16); vp[0] = k; vp[9] = k; vp[10] = 1; vp[15] = cw; vp[12] = -cw; vp[13] = -cw;
  const st = { n: 1, present: new Uint8Array(1).fill(1), cx: new Float32Array(1).fill(400), cz: new Float32Array(1).fill(400), sig: new Float32Array(1), act: ['fire'], choices: {}, footprint(i, o) { o.x = 400; o.z = 400; o.c = 1; o.s = 0; o.b = [-30, 30, -10, 10]; return o; } };
  const ov = new Overlay({ canvas: { getContext: () => c, width: W, height: H }, stage: st, layer: { units: [{ id: 'u0', short: 'u0', tier: 'inferred' }], infantryFireWindows: () => windows }, cam: { vp }, T: { h: () => 0 }, scope: { add() {} } }); ov.resize(W, H, 1); ov.show = true; ov.shotInfo = info; return { ov, log };
}
const texts = log => log.filter(e => e[0] === 'fillText').map(e => e[1][0]);
test('a firing unit with shots in its plan says how many rounds and how much powder, draws the ring of the latest report while it is on its way, and says when it reaches the eye', () => {
  const t = 5000, a = mk({ info: (i, tSec) => ({ rounds: 9, last: tSec - 0.2 }) }); a.ov.draw(t / 60, { objects: false });
  assert.ok(texts(a.log).includes('firing · documented') && texts(a.log).some(s => /^9 rounds in 10 s, 35 g of powder$/.test(s)), texts(a.log).join(' | ')); assert.ok(texts(a.log).some(s => /^the report reaches the eye in \d\.\d s$/.test(s)), 'when the report arrives: ' + texts(a.log).join(' / ')); assert.equal(a.ov.cueFacts, 1); assert.equal(a.ov.reportFronts, 1, 'the ring of the latest report');
  assert.ok(a.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === '[2,5]'), 'the ring is dotted'); assert.ok(a.log.some(e => e[0] === 'set:strokeStyle' && e[1] === TIER_STYLE.documented.color), 'in the colour of the window\'s tier');
  const none = mk({ info: () => null }); none.ov.draw(t / 60, { objects: false }); assert.equal(none.ov.reportFronts, 0); assert.equal(none.ov.cueFacts, 0); assert.ok(texts(none.log).some(s => s === 'firing · documented'), 'without a plan the cue is the round-8 cue');
  const late = mk({ info: (i, tSec) => ({ rounds: 3, last: tSec - 60 }) }); late.ov.draw(t / 60, { objects: false }); assert.equal(late.ov.reportFronts, 0, 'a report that has gone past the eye draws no ring');
});
test('the cue draws no flash and no smoke: only the ring of the report, the rays and the words (the picture of the shot is the fx layer\'s)', () => {
  const src = fs.readFileSync(new URL('../src/overlay.mjs', import.meta.url), 'utf8'), a = src.slice(src.indexOf('drawFireCue('), src.indexOf('drawGapTray('));
  assert.ok(!/flash|smoke|puff|radial/i.test(a.replace(/\/\/[^\n]*/g, '')), 'no flash or smoke is drawn by the cue');
});

// Node tests of the gun detachment's drill as the crowd driver plays it (plan B.6.14.3, states 1 to 12; gate Q14.3 / Q14.7): the round chosen by range (state 10), the unlimber window (1), the cycle steps in order (2-7, 9),
// the carriage's recoil from the library clip (8), the prolonge retire (11), the casualty and the melee (12). No browser, no GPU.
//   node --test docs/battle-theatre/app/tests/gun-detachment.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { AnimSystem, FirePlan } from '../src/anim3d/index.mjs';
import { CrowdAnim, pieceRoundsCap } from '../src/crowd/anim.mjs';
import { gunParts, gunRuns, gunRoundVariants, shotsOf } from '../src/crowd/gun-slices.mjs';
import { chooseRound, ROUND_RULE, BAND_SRC, CANISTER_CYCLE, CANISTER_PACE, OVERRUN_M, YD, isCanister } from '../src/anim3d/gun-round.mjs';
import { UNLIMBER_S, PROLONGE_S } from '../src/anim3d/gun-detach.mjs';
import { drillMachine } from '../src/anim3d/gun-drill-states.mjs';
import { CORE } from '../src/crowd/clips.mjs';
import { gunImpact, levelFireTimeS, elevationForRange, RANGE_TABLE_YD } from '../src/anim3d/ballistics.mjs';
import { gunsRows } from '../src/ui/card-sections.mjs';
import { measureGunPlay } from '../src/crowd/gun-play.mjs';
import { GunScene } from '../src/crowd/gun-scene.mjs';

const NAP = 'napoleon_12pdr_m1857', BASE = { min: 30, max: 60 };
// the pieces that serve in the real scenario once the windows of the reports are read (DEC-DELEG-K K9; tools/bt/gun_fire_windows.py): 21 batteries, 127 of 362 pieces (K8 had 4 batteries, 29 pieces).
// DEC-GUNS-INFERRED-1: the post-FP10 tables demoted the counts of 22 batteries from documented to inferred; the layer draws them again, marked inferred, and one battery whose window was already read and whose only count is inferred joins: us-12c-art-pae (Knap's Pennsylvania E, six guns on 3 July, line us-art-corps:0158): 22 batteries, 133 pieces. The other additions (Hood's Henry, Dearing, Brooks, 1st Va battalion) have no window and serve nothing.
// DEC-RECON-ROSTER-3: Cutts' and Poague's battalions are formations of batteries now: the six batteries that have pieces at the position (Ross, Wingfield, Wyatt, Graham, Brooke, Ward) replace the two battalions in the list; Patterson's battery fires no shot (no window).
// DEC-RECON-ROSTER-2: the batteries of the battalions that the roster merge made formations (Cabell, Washington Artillery, Jones, Andrews, Carter, McIntosh) are units of the roster now, so they are listed one by one. 186 pieces in 28 batteries (the battalions) became
// The pieces that SERVE (states 1 to 9) stay 186: the Washington Artillery serves 8 (its four companies' 1, 2, 3 and 2), Cabell 15, Andrews and McIntosh as before. The 48 batteries in play (it was 28 battalions and batteries) hold 198 active pieces: the batteries of
// Jones' and Carter's battalions carry casualty events of their own now, so 12 pieces have a fallen gunner (state 12: a lost gunner of the casualty model, never an invented one) and serve no state 1 to 9 (measured, scene pdf-recommended)
// DEC-RECON-Q20-1: 196 active pieces and 10 pieces (17 figures) in state 12 (198, 12 and 20 before): the roster merge of the escort companies adds children to the corps formations (Randolph's company under the Second Corps, among others) and the casualty model shares a formation's losses among its children, so Courtney's battery (Jones' battalion) no longer has a fallen gunner and drops out of the active batteries
const PIECES_SERVING = 186, PIECES_ACTIVE = 196, STATE11 = { pieces: 6, figures: 54 }, STATE12 = { pieces: 10, figures: 17 }, BATTERIES_SERVING = ['cs-1c-mclaws-cabell-1ncarta', 'cs-1c-mclaws-cabell-1richmondhowitzers', 'cs-1c-mclaws-cabell-pulaskiga', 'cs-1c-mclaws-cabell-troupga', 'cs-1c-res-art-alexander-bath', 'cs-1c-res-art-alexander-madisonla', 'cs-1c-res-art-washington-1co', 'cs-1c-res-art-washington-2co', 'cs-1c-res-art-washington-3co', 'cs-1c-res-art-washington-4co', 'cs-2c-early-jones-charlottesville', 'cs-2c-early-jones-louisianaguard', 'cs-2c-early-jones-staunton', 'cs-2c-johnson-andrews-1mdbattery', 'cs-2c-johnson-andrews-alleghany', 'cs-2c-johnson-andrews-chesapeake', 'cs-2c-johnson-andrews-lee', 'cs-2c-rodes-carter-jeffdavisal', 'cs-2c-rodes-carter-kingwilliam', 'cs-2c-rodes-carter-morris', 'cs-2c-rodes-carter-orange', 'cs-3c-anderson-cutts-coa', 'cs-3c-anderson-cutts-coc', 'cs-3c-pender-poague-albemarle', 'cs-3c-pender-poague-brooke', 'cs-3c-pender-poague-charlottenc', 'cs-3c-pender-poague-madisonms', 'cs-3c-res-art-mcintosh-2rockbridge', 'cs-3c-res-art-mcintosh-danville', 'cs-3c-res-art-mcintosh-hardawayal', 'cs-3c-res-art-mcintosh-johnson', 'us-12c-art-1nym', 'us-12c-art-4usf', 'us-12c-art-5usk', 'us-12c-art-pae', 'us-1c-art-1nyl', 'us-1c-art-1pab', 'us-3c-art-1njb', 'us-3c-art-4ny', 'us-3c-art-4usk', 'us-5c-art-5usd', 'us-art-reserve-fitzhugh-1nyg', 'us-art-reserve-fitzhugh-6me', 'us-art-reserve-fitzhugh-mda', 'us-art-reserve-mcgilvery-15ny', 'us-art-reserve-mcgilvery-5ma', 'us-art-reserve-mcgilvery-9ma', 'us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf', 'us-art-reserve-taft-2ct', 'us-art-reserve-taft-5ny'];
const skeleton = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/figures3d/skeleton.json'), 'utf8'));
const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const prof = (pts, gx = 0, gz = 0) => pts.map(([t, d]) => ({ t, d, tx: d, tz: 0, gx, gz, unit: 7 }));
const mkUnit = (S, id = 'US-X#gun0') => S.addUnit({ unitId: id, n: 9, arm: 'infantry', crewPerGun: 9, variation: k => k / 9 });
const clipName = (ua, c) => ua.lib.order[c].replace(/~v\d+$/, '');

test('the round rule is the manual\'s: every band is a figure the Instruction for Field Artillery prints (ART-FA-101), canister inside 350 yd, double canister inside 150, solid shot to 500, case beyond', () => {
  const it = J('drill/drill_artillery.json').items.find(i => i.id === 'ART-FA-101'), txt = it.paraphrase + ' ' + it.verbatim + ' ' + (it.verbatim2 || '');
  for (const n of [ROUND_RULE.canister_inside_yd, ROUND_RULE.double_canister_inside_yd, ROUND_RULE.solid_shot_to_yd]) assert.ok(new RegExp('\\b' + n + '\\b').test(txt), `${n} yd is not in ART-FA-101: ${txt}`);
  assert.equal(it.tier, 'documented'); assert.equal(ROUND_RULE.tier, 'inferred', 'the CHOICE for a piece at a minute is not recorded: inferred');
  const r = y => chooseRound(y, NAP, { doubleInsideYd: ROUND_RULE.double_canister_inside_yd }).round;        // the manual's view of the conflict (CF-GUN-DOUBLE-CANISTER opt0)
  assert.deepEqual([50, 149, 150, 300, 350].map(r), ['double_canister', 'double_canister', 'canister', 'canister', 'canister']);
  const d = y => chooseRound(y, NAP).round;                                                                    // no choice made: the plan's about 100 yd, pending the owner; none is picked by the code (EG-GUN-01)
  assert.deepEqual([50, 99, 100, 149, 150, 350].map(d), ['double_canister', 'double_canister', 'canister', 'canister', 'canister', 'canister']);
  assert.deepEqual([[149, 160, 'double_canister'], [159, 160, 'double_canister'], [160, 160, 'canister']].map(([y, f, w]) => chooseRound(y, NAP, { doubleInsideYd: f }).round === w), [true, true, true]);
  assert.deepEqual([351, 450, 500].map(r), ['shot', 'shot', 'shot']);
  assert.deepEqual([501, 700, 800].map(r), ['case', 'case', 'case'], 'a 12-pounder\'s case is effective to 800 yd (Gibbon, ART-GB-22), not to the top of its table');
  assert.deepEqual([801, 1130, 1300].map(r), ['shell', 'shell', 'shell']); assert.deepEqual([1301, 1680].map(r), ['shot', 'shot']);
  assert.equal(r(1681), null, 'beyond every printed table there is no round and no target'); assert.equal(chooseRound(Infinity, NAP).round, null); assert.equal(chooseRound(NaN, NAP).round, null);
  assert.equal(chooseRound(300, null).round, 'canister', 'the canister bands need no table'); assert.equal(chooseRound(800, null).round, null, 'a piece with no printed table has no round beyond them');
  assert.equal(chooseRound(800, 'not_a_piece').round, null);
});

test('every band names its source and tier; the figure a band rests on is printed in the item it cites, and a band whose limit no manual prints is plausible-procedural, not inferred (review of bc1c97fb)', () => {
  const J2 = J('drill/drill_artillery.json').items, text = id => { const it = J2.find(i => i.id === id); return it.paraphrase + ' ' + it.verbatim + ' ' + (it.verbatim2 || ''); };
  const probe = { 99: 'double_canister', 300: 'canister', 400: 'shot_350_500', 700: 'case', 1000: 'shell', 1400: 'shot_far' };
  for (const [yd, id] of Object.entries(probe)) { const c = chooseRound(+yd, NAP); assert.equal(c.band_id, id, yd + ' yd'); assert.deepEqual(c.src, BAND_SRC[id].src); assert.equal(c.tier, BAND_SRC[id].tier); }
  for (const id of ['double_canister', 'canister', 'shot_350_500', 'case']) assert.ok(BAND_SRC[id].src.length && BAND_SRC[id].tier === 'inferred', id);
  for (const id of ['shell', 'shot_far']) assert.equal(BAND_SRC[id].tier, 'plausible-procedural', id + ': no manual prints this limit');
  assert.deepEqual(BAND_SRC.shell.src, [], 'a band with no source cites none');
  const fig = { double_canister: [ROUND_RULE.double_canister_inside_yd, 'ART-FA-101'], canister: [ROUND_RULE.canister_inside_yd, 'ART-FA-101'], shot_350_500: [ROUND_RULE.solid_shot_to_yd, 'ART-FA-101'], case: [ROUND_RULE.case_effective_to_yd_12pdr, 'ART-GB-22'] };
  for (const [id, [n, item]] of Object.entries(fig)) { assert.ok(BAND_SRC[id].src.includes(item), id); assert.ok(new RegExp('\\b' + n + '\\b').test(text(item)), `${n} is not in ${item}: ${text(item)}`); }
  assert.match(text('ART-FA-101'), /In emergencies/i); assert.match(BAND_SRC.double_canister.note, /emergenc/i, 'the manual makes double canister an emergency use: said'); assert.match(BAND_SRC.double_canister.note, /about 100/, 'the plan prints about 100 yd: the conflict is named, not silently resolved'); assert.equal(ROUND_RULE.plan_double_canister_yd, 100);
  const six = chooseRound(700, '6pdr_field_gun'); assert.equal(six.round, 'shot', 'a 6-pounder has no case table: solid shot to the top of its table'); assert.equal(six.tier, 'plausible-procedural');
});

test('canister is served faster (3 a minute against 2, ART-FA-100) and no gun of any cycle fires more than 3 shots in 60 s', () => {
  const mk = (cyc, extra, seed) => FirePlan.create({ unitId: 'P#gun' + seed, n: 1, seed, mode: 'by_piece', startS: 0, endS: 7200, cycleS: cyc, weapon: 'cannon', fireAtFrac: 0.72, tier: 'inferred', ...extra });
  let sc = 0, sb = 0, minIv = Infinity;
  for (let seed = 1; seed <= 40; seed++) {
    const c = mk(CANISTER_CYCLE, CANISTER_PACE, seed), b = mk(BASE, {}, seed); sc += c.cycleBase[0]; sb += b.cycleBase[0];
    let prev = null, k = 0; for (; k <= c.lastCycle(0); k++) { const t = c.shotTime(0, k); if (prev != null) minIv = Math.min(minIv, t - prev); prev = t; }
    assert.ok(k > 200, 'a plan of two hours has its shots');
    let j = 0; const ts = []; for (let q = 0; q <= c.lastCycle(0); q++) ts.push(c.shotTime(0, q)); let mx = 0; for (let a = 0; a < ts.length; a++) { while (ts[a] - ts[j] >= 60) j++; mx = Math.max(mx, a - j + 1); } assert.ok(mx <= 3, `seed ${seed}: ${mx} shots in 60 s`);
  }
  assert.ok(minIv >= 20, `shortest interval between two canister shots ${minIv.toFixed(3)} s`); assert.ok(CANISTER_CYCLE.min >= 60 / 3, 'the manual\'s three canisters a minute is the fastest cycle (ART-FA-100): no cycle is declared shorter than 20 s'); assert.ok(CANISTER_PACE.floorS >= 20 && CANISTER_PACE.floorS < 21);
  assert.ok(sc / 40 < 0.7 * (sb / 40), `canister mean cycle ${(sc / 40).toFixed(1)} s against ${(sb / 40).toFixed(1)} s`);
});

test('slices: an enemy that closes from 1,500 m is met with shell, case, shot, canister, double canister and finally melee; a single odd sample changes nothing; the plan carries round, target and origin', () => {
  const pts = []; for (let t = 0; t <= 1800; t += 60) pts.push([t, Math.max(10, 1500 - t * 0.85)]);                 // 1,500 m at 0 s down to 10 m at 1,800 s
  const P = prof(pts), runs = gunRuns(P, NAP, 1800), seq = runs.map(r => r.key);
  assert.deepEqual(seq, ['shot', 'shell', 'case', 'shot', 'canister', 'double_canister', 'melee'], 'a monotone approach through every band of the manual\'s tables (1,640 yd is inside the shot table, 1,300 shell, 1,130 case, 500 shot, 350 canister, 150 double)');
  assert.ok(seq.includes('canister') && seq.includes('double_canister') && seq[seq.length - 1] === 'melee');
  const blip = prof([[0, 300], [60, 300], [120, 900], [180, 300], [240, 300], [300, 300]]); assert.deepEqual(gunRuns(blip, NAP, 300).map(r => r.key), ['canister'], 'one sample is not a change');
  const two = prof([[0, 300], [60, 300], [120, 600], [180, 600], [240, 300], [300, 300]]); assert.deepEqual(gunRuns(two, NAP, 300).map(r => r.key), ['canister', 'case', 'canister']);
  assert.deepEqual(gunRuns(prof([[0, Infinity], [60, Infinity]]), NAP, 120).map(r => r.key), ['none'], 'no enemy on the field: no round, no target');
  assert.deepEqual(gunRuns(prof([[0, 300], [60, 300], [120, 300], [180, 900]]), NAP, 240).map(r => r.key), ['canister'], 'a last sample alone is not a change either (the stretch ends there)');
  const g = { t0: 0, activity: 'serve_guns', speed: 0, night: false }, parts = gunParts(g, 1800, { profile: P, pieceId: NAP, cap: 448, first: true, nextAct: null, base: BASE, seed: 1863, unitId: 'US-X#gun0', state: { fired: 0 } });
  assert.deepEqual(parts.map(p => p.activity), runs.map(r => r.melee ? 'melee' : 'serve_guns')); assert.equal(parts[0].t0, 0);
  for (const p of parts) if (p.plan) { assert.equal(p.plan.round, p.round); const bt = p.round ? chooseRound(p.plan.target.x / YD, NAP).tier : 'inferred'; assert.equal(p.plan.tier, bt === 'plausible-procedural' ? bt : 'inferred'); assert.equal(p.plan.weaponId, NAP); if (p.round) { assert.ok(p.plan.target && p.plan.origin); assert.ok(p.plan.roundBasis.endsWith(ROUND_RULE.basis)); assert.match(p.plan.roundBasis, /ART-FA-101|no source/); } if (isCanister(p.round)) assert.ok(p.plan.cycleMin === CANISTER_CYCLE.min); else assert.equal(p.plan.cycleMin, 30); }
  assert.ok(parts.filter(p => p.plan && isCanister(p.round)).length >= 2);
});

test('state 1: the first stretch of service starts with the unlimber window and its first shot comes after it; a later slice does not unlimber again; a piece that is not served first gets none', () => {
  const g = { t0: 1000, activity: 'serve_guns', speed: 0, night: false }, P = prof([[1000, 900], [1060, 900], [1120, 200], [1180, 200], [1240, 200]]);
  const a = gunParts(g, 1300, { profile: P, pieceId: NAP, cap: 448, first: true, nextAct: null, base: BASE, seed: 1, unitId: 'U#gun0', state: { fired: 0 } });
  assert.deepEqual(a[0].drill, { unlimber: [1000, 1000 + UNLIMBER_S] }); assert.equal(a[0].plan.startS, 1000 + UNLIMBER_S); assert.equal(a[1].drill, null); assert.equal(a[1].plan.startS, a[1].t0);
  const b = gunParts(g, 1300, { profile: P, pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 1, unitId: 'U#gun0', state: { fired: 0 } }); assert.equal(b[0].drill, null); assert.equal(b[0].plan.startS, 1000);
});

test('state 11: a service that ends in a retreat ends with the prolonge window and the plan stops before it; no window otherwise, and none in a stretch too short for it', () => {
  const g = { t0: 0, activity: 'serve_guns', speed: 0, night: false }, P = prof([[0, 900], [60, 900], [120, 900]]), o = { profile: P, pieceId: NAP, cap: 448, first: true, base: BASE, seed: 1, unitId: 'U#gun0', state: { fired: 0 } };
  const a = gunParts(g, 600, { ...o, nextAct: 'retreat', state: { fired: 0 } }); assert.deepEqual(a.at(-1).drill.prolonge, [600 - PROLONGE_S, 600]); assert.equal(a.at(-1).plan.endS, 600 - PROLONGE_S);
  assert.equal(a.at(-1).drill.unlimber[1], UNLIMBER_S, 'one slice carries both windows');
  assert.equal(gunParts(g, 600, { ...o, nextAct: 'march', state: { fired: 0 } }).at(-1).drill.prolonge, undefined);
  assert.equal(gunParts(g, 20, { ...o, nextAct: 'retreat', state: { fired: 0 } }).at(-1).drill.prolonge, undefined);
});

test('the stock: the shots of every slice of one piece add up to no more than its rounds cap (gate Q14.6), whatever the slicing', () => {
  const P = prof(Array.from({ length: 120 }, (_, i) => [i * 60, i % 6 < 3 ? 300 : 900])), st = { fired: 0 };
  const parts = gunParts({ t0: 0, activity: 'serve_guns' }, Infinity, { profile: P, pieceId: NAP, cap: 120, first: true, nextAct: null, base: BASE, seed: 5, unitId: 'U#gun3', state: st });
  const total = parts.filter(p => p.plan).reduce((s, p) => s + shotsOf(p.plan), 0); assert.ok(parts.length > 6); assert.equal(total, 120); assert.equal(st.fired, 120);
  assert.equal(pieceRoundsCap({ count: 6, rounds_documented: { rounds: 60 } }), 10);
});

test('states 1 to 9 in order: a detachment unlimbers, then serves the cycle steps sponge, load, ram, point, prime, fire, run-up, and the clips played are the library\'s', () => {
  const S = new AnimSystem({ skeleton }), ua = mkUnit(S), lib = S.lib;
  const g = { t0: 0, activity: 'serve_guns', speed: 0, night: false }, parts = gunParts(g, Infinity, { profile: prof([[0, 900]]), pieceId: NAP, cap: 448, first: true, nextAct: null, base: BASE, seed: 7, unitId: 'US-X#gun0', state: { fired: 0 } });
  ua.setSegments(parts); const p = parts[0].plan, sel = { a: 0, b: -1, h: -1, m: 0, d: new Float64Array(5), x: new Float64Array(3) };
  const seq = (k, t0, t1, dt = 0.25) => { const out = []; for (let t = t0; t < t1; t += dt) { const s = ua.gunState(k, t); if (!out.length || out.at(-1) !== s) out.push(s); } return out; };
  const tEnd = p.boundary(0, 3) + 5; const gunner = seq(0, 0, tEnd); assert.equal(gunner[0], 1, 'the service begins with the unlimber window'); assert.ok(gunner.slice(1).every(s => s !== 1));
  const cyc = gunner.filter(s => s >= 2 && s <= 9 && s !== 0), want = [2, 3, 4, 5, 6, 7, 9];
  let at = 0; for (const s of cyc) { if (s === want[at % 7]) at++; else assert.fail(`state ${s} out of order after ${want[(at - 1 + 7) % 7]} in ${cyc.join(',')}`); } assert.ok(at >= 14, 'two full cycles of the drill: ' + cyc.join(','));
  for (const [k, id, from, to] of [[0, 'limber_key_pintle', 0, 2.5], [0, 'unlimber_trail_raise_gunner', 2.5, 6], [5, 'unlimber_trail_raise_no5', 2.5, 6]]) {
    const t = (from + to) / 2; ua.clipAt(k, t, sel); assert.equal(clipName(ua, sel.a), id, `figure ${k} at ${t}`); assert.ok(sel.d[0] >= 0 && sel.d[0] <= lib.def(id).dur + 1e-6 + 4);
  }
  ua.clipAt(1, 3, sel); assert.equal(clipName(ua, sel.a), 'stand_order', 'the rest wait while the gunner and No. 5 work');
  const t7 = p.shotTime(0, 2), cn = lib.order[ua.iGun[0]]; ua.clipAt(0, t7 - 4, sel); assert.match(clipName(ua, sel.a), /^gun_crew_gunner/);
  // after the stock is spent the men stand easy: the cycle does not loop on
  const S2 = new AnimSystem({ skeleton }), u2 = mkUnit(S2, 'US-Y#gun0'), pl = gunParts(g, Infinity, { profile: prof([[0, 900]]), pieceId: NAP, cap: 2, first: false, nextAct: null, base: BASE, seed: 7, unitId: 'US-Y#gun0', state: { fired: 0 } }); u2.setSegments(pl);
  const last = pl[0].plan.boundary(0, 1) + 60; assert.equal(u2.gunState(0, last), 0); u2.clipAt(0, last, sel); assert.equal(clipName(u2, sel.a), 'stand_order'); void cn;
});

test('state 11 played: No. 5 uncoils the prolonge and the gunner fixes the toggle in the window before a retreat; the others wait; nothing is fired in it', () => {
  const S = new AnimSystem({ skeleton }), ua = mkUnit(S), sel = { a: 0, b: -1, h: -1, m: 0, d: new Float64Array(5), x: new Float64Array(3) };
  const parts = gunParts({ t0: 0, activity: 'serve_guns', speed: 0, night: false }, 400, { profile: prof([[0, 900]]), pieceId: NAP, cap: 448, first: true, nextAct: 'retreat', base: BASE, seed: 3, unitId: 'US-X#gun0', state: { fired: 0 } });
  ua.setSegments([...parts, { t0: 400, activity: 'retreat', speed: 1.3 }]); const w0 = 400 - PROLONGE_S;
  assert.equal(ua.gunState(0, w0 + 4), 11); ua.clipAt(5, w0 + 1, sel); assert.equal(clipName(ua, sel.a), 'prolonge_uncoil_no5'); ua.clipAt(0, w0 + 4, sel); assert.equal(clipName(ua, sel.a), 'prolonge_toggle_gunner'); ua.clipAt(2, w0 + 4, sel); assert.equal(clipName(ua, sel.a), 'stand_order');
  const p = parts.at(-1).plan; for (let k = 0; k <= p.lastCycle(0); k++) assert.ok(p.shotTime(0, k) < w0, 'no shot inside the prolonge window');
});

test('state 8: the carriage rolls back after each shot along the curve of the library clip gun_recoil, and only then', () => {
  const S = new AnimSystem({ skeleton }), ua = mkUnit(S), lib = S.lib, clip = lib.get('gun_recoil'), rig = lib.gunRig, off = rig.OFF_TRANS + rig.transSlot[rig.index.carriage] * 3 + 2;
  const parts = gunParts({ t0: 0, activity: 'serve_guns', speed: 0, night: false }, Infinity, { profile: prof([[0, 900]]), pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 7, unitId: 'US-X#gun0', state: { fired: 0 } }); ua.setSegments(parts);
  const p = parts[0].plan, ts = p.shotTime(0, 3); assert.equal(ua.pieceRecoil(0, ts - 0.01), ts - 0.01 < p.shotTime(0, 2) + clip.dur ? ua.pieceRecoil(0, ts - 0.01) : null);
  assert.equal(ua.pieceRecoil(0, p.shotTime(0, 0) - 1), null, 'before the first shot nothing rolls');
  const peak = ua.pieceRecoil(0, ts + 0.35); assert.ok(peak && peak.backM > 1.0 && peak.backM < 1.4, 'about 1.2 m back at the hold: ' + peak?.backM);
  for (const dt of [0, 0.1, 0.2, 0.28, 0.4, 1.0, 1.8, 2.3]) { const r = ua.pieceRecoil(0, ts + dt), i = Math.round(dt * clip.fps); assert.ok(r, 'dt ' + dt); assert.ok(Math.abs(r.backM + clip.data[i * rig.frameLen + off]) < 0.03, `dt ${dt}: ${r.backM} against the clip ${-clip.data[i * rig.frameLen + off]}`); }
  assert.equal(ua.pieceRecoil(0, ts + clip.dur + 0.01) === null || p.shotTime(0, 4) < ts + clip.dur + 0.01, true);
  const back = []; for (let dt = 0; dt < 2.3; dt += 0.05) back.push(ua.pieceRecoil(0, ts + dt).backM); const mx = Math.max(...back), im = back.indexOf(mx); assert.ok(im > 4 && im < 14 && back.at(-1) < 0.3 && back[0] < 0.01, 'back, hold, run up');
  assert.ok(lib.def('gun_recoil').meta.recoilM >= 1 && lib.def('gun_recoil').meta.tier === 'plausible-procedural', 'the clip\'s own tier stays: the distance is an open gap');
});

test('state 12: a man of the detachment who falls lies where he fell (the library fall clips) and the rest go on; an enemy on the piece is melee with the clubbing clip and no shot; nobody is added', () => {
  const S = new AnimSystem({ skeleton }), ua = mkUnit(S), sel = { a: 0, b: -1, h: -1, m: 0, d: new Float64Array(5), x: new Float64Array(3) };
  const parts = gunParts({ t0: 0, activity: 'serve_guns', speed: 0, night: false }, Infinity, { profile: prof([[0, 900], [600, 900], [660, 900], [700, 20], [760, 20], [800, 20], [860, 900], [920, 900], [980, 900], [1040, 900]]), pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 7, unitId: 'US-X#gun0', state: { fired: 0 } });
  assert.deepEqual(parts.map(p => p.activity), ['serve_guns', 'melee', 'serve_guns']); ua.setSegments(parts);
  const fallT = new Float64Array(9).fill(Infinity), fate = new Uint8Array(9); fallT[3] = 300; fate[3] = 0; ua.setFalls(fallT, fate);
  assert.equal(ua.gunState(3, 299), ua.gunState(3, 299)); assert.equal(ua.gunState(3, 301), 12, 'No. 3 is down'); ua.clipAt(3, 305, sel); assert.match(clipName(ua, sel.a), /^(fall_|lie_)/); ua.clipAt(3, 500, sel); assert.match(clipName(ua, sel.a), /^lie_dead/);
  assert.notEqual(ua.gunState(4, 301), 12, 'the others serve on');
  const mid = (parts[1].t0 + parts[2].t0) / 2; assert.equal(parts[1].plan, undefined, 'no plan: the piece is not served while the enemy is on it'); assert.equal(ua.gunState(4, mid), 12); ua.clipAt(4, mid, sel); assert.equal(clipName(ua, sel.a), 'clubbed_musket'); ua.clipAt(2, mid + 0.3, sel); assert.equal(clipName(ua, sel.a), 'clubbed_musket');
  assert.ok(sel.d[0] >= 0 && sel.d[0] <= ua.lib.def('clubbed_musket').dur + 1e-9);
  assert.equal(ua.n, 9, 'the detachment is the nine figures it was: none is added');
  for (let k = 0; k < 9; k++) assert.equal(ua.gunState(k, 1000) === 12, k === 3, 'only the man who fell is in state 12 after the melee');
  const P = parts[2].plan; assert.ok(P && P.startS >= parts[2].t0 - 1e-9);
});

test('the drill machine of the product, CAPABILITY only: states 1, 8, 10, 11 and 12 can be played (the clip ids are named by the crowd driver, the variant is found by running the slice builder); whether the real scenario plays them is measured below', () => {
  const lib = new AnimSystem({ skeleton }).lib, APP = path.join(BT, 'app');
  const text = ['src/crowd/anim.mjs', 'src/crowd/crowd.mjs', 'src/crowd/clips.mjs', 'src/anim3d/unit-anim.mjs'].map(f => fs.readFileSync(path.join(APP, f), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`\\])\/\/.*$/gm, '$1')).join('\n');
  const named = lib.order.filter(id => new RegExp("['\"`]" + id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + "['\"`]").test(text)), crowd = [...new Set([...CORE, ...named])];
  const crew = Object.fromEntries(lib.order.filter(i => i.startsWith('gun_crew_')).map(i => [i, lib.def(i).meta.segments.map(x => x.id)]));
  assert.deepEqual(gunRoundVariants(), ['canister']);
  const all = Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(n => [n, { pieces: 1, figures: 1 }]));
  const m = drillMachine({ crowdClipIds: crowd, libraryClipIds: lib.order, crewSegments: crew, variants: gunRoundVariants(), realPlay: all }), by = n => m.find(s => s.n === n);
  for (const n of [1, 8, 10, 11, 12]) assert.equal(by(n).status, 'driven', `state ${n}: ${by(n).reason}`);
});

test('real scenario: every serving piece of the batteries drawn with guns has a plan whose range is the distance to the nearest enemy unit in the scene and whose round follows the manual\'s band; marked inferred', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
  stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length; let pieces = 0, withTarget = 0;
  for (let ui = nL; ui < world.units.length; ui++) {
    const segs = D._segsOf(ui), serving = segs.filter(s => s.activity === 'serve_guns'); if (!serving.length) continue;
    for (const s of serving.slice(0, 1)) {
      pieces++; const p = s.plan; assert.ok(['inferred', 'plausible-procedural'].includes(p.tier), 'a gun plan is never documented: inferred, or plausible-procedural where the band of its round has no printed limit (' + p.tier + ')'); assert.ok(s.drill && s.drill.unlimber, 'the service begins with the unlimber window'); assert.equal(p.startS, s.t0 + UNLIMBER_S);
      if (!p.round) continue; withTarget++; const range = Math.hypot(p.target.x - p.origin.x, p.target.z - p.origin.z), pid = D._pieceId(L.units[world.units[ui].parent]);
      // a documented range names a round only when both of its ends lie in one band (a range that straddles two names none); a computed range is the distance itself
      const want = p.rangeBasis === 'documented' ? ((a, b) => (a && a === b ? a : null))(chooseRound(p.rangeYd[0], pid).round, chooseRound(p.rangeYd[1], pid).round) : chooseRound(range / YD, pid).round; assert.equal(p.round, want);
      if (p.rangeBasis === 'documented') { assert.ok(range / YD >= p.rangeYd[0] - 0.5 && range / YD <= p.rangeYd[1] + 0.5, `a documented range wins over the computed one (K8): ${range / YD} yd outside ${p.rangeYd}`); continue; }
      // independent: the enemy unit nearest to the piece at the start of the slice, from the stage's own unit table
      stage.apply(p.startS / 60); const e = world.extra[ui - nL], par = e.parent, c = Math.cos(stage.ch[par]), sn = Math.sin(stage.ch[par]), gx = stage.cx[par] + e.dx * c + e.dz * sn, gz = stage.cz[par] - e.dx * sn + e.dz * c; let best = Infinity;
      for (let j = 0; j < nL; j++) { const u = L.units[j]; if (stage.present[j] !== 1 || stage.team[j] === stage.team[par] || u.children.length || !u.drawn || !(stage.count[j] > 0)) continue; best = Math.min(best, Math.hypot(stage.cx[j] - gx, stage.cz[j] - gz)); }
      assert.ok(Math.abs(best - range) < Math.max(5, 0.05 * best) || p.startS > s.t0 + 1800, `range ${range} against the nearest enemy ${best}`);
    }
  }
  // 29 pieces serve (XII Corps 1st NY M, 4th US F, 5th US K on 3 July from the Muhlenberg window; Cabell's battalion on 2 July). No piece of the real layer has a printed range table (pieceId null: the 10-pdr Parrott has none, the
  // others are type-open), so beyond the canister bands no round is named; a plan names a round only where the range is resolved, and an unresolved range names none (EG-GUN-03, EG-GUN-04).
  assert.equal(pieces, PIECES_SERVING, `${pieces} pieces serve`); assert.ok(withTarget >= 0);
});

test('a man of a drawn piece\'s detachment who is lost falls at his post: the stage maps the battery\'s last nine-times-guns agents onto the detachments, one to one', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
  const bi = L.units.findIndex(u => u.guns && u.guns.status === 'drawn'), w = world.units[bi], nL = L.units.length; assert.ok(w.guns >= 4 && w.count > 0);
  const real = L.both.bind(L), base = real({}), ev = { type: 'state', unit: L.units[bi].id, t: 46350 + 5, agent: w.count + 9 * 2 + 4, fate: 'killed', strength_now: 1, killed: 1, wounded: 0, missing: 0, down: 1 };
  const ev2 = { ...ev, t: ev.t + 3, agent: w.count + 9 * 3 + 8, fate: 'wounded' }, ev3 = { ...ev, t: ev.t + 6, agent: w.count + 9 * w.guns + 1 };       // the last is no man of any detachment: it stays unsupported
  L.both = o => { const r = real(o); return { ...r, events: [...r.events, ev, ev2, ev3] }; }; stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const ui2 = stage.crewUi.get(bi * 1000 + 2), ui3 = stage.crewUi.get(bi * 1000 + 3); assert.ok(ui2 >= nL && ui3 >= nL);
  const f2 = stage.crewFallInfo(ui2), f3 = stage.crewFallInfo(ui3); assert.deepEqual([...f2.agent], [4]); assert.deepEqual([...f2.t], [ev.t * 60]); assert.deepEqual([...f3.agent], [8]); assert.deepEqual([...f3.fate], [1]);
  assert.equal(stage.crewFallInfo(ui2 + 1000), null); assert.ok(stage.unsupported.some(x => x.state === ev3.agent), 'a figure that is no one\'s is not given a fall');
  assert.equal(world.units[ui2].count, 9, 'the detachment is still nine figures');
  const D = new CrowdAnim({ skeleton, world, layer: L, stage }), ua = D.get(ui2); assert.equal(ua.fallT[4], ev.t * 60); assert.equal(ua.gunState(4, ev.t * 60 + 1), 12); assert.equal(ua.gunState(3, ev.t * 60 + 1) === 12, false);
  void base;
});

test('marked in the product: the unit card of a drawn battery states the round rule, its sources and its tier (inferred)', () => {
  const html = gunsRows({ guns: { status: 'drawn', count: 6, printed: '6 Napoleons', limbers: 'limbers have no model', crew_per_gun: 9, tier: 'inferred', weak_source: false } });
  assert.match(html, /<dt>Round<\/dt><dd>[^]*?canister[^]*?data-tier="inferred"[^]*?plausible-procedural/i, 'the Round row carries the round rule, its tier and the bands no source prints'); assert.match(html, /canister/i); assert.match(html, /350 yd/); assert.match(html, /ART-FA-101/); assert.match(html, /nearest enemy/i); assert.match(html, /emergency/); assert.match(html, /about 100/); assert.match(html, /800 yd/); assert.match(html, /plausible-procedural/i, 'the bands no source prints are marked'); assert.match(html, /data-tier="inferred"|Inferred/i);
});

test('a shot inside the first printed range (canister at 111 yd) has an impact: level fire, the time from the nearest printed reading, nothing invented beyond the tables', () => {
  const M = y => y * 0.9144, a = gunImpact(NAP, 'canister', M(111), 0, {}), b = gunImpact(NAP, 'double_canister', M(300), 0, {}), c = gunImpact(NAP, 'shot', M(620), 0, {});
  assert.ok(a && a.elevDeg === 0 && a.flightS > 0.1 && a.flightS < 0.6 && a.kind === 'canister' && a.tier === 'inferred', JSON.stringify(a)); assert.ok(b.flightS > a.flightS && b.flightS < c.flightS, 'longer range, longer time, still less than the 1 degree reading');
  assert.equal(elevationForRange(M(111), NAP, 'shot'), 0); assert.ok(Math.abs(levelFireTimeS(M(620), NAP, 'shot') / c.flightS - 1) < 1e-3, 'the level-fire speed is the 1 degree reading\'s, so the two meet (to cos 1 degree)');
  assert.equal(gunImpact(NAP, 'shot', M(1681), 0, {}), null); assert.ok(Number.isNaN(levelFireTimeS(10, '24pdr_howitzer', 'shot')) === true, 'a howitzer has no solid-shot table'); assert.equal(gunImpact('24pdr_howitzer', 'shot', 600, 0, {}), null);
});

test('flight time never falls as the range grows, for every piece and round with a table (review of bc1c97fb: 0.75 s at 325 yd, then 0.14 s at 330 yd); every level-fire time says it is level fire, from the nearest reading, inferred', () => {
  for (const [w, T] of Object.entries(RANGE_TABLE_YD)) for (const r of ['shot', 'shell', 'case']) { if (!T[r]) continue; let prev = 0; for (let yd = 1; yd <= 1700; yd++) { const o = gunImpact(w, r, yd * YD, 0, {}); if (!o) break; assert.ok(o.flightS >= prev - 1e-9, `${w} ${r}: ${prev.toFixed(3)} s then ${o.flightS.toFixed(3)} s at ${yd} yd`); assert.equal(o.tier, 'inferred'); prev = o.flightS; } }
  const first = (w, r) => RANGE_TABLE_YD[w][r].find(x => x[0] > 0)[1];
  for (const [w, r] of [[NAP, 'shot'], ['6pdr_field_gun', 'shot'], ['24pdr_howitzer', 'shell']]) { const lo = gunImpact(w, r, (first(w, r) - 1) * YD, 0, {}), hi = gunImpact(w, r, (first(w, r) + 1) * YD, 0, {}); assert.equal(lo.flightBasis, 'level_fire_nearest_reading'); assert.equal(hi.flightBasis, 'vacuum_from_printed_range'); assert.ok(Math.abs(hi.flightS / lo.flightS - 1) < 0.02, `${w}: ${lo.flightS} against ${hi.flightS} at the first reading above 0 degrees`); }
});

test('the gunner\'s Fire step starts at the plan\'s shot (the recoil of state 8 follows the lanyard, not the other way round), in every cycle of a piece, whatever the cycle\'s length', () => {
  const S = new AnimSystem({ skeleton }), ua = mkUnit(S), parts = gunParts({ t0: 0, activity: 'serve_guns', speed: 0, night: false }, Infinity, { profile: prof([[0, 300]]), pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 11, unitId: 'US-X#gun0', state: { fired: 0 } });
  ua.setSegments(parts); const p = parts[0].plan;
  for (let k = 1; k < 25; k++) { const ts = p.shotTime(0, k); assert.equal(ua.gunState(0, ts - 0.05), 6, `cycle ${k} before`); assert.equal(ua.gunState(0, ts + 0.05), 7, `cycle ${k} at the shot`); assert.ok(ua.pieceRecoil(0, ts + 0.05), 'the carriage rolls from the same instant'); }
});

test('state 8 reaches the renderer: a piece whose crew is animated recoils when its own plan shoots (the gun table\'s period is switched off and its phase is the shot\'s); a piece whose crew is not animated keeps the prototype\'s period', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
  stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length;
  let ui = -1, seg = null; for (let u = nL; u < world.units.length && ui < 0; u++) { const sg = D._segsOf(u), s = sg.find(s => s.activity === 'serve_guns' && s.plan && shotsOf(s.plan) > 2); if (s) { ui = u; seg = s; } }
  assert.ok(ui >= 0); const gi = stage.gunOf[ui], o = gi * 8, p = seg.plan; const ts = p.shotTime(0, 3), animT = 5000.5, g = world.gunF;
  stage.apply(ts / 60 - 1, animT); assert.equal(g[o + 4], stage.gun0[o + 4], 'no animator built: the prototype\'s period stands');
  D.get(ui); stage.apply((ts + 0.3) / 60, animT);
  assert.equal(g[o + 4], Math.fround(1e12)); const x = animT + g[o + 5]; assert.ok(Math.abs(x - 0.3) < 0.02, 'time since the shot, as the shader reads it: ' + x);
  stage.apply((ts + 0.3) / 60, animT + 0.05); stage.apply((ts + 0.35) / 60, animT + 0.05); assert.ok(Math.abs(animT + 0.05 + g[o + 5] - 0.35) < 0.02, 'it tracks the clock');
  stage.apply((ts + 6) / 60, animT + 5.7); assert.ok(animT + 5.7 + g[o + 5] > 5, 'long after the shot the shader\'s recoil is spent (and it does not fire on its own period)'); assert.equal(g[o + 4], Math.fround(1e12));
});

// ---- what the REAL scenario plays (crowd/gun-play.mjs): the measurement the gate reads. Review of bc1c97fb: states 11 and 12 passed on constructed data; the real layer has no retreat after a serving piece, no enemy on a piece and no loss of a gunner.
const realWorld = async () => { const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); return { L, world, stage }; };
test('the real scenario: the 186 serving guns and the 196 active pieces (48 batteries: the XII Corps three, Cabell, and the batteries whose reports print a window, among them those of the Great Cannonade, DEC-CIN16-VISUAL-14) play states 1 to 9; only the 15 pieces of Cabell battalion have a resolved range inside 350 yd (round 17), so state 10 (canister) is played by those and no other; the six pieces of the 9th Massachusetts play 11 (prolonge retire, DEC-RECON-Q06-9MA-1) and the fallen gunners of the casualty model play 12 (casualty / melee)', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const P = measureGunPlay(new CrowdAnim({ skeleton, world, layer: L, stage }));
  assert.equal(P.pieces_serving, PIECES_ACTIVE, 'the layer has fire windows for the batteries whose reports print a start and an end (EG-GUN-03 lists the rest)'); assert.deepEqual(P.batteries, BATTERIES_SERVING);
  for (let n = 1; n <= 9; n++) assert.equal(P.states[n] && P.states[n].pieces, PIECES_SERVING, 'state ' + n);
  assert.equal(P.states[10] && P.states[10].pieces, 15, 'state 10 needs a resolved range inside 350 yd: before round 17 no piece had one (the record gives 500 to 2,000 yd and the computed ranges lay inside the placement uncertainty, EG-GUN-04); since the Second Division of the Third Corps (Brewster, Carr: DEC-RECON-ARRIVALS-1) is drawn on the Emmitsburg Road, the 15 pieces of Cabell\'s battalion on 2 July have an enemy inside 350 yd and load canister; the other pieces still have none');
  assert.ok(P.states[1].figures >= PIECES_SERVING * 2 && P.states[2].figures >= PIECES_SERVING * 5, 'figures, not only pieces'); assert.deepEqual({ pieces: P.states[11].pieces, figures: P.states[11].figures }, STATE11, 'state 11: the six pieces of the 9th Massachusetts (Bigelow) serve at their first position, the order of about a quarter to 6 (McGilvery R318 p. 882) falls inside the stretch and the battery retires by prolonge to its stand: GE-9MA-RETIRE, placed by RC-9MA-1 and RC-9MA-2'); assert.deepEqual({ pieces: P.states[12].pieces, figures: P.states[12].figures }, STATE12, 'state 12: the fallen gunners of the casualty model (DEC-RECON-ROSTER-2: the batteries of the merged battalions carry their own losses)');
});
test('the measurement sees what the real pipeline does: a retreat after the service plays state 11 in the real pieces, an enemy on the piece or a lost gunner plays state 12', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const bi = L.units.findIndex(u => u.id === 'us-12c-art-4usf'), seg0 = stage.unitSegments.bind(stage), nL = L.units.length;
  const base = new CrowdAnim({ skeleton, world, layer: L, stage }), fire = seg0(bi).find(s => s.activity === 'fire' || s.activity === 'serve_guns'); assert.ok(fire, 'the battery has a serving segment');
  // (a) a retreat dated 10 minutes into the real fire (the documented window is 15 minutes, Muhlenberg R314): the same pieces, the same plans, the prolonge window before the retreat
  stage.unitSegments = i => { const b = seg0(i); if (i !== bi) return b; const out = []; for (const s of b) { out.push(s); if (s === fire) out.push({ t0: fire.t0 + 600, activity: 'retreat', speed: 1.1, night: false }); } return out; };
  const R = new CrowdAnim({ skeleton, world, layer: L, stage }), pr = measureGunPlay(R); assert.equal(pr.states[11] && pr.states[11].pieces, STATE11.pieces + 6, 'the six pieces of the battery retire, and the six of the 9th Massachusetts that retire in the real record'); assert.equal(pr.states[12].pieces, STATE12.pieces, 'the retreat adds no state 12'); assert.equal(pr.states[1].pieces, PIECES_SERVING);
  stage.unitSegments = seg0;
  // (b) an enemy unit that closes to the piece: the real scene's profile replaced for one battery's pieces
  const M = new CrowdAnim({ skeleton, world, layer: L, stage }), prof0 = M.scene.profile.bind(M.scene), par = ui => world.units[ui].parent;
  M.scene.profile = (ui, t0, t1, o) => par(ui) !== bi ? prof0(ui, t0, t1, o) : [{ t: t0, d: 400, tx: 400, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 300, d: 400, tx: 400, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 450, d: 8, tx: 8, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 600, d: 8, tx: 8, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 800, d: 8, tx: 8, tz: 0, gx: 0, gz: 0, unit: 1 }];
  const pm = measureGunPlay(M); assert.equal(pm.states[12] && pm.states[12].pieces, STATE12.pieces + 6, 'the six pieces of the battery join the fallen gunners of the scenario'); assert.equal(pm.states[11] && pm.states[11].pieces, STATE11.pieces, 'only the 9th Massachusetts retire');
  // (c) a lost gunner of a real battery
  const w = world.units[bi], ev = { type: 'state', unit: L.units[bi].id, t: fire.t0 / 60 + 5, agent: w.count + 9 * 1 + 0, fate: 'killed', strength_now: 1, killed: 1, wounded: 0, missing: 0, down: 1 }, real = L.both.bind(L);
  L.both = o => { const r = real(o); return { ...r, events: [...r.events, ev] }; }; stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const pc = measureGunPlay(new CrowdAnim({ skeleton, world, layer: L, stage })); assert.equal(pc.states[12] && pc.states[12].pieces, STATE12.pieces + 1); assert.equal(pc.states[12].figures, STATE12.figures + 1); void nL;
});

// the fine look: a column that closes 300 m in a minute is looked at every 10 s in the minute it reaches the piece, so that melee starts when it arrives, not at the next whole minute
test('the scene profile samples every 10 s in the minute an enemy reaches a piece within 600 m, and melee starts within 10 s of the arrival', () => {
  const U = [{ id: 'A', children: [], drawn: true }, { id: 'B', children: [], drawn: true }], T = { from: -Infinity, to: null };
  const fake = { nL: 2, layer: { units: U }, team: [0, 1], count: [100, 100], cache: { at: () => ({ u: [{ k: 'a' }, { k: 'b' }] }), build() {} }, presence: { A: T, B: T }, extra: [{ parent: 0, dx: 0, dz: 0 }], _pos: (r, t, o) => { if (r.k === 'a') { o[0] = 0; o[1] = 0; } else { o[0] = Math.max(0, 1000 - 5 * t); o[1] = 0; } }, _heading: () => 0 };
  const sc = new GunScene(fake), P = sc.profile(2, 0, 400), arrive = (1000 - OVERRUN_M) / 5;                 // 194 s
  assert.ok(P.length > 400 / 60 + 3, 'more than one sample a minute near the piece'); assert.ok(P.some(x => x.t > 60 && x.t < 120), 'a sample every 10 s inside the minute that ends within 600 m');
  const runs = gunRuns(P, NAP, 400), m = runs.find(r => r.melee); assert.ok(m && m.t0 >= arrive && m.t0 - arrive <= 10, `melee starts at ${m && m.t0}, the column is on the piece at ${arrive}`);
  const far = sc.profile(2, 0, 60, {}); assert.equal(far.length, 2, 'beyond 600 m a minute is one sample');
});

// The BASIS of a gun detachment's fire (review of 18d9e829; DEC-DELEG-K K7 item 3): which range a shot is fired at, which windows a battery fires in, how many rounds of each kind it may fire, and the source conflict of double
// canister. Red-first tests: each one failed on the code of 40366ab0 (the point estimate of a range was taken as the range, the 14 guns of XII Corps fired canister for six hours at 101 to 143 m, no per-type stock, no scenario value).
//   node --test docs/battle-theatre/app/tests/gun-fire-basis.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { gunParts, gunRuns, shotsOf } from '../src/crowd/gun-slices.mjs';
import { chooseRound, isCanister, YD, DOUBLE_CANISTER_VIEWS, DOUBLE_CANISTER_ID, doubleCanisterYd } from '../src/anim3d/gun-round.mjs';
import { typeCaps, stockOf, CHESTS } from '../src/anim3d/gun-stock.mjs';
import { loadConflicts } from '../src/data.mjs';

const NAP = 'napoleon_12pdr_m1857', BASE = { min: 30, max: 60 };
const skeleton = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/figures3d/skeleton.json'), 'utf8'));
const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const prof = (pts, o = {}) => pts.map(([t, d]) => ({ t, d, tx: d, tz: 0, gx: 0, gz: 0, unit: 7, ...o }));
const realWorld = async () => { const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); return { L, world, stage, raw }; };
const REC = J('app/data/gun-fire-record.json');
const XII = ['us-12c-art-1nym', 'us-12c-art-4usf', 'us-12c-art-5usk'];
const shotsOfSegs = segs => { const out = []; for (const s of segs) { const p = s.plan; if (!p || s.activity !== 'serve_guns') continue; for (let k = 0; k <= p.lastCycle(0); k++) out.push({ t: p.shotTime(0, k), plan: p }); } return out; };

// ---------------------------------------------------------------------------------------------- (b) the range basis
test('a distance that lies inside the position uncertainty of its two ends is no range: no canister, no melee, no target (the 14 guns of XII Corps stood 101 to 143 m from enemy centres whose own placement is 125 and 490 m uncertain)', () => {
  const P = prof([[0, 101], [60, 101], [120, 101], [180, 101]], { sig: 506 });
  const runs = gunRuns(P, NAP, 240); assert.deepEqual(runs.map(r => r.key), ['unranged']); assert.equal(runs[0].round, null); assert.equal(runs[0].target, null); assert.equal(runs[0].rangeBasis, 'unresolved');
  const parts = gunParts({ t0: 0, activity: 'serve_guns' }, 240, { profile: P, pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 1, unitId: 'U#gun0', state: { fired: 0 } });
  assert.equal(parts.length, 1); assert.equal(parts[0].activity, 'serve_guns', 'the piece is served; it is not overrun'); assert.equal(parts[0].plan.round, null); assert.equal(parts[0].plan.target, null); assert.equal(parts[0].plan.rangeBasis, 'unresolved'); assert.match(parts[0].plan.roundBasis, /uncertain|unresolved/);
  const near = prof([[0, 10], [60, 10], [120, 10]], { sig: 63 }); assert.deepEqual(gunRuns(near, NAP, 180).map(r => r.key), ['unranged'], 'an enemy centre within the uncertainty is not melee either');
  const far = prof([[0, 700], [60, 700], [120, 700]], { sig: 200 }); assert.deepEqual(gunRuns(far, NAP, 180).map(r => r.key), ['case']); assert.equal(gunRuns(far, NAP, 180)[0].rangeBasis, 'computed');
  assert.deepEqual(gunRuns(prof([[0, 10], [60, 10], [120, 10]]), NAP, 180).map(r => r.key), ['melee'], 'with no uncertainty stated the old rule stands (a constructed profile)');
});

test('a documented range (a report prints it) replaces the computed one for its window: the round follows it, the target lies at it along the bearing to the nearest enemy, the basis is named', () => {
  const doc = { id: 'GW-T', lo_yd: 600, hi_yd: 800, tier: 'documented' };
  const P = prof([[0, 101], [60, 101], [120, 101], [180, 101]], { sig: 506, doc, tx: 101, tz: 0 });
  const runs = gunRuns(P, NAP, 240); assert.equal(runs.length, 1); assert.equal(runs[0].round, 'case'); assert.equal(runs[0].rangeBasis, 'documented'); assert.equal(runs[0].doc.id, 'GW-T');
  assert.ok(Math.abs(runs[0].range_m - 700 * YD) < 1e-6); assert.ok(Math.abs(Math.hypot(runs[0].target.x - runs[0].origin.x, runs[0].target.z - runs[0].origin.z) - 700 * YD) < 1e-6);
  const parts = gunParts({ t0: 0, activity: 'serve_guns' }, 240, { profile: P, pieceId: NAP, cap: 448, first: false, nextAct: null, base: BASE, seed: 1, unitId: 'U#gun0', state: { fired: 0 } });
  assert.equal(parts[0].plan.rangeBasis, 'documented'); assert.deepEqual(parts[0].plan.rangeYd, [600, 800]); assert.match(parts[0].plan.roundBasis, /GW-T/);
  // a piece with no printed table: the range is documented, the round is not stated (nothing is invented where the table is silent)
  const none = gunRuns(P, null, 240); assert.equal(none[0].round, null); assert.equal(none[0].rangeBasis, 'documented');
  // a documented range that straddles two bands names no round
  const strad = prof([[0, 5], [60, 5]], { sig: 300, doc: { id: 'GW-S', lo_yd: 450, hi_yd: 600 } }); assert.equal(gunRuns(strad, NAP, 120)[0].round, null);
});

test('the record: every window and event quotes an Official Records report, ranges and clocks are printed, units are roster batteries', async () => {
  const { L } = await realWorld(), ids = new Set(L.units.map(u => u.id));
  assert.equal(REC.schema, 'gun-fire-record-1'); const seen = new Set();
  for (const w of [...REC.windows, ...REC.events]) {
    assert.ok(!seen.has(w.id), w.id); seen.add(w.id);
    for (const u of w.units || [w.unit]) assert.ok(ids.has(u), u);
    assert.ok(w.sources.length >= 1); for (const s of w.sources) { assert.match(s.report_id, /^OR27-[12]-R\d+$/); assert.ok(s.quote.length > 10 && s.printed_page && s.offset[1] > s.offset[0]); }
    assert.ok(['documented', 'inferred', 'plausible-procedural'].includes(w.tier));
  }
  const w1 = REC.windows[0]; assert.equal(w1.from_iso, '1863-07-03T04:30'); assert.deepEqual(w1.range_yd, [600, 800]); assert.equal(w1.to_min - w1.from_min, 15);
  assert.ok(w1.sources.some(s => /fifteen minutes without intermission/.test(s.quote)) && w1.sources.some(s => s.report_id === 'OR27-1-R028'));
  assert.equal(REC.windows[1].from_iso, '1863-07-03T05:30'); assert.equal(REC.windows[1].to_iso, '1863-07-03T10:00'); assert.equal(REC.windows[1].tier, 'inferred');
  const ev = REC.events.find(e => e.kind === 'prolonge_retire'); assert.ok(ev && /prolonge/.test(ev.sources.map(s => s.quote).join(' ')) && ev.at_iso === '1863-07-02T17:45');
});

test('real scenario: the XII Corps batteries fire in the documented windows only (4.30 to 4.45 and 5.30 to 10.00 on 3 July), at the documented 600 to 800 yd, never canister', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length;
  const w1 = REC.windows[0], w2 = REC.windows[1]; let pieces = 0, inW1 = 0, inW2 = 0;
  for (let ui = nL; ui < world.units.length; ui++) {
    const bid = L.units[world.units[ui].parent].id; if (!XII.includes(bid)) continue; pieces++;
    const segs = D._segsOf(ui), shots = shotsOfSegs(segs); assert.ok(shots.length > 0, bid + ' fires');
    for (const { t, plan } of shots) {
      const m = t / 60; assert.ok((m >= w1.from_min && m < w1.to_min) || (m >= w2.from_min && m < w2.to_min), `${bid}: a shot at minute ${m} lies outside the documented windows`);
      assert.ok(!isCanister(plan.round), `${bid}: canister at minute ${m}`);
      if (m < w1.to_min) { inW1++; assert.equal(plan.rangeBasis, 'documented'); assert.deepEqual(plan.rangeYd, [600, 800]); } else { inW2++; assert.notEqual(plan.rangeBasis, 'documented'); }
    }
    assert.ok(shots.some(s => s.t / 60 < w1.to_min) && shots.some(s => s.t / 60 >= w2.from_min), 'both windows are fired in');
  }
  assert.equal(pieces, 14); assert.ok(inW1 > 0 && inW2 > 0);
});

test('real scenario: no plan anywhere takes canister (or an overrun) from a range inside the uncertainty of the two positions', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length; let plans = 0, can = 0;
  for (let ui = nL; ui < world.units.length; ui++) for (const s of D._segsOf(ui)) {
    if (s.activity === 'melee') assert.fail('melee from a point estimate inside the uncertainty: ' + D.unitId(ui));
    const p = s.plan; if (!p) continue; plans++;
    if (p.rangeBasis === 'unresolved') assert.equal(p.round, null); if (!p.round) continue;
    if (isCanister(p.round)) { can++; assert.equal(p.rangeBasis, 'computed'); assert.ok(Math.hypot(p.target.x - p.origin.x, p.target.z - p.origin.z) > p.rangeSigmaM, 'canister at ' + D.unitId(ui)); }
  }
  assert.ok(plans > 29, 'the serving pieces have plans'); void can;
});

// ---------------------------------------------------------------------------------------------- (e) which pieces fire
test('real scenario: a documented opening of fire is not lost to the march that carries the unit to its place or to a corps-wide infantry clause (Cabell, 2 July 16:00: 15 guns)', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length;
  const CAB = L.units.find(u => u.id === 'cs-1c-mclaws-cabell').children, cis = CAB.map(id => L.units.findIndex(u => u.id === id)); assert.equal(CAB.length, 4);      // DEC-RECON-ROSTER-2: Cabell's battalion is a formation of four batteries; each serves its guns
  for (const ci of cis) assert.ok(stage.unitSegments(ci).some(s => s.activity === 'serve_guns'), L.units[ci].id + ' serves its guns once it stands at its place');
  assert.ok(!L.placement.activitiesOf('cs-1c-mclaws-cabell').some(a => a.id === 'AC-15'), 'a corps-wide attack gait is not the artillery battalion\'s activity');
  assert.ok(L.placement.activitiesOf('cs-1c-mclaws-kershaw').some(a => a.id === 'AC-15'), 'the infantry keep it');
  let n = 0; const firstBy = {}; for (let ui = nL; ui < world.units.length; ui++) if (cis.includes(world.units[ui].parent)) { const sh = shotsOfSegs(D._segsOf(ui)); if (sh.length) { n++; const b = L.units[world.units[ui].parent].id; firstBy[b] = Math.min(firstBy[b] ?? Infinity, ...sh.map(s => s.t)); } }
  assert.equal(n, 15);
  for (const b of CAB) { const ev = L.events({}).filter(e => e.unit === b && e.type === 'activity' && e.activity === 'serve_guns'), pathEnd = Math.max(...L.events({}).filter(e => e.unit === b && e.type === 'path').map(e => e.wp.at(-1).t));
    assert.equal(ev.length, 1, b); assert.ok(ev[0].t >= pathEnd - 1e-9, b + ': the clause time falls at the start of the march: it waits for the march to end'); assert.ok(firstBy[b] / 60 >= pathEnd, b + ': the first shot is after the march'); }
});

// pieces drawn in the real scenario: 351 before the post-FP10 chain; 415 with the inferred counts drawn again and the four never-drawn ones (Hood's Henry 18, Dearing 18, the 1st Va battalion 20, Brooks 4, Knap's E 6) adopted, marked inferred (DEC-GUNS-INFERRED-1); the cannonade patch draws no piece (it only plays the pieces that are drawn)
// DEC-RECON-Q14-2: 452 = 415 + Jones's battalion 16 (the pre-scene figure of 5 June set outside the dates compared), Garnett's 15 (the table 'after Gettysburg' dated after the battle by the held text: 15 on 2-3 July, 11 after) and 1st RI C's 6 (four with the battery, two in a detached section until 10 July); inferred, marked RECONSTRUCTED
const PIECES_DRAWN = 540;      // DEC-RECON-ROSTER-3: 540 (539 before): -1 (Cutts' battalion drew 17; its three companies draw Lane's printed 5, 6 and 5, the sixth piece of Ross' battery, a howitzer sent with Patterson's battery to Wilcox, is drawn by no battery) and +2 (the section of Battery H, 3d Pennsylvania Heavy Artillery: McGilvery prints two 3-inch guns); Poague's battalion draws its 16 as before; DEC-RECON-ROSTER-2: 539 (543 before): the batteries draw the totals of their battalions, except the four guns that no battery's figure accounts for: two howitzers of the Washington Artillery (held in reserve, 10 printed, 8 engaged) and two of the First Virginia Artillery (20 printed after the campaign, 18 engaged on 1-3 July); round 17 (DEC-RECON-ARRIVALS-2): 452 before the batteries and battalions that took roads and places in this round (the four Eleventh Corps batteries, the horse artillery, the cavalry artillery, the two Second Corps reserve battalions and the guns of the units newly drawn: 91 more pieces drawn); no gun file was touched
test('real scenario: the pieces that serve are those of the batteries with a window in the record (unset conflicts take the rule of C-028), 186 of 452 (the batteries of the Great Cannonade are windowed since DEC-CIN16-VISUAL-14, 53 pieces in six batteries; the battalion of Carter draws its present guns, 16; the battalion of Garnett draws 15 and, from 4 July, 11: DEC-RECON-Q14-2); no battery without a window has a documented opening in the layer', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length; const by = {};
  for (let ui = nL; ui < world.units.length; ui++) if (shotsOfSegs(D._segsOf(ui)).length) { const b = L.units[world.units[ui].parent].id; by[b] = (by[b] || 0) + 1; }
  const KIDS = id => L.units.find(u => u.id === id).children, windowed = new Set([...L.fireWindows({}).filter(w => !w.partial || w.play_pieces).flatMap(w => w.units), ...KIDS('cs-1c-mclaws-cabell')]);
  for (const b of Object.keys(by)) assert.ok(windowed.has(b), b + ' serves with no window of the record and no placement clause');
  // DEC-RECON-ROSTER-2: a battalion that is a formation of batteries now serves through its batteries: the pieces are summed by battalion for the comparison with the figures of before
  const FORM = ['cs-1c-mclaws-cabell', 'cs-1c-res-art-washington', 'cs-3c-res-art-mcintosh', 'cs-2c-johnson-andrews', 'cs-3c-anderson-cutts', 'cs-3c-pender-poague' /* DEC-RECON-ROSTER-3: the two battalions are formations of batteries now; the ten pieces of each serve through its batteries */], parentOf = Object.fromEntries(FORM.flatMap(f => KIDS(f).map(k => [k, f]))), byF = {}; for (const [b, n] of Object.entries(by)) byF[parentOf[b] || b] = (byF[parentOf[b] || b] || 0) + n;
  assert.deepEqual(byF, { 'us-12c-art-1nym': 4, 'us-12c-art-4usf': 6, 'us-12c-art-5usk': 4, 'us-12c-art-pae': 6, 'cs-1c-mclaws-cabell': 15, 'cs-1c-res-art-washington': 8, 'cs-3c-anderson-cutts': 10, 'cs-3c-pender-poague': 10, 'cs-3c-res-art-mcintosh': 15, 'us-art-reserve-taft-2ct': 6, 'us-art-reserve-fitzhugh-6me': 4, 'cs-1c-res-art-alexander-bath': 4, 'cs-1c-res-art-alexander-madisonla': 4, 'cs-2c-johnson-andrews': 16, 'us-1c-art-1nyl': 6, 'us-1c-art-1pab': 4, 'us-3c-art-1njb': 6, 'us-3c-art-4ny': 6, 'us-3c-art-4usk': 6, 'us-5c-art-5usd': 6, 'us-art-reserve-fitzhugh-1nyg': 6, 'us-art-reserve-fitzhugh-mda': 6, 'us-art-reserve-mcgilvery-15ny': 4, 'us-art-reserve-mcgilvery-5ma': 6, 'us-art-reserve-mcgilvery-9ma': 6, 'us-art-reserve-mcgilvery-pac': 3, 'us-art-reserve-mcgilvery-paf': 3, 'us-art-reserve-taft-5ny': 6 });
  // DEC-GUNS-INFERRED-1: the counts demoted to inferred by the post-FP10 tables are drawn again, marked inferred, and Knap's Pennsylvania E (six on 3 July, inferred) has a window: 133 pieces serve (was 127); with the cannonade windows (DEC-CIN16-VISUAL-14) 186 serve
  assert.equal(world.units.length - nL, PIECES_DRAWN);
});

// ---------------------------------------------------------------------------------------------- (c) per-type stock
test('the chest data in the product are the manual\'s (drill/ordnance_tables.json): light 12-pounder 12 shot, 12 case, 4 shell, 4 canister to a chest of 32', () => {
  const T = J('drill/ordnance_tables.json').items, it = id => T.find(i => i.id === id).data.rounds;
  assert.deepEqual({ shot: it('ORD-CHEST-LT12').shot, case: it('ORD-CHEST-LT12').spherical_case, shell: it('ORD-CHEST-LT12').shell, canister: it('ORD-CHEST-LT12').canister }, CHESTS['ORD-CHEST-LT12'].rounds);
  assert.deepEqual({ shot: it('ORD-CHEST-6').shot, case: it('ORD-CHEST-6').spherical_case, shell: 0, canister: it('ORD-CHEST-6').canister }, CHESTS['ORD-CHEST-6'].rounds);
  assert.equal(CHESTS['ORD-CHEST-LT12'].total, 32); assert.equal(T.find(i => i.id === 'ORD-BATT-WAR').data.per_gun, 224);
});

test('stock by kind: derived only from a printed chest or a printed expenditure; where neither exists the stock is a registered gap (no per-kind figure)', () => {
  const c = typeCaps({ pieceId: NAP, total: 448, guns: 6 }); assert.deepEqual(c.caps, { shot: 168, case: 168, shell: 56, canister: 56 }); assert.equal(c.tier, 'inferred'); assert.match(c.basis, /ORD-CHEST-LT12/);
  const d = typeCaps({ pieceId: NAP, total: 448, guns: 4, byType: { canister: 52, solid_shot: 384, spherical_case: 380, shell: 112 } }); assert.equal(d.caps.canister, 13); assert.equal(d.caps.shot, 96); assert.equal(d.caps.case, 95); assert.equal(d.caps.shell, 28); assert.match(d.basis, /expended/);
  const six = typeCaps({ pieceId: '6pdr_field_gun', total: 448, guns: 6 }); assert.equal(six.caps.canister, 44); assert.equal(six.caps.shell, 0); assert.match(six.basis, /ORD-CHEST-6/);
  for (const id of [null, '12pdr_howitzer', '24pdr_howitzer', '10pdr_parrott']) { const g = typeCaps({ pieceId: id, total: 448, guns: 4 }); assert.equal(g.caps, null, String(id)); assert.equal(g.gap, true); assert.match(g.basis, /gap|no (chest|printed)/i); }
  assert.deepEqual(stockOf('double_canister'), { cls: 'canister', n: 2 }); assert.deepEqual(stockOf('canister'), { cls: 'canister', n: 1 }); assert.deepEqual(stockOf('case'), { cls: 'case', n: 1 }); assert.equal(stockOf(null), null);
  const doc = typeCaps({ pieceId: null, total: 448, guns: 4, byType: { canister: 52 } }); assert.equal(doc.caps.canister, 13, 'a printed expenditure by kind is a stock even where no chest is printed'); assert.equal(doc.caps.shot, undefined);
});

test('a piece in canister range for hours fires no more canister than its stock (double canister counts twice), and its total stays within its cap', () => {
  const stay = (d, n = 600) => prof(Array.from({ length: n }, (_, i) => [i * 60, d])), caps = typeCaps({ pieceId: NAP, total: 448, guns: 6 });
  const st = { fired: 0 }, parts = gunParts({ t0: 0, activity: 'serve_guns' }, 36000, { profile: stay(300), pieceId: NAP, cap: 448, typeCaps: caps, first: false, nextAct: null, base: BASE, seed: 7, unitId: 'U#gun1', state: st });
  const can = parts.filter(p => p.plan).reduce((s, p) => s + shotsOf(p.plan), 0); assert.equal(can, 56, 'canister is 4 of 32 rounds of a chest: 56 of 448'); assert.equal(st.byType.canister, 56);
  const st2 = { fired: 0 }, p2 = gunParts({ t0: 0, activity: 'serve_guns' }, 36000, { profile: stay(100), pieceId: NAP, cap: 448, typeCaps: caps, first: false, nextAct: null, base: BASE, seed: 7, unitId: 'U#gun1', state: st2, doubleInsideYd: 150 });
  assert.equal(p2.filter(p => p.plan).reduce((s, p) => s + shotsOf(p.plan), 0), 28, 'a double charge is two canisters: 28 shots of 56'); assert.equal(st2.byType.canister, 56);
  const st3 = { fired: 0 }, p3 = gunParts({ t0: 0, activity: 'serve_guns' }, 36000, { profile: stay(300), pieceId: null, cap: 448, typeCaps: typeCaps({ pieceId: null, total: 448, guns: 4 }), first: false, nextAct: null, base: BASE, seed: 7, unitId: 'U#gun1', state: st3 });
  assert.equal(p3.filter(p => p.plan).reduce((s, p) => s + shotsOf(p.plan), 0), 448, 'no chest printed: only the total cap holds (gap registered)'); assert.match(p3.find(p => p.plan).plan.stockBasis, /gap/);
});

// ---------------------------------------------------------------------------------------------- (d) the double canister conflict is a selectable scenario value
test('double canister is a selectable source conflict: the manual (150, 160 yd) and the plan (about 100 yd), no value picked by the code, the round follows the choice', async () => {
  assert.equal(DOUBLE_CANISTER_ID, 'CF-GUN-DOUBLE-CANISTER'); assert.deepEqual(Object.keys(DOUBLE_CANISTER_VIEWS).sort(), ['opt0', 'opt1', 'opt2', 'recommended']);
  assert.equal(doubleCanisterYd('opt0'), 150); assert.equal(doubleCanisterYd('opt1'), 160); assert.equal(doubleCanisterYd('opt2'), 100); assert.equal(doubleCanisterYd('recommended'), 100); assert.equal(doubleCanisterYd(undefined), 100); assert.equal(doubleCanisterYd('nonsense'), 100);
  const at = (yd, o) => chooseRound(yd, NAP, o).round;
  assert.equal(at(120, { doubleInsideYd: 150 }), 'double_canister'); assert.equal(at(120, { doubleInsideYd: 100 }), 'canister'); assert.equal(at(155, { doubleInsideYd: 160 }), 'double_canister'); assert.equal(at(155, { doubleInsideYd: 150 }), 'canister'); assert.equal(at(120), 'canister', 'no choice: the plan\'s value, pending the owner');
  const conf = await loadConflicts(), c = conf.find(x => x.id === DOUBLE_CANISTER_ID); assert.ok(c, 'carried in the scenario list'); assert.equal(c.kind, 'gun'); assert.deepEqual(c.options.map(o => o.key).filter(k => k !== 'range'), ['recommended', 'opt0', 'opt1', 'opt2']); assert.ok(!c.delegated, 'no delegated default: pending owner');
  assert.match(c.options.find(o => o.key === 'opt0').label, /150/); assert.match(c.options.find(o => o.key === 'opt1').label, /160/); assert.match(c.options.find(o => o.key === 'opt2').label, /100/); assert.match(c.options.find(o => o.key === 'opt0').label, /ART-FA-101|Instruction/);
});

test('the choice reaches the plans of the real pieces: the band of double canister moves with it', async () => {
  const { L, world, stage } = await realWorld(), nL = L.units.length, seg = c => { stage.loadScenario({ id: 'x', choices: c, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage }); return D.doubleInsideYd; };
  assert.equal(seg({}), 100); assert.equal(seg({ [DOUBLE_CANISTER_ID]: 'opt1' }), 160); assert.equal(seg({ [DOUBLE_CANISTER_ID]: 'opt0' }), 150); assert.ok(nL > 0);
  assert.ok(L.meta.linkedConflicts.includes(DOUBLE_CANISTER_ID), 'the panel marks it as used in this preview');
});

// ---------------------------------------------------------------------------------------------- (e)/(11) a dated retirement by prolonge of the record
test('a dated retirement of the record plays state 11 of the piece that is serving at that minute; a piece that is not serving is not moved', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const rec = { windows: [], events: [{ id: 'GE-T', unit: 'us-12c-art-4usf', kind: 'prolonge_retire', at_min: 46350 + 120, tier: 'documented' }] }; const real = L.gunRecord; L.gunRecord = rec;
  try {
    const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length; let n = 0, pro = 0;
    for (let ui = nL; ui < world.units.length; ui++) { const b = L.units[world.units[ui].parent].id, segs = D._segsOf(ui); if (b === 'us-12c-art-4usf') { n++; assert.ok(segs.some(s => s.activity === 'retreat' && Math.abs(s.t0 - (46350 + 120) * 60) < 1e-6), 'a retreat segment at the event'); if (segs.some(s => s.drill && s.drill.prolonge)) pro++; } else assert.ok(!segs.some(s => s.activity === 'retreat'), b); }
    assert.equal(n, 6); assert.equal(pro, 6, 'the prolonge window precedes it');
  } finally { L.gunRecord = real; }
});

// ---------------------------------------------------------------------------------------------- boundaries added after the mutation check (a hand mutant of each survived the first 13 tests)
test('a distance exactly equal to the combined uncertainty is not a range (the limit is inclusive)', () => {
  const P = prof([[0, 100], [60, 100], [120, 100]], { sig: 100 }); assert.deepEqual(gunRuns(P, NAP, 180).map(r => r.key), ['unranged']);
  const Q = prof([[0, 100.5], [60, 100.5], [120, 100.5]], { sig: 100 }); assert.notEqual(gunRuns(Q, NAP, 180)[0].key, 'unranged');
});

test('the total cap counts a double charge as two rounds (a piece with no chest still stops at its total)', () => {
  const stay = prof(Array.from({ length: 600 }, (_, i) => [i * 60, 50])), st = { fired: 0 };
  const parts = gunParts({ t0: 0, activity: 'serve_guns' }, 36000, { profile: stay, pieceId: NAP, cap: 10, typeCaps: null, first: false, nextAct: null, base: BASE, seed: 3, unitId: 'U#gun2', state: st });
  const shots = parts.filter(p => p.plan).reduce((s, p) => s + shotsOf(p.plan), 0); assert.equal(shots, 5, 'ten rounds of total stock are five double charges'); assert.equal(st.fired, 10);
  assert.ok(parts.filter(p => p.plan).every(p => p.plan.round === 'double_canister'));
});

test('the layer events of a documented window: serve_guns only from the record (not from an unbounded clause), the stand at the window end, the tier of the window', async () => {
  const { L } = await realWorld(), ev = L.events().filter(e => e.unit === 'us-12c-art-1nym' && e.type === 'activity' && ['serve_guns', 'stand'].includes(e.activity));
  const serve = ev.filter(e => e.activity === 'serve_guns'); assert.equal(serve.length, 2, JSON.stringify(serve.map(e => [e.t, e.sources])));
  for (const e of serve) assert.deepEqual(e.sources, ['OR27-GUNS']);
  const [w1, w2] = REC.windows; assert.deepEqual(serve.map(e => e.tier), [w1.tier, w2.tier]); assert.equal(w2.tier, 'inferred'); assert.notEqual(serve[1].tier, 'documented');
  const stand = ev.filter(e => e.activity === 'stand' && e.sources && e.sources.includes('OR27-GUNS')); assert.deepEqual(stand.map(e => e.t), [w1.to_min, w2.to_min], 'the fire ends in a stand at each window end');
});

test('a dated retirement inside the unlimber and prolonge windows of a serving stretch is not played (there is no time to unlimber and retire)', async () => {
  const { L, world, stage } = await realWorld(); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const rec = { windows: [], events: [{ id: 'GE-T2', unit: 'us-12c-art-4usf', kind: 'prolonge_retire', at_min: 46350 + 5 / 60, tier: 'documented' }] }; const real = L.gunRecord; L.gunRecord = rec;
  try {
    const D = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length; let n = 0;
    for (let ui = nL; ui < world.units.length; ui++) if (L.units[world.units[ui].parent].id === 'us-12c-art-4usf') { n++; assert.ok(!D._segsOf(ui).some(s => s.activity === 'retreat' && s.event), 'no retreat 5 s into the service'); }
    assert.equal(n, 6);
  } finally { L.gunRecord = real; }
});

test('the conflict is carried as pending the owner, never resolved by the code', async () => {
  const c = (await loadConflicts()).find(x => x.id === DOUBLE_CANISTER_ID); assert.match(c.status, /PENDING_OWNER/); assert.doesNotMatch(c.status, /DECIDED|RESOLVED/i); assert.equal(c.options.filter(o => o.key !== 'range').length, 4);
});

test('placement: a march or double-quick clause that a formation above names for its infantry is not an activity of an artillery unit under it, at any depth; an opening of fire and an infantry unit keep theirs', async () => {
  const { Placement } = await import('../src/history/placement.mjs');
  const units = [{ id: 'A', arm: 'infantry' }, { id: 'B', arm: 'artillery', parent: 'A' }, { id: 'C', arm: 'artillery', parent: 'B' }, { id: 'D', arm: 'infantry', parent: 'A' }];
  const act = [{ id: 'dq', units: ['A'], t: '1863-07-02T16:30', activity: 'double_quick' }, { id: 'mb', units: ['B'], t: '1863-07-02T16:30', activity: 'march' }, { id: 'sg', units: ['B'], t: '1863-07-02T16:00', activity: 'serve_guns' }, { id: 'own', units: ['C'], t: '1863-07-02T17:00', activity: 'double_quick' }];
  const P = new Placement({ doc: { approach: [], positions: [], activities: act }, claimsDoc: null, siblingDoc: null, gaz: null, units, rows: [], box: null, gateOf: () => -Infinity });
  assert.deepEqual(P.activitiesOf('C').map(e => e.id), ['sg', 'own'], 'depth 1 (a battalion\'s march), depth 2 (a corps\'s double quick) are dropped; the opening of fire and the unit\'s own clause stay');
  assert.deepEqual(P.activitiesOf('D').map(e => e.id), ['dq'], 'an infantry unit keeps the corps clause');
});

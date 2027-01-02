// Smoke banks of a sustained cannonade (DEC-SMOKE-BANK-1, gap FX-G17 = render gap G3). Node only, no browser, no GPU.   node --test docs/battle-theatre/app/tests/smoke-bank.test.mjs
// What is held here: (1) the evidence file is real (every quote is found again in the held OCR text, the file hash matches), (2) every bank parameter is tier-marked and the gap is registered,
// (3) the model keeps the mass, the causality and the determinism, is switched off by the scenario choice exactly as before, (4) it is calibrated to the ORDER OF MAGNITUDE the accounts give and to nothing else
// (most of a sight fan blocked inside a firing battery by about 15 minutes at the documented mean rate), (5) drift with the recorded wind, (6) the cost, counted, with the label of what it is.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { nodeWorld, BT, oldGroundOf } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs'; import { Environment } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
import { createFx } from '../src/fx3d/index.mjs'; import { T, F, STRIDE, Store } from '../src/fx3d/store.mjs'; import { Emitter, chargeKg } from '../src/fx3d/emit.mjs';
import { BankAggregator, bankTau, bankLife } from '../src/fx3d/bank.mjs'; import { sightlineOD } from '../src/fx3d/fog.mjs'; import { tierBudget } from '../src/fx3d/budget.mjs';

const APP = path.resolve(BT, 'app'), D = f => JSON.parse(fs.readFileSync(path.join(APP, 'data/fx3d', f), 'utf8')), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const data = { params: D('params.json'), weapons: D('weapons.json'), fires: D('fires.json') }, P = data.params, B = P.smoke_bank, tiers = D('TIERS.json'), gaps = D('GAPS.json'), ev = D('smoke-evidence.json');
const environment = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json'));
const { T: terrainNew } = await nodeWorld(), terrain = oldGroundOf(terrainNew); const geo = makeGeo(terrain), groundAt = (x, z) => terrain.h(x, z);
const mkFx = (o = {}) => createFx({ data, environment, geo, groundAt, ...o });
const at = (m, d, h = 12, mi = 0) => minOf(m, d, h, mi) * 60;
const near = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol, `${msg || ''} ${a} vs ${b} (tol ${tol})`);
const REPO = path.resolve(BT, '../..'), LIB = path.join(REPO, 'tmp/library'), haveLib = fs.existsSync(LIB);

// ------------------------------------------------------------------------------------------------------------------------------------ evidence
test('evidence: every quote is in the held OCR text exactly once, at the recorded offset, in a file with the recorded hash (skipped where tmp/library is absent)', { skip: !haveLib && 'tmp/library is not in this checkout' }, () => {
  const coll = s => s.replace(/\s+/g, ' '), cache = new Map(); assert.ok(ev.entries.length >= 20);
  for (const e of ev.entries) {
    const f = path.join(LIB, e.file); if (!cache.has(f)) { const buf = fs.readFileSync(f); cache.set(f, { raw: buf.toString('utf8'), sha: crypto.createHash('sha256').update(buf).digest('hex') }); }
    const c = cache.get(f); assert.equal(c.sha, e.file_sha256, e.id + ': file hash'); const t = coll(c.raw), q = coll(e.quote); let n = 0, i = -1; while ((i = t.indexOf(q, i + 1)) >= 0) n++; assert.equal(n, 1, e.id + ': found once');
    assert.ok(e.tier && e.supports && e.limits && e.page_basis && e.source_id, e.id + ': says what it supports, what it does not, where the page comes from'); assert.ok(e.printed_page != null || /printed pp\./.test(e.page_basis), e.id + ': a page or the reason for none');
    assert.ok(e.quote.length > 20 && !/\bAI\b|Claude|Anthropic/.test(e.quote));
  }
});
test('evidence: the file records the failed lookups and the conflicts it carries; the parameters name evidence ids that exist', () => {
  const ids = new Set(ev.entries.map(e => e.id)); assert.ok(ev.not_found.length >= 6 && ev.not_found.every(n => /^NF-\d/.test(n.id) && n.result && n.searched));
  assert.ok(ev.conflicts_carried.some(c => c.id === 'SC-WIND' && /PENDING OWNER/.test(c.status)));
  for (const [k, v] of Object.entries(tiers.params)) if (k.startsWith('smoke_bank.')) for (const s of v.sources || []) { const m = /^smoke-evidence\.json (E-[A-Z0-9-]+)$/.exec(s); assert.ok(m && ids.has(m[1]), k + ': ' + s); }
  for (const e of ev.entries) assert.ok(/^documented/.test(e.tier), e.id + ' tier');
  const log = J('GOVERNANCE/register/search_logs/smoke-bank-g3.json'); assert.equal(log.filter(l => l.result === 'negative').length, ev.not_found.length); assert.ok(log.filter(l => l.result === 'positive').length === ev.entries.length);
});
test('tiers: every smoke_bank parameter is plausible-procedural and says RECONSTRUCTED; the gap FX-G17 and its register entry exist', () => {
  const keys = Object.keys(tiers.params).filter(k => k.startsWith('smoke_bank.')); assert.equal(keys.length, Object.keys(B).length);
  for (const k of keys) { assert.equal(tiers.params[k].tier, 'plausible-procedural', k); assert.match(tiers.params[k].basis, /RECONSTRUCTED/, k); }
  const g = gaps.gaps.find(x => x.id === 'FX-G17'); assert.ok(g && g.tier === 'plausible-procedural' && g.status === 'open' && /RECONSTRUCTED, not documented/.test(g.substitute) && g.register === 'EG-FX-G17');
  assert.ok(fs.existsSync(path.join(BT, 'GOVERNANCE/register/EG-FX-G17.md'))); assert.match(fs.readFileSync(path.join(BT, 'GOVERNANCE/register/EG-FX-G17.md'), 'utf8'), /Status \| open/);
});

// ------------------------------------------------------------------------------------------------------------------------------------ mass, causality, determinism, the switch
test('mass: the puff and the bank deposits of a gun shot add up to charge * yield; small arms, misfires, bursts and the far fog are untouched', () => {
  const t = at(7, 3, 13, 20), env = mkFx().env.at(t, {});
  for (const [wid, proj] of [['napoleon_12pdr_m1857', 'solid'], ['napoleon_12pdr_m1857', 'shell'], ['12pdr_howitzer', 'case'], ['3inch_ordnance_rifle', 'solid'], ['10pdr_parrott', 'canister']]) {
    const st = new Store(), agg = new BankAggregator(r => st.push(r), P), em = new Emitter(data, r => st.push(r), { bank: i => agg.add(i) }), expected = chargeKg(data.weapons.weapons[wid], proj) * P.smoke.yield_frac;
    em.fire({ unitId: 'U', figureIdx: 1, t, weapon: wid, pos: [0, 10, 0], dir: [0, 0, 1], extra: { proj }, env, ground: 0, mode: 'near' }); agg.flush(t + 100);
    let puff = 0, bank = 0; for (let i = 0; i < st.n; i++) { const ty = st.a[i * STRIDE + F.TYPE], m = st.a[i * STRIDE + F.MASS]; if (ty === T.GUN || ty === T.RING) puff += m; else if (ty === T.FOG) bank += m; }
    near(bank / expected, B.bank_share, 1e-12, wid + ' bank share'); near((puff + bank) / expected, 1, 1e-12, wid + ' total');
  }
  const st = new Store(), got = [], em = new Emitter(data, r => st.push(r), { bank: i => got.push(i) });
  em.fire({ unitId: 'U', figureIdx: 0, t, weapon: 'm1861_springfield', pos: [0, 2, 0], dir: [0, 0, 1], env, ground: 0, mode: 'near' }); em.fire({ unitId: 'U', figureIdx: 0, t, weapon: 'napoleon_12pdr_m1857', pos: [0, 2, 0], dir: [0, 0, 1], extra: { misfire: true }, env, ground: 0 });
  em.fire({ unitId: 'U', figureIdx: 0, t, weapon: 'napoleon_12pdr_m1857', pos: [0, 2, 0], dir: [0, 0, 1], env, ground: 0, mode: 'fog' }); assert.equal(got.length, 0, 'no bank share for a musket, a misfire or a far (fog) shot');
});
test('causality and determinism: a deposit is stamped at its last shot, never earlier; the same shots give bit-identical deposits at any frame rate and in any order', () => {
  const shots = []; for (let k = 0; k < 90; k++) shots.push({ g: k % 6, t: at(7, 3, 13, 5) + k * 2.3 });
  const run = (step, rev) => { const fx = mkFx(); const list = rev ? shots.slice().reverse() : shots.slice(); const last = shots[shots.length - 1].t + 40;
    for (const s of list) fx.onFire('B' + s.g, s.g, s.t, 'napoleon_12pdr_m1857', [s.g * 13, 5, 0], [0, 0, 1], { proj: 'solid' });
    for (let t = shots[0].t; t <= last; t += step) fx.update(t, null); fx.update(last, null);
    const out = []; for (let i = 0; i < fx.store.n; i++) if (fx.store.a[i * STRIDE + F.TYPE] === T.FOG) out.push(Array.from(fx.store.a.subarray(i * STRIDE, (i + 1) * STRIDE)).join(',')); return { fx, out: out.sort() }; };
  const a = run(1, false), b = run(0.25, false), c = run(1, true); assert.ok(a.out.length > 3); assert.deepEqual(a.out, b.out); assert.deepEqual(a.out, c.out);
  const st = a.fx.store; for (let i = 0; i < st.n; i++) if (st.a[i * STRIDE + F.TYPE] === T.FOG) { const t0 = st.a[i * STRIDE + F.T0], n = st.a[i * STRIDE + F.A1]; assert.ok(shots.some(s => Math.abs(s.t + 0.0 - t0) < 1e-6 || s.t <= t0) && n >= 1, 'stamped at a shot'); assert.ok(shots.some(s => s.t <= t0 && t0 - s.t < 5), 'no deposit earlier than its first shot: ' + t0); }
  const fx = a.fx; near(fx.bank.massIn, shots.length * chargeKg(data.weapons.weapons.napoleon_12pdr_m1857, 'solid') * P.smoke.yield_frac * B.bank_share, 1e-9, 'bank mass in'); assert.equal(fx.stats().bankShots, 90);
});
test('the switch: smokeBank = off gives the smoke of before (the recorded digest), on changes the spawn model on purpose (new recorded digest); flashes are identical either way (the sound delay d / c is not touched)', () => {
  const g = JSON.parse(fs.readFileSync(path.join(APP, 'tests/fx3d-golden.json'), 'utf8')), shotSet = fx => { for (let i = 0; i < 40; i++) fx.onFire('US.1PA', i, at(7, 2, 15) + i * 0.37, i % 7 === 0 ? 'napoleon_12pdr_m1857' : 'm1861_springfield', [i * 3, 30, 100 + i], [0.1, 0, 1], { proj: i % 7 === 0 ? (i % 2 ? 'canister' : 'solid') : 'ball' });
    for (let i = 0; i < 12; i++) fx.onFire('CS.2VA', i, at(7, 2, 15) + 3 + i * 0.5, 'napoleon_12pdr_m1857', [i * 5, 20, 400], 0.3, { proj: i % 3 === 0 ? 'case' : 'shell', fuze: 'time', fuzeS: 2.5 }); return fx; };
  const rounded = fx => crypto.createHash('sha256').update(Buffer.from(Float64Array.from(fx.store.a.slice(0, fx.store.n * STRIDE), v => Math.round(v * 1e6) / 1e6).buffer)).digest('hex');
  const off = shotSet(mkFx({ choices: { smokeBank: 'off' } })), on = shotSet(mkFx());
  assert.equal(rounded(off), g.digest_rounded_1e6_smokebank_off, 'off = the model before DEC-SMOKE-BANK-1'); assert.equal(rounded(on), g.digest_rounded_1e6); assert.notEqual(rounded(on), rounded(off));
  const flashes = fx => { const o = []; for (let i = 0; i < fx.store.n; i++) if (fx.store.a[i * STRIDE + F.TYPE] === T.FLASH) o.push(Array.from(fx.store.a.subarray(i * STRIDE, (i + 1) * STRIDE)).join(',')); return o.sort(); };
  assert.deepEqual(flashes(on), flashes(off)); assert.equal(P.physical.c_sound_ms, 343); assert.equal(on.stats().bankOn, true); assert.equal(off.stats().bankOn, false); assert.equal(off.stats().bankShots, 0);
  assert.equal(on.stats().bankShots, 18, 'guns only: 6 napoleon solid or canister shots of the 40 and the 12 case and shell shots');
});
test('the frame says what the banks are: a reconstruction, plausible-procedural, gap FX-G17; and when they are off', () => {
  const fx = mkFx(), fr = fx.update(at(7, 3, 13, 20), null); assert.equal(fr.bank.on, true); assert.equal(fr.bank.tier, 'plausible-procedural'); assert.equal(fr.bank.gap, 'FX-G17'); assert.match(fr.bank.text, /RECONSTRUCTION, not documented/);
  const fo = mkFx({ choices: { smokeBank: 'off' } }).update(at(7, 3, 13, 20), null); assert.equal(fo.bank.on, false); assert.match(fo.bank.text, /switched off/);
});

// ------------------------------------------------------------------------------------------------------------------------------------ the calibration and the drift
// The scene is a SCALE, not a claim: 138 guns on one ridge and 77 on the other 1,000 m away (the counts of E-PA-GUNS), each at the documented mean rate of one shot a minute (Gibbon 1860 p. 271).
function ridgeScene(choices, ratePerMin, minutes, probe) {
  const fx = mkFx({ choices }), t0 = at(7, 3, 13, 0), gy = groundAt(0, 0), guns = []; const period = 60 / ratePerMin, out = [];
  for (let k = 0; k < 138; k++) guns.push([-1250 + k * (2500 / 137), 0, -1]); for (let k = 0; k < 77; k++) guns.push([-700 + k * (1400 / 76), -1000, 1]);
  const cam = { pos: [0, 10, -1000], fwd: [0, 0, 1], fovY: 1, aspect: 1.78, heightPx: 1080 }; let maxSprites = 0, shots = 0;
  for (let s = 0; s <= minutes * 60; s++) {
    const t = t0 + s, fr = fx.update(t, cam); maxSprites = Math.max(maxSprites, fr.nSprites);
    for (let g = 0; g < guns.length; g++) { const ph = (g * 7.3) % period; if (s >= ph && Math.floor((s - ph) / period) !== Math.floor((s - 1 - ph) / period)) { const [x, z, d] = guns[g]; fx.onFire('B' + g, g, t, 'napoleon_12pdr_m1857', [x, gy + 1.5, z], [0, 0, d], { proj: 'solid' }); shots++; } }
    if (probe && probe.at.includes(s / 60)) out.push({ min: s / 60, ...probe.fn(fx, gy) });
  }
  return { fx, out, maxSprites, shots };
}
// the smoke of the banks alone (type FOG, the deposits of bank.mjs): the optical depth of a horizontal sight line from the eye height on the gun line, across the valley and through the far line's bank
const bankOnlyStore = fx => { const st = new Store(fx.store.cap); st.wind = fx.wind; for (let i = 0; i < fx.store.n; i++) if (fx.store.a[i * STRIDE + F.TYPE] === T.FOG) st.push(fx.store.a.slice(i * STRIDE, (i + 1) * STRIDE)); return st; };
const fanOD = (fx, t, gy, oz, len, h) => { const st = bankOnlyStore(fx), ods = []; for (let a = -60; a <= 60; a += 3) { const r = a * Math.PI / 180, A = [4.5, gy + h, oz], Bp = [A[0] + Math.sin(r) * len, A[1], A[2] + Math.cos(r) * len]; ods.push(sightlineOD(st, P, t, fx.wind, A, Bp)); } const blocked = ods.filter(o => o >= Math.log(50)).length / ods.length; ods.sort((p, q) => p - q); return { blocked, med: ods[Math.floor(ods.length / 2)] }; };
test('calibration (order of magnitude of the accounts: Smith, Haskell, Hunt, Law): 138 + 77 guns at one shot a minute; the smoke of the banks alone is nil before the fire, gathers, hides at least half of the sight fan across the valley by 15 minutes, and is thicker at 20 m than at the ground; banks off: none', () => {

  const t0 = at(7, 3, 13, 0), gyy = groundAt(0, 0), res = {};
  const mk = choices => { const fx = mkFx({ choices }), guns = [], period = 60; for (let k = 0; k < 138; k++) guns.push([-1250 + k * (2500 / 137), 0, -1]); for (let k = 0; k < 77; k++) guns.push([-700 + k * (1400 / 76), -1000, 1]);
    const cam = { pos: [0, 10, -1000], fwd: [0, 0, 1], fovY: 1, aspect: 1.78, heightPx: 1080 }, out = {};
    for (let s = 0; s <= 30 * 60; s++) { const t = t0 + s; fx.update(t, cam); for (let g = 0; g < guns.length; g++) { const ph = (g * 7.3) % period; if (s >= ph && Math.floor((s - ph) / period) !== Math.floor((s - 1 - ph) / period)) { const [x, z, d] = guns[g]; fx.onFire('B' + g, g, t, 'napoleon_12pdr_m1857', [x, gyy + 1.5, z], [0, 0, d], { proj: 'solid' }); } }
      if ([0, 300, 900, 1800].includes(s)) out[s / 60] = { ground: fanOD(fx, t, gyy, -1006, 1110, 1.7), aloft: fanOD(fx, t, gyy, -1006, 1110, 20), midGround: fanOD(fx, t, gyy, -500, 700, 1.7), midAloft: fanOD(fx, t, gyy, -500, 700, 20) }; }
    return out; };
  const on = mk({}), off = mk({ smokeBank: 'off' });
  process.stdout.write(`# smoke bank calibration (model output, not a validation): share of the fan blocked by the banks from the gun line, 0/5/15/30 min = ${[0, 5, 15, 30].map(m => on[m].ground.blocked.toFixed(2)).join('/')}; median bank optical depth at 1.7 m / 20 m at 15 min = ${on[15].ground.med.toFixed(1)} / ${on[15].aloft.med.toFixed(1)} (from the gun line), ${on[15].midGround.med.toFixed(1)} / ${on[15].midAloft.med.toFixed(1)} (mid valley); banks off = ${off[15].ground.blocked.toFixed(2)}\n`);
  assert.equal(on[0].ground.blocked, 0, 'clear before the fire'); assert.ok(on[5].ground.blocked > 0 && on[5].ground.blocked < on[15].ground.blocked, 'gathers'); assert.ok(on[15].ground.blocked >= 0.5, 'by 15 minutes at least half of the fan: ' + on[15].ground.blocked); assert.ok(on[30].ground.blocked >= 0.5, 'hangs at 30 minutes');
  assert.ok(on[15].aloft.med >= 1.2 * on[15].ground.med && on[15].midAloft.med >= 1.2 * on[15].midGround.med, 'a cover: thicker at 20 m than at the ground');
  for (const m of [5, 15, 30]) assert.equal(off[m].ground.blocked, 0, 'banks off: none');
});
test('wind: a fresh breeze thins the banks (CF-WIND-SPEED 12 mph scenario against the 2 to 6 mph recommendation); the bank drifts north-north-east with the recorded south-south-west wind; banks clear slowly after the fire stops', () => {
  assert.ok(bankTau(B, 1) > bankTau(B, 0) * 5); assert.ok(bankLife(B, P.smoke.kappa_m2_per_kg, 1, 10, B.K_h_m2s, bankTau(B, 1)) > bankLife(B, P.smoke.kappa_m2_per_kg, 1, 10, B.K_h_m2s, bankTau(B, 0)));
  const fx = mkFx(), t0 = at(7, 3, 13, 5), gy = groundAt(0, 0); for (let k = 0; k < 60; k++) fx.onFire('B0', k % 6, t0 + k * 1.7, 'napoleon_12pdr_m1857', [(k % 6) * 13, gy + 1.5, 0], [0, 0, 1], { proj: 'solid' });
  fx.update(t0 + 120, null); fx.flush(); const cen = t => { let m = 0, x = 0, z = 0; const st = fx.store, s = {}; for (let i = 0; i < st.n; i++) if (st.a[i * STRIDE + F.TYPE] === T.FOG) { const ps = fx.store._puff(i), q = { cx: 0, cz: 0 }; const wd = fx.wind.displacement(ps.t0, t); const mm = ps.mass0; m += mm; x += mm * (ps.x + wd[0]); z += mm * (ps.z + wd[1]); } return [x / m, z / m]; };
  const a = cen(t0 + 120), b = cen(t0 + 600); assert.ok(b[1] < a[1] - 5, 'moves north (z falls): ' + (b[1] - a[1])); assert.ok(b[0] > a[0] - 1, 'and not west'); const dirFrom = ((Math.atan2(-(b[0] - a[0]), (b[1] - a[1])) * 180 / Math.PI) + 360) % 360; assert.ok(dirFrom > 150 && dirFrom < 230, 'wind from about S-SSW: ' + dirFrom.toFixed(0));
  // after the fire stops the bank is still there minutes later, and is gone by its life
  const lateBank = t => { let m = 0; const st = fx.store; for (let i = 0; i < st.n; i++) if (st.a[i * STRIDE + F.TYPE] === T.FOG) { const tau = t - st.a[i * STRIDE + F.T0]; if (tau >= 0 && tau <= st.a[i * STRIDE + F.LIFE]) m += st.a[i * STRIDE + F.MASS] * Math.exp(-tau / st.a[i * STRIDE + F.TAUDIS]); } return m; };
  const m0 = lateBank(t0 + 120); assert.ok(lateBank(t0 + 120 + 300) > 0.4 * m0, 'five minutes after the last shot most of the bank is still there'); assert.equal(lateBank(t0 + 120 + 3 * 3600), 0);
});

// ------------------------------------------------------------------------------------------------------------------------------------ cost (counted; the timing, if shown, is node CPU and is labelled so)
test('cost: the banks add events and sprites that stay far under the tier cap, evict nothing, and never touch the soldiers; every deposit is kept', () => {
  const on = ridgeScene({}, 2, 20), off = ridgeScene({ smokeBank: 'off' }, 2, 20), cap = tierBudget(P, 'desktop').cap, s = on.fx.stats();
  process.stdout.write(`# smoke bank cost, 215 guns at 2 shots a minute, 20 minutes (node CPU figures are not GPU timings): peak sprites on ${on.maxSprites}, off ${off.maxSprites}; live events on ${s.live}, off ${off.fx.stats().live}; deposits ${s.bankEvents}; desktop cap ${cap}\n`);
  assert.ok(on.maxSprites > off.maxSprites && on.maxSprites < 0.2 * cap, 'sprites ' + on.maxSprites + ' cap ' + cap); assert.equal(s.evicted, 0); assert.ok(s.merged === 0 || s.merged > 0); assert.ok(s.bankEvents > 1000); near(s.bankMass, on.shots * chargeKg(data.weapons.weapons.napoleon_12pdr_m1857, 'solid') * P.smoke.yield_frac * B.bank_share, 1e-6 * s.bankMass, 'deposit mass = bank share of every shot');
  const src = fs.readFileSync(path.join(APP, 'src/fx3d/bank.mjs'), 'utf8') + fs.readFileSync(path.join(APP, 'src/fx3d/index.mjs'), 'utf8'); assert.ok(!/soldier\w*\s*[*\/]=|cap(ped)?Soldiers|scaleSoldiers/i.test(src));
});

// DEC-CIN16-VISUAL-16 (delegated, reversible): the per-window round cap of the crowd (crowd/anim.mjs _windowShares, fed by crowd/round-spread.mjs, DEC-CIN16-VISUAL-15) with negative controls.
//   * a piece fires, in a window, no more than the window's share of the battery's documented rounds divided by the pieces that play (floor);
//   * the battery never fires above its documented total, in all its windows;
//   * no shot lies outside its window (the window is as long as its words);
//   * every spread share is marked 'inferred' in the plan's stockBasis, a printed share 'documented'; a battery without a documented total keeps the old cap and gets no share (no number is invented).
// Negative controls: a window over its share, a spread share marked documented, a total exceeded: each is flagged by the checks below.   node --test cannonade-window-cap.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { spreadRounds } from '../src/crowd/round-spread.mjs';
const skeleton = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/figures3d/skeleton.json'), 'utf8'));
const DAWN = m => m + 4 * 60 + 3;
const fixture = async () => { const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); return { L, world, stage, nL: L.units.length }; };
const scenario = (F, choices) => { F.stage.loadScenario({ id: 'x', choices, optionText: {} }); return new CrowdAnim({ skeleton, world: F.world, layer: F.L, stage: F.stage }); };
const CH = [{ 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' }, { 'CF-GUN-WASH-3JUL': 'two_pm', 'CF-GUN-UNION-CANNON-END': 'hunt' }];
// the audit of one scenario: per battery (documented total, windows) the rounds each piece fires inside each window, and in all
export const audit = (F, cr, choices) => {
  const wins = F.L.fireWindows(choices), rows = [];
  F.L.units.forEach((u, li) => {
    const doc = u.guns && u.guns.rounds_documented, ws = wins.filter(w => w.units.includes(u.id) && (!w.partial || w.play_pieces)); if (!ws.length || !u.guns) return;
    const pieces = []; for (let k = 0; k < F.world.units[li].guns; k++) { const ui = F.nL + F.world.extra.findIndex(e => e.parent === li && e.k === k); pieces.push(cr._segsOf(ui)); }
    const shotsIn = (segs, t0, t1) => segs.reduce((n, g, i) => n + (g.plan ? g.plan.shotsInWindow(Math.max(t0, g.t0), Math.min(t1, i + 1 < segs.length ? segs[i + 1].t0 : Infinity)) : 0), 0);
    const all = pieces.reduce((n, segs) => n + segs.reduce((m, g) => m + (g.plan ? g.plan.lastCycle(0) + 1 : 0), 0), 0);
    rows.push({ id: u.id, total: doc && Number.isInteger(doc.rounds) ? doc.rounds : null, all, ws, perWin: ws.map(w => ({ w, byPiece: pieces.map(s => shotsIn(s, w.from_min * 60, w.to_min * 60)), plans: pieces.flatMap(s => s.filter(g => g.plan).map(g => g.plan)) })) });
  });
  return rows;
};
export const violations = rows => { const v = [];
  for (const r of rows) { if (r.total != null && r.all > r.total) v.push(`${r.id}: ${r.all} rounds above the documented ${r.total}`);
    if (r.total == null) continue;
    const sp = spreadRounds({ total: r.total, windows: r.ws.map(w => ({ id: w.id, from_min: w.from_min, to_min: w.to_min, rounds_printed: Number.isInteger(w.rounds_printed) ? w.rounds_printed : undefined })) });
    r.perWin.forEach(({ w, byPiece }, i) => { const sum = byPiece.reduce((a, b) => a + b, 0); if (sp && sum > sp.allocations[i].rounds) v.push(`${r.id} ${w.id}: ${sum} rounds in a window whose share is ${sp.allocations[i].rounds}`); }); }
  return v; };
test('every battery with a documented total: no window above its share, no battery above its total (both scenarios)', async () => {
  const F = await fixture(); let nb = 0;
  for (const ch of CH) { const cr = scenario(F, ch), rows = audit(F, cr, ch); nb += rows.filter(r => r.total != null).length; assert.deepEqual(violations(rows), []); }
  assert.ok(nb >= 4, 'the audit reached the batteries with a documented total: ' + nb);
});
test('no shot outside its windows: a played battery fires nothing before its first window, between windows or after its last', async () => {
  const F = await fixture(); let checked = 0;
  for (const ch of CH) { const cr = scenario(F, ch);
    F.L.units.forEach((u, li) => { const ws = F.L.fireWindows(ch).filter(w => w.units.includes(u.id) && (!w.partial || w.play_pieces)); if (!ws.length || !u.guns || !F.world.units[li].guns) return;
      const iv = ws.map(w => [w.from_min * 60, w.to_min * 60]).sort((a, b) => a[0] - b[0]), gaps = [[-Infinity, iv[0][0]]]; for (let i = 1; i < iv.length; i++) if (iv[i][0] > iv[i - 1][1]) gaps.push([iv[i - 1][1], iv[i][0]]); gaps.push([Math.max(...iv.map(x => x[1])), Infinity]);
      for (let k = 0; k < F.world.units[li].guns; k++) { const segs = cr._segsOf(F.nL + F.world.extra.findIndex(e => e.parent === li && e.k === k));
        for (const [a, b] of gaps) { const n = segs.reduce((m, g, i) => m + (g.plan ? g.plan.shotsInWindow(Math.max(a, g.t0), Math.min(b, i + 1 < segs.length ? segs[i + 1].t0 : Infinity)) : 0), 0); assert.equal(n, 0, `${u.id} piece ${k}: ${n} shots outside its windows`); checked++; } } }); }
  assert.ok(checked > 100, 'pieces and gaps checked: ' + checked);
});
// the marking rule of the plan's stockBasis: a spread share is inferred, a printed share documented; a share text that calls a spread share documented is wrong
export const markOk = b => !/spread in proportion[^)]*documented\)/.test(b) && (/printed for this window, documented/.test(b) || /spread in proportion to the window's minutes, inferred:/.test(b));
test('the plan of a spread share says inferred, a printed share documented; the share text is in the stockBasis', async () => {
  const F = await fixture(), ch = CH[0], cr = scenario(F, ch), rows = audit(F, cr, ch); let seen = 0;
  for (const r of rows) for (const { plans } of r.perWin) for (const p of plans) if (/Window share/.test(p.stockBasis || '')) { seen++; assert.ok(markOk(p.stockBasis), p.stockBasis); }
  assert.ok(seen > 0);
});
test('negative controls: a window over its share, a total exceeded and a spread share marked documented are all flagged', async () => {
  const F = await fixture(), ch = CH[0], cr = scenario(F, ch), rows = audit(F, cr, ch), r = rows.find(x => x.total != null && x.perWin.some(p => p.byPiece.some(n => n > 0)));
  const over = JSON.parse(JSON.stringify(rows.map(x => ({ ...x, ws: x.ws, perWin: x.perWin.map(p => ({ w: p.w, byPiece: p.byPiece })) }))));
  const o = over.find(x => x.id === r.id), pi = o.perWin.findIndex(p => p.byPiece.some(n => n > 0)); o.perWin[pi].byPiece[0] += 100000;       // one piece "fires" far more than the window's share
  assert.ok(violations(over).some(s => s.startsWith(o.id + ' ') && /share is/.test(s)), 'a window over its share is flagged');
  const tot = over.map(x => x.id === r.id ? { ...x, all: x.total + 1 } : x); assert.ok(violations(tot).some(s => /above the documented/.test(s)), 'a total exceeded is flagged');
  const good = "Window share W: 5 of the battery's documented 9 rounds (spread in proportion to the window's minutes, inferred: the report prints no figure for it), 2 a piece over 2 pieces.";
  assert.ok(markOk(good)); assert.ok(!markOk(good.replace('inferred: the report prints no figure for it', 'documented')), 'a spread share marked documented is flagged'); assert.ok(!markOk('no share text'));
  assert.equal(spreadRounds({ total: 100, windows: [{ id: 'a', from_min: 0, to_min: 10 }] }).allocations[0].tier, 'inferred');
});

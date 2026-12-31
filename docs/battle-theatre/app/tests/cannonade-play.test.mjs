// The Great Cannonade of 3 July (signal guns about 13:00, fire to about 15:00) played from the words the reports print (DEC-CIN16-VISUAL-14, delegated, reversible).
// The record (app/data/gun-fire-record.json, built by tools/bt/gun_fire_windows.py) holds a window for every battery of the layer whose report puts it in action with a clock; a window that names its pieces (`play_pieces`) is played
// for those pieces and the others stand; the alternatives of the signal (CF-GUN-WASH-3JUL: about 1 p. m. / about 2 p. m.) and of the Union end (CF-GUN-UNION-CANNON-END: own report / Hunt) are selectable and none is the default.
// Every played piece has a report quote; none fires before its battery's arrival; none fires outside its window; the tier mark is on the event and on the card line. Negative controls at the end.
//   node --test docs/battle-theatre/app/tests/cannonade-play.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { resolveFireWindows, piecesOf, weakestTier } from '../src/history/fire-windows.mjs';
import { gunCueText } from '../src/ui/gun-cue.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const skeleton = J('app/data/figures3d/skeleton.json'), REC = J('app/data/gun-fire-record.json');
// DEC-RECON-ROSTER-2: a window the reports state for a battalion (Washington Artillery, Cabell's, McIntosh's) is carried by the battalion's batteries (history/units.json children; the record names the battalion in `rekeyed_from`).
// FM names the battalion of a window and KIDS the batteries of a battalion; the clocks and pieces below are still the battalion's, now played by each of its batteries.
const UNITS_ALL = J('history/units.json').units, KIDS = id => (UNITS_ALL.find(u => u.id === id) || {}).children || [], fm = w => (w.rekeyed_from && w.rekeyed_from[0]) || w.units[0];
const D3 = (30 + 3 - 1) * 1440, M = (h, m) => D3 + h * 60 + m;                    // minutes since 1863-06-01 00:00 of a clock of 3 July
const DAWN = m => m + 4 * 60 + 3, TIERS = ['documented', 'inferred', 'plausible-procedural'];
const fixture = async (mod = r => r) => { const raw = mod(loadRawFromDisk()), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); return { L, world, stage, T, geo, raw, nL: L.units.length }; };
const scenario = (F, choices) => { F.stage.loadScenario({ id: 'x', choices, optionText: {} }); F.crowd = new CrowdAnim({ skeleton, world: F.world, layer: F.L, stage: F.stage }); return F.crowd; };
const crewUi = (F, id, k) => F.nL + F.world.extra.findIndex(e => e.parent === F.L.units.findIndex(u => u.id === id) && e.k === k);

// what the reports print, as the window each of the 24 new windows plays (from, to in minutes of 3 July) and the pieces: the guard against a clock that was not printed
// DEC-RECON-ROSTER-3: Cutts' and Poague's battalions are formations of batteries; the windows of the signal are re-read for each battery that has pieces at the position (Lane: Ross' five and Wingfield's five; Poague: three of Wyatt's, two of Graham's and five Napoleons of Ward's and Brooke's together). Patterson's battery has no window.
const BATS = ['cs-3c-anderson-cutts-coa', 'cs-3c-anderson-cutts-coc', 'cs-3c-pender-poague-albemarle', 'cs-3c-pender-poague-charlottenc', 'cs-3c-pender-poague-madisonms', 'cs-3c-pender-poague-brooke'];
const BAT13 = Object.fromEntries(BATS.map(u => [u, [[13, 0], [15, 0]]])), BAT14 = Object.fromEntries(BATS.map(u => [u, [[14, 0], [15, 0]]]));
const ONE = { 'cs-1c-res-art-alexander-bath': [[13, 0], [13, 30]], 'cs-1c-mclaws-cabell': [[13, 0], [15, 0]], 'cs-3c-res-art-mcintosh': [[13, 0], [15, 0]], ...BAT13, 'cs-1c-res-art-washington': [[13, 0], [13, 30]] };
const TWO = { 'cs-1c-res-art-alexander-bath': [[14, 0], [14, 30]], 'cs-1c-mclaws-cabell': [[14, 0], [15, 0]], 'cs-3c-res-art-mcintosh': [[14, 0], [15, 0]], ...BAT14, 'cs-1c-res-art-washington': [[14, 0], [14, 30]] };
const MCG = ['us-art-reserve-mcgilvery-5ma', 'us-art-reserve-mcgilvery-15ny', 'us-art-reserve-taft-2ct', 'us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf', 'us-art-reserve-fitzhugh-6me'];
const OWN = Object.fromEntries([...MCG.map(u => [u, [[14, 0], [15, 0]]]), ['us-art-reserve-taft-5ny', [[13, 30], [15, 0]]]]), HUNT = Object.fromEntries([...MCG.map(u => [u, [[14, 0], [14, 30]]]), ['us-art-reserve-taft-5ny', [[13, 30], [14, 30]]]]);
const PIECES = { 'cs-1c-res-art-washington': { n: 8, of: 10, stand_in: false }, 'cs-3c-anderson-cutts-coa': { n: 5, of: 5, stand_in: false }, 'cs-3c-anderson-cutts-coc': { n: 5, of: 5, stand_in: false }, 'cs-3c-pender-poague-albemarle': { n: 3, of: 4, stand_in: true }, 'cs-3c-pender-poague-charlottenc': { n: 2, of: 4, stand_in: true }, 'cs-3c-pender-poague-brooke': { n: 3, of: 4, stand_in: true }, 'cs-3c-pender-poague-madisonms': { n: 2, of: 4, stand_in: true }, 'us-art-reserve-taft-5ny': { n: 5, of: 6, stand_in: true }, 'cs-1c-mclaws-cabell': { n: 15, of: 15, stand_in: false }, 'cs-3c-res-art-mcintosh': { n: 15, of: 15, stand_in: false } };
const cannonWindows = rec => rec.windows.filter(w => w.day === 3 && w.from_min != null && w.from_min >= M(13, 0) && w.to_min <= M(15, 0) && w.sources.length);
const alts = (ONEorTWO, UNION) => Object.entries({ ...ONEorTWO, ...UNION });

// the record's own check of a window of the cannonade: used on the real record and, mutated, as a negative control
function checkWindow(w, conflicts) {
  const err = [];
  if (!TIERS.includes(w.tier) || !TIERS.includes(w.start_tier) || !TIERS.includes(w.end_tier)) err.push('tier mark missing');
  else if (w.tier !== weakestTier(w.start_tier, w.end_tier)) err.push('the window shows the weakest of its start and end');
  if (!w.start_basis || !w.end_basis) err.push('basis missing');
  if (!(w.sources.length >= 1 && w.sources.every(s => /^OR27-[12]-R\d+$/.test(s.report_id) && s.quote && s.quote.length > 10 && s.printed_page && s.offset && s.offset[1] > s.offset[0]))) err.push('a quote with its report, page and offset is missing');
  if (w.end_tier === 'plausible-procedural' && !/BOUND|CONVENTION/.test(w.end_basis)) err.push('a plausible-procedural end names its bound');
  if (!(w.from_min >= M(13, 0) && w.to_min <= M(15, 0) && w.to_min > w.from_min)) err.push('outside 13:00 to 15:00 of 3 July');
  const c = conflicts.find(c => c.id === w.conflict); if (w.conflict && !(c && c.candidates.some(k => k.key === w.alt))) err.push('an alternative that is not selectable');
  if (w.play_pieces) { const p = w.play_pieces; if (!['type', 'type_not', 'count_first', 'all_present'].includes(p.select) || !p.basis || !['documented', 'plausible-procedural'].includes(p.tier)) err.push('play_pieces incomplete'); if (p.select === 'count_first' && p.tier !== 'plausible-procedural') err.push('a stand-in is plausible-procedural'); }
  return err;
}

test('the record: 34 windows of the cannonade, each with its quotes, tier marks and basis; the clocks are exactly the ones the reports print (no window is longer than its words)', () => {
  const W = cannonWindows(REC); assert.equal(W.length, 34, 'the Washington pair, Bath, Cabell, McIntosh, the two Sumter companies that have pieces at the position and Poague\'s four batteries (two alternatives each: 26 windows before DEC-RECON-ROSTER-3, which re-read the two battalions\' windows for their batteries: +2 and +6), Taft and McGilvery\'s six');
  for (const w of W) assert.deepEqual(checkWindow(w, REC.conflicts), [], w.id);
  const got = {}; for (const w of W) got[w.alt + '|' + fm(w)] = [w.from_min - D3, w.to_min - D3];
  const want = {}; for (const [u, [a, b]] of Object.entries(ONE)) want['one_pm|' + u] = [a[0] * 60 + a[1], b[0] * 60 + b[1]]; for (const [u, [a, b]] of Object.entries(TWO)) want['two_pm|' + u] = [a[0] * 60 + a[1], b[0] * 60 + b[1]];
  for (const [u, [a, b]] of Object.entries(OWN)) want['own|' + u] = [a[0] * 60 + a[1], b[0] * 60 + b[1]]; for (const [u, [a, b]] of Object.entries(HUNT)) want['hunt|' + u] = [a[0] * 60 + a[1], b[0] * 60 + b[1]];
  assert.deepEqual(got, want, 'every clock of the cannonade windows is one the reports print: 13:00 or 14:00 for the signal (Lee, Pendleton, Cabell, Walker / Longstreet, Eshleman\'s range), 13:30 Taft, 14:00 McGilvery (12.30 and an hour and a half), the ends 13:30/14:30 (thirty minutes after the signal: Eshleman), 15:00 (two hours: Lee, Cabell; 3 p. m.: Taft, McGilvery), 14:30 (Hunt)');
  const quotes = new Set(W.flatMap(w => w.sources.map(s => s.report_id + ':' + s.quote))), has = (rid, q) => [...quotes].some(x => x.startsWith(rid + ':') && x.includes(q));
  assert.ok(has('OR27-2-R426', 'About 1 p. m., at a given signal') && has('OR27-2-R430', 'About 2 p. m. General Pickett') && has('OR27-2-R435', 'about 1 p. m. For over two hours') && has('OR27-2-R535', 'about 1 j). m.') && has('OR27-2-R466', 'Captain Taylor, on my right') && has('OR27-1-R325', 'about 1.30 p. m.') && has('OR27-1-R318', 'about one hour and a half') && has('OR27-1-R028', 'gradually stopped'), 'the words that carry the clocks are in the record');
  // the pieces: a played window that does not play the whole battery says so, and every one of them is marked
  for (const [u, e] of Object.entries(PIECES)) for (const w of W.filter(x => fm(x) === u)) { const p = w.play_pieces; if (u === 'cs-1c-res-art-washington') { assert.ok(p && p.select === 'all_present' && p.tier === 'plausible-procedural' && !w.partial && w.units.length === 4, 'the Washington Artillery: the four companies play every piece they show present (the re-reading of DEC-RECON-ROSTER-2 for the eight Napoleons)'); continue; } assert.ok(p, u + ' names its pieces'); assert.equal(p.select === 'count_first', e.stand_in, u); if (e.stand_in) assert.equal(p.count, e.n); }
  assert.deepEqual(W.filter(w => !w.play_pieces).map(w => fm(w)).filter((u, i, a) => a.indexOf(u) === i).sort(), ['cs-1c-res-art-alexander-bath', ...MCG].sort(), 'Bath (Taylor\'s four Napoleons) and McGilvery\'s six batteries are played whole');
});

test('the alternatives of the signal and of the Union end are selectable, carry the reports\' own clocks, name no default, and an unset choice is the rule of C-028 (the latest start, then the earliest end), never a pick', () => {
  const by = Object.fromEntries(REC.conflicts.map(c => [c.id, c])); assert.deepEqual(by['CF-GUN-WASH-3JUL'].candidates.map(k => k.key), ['one_pm', 'two_pm']); assert.deepEqual(by['CF-GUN-UNION-CANNON-END'].candidates.map(k => k.key), ['own', 'hunt']);
  for (const c of Object.values(by)) { assert.equal(c.rule, 'range_end'); assert.ok(!('default' in c) && !c.candidates.some(k => 'default' in k || k.recommended), c.id + ' names no default'); }
  assert.match(by['CF-GUN-WASH-3JUL'].candidates[0].label, /Lee.*Pendleton.*Cabell.*Walker/); assert.match(by['CF-GUN-WASH-3JUL'].candidates[1].label, /Longstreet/); assert.match(by['CF-GUN-UNION-CANNON-END'].candidates[1].label, /Hunt/);
  const at = (ch) => resolveFireWindows(REC, ch, { civilDawn: DAWN }).windows.filter(w => w.day === 3 && w.from_min >= M(13, 0) && w.to_min <= M(15, 0));
  const one = at({ 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' }), two = at({ 'CF-GUN-WASH-3JUL': 'two_pm', 'CF-GUN-UNION-CANNON-END': 'hunt' }), rule = at({}), recd = at({ 'CF-GUN-WASH-3JUL': 'recommended', 'CF-GUN-UNION-CANNON-END': 'recommended' });
  assert.equal(one.length, 17); assert.equal(two.length, 17); assert.equal(rule.length, 17);      // 13 before DEC-RECON-ROSTER-3: the two battalions' windows are played by six batteries
  assert.ok(one.every(w => w.view === 'chosen') && two.every(w => w.view === 'chosen') && rule.every(w => w.view === 'rule') && recd.every(w => w.view === 'rule'), 'the unset view is the rule view, not a chosen alternative');
  assert.deepEqual(one.map(w => [fm(w), w.from_min - D3, w.to_min - D3]).sort(), Object.entries({ ...ONE, ...OWN }).map(([u, [a, b]]) => [u, a[0] * 60 + a[1], b[0] * 60 + b[1]]).sort());
  assert.deepEqual(rule.map(w => [fm(w), w.from_min - D3, w.to_min - D3]).sort(), Object.entries({ ...TWO, ...HUNT }).map(([u, [a, b]]) => [u, a[0] * 60 + a[1], b[0] * 60 + b[1]]).sort(), 'unset: the later start (14:00 / 13:30 Taft) and the earlier end (14:30 / 15:00)');
});

test('piecesOf: the eight Napoleons by the type the report prints, ten of sixteen as a marked stand-in, every present piece where the report names the battery only; no pieces named, no guns drawn, a type the unit does not hold: nothing is invented', async () => {
  const F = await fixture(), g = id => F.L.units.find(u => u.id === id).guns, win = (u, alt) => resolveFireWindows(REC, { 'CF-GUN-WASH-3JUL': alt, 'CF-GUN-UNION-CANNON-END': 'own' }, { civilDawn: DAWN }).windows.find(w => (w.units.includes(u) || fm(w) === u) && w.from_min >= M(13, 0));
  // the Washington Artillery (DEC-RECON-ROSTER-2): the four companies serve every piece they show present (1, 2, 3 and 2: the eight Napoleons); no company holds the two howitzers that were held in reserve
  let washN = 0; for (const c of KIDS('cs-1c-res-art-washington')) { const pw = piecesOf(win(c, 'one_pm'), g(c)); assert.equal(pw.k, null, c); assert.equal(pw.n, g(c).count, c); assert.equal(pw.stand_in, false); assert.equal(pw.tier, 'plausible-procedural'); washN += pw.n; } assert.equal(washN, 8, 'the four companies serve eight pieces');
  // Poague's ten pieces by battery (DEC-RECON-ROSTER-3): three of Wyatt's, two of Graham's and the five Napoleons of Ward's and Brooke's together divided 3 and 2; each a marked stand-in
  let poaN = 0; for (const [b, n] of [['cs-3c-pender-poague-albemarle', 3], ['cs-3c-pender-poague-charlottenc', 2], ['cs-3c-pender-poague-brooke', 3], ['cs-3c-pender-poague-madisonms', 2]]) { const p = piecesOf(win(b, 'one_pm'), g(b)); assert.deepEqual(p.k, Array.from({ length: n }, (_, i) => i), b); assert.equal(p.of, g(b).count); assert.equal(p.stand_in, true); assert.equal(p.tier, 'plausible-procedural'); poaN += p.n; } assert.equal(poaN, 10, 'the four batteries play the ten guns that Poague puts in position');
  // the Sumter companies (Lane): Wingfield's five serve whole; Ross' five are the pieces that are not howitzers (select type_not: his sixth piece, a howitzer, went to Wilcox); Patterson's battery has no window
  const wf = piecesOf(win('cs-3c-anderson-cutts-coc', 'one_pm'), g('cs-3c-anderson-cutts-coc')), rs = piecesOf(win('cs-3c-anderson-cutts-coa', 'one_pm'), g('cs-3c-anderson-cutts-coa')); assert.equal(wf.k, null); assert.equal(wf.n, g('cs-3c-anderson-cutts-coc').count); assert.equal(rs.stand_in, false); assert.equal(rs.n, g('cs-3c-anderson-cutts-coa').count, 'no howitzer is among the five pieces the table gives Ross');
  assert.equal(win('cs-3c-anderson-cutts-cob', 'one_pm'), undefined, 'Patterson\'s battery has no window (the report does not say where it stood on the 3d)');
  // select type_not: every piece but those of the type named; a type the battery does not hold excludes nothing; the howitzer of a six-piece battery is the one piece left out (negative control: a type that is not named leaves all six)
  const six = { count: 6, types: [{ count: 3, type_id: '10pdr_parrott' }, { count: 1, type_id: null }, { count: 1, type_id: 'napoleon_12pdr_m1857' }, { count: 1, type_id: '12pdr_howitzer' }] };
  assert.deepEqual(piecesOf({ play_pieces: { select: 'type_not', type_id: '12pdr_howitzer', tier: 'plausible-procedural', basis: 'x' } }, six).k, [0, 1, 2, 3, 4]); assert.equal(piecesOf({ play_pieces: { select: 'type_not', type_id: '12pdr_howitzer', tier: 'plausible-procedural', basis: 'x' } }, six).of, 6);
  assert.equal(piecesOf({ play_pieces: { select: 'type_not', type_id: 'napoleon_12pdr_m1857', tier: 'plausible-procedural', basis: 'x' } }, { count: 4, types: [{ count: 4, type_id: '10pdr_parrott' }] }).n, 4, 'a type the battery does not hold leaves every piece');
  let cabN = 0; for (const b of KIDS('cs-1c-mclaws-cabell')) { const c = piecesOf(win(b, 'one_pm'), g(b)); assert.equal(c.k, null); assert.equal(c.n, g(b).count, b); assert.equal(c.stand_in, false); cabN += c.n; } assert.equal(cabN, 15, 'Cabell\'s four batteries serve the fifteen pieces of the battalion');
  const t = piecesOf(win('us-art-reserve-taft-5ny', 'one_pm'), g('us-art-reserve-taft-5ny')); assert.equal(t.n, 5); assert.equal(t.of, 6);
  // negative: no pieces named, no guns, an unheld type
  const W1 = KIDS('cs-1c-res-art-washington')[0]; assert.equal(piecesOf({ id: 'x' }, g(W1)), null); assert.equal(piecesOf(win(W1, 'one_pm'), null), null); assert.equal(piecesOf(win(W1, 'one_pm'), { count: 0 }), null);
  assert.equal(piecesOf({ play_pieces: { select: 'type', type_id: 'napoleon_12pdr_m1857', tier: 'documented', basis: 'x' } }, { count: 4, types: [{ count: 4, type_id: '10pdr_parrott' }] }).n, 0, 'a type the battery does not hold plays no piece');
  assert.equal(piecesOf({ play_pieces: { select: 'nonsense' } }, g(W1)), null);
});

test('the layer: each played battery serves at the start of its window and stands at its end, with its tier marks and its pieces on the event; nothing before it is on the field; the notes say "partly played"', async () => {
  const F = await fixture(), enter = id => F.L.events({ choices: {}, optionText: {} }).find(e => e.unit === id && e.type === 'enter').t;
  for (const [choices, SIG, UN] of [[{ 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' }, ONE, OWN], [{ 'CF-GUN-WASH-3JUL': 'two_pm', 'CF-GUN-UNION-CANNON-END': 'hunt' }, TWO, HUNT], [{}, TWO, HUNT]]) {
    const ch = { choices, optionText: {} }, ev = F.L.events(ch), rep = F.L.report(ch);
    for (const [fu, [a, b]] of Object.entries({ ...SIG, ...UN })) for (const u of (KIDS(fu).length ? KIDS(fu) : [fu])) {       // a battalion's window is played by each of its batteries (DEC-RECON-ROSTER-2)
      const mine = ev.filter(e => e.unit === u && e.type === 'activity' && e.t >= M(12, 0) && e.t <= M(16, 0) && (e.activity === 'serve_guns' || e.activity === 'stand') && e.window);
      assert.deepEqual(mine.map(e => [e.activity, e.t]), [['serve_guns', M(a[0], a[1])], ['stand', M(b[0], b[1])]], u + ' ' + JSON.stringify(choices));
      assert.ok(TIERS.includes(mine[0].tier) && TIERS.includes(mine[1].tier) && mine[0].sources.includes('OR27-GUNS'), 'the tier marks and the source key are on the events');
      assert.ok(M(a[0], a[1]) > enter(u), u + ': arrival is a march: the battery is on the field before it serves');
      if (PIECES[fu] && fu === u) assert.ok(mine[0].pieces && mine[0].pieces.n === PIECES[u].n && mine[0].pieces.of === PIECES[u].of && mine[0].pieces.stand_in === PIECES[u].stand_in, u);
      assert.equal(mine[1].pieces, undefined, 'the stand carries no pieces');
    }
    const partly = rep.activity_notes.filter(n => n.partly_played).map(n => n.unit).sort(); for (const u of ['cs-3c-pender-poague-albemarle', 'cs-3c-pender-poague-charlottenc', 'cs-3c-pender-poague-brooke', 'cs-3c-pender-poague-madisonms', 'us-art-reserve-taft-5ny']) assert.ok(partly.includes(u), u + ' is marked partly played');       // the Washington Artillery's companies play every piece they show present: not partly played (DEC-RECON-ROSTER-2)
    assert.ok(rep.activity_notes.some(n => n.unit === 'cs-3c-pender-poague-albemarle' && /3 of 4 pieces serve \(a stand-in/.test(n.partly_played)), 'the stand-in is named as one');
  }
});

test('the crowd: only the named pieces have a fire plan, the shots lie inside the window, none beyond the documented expenditure, the others stand', async () => {
  const F = await fixture(), cr = scenario(F, { 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' }), S = M(13, 0) * 60;
  const plansOf = ui => cr._segsOf(ui).filter(g => g.plan), shots = (ui, t0, t1) => cr._segsOf(ui).reduce((n, g, i, a) => n + (g.plan ? g.plan.shotsInWindow(Math.max(t0, g.t0), Math.min(t1, i + 1 < a.length ? a[i + 1].t0 : Infinity)) : 0), 0);
  const wash = 'cs-1c-res-art-washington', li = id => F.L.units.findIndex(u => u.id === id);
  // the four companies of the Washington Artillery: every piece each shows present fires inside 13:00 to 13:30 (eight pieces; the two howitzers held in reserve are drawn by no company), none before or after
  let washPieces = 0; for (const c of KIDS(wash)) for (let k = 0; k < F.world.units[li(c)].guns; k++) { washPieces++; const ui = crewUi(F, c, k), n = shots(ui, M(13, 0) * 60, M(13, 30) * 60); assert.ok(n > 5, `${c} piece ${k} fires in 13:00 to 13:30 (${n} shots)`); assert.equal(shots(ui, 0, M(13, 0) * 60), 0, 'no shot before the signal (an arrival is a march)'); assert.equal(shots(ui, M(13, 30) * 60, M(24, 0) * 60), 0, 'none after the printed end'); }
  assert.equal(washPieces, 8, 'the four companies draw eight pieces');
  const withPlan1 = id => { let n = 0; for (let k = 0; k < F.world.units[li(id)].guns; k++) if (shots(crewUi(F, id, k), M(13, 0) * 60, M(15, 0) * 60) > 0) n++; return n; }, withPlan = id => KIDS(id).length ? KIDS(id).reduce((t, c) => t + withPlan1(c), 0) : withPlan1(id);
  assert.equal(withPlan('cs-3c-pender-poague'), 10); assert.equal(withPlan('cs-3c-anderson-cutts'), 10); assert.equal(withPlan('cs-1c-mclaws-cabell'), 15); assert.equal(withPlan('cs-3c-res-art-mcintosh'), 15); assert.equal(withPlan('cs-1c-res-art-alexander-bath'), 4);
  for (const [id, n] of [['us-art-reserve-mcgilvery-5ma', 6], ['us-art-reserve-mcgilvery-15ny', 4], ['us-art-reserve-taft-2ct', 6], ['us-art-reserve-mcgilvery-pac', 3], ['us-art-reserve-mcgilvery-paf', 2], ['us-art-reserve-fitzhugh-6me', 4]]) assert.equal(withPlan(id), n, id + ': the pieces the layer shows present on 3 July (guns by date: Thompson\'s five are three of C and two of F) serve');
  // a played piece fires only inside its window (Poague: 13:00 to 15:00), and the men of the unselected pieces stand
  const poaDoc = (id, k) => crewUi(F, id, k);
  for (const [b, n] of [['cs-3c-pender-poague-albemarle', 3], ['cs-3c-pender-poague-charlottenc', 2], ['cs-3c-pender-poague-brooke', 3], ['cs-3c-pender-poague-madisonms', 2]]) {
    for (let k = n; k < F.world.units[li(b)].guns; k++) assert.equal(shots(poaDoc(b, k), M(12, 0) * 60, M(24, 0) * 60), 0, b + ' piece ' + k + ': the pieces beyond the ones the report puts in position (and the howitzers kept in rear) fire no shot');
    for (let k = 0; k < n; k++) { const ui = poaDoc(b, k); assert.equal(shots(ui, M(12, 0) * 60, M(13, 0) * 60), 0); assert.equal(shots(ui, M(15, 0) * 60, M(24, 0) * 60), 0); assert.ok(shots(ui, M(13, 0) * 60, M(15, 0) * 60) > 0, b + ' piece ' + k + ' fires in its window'); }
  }
  for (let k = 0; k < F.world.units[li('cs-3c-anderson-cutts-cob')].guns; k++) assert.equal(shots(poaDoc('cs-3c-anderson-cutts-cob', k), M(12, 0) * 60, M(24, 0) * 60), 0, 'Patterson\'s battery has no window: it fires no shot (negative control of the per-battery re-reading)');
  // the 5th New York: five pieces serve (the sixth burst) and its documented stock of 557 rounds is the bound: never above it, at the manuals' pace the 2 July windows have spent it before 13:30
  let total = 0; for (let k = 0; k < 6; k++) total += cr._segsOf(crewUi(F, 'us-art-reserve-taft-5ny', k)).reduce((n, g) => n + (g.plan ? g.plan.lastCycle(0) + 1 : 0), 0); assert.ok(total <= 557, 'rounds of the battery ' + total + ' <= 557 documented');
  void S; void plansOf;
});

test('the card line: the window\'s tier, the number of pieces that serve and the stand-in mark', () => {
  const w = { tier: 'inferred', start_tier: 'inferred', end_tier: 'inferred' };
  const t1 = gunCueText(w, { n: 10, of: 16, stand_in: true, tier: 'plausible-procedural' }); assert.match(t1, /Partly played: 10 of 16 pieces serve \(a stand-in, .*plausible.*not each piece\)/i); assert.match(t1, /start inferred, end inferred/);
  assert.match(gunCueText(w, { n: 8, of: 10, stand_in: false, tier: 'documented' }), /8 of 10 pieces serve \(named by the report, documented\); the others stand/);
  assert.match(gunCueText(w, { n: 15, of: 15, stand_in: false, tier: 'plausible-procedural' }), /Every piece present serves/);
});

// ------------------------------------------------------------------------------------------------------------------ negative controls (each of these must FAIL the guard it names)
test('negative control: a window with no quote, a tier mark removed, a window longer than its words, an alternative that is not selectable, a stand-in marked documented: the record check fails each', () => {
  const W = cannonWindows(REC), ok = W.find(w => w.id === 'GW-POAGUE-WYATT-3JUL-cannonade-1pm'), mut = f => { const c = JSON.parse(JSON.stringify(ok)); f(c); return checkWindow(c, REC.conflicts); };
  assert.deepEqual(checkWindow(ok, REC.conflicts), []);
  assert.ok(mut(c => { c.sources = []; }).some(e => /quote/.test(e)), 'no quote');
  assert.ok(mut(c => { delete c.start_tier; }).some(e => /tier mark/.test(e)), 'no tier mark');
  assert.ok(mut(c => { c.to_min += 120; }).some(e => /outside 13:00 to 15:00/.test(e)), 'a window longer than 15:00');
  assert.ok(mut(c => { c.alt = 'three_pm'; }).some(e => /not selectable/.test(e)), 'an alternative nobody can select');
  assert.ok(mut(c => { c.play_pieces.tier = 'documented'; }).some(e => /stand-in/.test(e)), 'a stand-in is never documented');
  const wash = W.find(w => w.id === 'GW-WASH-3JUL-signal-1pm'); assert.ok(wash.to_min - wash.from_min === 30 && wash.end_tier === 'plausible-procedural' && /LOWER BOUND/.test(wash.end_basis), 'the Washington end is the printed thirty minutes, a lower bound');
  const got = {}; for (const w of W) got[w.alt + '|' + fm(w)] = [w.from_min - D3, w.to_min - D3]; const stretched = { ...got, 'one_pm|cs-3c-pender-poague-albemarle': [13 * 60, 16 * 60] }; assert.notDeepEqual(stretched, got, 'the clock guard of the first test would fail on a window stretched to 16:00');
});

test('negative control: with the old state of the Washington window (`partial` set, no `play_pieces`) its companies play nothing and the note says partial; with `play_pieces` selecting a type the companies do not hold, no piece plays', async () => {
  const washW = r => r.gunRecord.windows.filter(w => w.rekeyed_from && w.rekeyed_from[0] === 'cs-1c-res-art-washington'), COMP = KIDS('cs-1c-res-art-washington'), ch = { choices: { 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' }, optionText: {} };
  const F0 = await fixture(r => { const c = JSON.parse(JSON.stringify(r)); for (const w of washW(c)) { delete w.play_pieces; w.partial = 'eight of ten pieces (the state before the re-keying)'; } return c; });
  for (const u of COMP) { assert.equal(F0.L.events(ch).filter(e => e.unit === u && e.window).length, 0, u + ': no events: recorded and not played'); assert.ok(F0.L.report(ch).activity_notes.some(n => n.unit === u && /partial/.test(n.skipped || '')), u); }
  const F1 = await fixture(r => { const c = JSON.parse(JSON.stringify(r)); for (const w of washW(c)) { w.partial = 'eight of ten pieces'; w.play_pieces = { select: 'type', type_id: '20pdr_parrott', tier: 'documented', basis: 'mutation' }; } return c; });
  for (const u of COMP) assert.equal(F1.L.events(ch).filter(e => e.unit === u && e.activity === 'serve_guns' && e.pieces && e.pieces.k.length === 0).length, 1, u + ': a type the battery does not hold selects no piece');
  const cr1 = scenario(F1, ch.choices); const n = (u, k) => cr1._segsOf(crewUi(F1, u, k)).filter(g => g.plan && g.t0 >= M(13, 0) * 60).length; assert.equal(COMP.reduce((t, u) => t + n(u, 0), 0), 0, 'no piece has a plan');
});

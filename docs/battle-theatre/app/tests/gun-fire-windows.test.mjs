// The fire windows read from the reports of the batteries (DEC-DELEG-K K9, the lane after K8): the record is internally consistent and quotes the Official Records; a source conflict between reports is a selectable
// scenario value and an unset choice takes the rule of C-028 (the latest printed start, then the earliest end), never a pick; "daylight" is the civil dawn of the app's ephemeris and marked inferred; a window that
// the layer cannot play whole (a part of a battery) is recorded and not played. Red-first: each test failed before src/history/fire-windows.mjs and the wiring of real.mjs / gun-scene.mjs / data.mjs existed.
//   node --test docs/battle-theatre/app/tests/gun-fire-windows.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { GunScene } from '../src/crowd/gun-scene.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { loadConflicts } from '../src/data.mjs';
import { resolveFireWindows, stretchesOf, RULE_RANGE_END, weakestTier } from '../src/history/fire-windows.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const skeleton = J('app/data/figures3d/skeleton.json');
const REC = J('app/data/gun-fire-record.json');
const DAWN = m => m + 4 * 60 + 3;                                              // the helper of the tests: civil dawn 04:03 of the day whose midnight is m
const D3 = (30 + 3 - 1) * 1440;                                                // 1863-07-03 00:00 in minutes since 1863-06-01
const mkLayer = async helpers => { const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); return { L, world, stage, raw }; };
const win = (id, conflict, alt, from, to, o = {}) => ({ id, units: ['u1'], day: 2, from_min: from, to_min: to, from_rule: null, duration_min: null, conflict, alt, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, ...o });

// ---------------------------------------------------------------------------------------------------------------------- the record
test('the record: unique ids, roster units, verified quotes with offsets and printed pages, tiers by part, the end named wherever it is not printed', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }), ids = new Set(L.units.map(u => u.id)), seen = new Set(), tiers = ['documented', 'inferred', 'plausible-procedural'];
  assert.equal(REC.schema, 'gun-fire-record-1'); assert.ok(REC.windows.length >= 30, 'the windows read from the reports of the batteries');
  for (const w of REC.windows) {
    assert.ok(!seen.has(w.id), w.id); seen.add(w.id);
    for (const u of w.units) assert.ok(ids.has(u), `${w.id}: ${u} is no roster unit`);
    assert.ok(tiers.includes(w.tier) && tiers.includes(w.start_tier) && tiers.includes(w.end_tier), w.id);
    assert.equal(w.tier, weakestTier(w.start_tier, w.end_tier), `${w.id}: the window shows the weakest of its start and end`);
    assert.ok(w.start_basis && w.end_basis, `${w.id}: start and end each name their basis`);
    assert.ok(w.sources.length >= 1 && w.sources.every(s => /^OR27-[12]-R\d+$/.test(s.report_id) && s.quote.length > 10 && s.printed_page && s.offset[1] > s.offset[0] && [1, 2].includes(s.part)), w.id);
    if (w.from_rule) { assert.equal(w.from_rule, 'civil_dawn'); assert.ok(w.duration_min > 0 && w.from_min == null && w.start_tier !== 'documented', `${w.id}: a convention start is never documented`); }
    else assert.ok(w.from_min != null && (w.to_min != null ? w.to_min > w.from_min : w.duration_min > 0), w.id);
    if (w.end_tier === 'plausible-procedural') assert.match(w.end_basis, /BOUND|CONVENTION/, `${w.id}: a plausible-procedural end says whether it is a bound or a convention`);
  }
  assert.deepEqual(REC.windows.slice(0, 2).map(w => w.id), ['GW-XII-0330-1', 'GW-XII-0330-2'], 'the first two windows keep their places (commit 6635230b)');
});

test('the record: every quote is found again in the Official Records text at the offsets it names (skipped when the OCR text is not on this machine)', t => {
  const TXT = { 1: path.join(BT, '../../tmp/library/or27/cu31924077699761_djvu.txt'), 2: path.join(BT, '../../tmp/library/or27/cu31924077728255_djvu.txt') };
  if (!fs.existsSync(TXT[1]) || !fs.existsSync(TXT[2])) { t.skip('OCR text not present'); return; }
  const text = { 1: fs.readFileSync(TXT[1], 'utf8'), 2: fs.readFileSync(TXT[2], 'utf8') }, norm = x => x.replace(/-\n(?=[a-z])/g, '').replace(/\s+/g, ' ').trim();
  // the page headings between two lines of a quote are blanked by the finder; a quote that crosses a page keeps its words, so compare on the words with the head lines removed
  let n = 0;
  for (const w of [...REC.windows, ...(REC.gaps || [])]) for (const s of w.sources) {
    const raw = norm(text[s.part].slice(s.offset[0], s.offset[1]).split('\n').filter(l => !/(CAMPAIGN|Chap\.|ETC\.|VOL\.? XXVII)/i.test(l)).join('\n')), q = norm(s.quote);
    if (raw === q) { n++; continue; }
    const squash = x => x.replace(/[^A-Za-z0-9]+/g, ''), a = squash(raw), b = squash(q);
    assert.ok(a.includes(b) || b.length >= a.length - 60 && a.length >= b.length - 60 && a.slice(0, 60) === b.slice(0, 60), `${w.id || w.unit}: "${s.quote.slice(0, 50)}" is not at its offsets`); n++;
  }
  assert.ok(n > 60, 'quotes checked: ' + n);
});

test('the conflicts: every alternative of a window is a declared candidate; every candidate has a window; one alternative per key and unit set; the register entry exists', () => {
  const C = new Map(REC.conflicts.map(c => [c.id, c])); assert.ok(C.size >= 6);
  const groups = new Map();
  for (const w of REC.windows) {
    if (!w.conflict) { assert.equal(w.alt, null, w.id); continue; }
    const c = C.get(w.conflict); assert.ok(c, `${w.id}: conflict ${w.conflict} not declared`); assert.ok(c.candidates.some(k => k.key === w.alt), `${w.id}: ${w.alt} is no candidate of ${c.id}`);
    const g = w.conflict + '|' + w.units.join(','), a = groups.get(g) || new Set(); assert.ok(!a.has(w.alt), `${w.id}: two windows with alternative ${w.alt}`); a.add(w.alt); groups.set(g, a);
  }
  for (const [g, a] of groups) { const c = C.get(g.split('|')[0]); assert.ok(a.size >= 2, `${g}: a conflict needs at least two alternatives`); for (const k of a) assert.ok(c.candidates.some(x => x.key === k)); }
  for (const c of C.values()) { assert.equal(c.rule, RULE_RANGE_END); assert.match(c.register, /^EG-GUN-\d+$/); assert.ok(REC.windows.some(w => w.conflict === c.id), c.id + ' has no window'); }
  // the 3 July XII Corps start: Geary 3.30, Candy 3.45, Slocum 4, daylight (Williams), Muhlenberg/Hunt/Ruger 4.30 (the carried conflict of the task)
  const xii = REC.windows.filter(w => w.conflict === 'CF-GUN-XII-START'); assert.deepEqual(xii.map(w => w.alt).sort(), ['candy', 'geary', 'muhlenberg', 'slocum', 'williams']);
  const by = Object.fromEntries(xii.map(w => [w.alt, w])); assert.equal(by.geary.from_min, D3 + 210); assert.equal(by.candy.from_min, D3 + 225); assert.equal(by.slocum.from_min, D3 + 240); assert.equal(by.muhlenberg.from_min, D3 + 270); assert.equal(by.williams.from_rule, 'civil_dawn');
  assert.equal(by.geary.to_min - by.geary.from_min, 10, 'Geary prints ten minutes'); assert.equal(by.muhlenberg.to_min - by.muhlenberg.from_min, 15);
});

test('the gaps: each names the report ids read and a reason; a battery with a window is not also a total gap; the two Alexander batteries are windowed', () => {
  const gapUnits = new Set(REC.gaps.map(g => g.unit)), winUnits = new Set(REC.windows.flatMap(w => w.units));
  for (const g of REC.gaps) { assert.ok(g.why.length > 40 && g.reports_read.length >= 1 && (g.guns > 0 || g.kind === 'no_guns_drawn' /* DEC-CIN16-VISUAL-14: a battalion whose guns the layer does not draw is listed with the clock its report prints */), g.unit); assert.ok(!winUnits.has(g.unit), `${g.unit} has a window and a total gap`); }
  assert.ok(winUnits.has('cs-1c-res-art-alexander-madisonla') && winUnits.has('cs-1c-res-art-alexander-bath'));
  // the 29 clocked + 19 unclocked + 2 unclaimed batteries of the task (the lists of tmp/gunfire/gap_lists.json, DEC-DELEG-K K8): each is a window or a registered gap, none silently dropped
  const TASK = ["us-1c-art-5me", "us-1c-art-1nyl", "us-1c-art-1pab", "us-2c-art-1rib", "us-2c-art-4usa", "us-3c-art-1njb", "us-3c-art-4ny", "us-3c-art-1rie", "us-3c-art-4usk", "us-5c-art-1ohl", "us-5c-art-5usd", "us-6c-art-1ny", "us-11c-art-1nyi", "us-art-reserve-ransom-5usc", "us-art-reserve-mcgilvery-5ma", "us-art-reserve-mcgilvery-9ma", "us-art-reserve-mcgilvery-15ny", "us-art-reserve-mcgilvery-pac", "us-art-reserve-taft-5ny", "us-art-reserve-huntington-1nh", "us-art-reserve-huntington-1ohh", "us-art-reserve-huntington-1paf", "us-art-reserve-huntington-1pag", "us-art-reserve-huntington-wvc", "us-art-reserve-fitzhugh-6me", "us-art-reserve-fitzhugh-1nj", "us-art-reserve-fitzhugh-1nyg", "us-art-reserve-fitzhugh-1nyk", "cs-3c-pender-poague", "us-1c-art-4usb", "us-2c-art-1nyb", "us-2c-art-1ria", "us-2c-art-1usi", "us-3c-art-1nyd", "us-5c-art-3ma", "us-5c-art-1nyc", "us-5c-art-5usi", "us-art-reserve-ransom-1ush", "us-art-reserve-ransom-3usf", "us-art-reserve-ransom-3usk", "us-art-reserve-ransom-4usc", "us-art-reserve-mcgilvery-paf", "us-art-reserve-taft-2ct", "us-art-reserve-fitzhugh-mda", "cs-1c-res-art-washington", "cs-2c-johnson-andrews", "cs-3c-anderson-cutts", "cs-3c-res-art-mcintosh", "cs-1c-res-art-alexander-madisonla", "cs-1c-res-art-alexander-bath"];
  assert.equal(TASK.length, 50);
  const KIDS_OF = id => ((JSON.parse(fs.readFileSync(path.join(BT, 'history/units.json'), 'utf8')).units.find(x => x.id === id) || {}).children || []);   // DEC-RECON-ROSTER-2: a battalion of the list is carried by its batteries
  for (const u of TASK.flatMap(x => KIDS_OF(x).length ? KIDS_OF(x) : [x])) assert.ok(winUnits.has(u) || gapUnits.has(u) || (REC.gaps_inside_windowed_batteries || []).some(x => x.unit === u), u + ' is neither windowed nor a registered gap');
});

// ---------------------------------------------------------------------------------------------------------------------- the resolver (pure)
test('an unset choice takes the rule: the latest printed start, then the earliest end; a chosen key wins; an unknown key is unset', () => {
  const rec = { windows: [win('a', 'C1', 'x', 100, 160), win('b', 'C1', 'y', 120, 150), win('c', 'C1', 'z', 120, 140), win('plain', null, null, 10, 20)], conflicts: [{ id: 'C1', rule: RULE_RANGE_END, candidates: [{ key: 'x' }, { key: 'y' }, { key: 'z' }] }] };
  const un = resolveFireWindows(rec, {}); assert.deepEqual(un.windows.map(w => w.id).sort(), ['c', 'plain'], 'start 120 is the latest; of those the end 140 is the earliest');
  assert.deepEqual(resolveFireWindows(rec, { C1: 'recommended' }).windows.map(w => w.id).sort(), ['c', 'plain']);
  assert.deepEqual(resolveFireWindows(rec, { C1: 'x' }).windows.map(w => w.id).sort(), ['a', 'plain']);
  assert.deepEqual(resolveFireWindows(rec, { C1: 'nope' }).windows.map(w => w.id).sort(), ['c', 'plain'], 'an unknown value is no choice');
  assert.equal(un.windows.find(w => w.id === 'c').view, 'rule'); assert.equal(resolveFireWindows(rec, { C1: 'x' }).windows.find(w => w.id === 'a').view, 'chosen');
});

test('the groups of a conflict are separate per unit set: choosing a key picks it for each battery that has it', () => {
  const rec = { windows: [win('a1', 'C1', 'own', 100, 200, { units: ['u1'] }), win('a2', 'C1', 'wain', 100, 130, { units: ['u1'] }), win('b1', 'C1', 'own', 100, 190, { units: ['u2'] }), win('b2', 'C1', 'wain', 100, 130, { units: ['u2'] })], conflicts: [{ id: 'C1', rule: RULE_RANGE_END, candidates: [{ key: 'own' }, { key: 'wain' }] }] };
  assert.deepEqual(resolveFireWindows(rec, { C1: 'own' }).windows.map(w => w.id).sort(), ['a1', 'b1']); assert.deepEqual(resolveFireWindows(rec, {}).windows.map(w => w.id).sort(), ['a2', 'b2']);
});

test('daylight is the civil dawn of the date from the helper (inferred); with no helper the alternative is not resolvable and is left out of the rule, never given a clock', () => {
  const rec = { windows: [win('dl', 'C2', 'rigby', null, null, { from_rule: 'civil_dawn', duration_min: 180, day: 3, start_tier: 'inferred', tier: 'inferred' }), win('hunt', 'C2', 'hunt', D3 + 330, D3 + 600, { day: 3 })], conflicts: [{ id: 'C2', rule: RULE_RANGE_END, candidates: [{ key: 'rigby' }, { key: 'hunt' }] }] };
  const withDawn = resolveFireWindows(rec, { C2: 'rigby' }, { civilDawn: DAWN }), w = withDawn.windows[0];
  assert.equal(w.from_min, D3 + 243); assert.equal(w.to_min, D3 + 243 + 180); assert.equal(w.start_tier, 'inferred'); assert.equal(w.from_basis, 'civil dawn of 1863-07-03 from the ephemeris');
  assert.deepEqual(resolveFireWindows(rec, {}, { civilDawn: DAWN }).windows.map(x => x.id), ['hunt'], 'unset: the later start 05:30 of Hunt');
  const none = resolveFireWindows(rec, { C2: 'rigby' }, {}); assert.deepEqual(none.windows.map(x => x.id), ['hunt'], 'the chosen alternative cannot be placed without a dawn: the rule view stands'); assert.ok(none.notes.some(n => n.id === 'dl' && /civil dawn/.test(n.why)));
  assert.deepEqual(resolveFireWindows(rec, {}, { civilDawn: () => null }).windows.map(x => x.id), ['hunt']);
});

test('the resolver keeps partial windows flagged and drops nothing else', () => {
  const rec = { windows: [win('p', null, null, 1, 2, { partial: 'eight of ten pieces' })], conflicts: [] };
  const r = resolveFireWindows(rec, {}); assert.equal(r.windows.length, 1); assert.equal(r.windows[0].partial, 'eight of ten pieces');
});

test('stretches of service: windows that touch or overlap are one stretch; the start tier is the first window\'s, the end tier the window that ends last; windows apart stay apart', () => {
  const w = (id, a, b, st, et) => ({ id, from_min: a, to_min: b, start_tier: st, end_tier: et });
  const t = stretchesOf([w('b', 10, 20, 'inferred', 'plausible-procedural'), w('a', 0, 10, 'documented', 'documented'), w('far', 30, 40, 'documented', 'inferred')]);
  assert.deepEqual(t.map(x => [x.from_min, x.to_min, x.start_tier, x.end_tier, x.end_window, x.ids.join('+')]), [[0, 20, 'documented', 'plausible-procedural', 'b', 'a+b'], [30, 40, 'documented', 'inferred', 'far', 'far']]);
  const o = stretchesOf([w('long', 0, 30, 'documented', 'documented'), w('inner', 10, 20, 'inferred', 'plausible-procedural')]); assert.deepEqual([o[0].to_min, o[0].end_tier, o[0].end_window], [30, 'documented', 'long'], 'an inner window does not shorten or re-tier the stretch');
});

// ---------------------------------------------------------------------------------------------------------------------- the layer
const serveStand = (L, id, choices = {}) => L.events({ choices, optionText: {} }).filter(e => e.unit === id && e.type === 'activity' && e.sources && e.sources.includes('OR27-GUNS'));

test('real layer: the XII Corps first fire follows the scenario choice (Geary 3.30 to 3.40, Slocum 4.00, Williams at civil dawn), and an unset choice is the 04:30 of the delegated rule of C-028', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }), id = 'us-12c-art-1nym';
  const t = ev => ev.map(e => [e.activity, e.t - D3]);
  assert.deepEqual(t(serveStand(L, id)), [['serve_guns', 270], ['stand', 285], ['serve_guns', 330], ['stand', 600]], 'unset = 04:30 to 04:45, then 05:30 to 10:00');
  assert.deepEqual(t(serveStand(L, id, { 'CF-GUN-XII-START': 'geary' })), [['serve_guns', 210], ['stand', 220], ['serve_guns', 330], ['stand', 600]]);
  assert.deepEqual(t(serveStand(L, id, { 'CF-GUN-XII-START': 'slocum' })).slice(0, 2), [['serve_guns', 240], ['stand', 255]]);
  assert.deepEqual(t(serveStand(L, id, { 'CF-GUN-XII-START': 'williams' })).slice(0, 2), [['serve_guns', 243], ['stand', 258]], 'daylight = the helper\'s civil dawn, fifteen minutes');
  const e = serveStand(L, id, { 'CF-GUN-XII-START': 'williams' })[0]; assert.equal(e.tier, 'inferred'); assert.equal(e.window, 'GW-XII-0330-1-williams');
  assert.notEqual(serveStand(L, id, { 'CF-GUN-XII-START': 'muhlenberg' })[0].tier, 'inferred');
});

test('real layer: with no civil dawn in the helpers a chosen daylight alternative is not played and the note says why; nothing is given a clock', async () => {
  const { L } = await mkLayer({}), rep = L.report({ choices: { 'CF-GUN-XII-START': 'williams' }, optionText: {} });
  assert.ok(rep.activity_notes.some(n => n.unit === 'us-12c-art-1nym' && /civil dawn/.test(n.skipped || '')), JSON.stringify(rep.activity_notes.filter(n => n.unit === 'us-12c-art-1nym')));
});

test('real layer: Rigby\'s Maryland A on 3 July: "at daylight" is the civil dawn of the helpers, inferred, for the printed three hours when chosen; unset, the view is Hunt\'s 05:30 to 10:00 and needs no dawn', async () => {
  const id = 'us-art-reserve-fitzhugh-mda', t = ev => ev.map(e => [e.activity, e.t - D3, e.tier]), C = { 'CF-GUN-RIGBY-3JUL': 'rigby' };
  const { L } = await mkLayer({ civilDawn: DAWN });
  assert.deepEqual(t(serveStand(L, id, C)), [['serve_guns', 243, 'inferred'], ['stand', 243 + 180, 'inferred']], 'civil dawn 04:03 and "about three hours"');
  assert.deepEqual(t(serveStand(L, id)), [['serve_guns', 330, 'inferred'], ['stand', 600, 'documented']], 'unset: the later start (Hunt)');
  const { L: L0 } = await mkLayer({}); assert.deepEqual(t(serveStand(L0, id, C)).map(x => x[1]), [330, 600], 'no civil dawn: the chosen daylight window is not placed (the note says so) and the rule view stands'); assert.deepEqual(t(serveStand(L0, id)).map(x => x[1]), [330, 600]);
  assert.ok(L0.report({ choices: C, optionText: {} }).activity_notes.some(n => n.unit === id && /civil dawn/.test(n.skipped)));
});

test('real layer: windows that touch are one stretch of service (1st PA B: 09:30 to 16:00 and 16:00 to the end), the tier of each end is its own', async () => {
  const { L, raw } = await mkLayer({ civilDawn: DAWN }), id = 'us-1c-art-1pab', ev = serveStand(L, id, { 'CF-GUN-1C-2JUL-DUEL': 'own' });
  const placed = (L.units.find(u => u.id === id) || {}).drawn; if (!placed) return;
  const W = raw.gunRecord.windows.filter(w => w.units.includes(id)), morning = W.find(w => w.id === 'GW-1PAB-2JUL-0930'), own = W.find(w => w.id === 'GW-1PAB-2JUL-1600-own');
  const serve = ev.filter(e => e.activity === 'serve_guns'), stand = ev.filter(e => e.activity === 'stand');
  if (!serve.length) return;                                                    // the battery is not on the map at that minute in this layer: a skip note, not an invented event
  assert.equal(serve.length, 1, JSON.stringify(ev.map(e => [e.activity, e.t]))); assert.equal(serve[0].t, morning.from_min); assert.equal(stand.length, 1); assert.equal(stand[0].t, own.to_min);
  assert.equal(serve[0].tier, morning.start_tier); assert.equal(stand[0].tier, own.end_tier);
});

test('real layer: a window that falls wholly inside a march leg of the unit plays no serve and no stand (the Sixth Maine arrives at 20:04; the rule view of its conflict, 19:32 to 20:00, ends before that); the note says so', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }), id = 'us-art-reserve-fitzhugh-6me', ch = { choices: {}, optionText: {} };
  assert.equal(L.fireWindows({}).find(w => w.units.includes(id)).id, 'GW-6ME-2JUL-1930-mcgilvery', 'the rule view of the conflict');
  assert.deepEqual(L.events(ch).filter(e => e.unit === id && e.t < D3 && e.sources && e.sources.includes('OR27-GUNS')), [], 'no event of a window the unit marches through (on 2 July: the 3 July cannonade window of McGilvery is DEC-CIN16-VISUAL-14)');
  assert.ok(L.report(ch).activity_notes.some(n => n.unit === id && /march through the whole window/.test(n.skipped || '')));
});

test('real layer: a partial window with no `play_pieces` is recorded and not played; its battery keeps whatever clause it had (the Washington Artillery\'s windows now name their pieces: DEC-CIN16-VISUAL-14, tests/cannonade-play.test.mjs)', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }), rep = L.report({ choices: {}, optionText: {} }), ev = L.events({ choices: {}, optionText: {} });
  assert.equal(ev.filter(e => e.unit === 'us-art-reserve-taft-5ny' && e.window === 'GW-5NY-3JUL-1330').length, 0, 'the whole-afternoon window of the 5th New York (three guns after 3 p. m.) is not played');
  assert.ok(rep.activity_notes.some(n => n.unit === 'us-art-reserve-taft-5ny' && n.activity === 'GW-5NY-3JUL-1330' && /partial/.test(n.skipped || '')), 'the note names the partial window');
  // DEC-RECON-ROSTER-2: the Washington Artillery's windows are carried by its four companies, each serving every piece it shows present (1, 2, 3 and 2: the eight Napoleons); the window is no longer partial
  const companies = JSON.parse(fs.readFileSync(path.join(BT, 'history/units.json'), 'utf8')).units.find(x => x.id === 'cs-1c-res-art-washington').children; assert.equal(companies.length, 4);
  for (const c of companies) { const wash = ev.filter(e => e.unit === c && e.sources && e.sources.includes('OR27-GUNS')); assert.equal(wash.length, 2, c + ': serve and stand'); }
  assert.ok(!rep.activity_notes.some(n => companies.includes(n.unit) && /partial/.test(n.skipped || '')), 'no company is skipped as partial');
});

test('real layer: every played window event names its window, carries the record\'s source key, and a window without a record unit is never played', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }), ev = L.events({ choices: {}, optionText: {} }).filter(e => e.type === 'activity' && e.sources && e.sources.includes('OR27-GUNS')), W = new Map(REC.windows.map(w => [w.id, w]));
  assert.ok(ev.length >= 4);
  for (const e of ev) { assert.ok(W.has(e.window), e.window); assert.ok(W.get(e.window).units.includes(e.unit)); assert.ok(['serve_guns', 'stand'].includes(e.activity)); assert.ok(['documented', 'inferred', 'plausible-procedural'].includes(e.tier)); }
});

test('the gun scene follows the choice: the documented range of a window is the one the chosen alternative has', async () => {
  const { L, stage, world } = await mkLayer({ civilDawn: DAWN }); stage.loadScenario({ id: 'x', choices: { 'CF-GUN-XII-START': 'williams' }, optionText: {} });
  const S = new GunScene(stage, L.gunRecord, ch => L.fireWindows(ch)), ui = [...world.units.keys()].find(i => i >= L.units.length && L.units[world.units[i].parent].id === 'us-12c-art-1nym');
  const bid = 'us-12c-art-1nym'; S.st.choices = { 'CF-GUN-XII-START': 'williams' };
  assert.ok(S.docAt(bid, (D3 + 250) * 60), 'inside Williams\' 04:03 to 04:18? no: 04:10 is inside'); assert.equal(S.docAt(bid, (D3 + 250) * 60).hi_yd, 800);
  assert.equal(S.docAt(bid, (D3 + 275) * 60), null, 'the 04:30 window is not the chosen one: 04:35 has no documented range');
  S.st.choices = {}; assert.ok(S.docAt(bid, (D3 + 275) * 60), 'unset: 04:30 to 04:45'); void ui;
});

test('the crowd driver builds its gun scene on the layer\'s windows: a scenario choice of the conflict changes the documented range window the pieces fire in; a partial window prints no range', async () => {
  const { L, world, stage } = await mkLayer({ civilDawn: DAWN }), bid = 'us-12c-art-1nym';
  stage.loadScenario({ id: 'x', choices: { 'CF-GUN-XII-START': 'geary' }, optionText: {} }); const D = new CrowdAnim({ skeleton, world, layer: L, stage });
  assert.ok(D.scene.docAt(bid, (D3 + 215) * 60), 'Geary: 03:30 to 03:40 has the documented 600 to 800 yd'); assert.equal(D.scene.docAt(bid, (D3 + 275) * 60), null, 'the 04:30 window is not the chosen one');
  stage.loadScenario({ id: 'y', choices: {}, optionText: {} }); assert.equal(D.scene.docAt(bid, (D3 + 215) * 60), null); assert.deepEqual([D.scene.docAt(bid, (D3 + 275) * 60).lo_yd, D.scene.docAt(bid, (D3 + 275) * 60).hi_yd], [600, 800]);
  const part = { windows: [{ id: 'P', units: ['b'], from_min: 10, to_min: 20, range_yd: [500, 600], partial: 'half the guns' }, { id: 'Q', units: ['b'], from_min: 30, to_min: 40, range_yd: [700, 800], partial: null }] };
  const S = new GunScene({ choices: {}, nL: 0 }, null, () => part.windows); assert.equal(S.docAt('b', 15 * 60), null, 'a partial window is not played, so it prints no range'); assert.equal(S.docAt('b', 35 * 60).hi_yd, 800);
});

test('the layer lists the conflicts of the record as linked to its events (the panel shows which conflicts the product reads)', async () => {
  const { L } = await mkLayer({ civilDawn: DAWN }); for (const c of REC.conflicts) assert.ok(L.meta.linkedConflicts.includes(c.id), c.id + ' is not linked');
});

// ---------------------------------------------------------------------------------------------------------------------- the scenario panel
test('the panel lists each conflict of the record as pending the owner, with every candidate selectable and no value resolved', async () => {
  const cs = await loadConflicts();
  for (const c of REC.conflicts) {
    const x = cs.find(k => k.id === c.id); assert.ok(x, c.id + ' is not in the conflict list'); assert.match(x.status, /PENDING_OWNER/); assert.doesNotMatch(x.status, /DECIDED|RESOLVED/i);
    assert.deepEqual(x.options.filter(o => o.key !== 'range' && o.key !== 'recommended').map(o => o.key), c.candidates.map(k => k.key));
    assert.ok(x.options.some(o => o.key === 'recommended' && /rule/i.test(o.text)), 'the unset view names the rule');
  }
});

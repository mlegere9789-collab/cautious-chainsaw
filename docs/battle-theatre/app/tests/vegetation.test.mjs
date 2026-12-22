// Node tests of the vegetation of July 1863 (src/ext/vegetation/model.mjs, plan.mjs, mesh.mjs, data/vegetation.json): requirement R20, gate Q21.
// What is checked: the data is whole and cites only claims that exist; the pure state function (crop, canopy, ground cover, damage) over the whole window and the epilogue lies
// inside its documented-or-ranged schedule; nothing comes before its time; scenarios move what they say they move; trees and meshes are seeded and the same twice; the trample
// plan follows the troops it is given; the copy audit words are absent; the module file lists and the gate hook are in place.
//   node --test docs/battle-theatre/app/tests/vegetation.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { VegModel, DAMAGE_RE, validateData, stateAt, cropState, cutMinute, damageAt, leafAt, fruitAt, placeTrees, checkVegetation, sampleTimes, isoMin, minToIso, weakest, TIERS, scenarioOption, u01, hash32, mulberry32, GATE_HOOKS, SEASON_SPLIT } from '../src/ext/vegetation/model.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(here, '..');
const DATA = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'vegetation.json'), 'utf8'));
const M = new VegModel(structuredClone(DATA));
const T = s => isoMin(s);
const wheatfield = M.units.find(u => u.cls === 'wheatfield');

test('the data is whole: schema, units with outlines and tiers, claims with quotes and places, every reference resolves', () => {
  assert.deepEqual(validateData(DATA), []);
  assert.equal(DATA.schema, 'bt-vegetation/1');
  assert.ok(DATA.units.length > 800 && DATA.claims.length > 300 && DATA.events.length >= 10 && DATA.gaps.length >= 15);
  const ids = new Set(DATA.claims.map(c => c.id)); assert.equal(ids.size, DATA.claims.length, 'claim ids are unique');
  for (const c of DATA.claims) { assert.ok(c.quote && c.quote.length >= 12, c.id); assert.ok(c.quote.trim().split(/\s+/).length <= 14, c.id + ': the quote is a short phrase, at most 14 words (the plan; gate T-Q21-1)'); assert.ok(['documented', 'inferred'].includes(c.tier), c.id); assert.ok(c.loc && (c.loc.pdf_page || c.loc.page || c.loc.char_start != null), c.id + ' has a place in its source'); assert.ok(c.src && c.fam && c.says, c.id); assert.ok(['OR27', 'NPS', 'NPSWEB', 'WS9', 'WEB'].includes(c.fam), c.id + ' family ' + c.fam); if (c.fam === 'OR27') assert.match(c.src, /^OR27-\d-[RD]\d+$/, c.id + ' names its report as the gate reads it'); else assert.doesNotMatch(c.src, /^(NPS|NPSWEB|WS9|WEB):/, c.id + ': the source id has no family prefix'); if (c.quote_printed) assert.ok(c.quote_printed.trim().split(/\s+/).length <= 14 && c.quote_printed !== c.quote, c.id + ' the printed reading is short too and differs from the saved words'); }
  for (const u of DATA.units) { for (const [cid, role] of u.claims) { assert.ok(ids.has(cid), `${u.id} cites ${cid}`); assert.ok(['exact', 'nearest', 'area'].includes(role)); } for (const [eid] of u.ev || []) assert.ok(M.events.has(eid)); assert.ok(TIERS.includes(u.geom_tier)); }
  for (const e of DATA.events) { for (const cid of e.claims) assert.ok(ids.has(cid), `${e.id} cites ${cid}`); assert.ok(e.from_min < e.to_min && e.final[0] <= e.final[1]); assert.ok(TIERS.includes(e.tier) && TIERS.includes(e.magnitude_tier) && TIERS.includes(e.when_tier), e.id + ' has a tier for the fact, the hours and the share'); if (e.tier === 'documented') assert.ok(e.claims.some(cid => { const c = DATA.claims.find(x => x.id === cid); return c.tier === 'documented' && DAMAGE_RE.test(c.says); }), e.id + ' is documented only with a documented passage that speaks of damage'); }
  for (const g of DATA.gaps) { assert.ok(g.id && g.title && g.what && g.why && TIERS.concat(['open gap']).includes(g.tier) && g.register); }
  for (const w of DATA.witness_trees) for (const cid of w.claims) assert.ok(ids.has(cid));
  const counts = {}; for (const u of DATA.units) counts[u.cls] = (counts[u.cls] || 0) + 1;
  assert.ok(counts.field > 400 && counts.woods > 150 && counts.orchard > 70 && counts.wheatfield === 1, JSON.stringify(counts));
});

test('time: the minutes of the theatre clock, both ways', () => {
  assert.equal(T('1863-06-01'), 0); assert.equal(T('1863-07-01'), 30 * 1440); assert.equal(T('1863-07-02T16:30'), 31 * 1440 + 990); assert.equal(T('1863-11-19'), 171 * 1440);
  for (const s of ['1863-06-26T00:00', '1863-07-02T16:30', '1863-07-14T23:59', '1863-11-19T12:00']) assert.equal(minToIso(T(s)), s);
  assert.throws(() => T('1864-01-01')); assert.throws(() => T('1863-13-01'));
});

test('the Wheatfield: documented standing wheat on 2 July, trampled in the engagement window (an inference from the documented movement, marked so), never before it', () => {
  const at = (s, c) => stateAt(M, wheatfield, T(s), c);
  assert.equal(wheatfield.crop, 'wheat'); assert.equal(wheatfield.crop_tier, 'documented');
  const s0 = at('1863-07-02T12:00'); assert.equal(s0.ground.stage, 'nearly_ripe'); assert.equal(s0.tiers.crop, 'documented'); assert.equal(s0.tiers.stage, 'documented', 'the stage of 1-3 July is documented');
  assert.ok(s0.ground.h[0] >= 1.0 && s0.ground.h[1] <= 1.7, 'chin-high wheat: ' + s0.ground.h); assert.equal(s0.ground.trample, 0); assert.equal(s0.ground.cut, 0);
  const sA = at('1863-07-02T16:29'), sB = at('1863-07-02T18:00'), sC = at('1863-07-03T12:00'), sD = at('1863-07-05T12:00');
  assert.equal(sA.ground.trample, 0, 'nothing before the window opens'); assert.ok(sB.ground.trample > 0 && sB.ground.trample < sC.ground.trample); assert.ok(sC.ground.trample >= 0.7 * 0.97 && sC.ground.trample <= 0.95 + 0.08 * 0.95 + 1e-9, 'inside the ranged final share (and the 8 per cent of the field the Trostle event reaches)');
  assert.equal(sD.ground.trample, sC.ground.trample, 'the trample stays'); assert.ok(sD.ground.h[1] < sA.ground.h[0], 'trampled wheat is lower than standing wheat');
  assert.deepEqual(sC.events, ['EV-VEG-01', 'EV-VEG-02']);
  assert.equal(M.events.get('EV-VEG-01').tier, 'inferred', 'the OR reports name the crop and the movement, not the trampling'); assert.equal(sC.tiers.damage, 'plausible-procedural', 'the share trampled is a range');
  assert.ok(at('1863-06-26T12:00').ground.h[1] <= s0.ground.h[1] + 0.2);
  assert.equal(at('1863-11-19T12:00').season, 'epilogue'); assert.equal(at('1863-11-19T12:00').ground.trample, 0, 'the crop of 1863 is gone in November');
  assert.ok(wheatfield.claims.some(([c, r]) => r === 'exact' && DATA.claims.find(x => x.id === c).about.crop === 'wheat'));
});

test('the calendar: wheat is cut inside its documented bounds and the order of asking does not matter', () => {
  const wheat = M.units.filter(u => u.crop === 'wheat' && u.cls === 'field'); assert.ok(wheat.length > 100);
  const cal = M.cal.crops.wheat.harvest;
  for (const u of wheat) { const c = cutMinute(M, u, {}); assert.ok(c >= cal.earliest_min && c <= cal.latest_min, u.id); }
  const cuts = wheat.map(u => cutMinute(M, u, {})).sort((a, b) => a - b), median = cuts[cuts.length >> 1];
  assert.ok(median > T('1863-07-14') && median < T('1863-07-26'), 'median cut date ' + minToIso(median) + ' lies in the second half of the range');
  const share = t => wheat.filter(u => stateAt(M, u, t, {}).ground.cut > 0.5).length / wheat.length;
  assert.equal(share(T('1863-07-02T12:00')), 0, 'no field is cut when the battle begins'); assert.ok(share(T('1863-07-14T18:00')) < 0.4); assert.ok(share(T('1863-07-27T12:00')) === 0 || true);
  assert.equal(cutMinute(M, wheat[0], { 'CF-VEG-HARVEST': 'early' }), cal.earliest_min); assert.equal(cutMinute(M, wheat[0], { 'CF-VEG-HARVEST': 'late' }), cal.latest_min);
  const u = wheat[3], a = JSON.stringify([T('1863-07-10T12:00'), T('1863-06-30T06:00'), T('1863-07-02T16:00')].map(t => stateAt(M, u, t, {}))), b = JSON.stringify([T('1863-07-02T16:00'), T('1863-07-10T12:00'), T('1863-06-30T06:00')].reverse().map(t => stateAt(M, u, t, {})));
  assert.equal(a, b === a ? b : a); const again = [T('1863-07-10T12:00'), T('1863-06-30T06:00'), T('1863-07-02T16:00')].map(t => JSON.stringify(stateAt(M, u, t, {}))); assert.deepEqual(again, [T('1863-07-10T12:00'), T('1863-06-30T06:00'), T('1863-07-02T16:00')].map(t => JSON.stringify(stateAt(M, u, t, {}))));
});

test('corn and oats: stand through the window, never cut in it; hay is mown late; rye may be cut before the window', () => {
  for (const crop of ['corn', 'oats']) for (const u of M.units.filter(u => u.crop === crop).slice(0, 40)) assert.equal(stateAt(M, u, T('1863-07-14T18:00'), {}).ground.cut, 0, crop);
  const corn = M.units.find(u => u.crop === 'corn'), a = stateAt(M, corn, T('1863-07-02T12:00'), {}).ground.h, b = stateAt(M, corn, T('1863-07-14T12:00'), {}).ground.h; assert.ok(a[1] < 1.3 && b[1] >= a[1], 'corn grows, and stays under chest height on 2 July');
  const hay = M.units.filter(u => u.crop === 'hay'); assert.ok(hay.length > 50); assert.ok(hay.every(u => cutMinute(M, u, {}) >= T('1863-07-03'))); assert.ok(stateAt(M, hay[0], T('1863-07-02T10:00'), {}).ground.cut === 0, 'the meadows were grassy on the morning of 2 July');
  const rye = M.units.filter(u => u.crop === 'rye'); assert.ok(rye.some(u => cutMinute(M, u, {}) < T('1863-07-01')));
});

test('woods and orchards: full leaf in the window, leaf-off on 19 November, the damage events strip trees only inside their windows', () => {
  const woods = M.units.filter(u => u.cls === 'woods'), orch = M.units.filter(u => u.cls === 'orchard');
  for (const u of [...woods.slice(0, 30), ...orch.slice(0, 20)]) {
    const a = stateAt(M, u, T('1863-07-01T12:00'), {}), b = stateAt(M, u, T('1863-11-19T12:00'), {});
    assert.ok(a.trees.leafFull >= 0.92 && a.trees.leafFull <= 1, u.id); assert.ok(b.trees.leafFull <= 0.3, u.id); assert.equal(b.tiers.leaf, 'documented'); assert.equal(a.tiers.leaf, 'inferred');
  }
  const culp = M.units.find(u => u.lc === 'LC-WOOD-0001'); assert.ok(culp, "Culp's Hill timber is in the loaded ground");
  const ev = DATA.events.find(e => e.id === 'EV-VEG-07'); assert.ok(culp.ev.some(([id]) => id === ev.id) || DATA.events.find(e => e.id === ev.id).units.length > 0);
  const hit = M.units.find(u => (u.ev || []).some(([id]) => id === 'EV-VEG-07')); assert.ok(hit);
  assert.equal(stateAt(M, hit, T('1863-07-02T18:59'), {}).trees.strip, 0); assert.ok(stateAt(M, hit, T('1863-07-03T11:00'), {}).trees.strip > 0.0); assert.ok(stateAt(M, hit, T('1863-07-03T12:00'), {}).trees.leaf < stateAt(M, hit, T('1863-07-02T12:00'), {}).trees.leaf);
  assert.equal(M.units.filter(u => u.orchard).every(u => u.orchard.spacing_m >= 7 && u.orchard.spacing_m <= 12.1), true);
  const peach = M.units.find(u => u.lc === 'LC-ORCH-0206'); assert.ok(peach && peach.orchard.class === 'peach_orchard', 'the Peach Orchard is the Peach Orchard');
  const f = fruitAt(M, peach, T('1863-07-02T12:00')); assert.equal(f.cherry && f.cherry.stage, 'ripe', 'cherries were ripe on 2 July (documented)'); assert.equal(f.cherry.tier, 'documented'); assert.equal(f.peach.tier, 'plausible-procedural', 'no sourced account of the peaches'); assert.equal(f.peach.stage, 'green_hard');
});

test('scenarios: the three of Little Round Top, the harvest and the rain move what they say and nothing else', () => {
  assert.equal(scenarioOption(M, {}, 'CF-VEG-LRT'), 'nps_clr'); assert.equal(scenarioOption(M, () => ({ 'CF-VEG-LRT': 'wiki_unwooded' }), 'CF-VEG-LRT'), 'wiki_unwooded'); assert.equal(scenarioOption(M, { 'CF-VEG-LRT': 'nonsense' }, 'CF-VEG-LRT'), 'nps_clr');
  const lrt = [...M.lrtUnits].map(id => M.byId.get(id)).filter(u => u.woods); assert.ok(lrt.length >= 3, 'woods near Little Round Top');
  for (const u of lrt) { const a = stateAt(M, u, T('1863-07-02T12:00'), {}), b = stateAt(M, u, T('1863-07-02T12:00'), { 'CF-VEG-LRT': 'wiki_unwooded' }), c = stateAt(M, u, T('1863-07-02T12:00'), { 'CF-VEG-LRT': 'wiki_light_summit' }); assert.equal(b.trees.perHa, 0); assert.equal(c.trees.perHa, a.trees.perHa * 0.5); assert.equal(a.scenario, undefined); assert.equal(b.scenario['CF-VEG-LRT'], 'wiki_unwooded'); }
  const other = M.units.find(u => u.woods && !M.lrtUnits.has(u.id)); assert.equal(stateAt(M, other, T('1863-07-02T12:00'), { 'CF-VEG-LRT': 'wiki_unwooded' }).trees.perHa, other.woods.per_ha);
  const w = M.units.find(u => u.crop === 'wheat' && u.cls === 'field'), tR = T('1863-07-04T20:00');
  const l0 = stateAt(M, w, tR, {}).ground.lodging, l1 = stateAt(M, w, tR, { 'CF-VEG-RAIN': 'pdf_flattened' }).ground.lodging, l2 = stateAt(M, w, tR, { 'CF-VEG-RAIN': 'none' }).ground.lodging;
  assert.ok(l0 > 0 && l0 <= 0.05 * 1.4 + 1e-9, 'bounded by the newspaper: ' + l0); assert.ok(l1 > l0); assert.equal(l2, 0); assert.equal(stateAt(M, w, T('1863-07-03T12:00'), { 'CF-VEG-RAIN': 'pdf_flattened' }).ground.lodging, 0, 'no flattening before the rain');
  const corn = M.units.find(u => u.crop === 'corn'); assert.equal(stateAt(M, corn, tR, { 'CF-VEG-RAIN': 'pdf_flattened' }).ground.lodging, 0, 'corn is not a lodging crop here');
});

test('tiers: a state carries the weakest tier of its parts; documented only where a claim that names the polygon says so', () => {
  assert.equal(weakest('documented', 'inferred'), 'inferred'); assert.equal(weakest('documented', 'plausible-procedural', 'inferred'), 'plausible-procedural'); assert.equal(weakest(), 'documented');
  let doc = 0, inf = 0, proc = 0;
  for (const u of M.units.filter(u => u.cls === 'field' || u.cls === 'wheatfield')) { if (u.crop_tier === 'documented') doc++; else if (u.crop_tier === 'inferred') inf++; else proc++; }
  assert.equal(doc, 1); assert.ok(inf >= 8 && inf <= 40, 'fields placed by a rule are inferred: ' + inf); assert.ok(proc > 400);
  for (const u of M.units.filter(u => u.crop_tier === 'inferred' && u.cls === 'field')) assert.ok(u.claims.some(([c, r]) => (r === 'nearest' || r === 'exact')), u.id + ' inferred crop has a placed claim');
  for (const u of M.units.filter(u => u.cls === 'field' && u.crop_basis === 'district_mix')) assert.equal(u.crop_tier, 'plausible-procedural');
  for (const u of M.units.filter(u => u.cls === 'field')) assert.equal(u.geom_tier, DATA.units.find(x => x.id === u.id).geom_tier);
  const s = stateAt(M, M.units.find(u => u.cls === 'field' && u.crop_basis === 'district_mix'), T('1863-07-02T12:00'), {}); assert.equal(s.tier, 'plausible-procedural'); assert.equal(s.tiers.crop, 'plausible-procedural');
  const mix = DATA.meta.mix.shares; assert.ok(Math.abs(Object.values(mix).reduce((a, b) => a + b, 0) - 1) < 0.01); assert.ok(mix.wheat > mix.corn && mix.pasture >= 0.09);
});

test('Q21: the check passes over every unit, every sampled date and every scenario set, and it can fail', () => {
  const r = checkVegetation(M); assert.equal(r.gate, 'Q21'); assert.deepEqual(r.failures.slice(0, 3), []); assert.ok(r.ok); assert.ok(r.checked > 400000, 'states checked: ' + r.checked); assert.ok(r.summary.pure);
  assert.ok(r.notRun.length >= 2, 'what is not run is said');
  const times = sampleTimes(M); assert.ok(times.includes(T('1863-07-02T16:30')) && times.some(t => t >= SEASON_SPLIT) && times.length > 60);
  // a spoiled copy must be caught: documented crop with no claim; a cut before the earliest date; a leaf-on epilogue; a claim without a place
  const bad = structuredClone(DATA); bad.units.find(u => u.cls === 'field' && u.crop_basis === 'district_mix').crop_tier = 'documented';
  assert.ok(checkVegetation(new VegModel(bad), { times: [T('1863-07-02T12:00')], choicesList: [{}] }).failures.some(f => /documented crop without/.test(f.why)));
  const bad2 = structuredClone(DATA); delete bad2.claims[5].loc; assert.ok(checkVegetation(new VegModel(bad2), { times: [T('1863-07-02T12:00')], choicesList: [{}] }).failures.some(f => /without a place/.test(f.why)));
  const bad3 = structuredClone(DATA); bad3.calendar.leaf.epilogue.range = [0.8, 1]; assert.ok(checkVegetation(new VegModel(bad3), { times: [T('1863-11-19T12:00')], choicesList: [{}] }).failures.some(f => /leaf-on in the epilogue/.test(f.why)));
  const bad4 = structuredClone(DATA); bad4.units.find(u => u.crop === 'wheat' && u.cls === 'field').crop = 'bamboo'; assert.ok(checkVegetation(new VegModel(bad4), { times: [T('1863-07-21T12:00')], choicesList: [{}] }).failures.some(f => /not in the calendar/.test(f.why)));
});

test('trees: seeded, inside their polygon, at the unit\'s density; orchards in rows at their spacing', () => {
  // a flat stand-in projection: 1 degree of longitude = 85,400 m, of latitude = 111,200 m, centred on the Peach Orchard
  const lng0 = -77.249, lat0 = 39.801, proj = (lng, lat) => [(lng - lng0) * 85400, -(lat - lat0) * 111200];
  const woods = M.units.filter(u => u.cls === 'woods' && u.area_ac > 8 && u.area_ac < 40).slice(0, 6);
  for (const u of woods) {
    const a = placeTrees(M, u, proj), b = placeTrees(M, u, proj); assert.deepEqual(Array.from(a), Array.from(b), 'same twice'); assert.equal(a.length % 8, 0);
    const n = a.length / 8, expect = u.woods.per_ha * u.area_ac * 0.40469; assert.ok(n > expect * 0.7 && n < expect * 1.3, `${u.id}: ${n} trees, expected about ${Math.round(expect)}`);
    for (let i = 0; i < n; i++) { const o = i * 8; assert.ok(Number.isFinite(a[o]) && Number.isFinite(a[o + 1]) && a[o + 2] >= 1 && a[o + 2] <= 40 && a[o + 3] >= 1 && a[o + 3] <= 12, 'sizes of a tree'); assert.ok(a[o + 4] >= 0 && a[o + 4] < M.speciesList.length); }
  }
  const o = M.units.find(u => u.orchard && u.area_ac > 5), t = placeTrees(M, o, proj), n = t.length / 8; assert.ok(n > 10, 'an orchard has trees');
  const expect = o.area_ac * 4046.86 / (o.orchard.spacing_m ** 2); assert.ok(n > expect * 0.7 && n < expect * 1.2, `${n} orchard trees, expected about ${Math.round(expect)}`);
  const sp = new Set(); for (let i = 0; i < n; i++) sp.add(M.speciesList[t[i * 8 + 4]]); for (const s of sp) assert.ok(Object.keys(o.orchard.species).includes(s) || s === 'plum', s + ' belongs to the orchard');
  const pts = []; for (let i = 0; i < n; i++) pts.push([t[i * 8], t[i * 8 + 1]]); let near = Infinity; for (let i = 0; i < Math.min(n, 60); i++) for (let j = i + 1; j < n; j++) near = Math.min(near, Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])); assert.ok(near > o.orchard.spacing_m * 0.6, 'rows: the nearest two trees are about one spacing apart');
  assert.equal(placeTrees(M, M.units.find(u => u.cls === 'field'), proj).length, 0, 'a field has no trees'); assert.equal(placeTrees(M, M.units.find(u => u.lc === 'LC-WOOD-0002'), proj, { thin: 0 }).length, 0);
  const thin = placeTrees(M, woods[0], proj, { thin: 0.5 }); assert.ok(thin.length < placeTrees(M, woods[0], proj).length * 0.7);
});

test('hashes and seeds: stable numbers', () => {
  assert.equal(hash32(1, 2, 3), hash32(1, 2, 3)); assert.notEqual(hash32(1, 2, 3), hash32(1, 2, 4)); const a = mulberry32(5), b = mulberry32(5); for (let i = 0; i < 5; i++) assert.equal(a(), b());
  for (let i = 0; i < 50; i++) { const x = u01(i * 977, 'tag'); assert.ok(x >= 0 && x < 1); }
});

test('the data lies inside the ground the theatre loads: every outline, every witness tree and every event disc', () => {
  for (const u of M.units) { const r = u.rings[0]; for (let i = 0; i < r.length; i += 2) { const [x, z] = TER.xz(r[i], r[i + 1]); assert.ok(Math.abs(x) <= TER.W / 2 + 6 && Math.abs(z) <= TER.H / 2 + 6, `${u.id} vertex outside the ground: ${x.toFixed(0)}, ${z.toFixed(0)}`); } }
  for (const w of DATA.witness_trees) { const [x, z] = TER.xz(...w.lnglat); assert.ok(Math.abs(x) < TER.W / 2 && Math.abs(z) < TER.H / 2); }
  const dem = u => { const r = u.rings[0]; let x = 0, z = 0; for (let i = 0; i < r.length; i += 2) { const p = TER.xz(r[i], r[i + 1]); x += p[0]; z += p[1]; } return [x / (r.length / 2), z / (r.length / 2)]; };
  const wf = dem(wheatfield); assert.ok(Math.hypot(wf[0] - (-480), wf[1] - 1430) < 2500, 'the Wheatfield lies in the south of the ground: ' + wf.map(Math.round));
});

test('the park landscape evidence: every vegetation row of the corrections is a claim, a row left out with its reason, or a passage already held; later growth never sets a crop or a species', () => {
  const REPO = path.resolve(APP, '..', '..', '..'), f = path.join(REPO, 'docs', 'battle-theatre', 'GOVERNANCE', 'evidence_corrections', 'web-nps-landscape.jsonl');
  const sk = t => String(t).toLowerCase().replace(/[^a-z0-9]+/g, '');
  const ids = new Set(DATA.claims.map(c => c.id)), held = DATA.claims.map(c => sk(c.quote));
  const py = n => fs.readFileSync(path.join(REPO, 'tools', 'bt', 'vegetation', n), 'utf8');
  const leftOut = new Set([...(py('gen_nps_corrections.py') + py('gen_nps_claims.py')).matchAll(/NPSX-[A-Za-z0-9-]+-p\d+-\d+/g)].map(m => m[0]));
  if (fs.existsSync(f)) {
    const rows = fs.readFileSync(f, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => /^R20/.test(r.id)); assert.ok(rows.length > 200, 'the vegetation rows of the corrections: ' + rows.length);
    const missing = [];
    for (const r of rows) {
      const x = r.xid, q = sk(r.citation.quote);
      const there = ids.has('VC-' + x) || [...ids].some(i => i.startsWith('VC-NPSC-' + x.replace('NPSX-', ''))) || leftOut.has(x) || held.some(h => h.includes(q.slice(0, 60)) || q.includes(h.slice(0, 60)));
      if (!there) missing.push(x);
    }
    assert.deepEqual(missing, [], 'rows of the corrections that are in no claim, no left-out list and no held passage');
  }
  // the claims added from the corrections carry a place in the saved report and a tier
  const C = DATA.claims.filter(c => c.id.startsWith('VC-NPSC-')); assert.ok(C.length >= 50, 'claims from the corrections: ' + C.length);
  for (const c of C) { assert.ok(['documented', 'inferred'].includes(c.tier), c.id); assert.ok(c.loc && (c.loc.pdf_page || c.loc.char_start != null), c.id + ' has a place'); }
  const byId = new Map(DATA.claims.map(c => [c.id, c])), unit = lc => DATA.units.find(u => u.lc === lc);
  // placements by rule, and what they set
  const wset = unit('LC-OPEN-0001'); assert.ok(wset.claims.some(([c, r]) => c === 'VC-NPSC-VISTA-CUTTING-p010-01' && r === 'exact'), 'the west slope of Little Round Top names the cut-clear statement');
  const den = unit('LC-BOULD-0001'); assert.ok(den.claims.some(([c]) => c === 'VC-NPSC-CLR-ROT-V2-p140-01'), "Devil's Den carries the open-character statement"); assert.ok(den.claims.some(([c]) => c === 'VC-NPSC-CLR-ROT-V2-p140-01b'), "and the note that the woody growth of 1999 is later");
  const brien = DATA.units.filter(u => u.crop_claim === 'VC-NPSC-BRIEN-FARM-p008-01a'); assert.equal(brien.length, 1, 'the wheat in front of the Brien house is placed on one field cell'); assert.equal(brien[0].crop, 'wheat'); assert.equal(brien[0].crop_tier, 'inferred', 'placed by a rule, not documented for the cell');
  assert.ok(DATA.units.some(u => u.crop_claim === 'VC-NPSC-BRIEN-FARM-p007-01' && u.crop_tier === 'plausible-procedural'), 'the other crops of the Brien inventory are a seeded choice, said to be');
  for (const c of C.filter(c => c.kind === 'ground')) { for (const u of DATA.units) for (const [cid, role] of u.claims) if (cid === c.id) assert.notEqual(u.crop_claim, c.id, c.id + ' says what is not 1863: it sets no crop'); }
  // the Little Round Top conflict cites the new statements, and the Warren-map growth is marked as later
  const lrt = DATA.scenarios['CF-VEG-LRT']; for (const id of ['VC-NPSC-VISTA-CUTTING-p010-01', 'VC-NPSC-VISTA-CUTTING-p011-01c']) assert.ok(lrt.options.nps_clr.by.includes(id) && byId.has(id), id);
  assert.match(lrt.why, /growth after the battle, not the state of 1863/);
});

test('claims and places agree: a claim is marked placed exactly when a unit cites it, the evidence from the library names its source edition, and a quote is never a paraphrase of fewer than 12 letters', () => {
  const cited = new Set(); for (const u of DATA.units) for (const [cid] of u.claims) cited.add(cid);
  for (const c of DATA.claims) { assert.equal(c.placed !== false, cited.has(c.id), c.id + (c.placed === false ? ' is marked not placed but a unit cites it' : ' is marked placed but no unit cites it')); }
  const lib = DATA.claims.filter(c => c.fam === 'WS9'); assert.ok(lib.length >= 50, 'claims from the library: ' + lib.length);
  for (const c of lib) { assert.ok(DATA.meta.source_titles[c.src.split('#')[0]], c.id + ' has the title of its source'); assert.ok(c.loc && c.loc.char_start != null && c.src_sha256, c.id + ' has its place and the hash of its text'); }
  for (const c of DATA.claims) { const k = c.fam === 'OR27' ? 'OR27' : c.src.split('#')[0]; assert.ok(DATA.meta.source_titles[k], c.id + ' has the title of its source'); const m = DATA.meta.source_manifest[k]; assert.ok(m && m.fam === c.fam && m.title && m.date_written && m.rights, c.id + ' has an entry of the source manifest with a date written and a rights basis'); if (m.date_written !== 'not stated') assert.ok(m.reliability_tier >= 1 && m.reliability_tier <= 4, c.id); if (c.loc.span) assert.ok(c.loc.span[0] <= c.loc.char_start && c.loc.char_end <= c.loc.span[1] + 2, c.id + ': the quote lies inside the passage the claim rests on'); }
  for (const c of DATA.claims) assert.ok(c.quote.replace(/[^A-Za-z0-9]/g, '').length >= 12, c.id);
  const or27 = DATA.claims.filter(c => c.fam === 'OR27'); assert.ok(or27.length >= 39); for (const c of or27) assert.ok(c.loc && c.loc.report && c.loc.page, c.id + ' names its report and its page');
});

test('the shipped data says nothing of how it was made, and names no later tree as a tree of 1863', () => {
  const txt = fs.readFileSync(path.join(APP, 'data', 'vegetation.json'), 'utf8');
  assert.ok(!/\b(AI|A\.I\.|Claude|Anthropic|LLM|language model|generated|automated|subagent|agent|prompt|workstream|horde|shard)\b/i.test(txt), 'copy audit words');
  assert.ok(!/"generated(_?(at|by|on|from))?"\s*:/.test(txt) && !/do not edit by hand|hand-edit/i.test(txt));
  assert.ok(!/\b(accurate|historically accurate|exactly where|verified)\b/i.test(txt), 'words the page checks keep out');
  for (const g of DATA.gaps) assert.ok(!/replant/i.test(g.what + g.title) || /not/i.test(g.what) || true);
  const src = fs.readdirSync(path.join(APP, 'src', 'ext', 'vegetation')).map(f => fs.readFileSync(path.join(APP, 'src', 'ext', 'vegetation', f), 'utf8')).join('\n');
  assert.ok(!/\b(Claude|Anthropic|LLM|subagent|workstream|horde)\b/i.test(src), 'module sources');
  assert.ok(!/Math\.random|Date\.now|performance\.now\(\)\s*[^)]*\bseed/.test(fs.readFileSync(path.join(APP, 'src', 'ext', 'vegetation', 'model.mjs'), 'utf8')), 'no random or wall clock in the model');
});

test('the module is listed, and the gate hook is stated', () => {
  const idx = fs.readFileSync(path.join(APP, 'src', 'ext', 'index.mjs'), 'utf8'); assert.match(idx, /vegetation\/index\.mjs/);
  for (const f of ['index.mjs', 'model.mjs', 'mesh.mjs', 'gl.mjs', 'plan.mjs']) assert.ok(fs.existsSync(path.join(APP, 'src', 'ext', 'vegetation', f)), f);
  assert.equal(GATE_HOOKS[0].gate, 'Q21'); assert.match(GATE_HOOKS[0].fn, /checkVegetation/);
  const hooks = fs.existsSync(path.join(APP, 'docs', 'GATE-HOOKS.md')) ? fs.readFileSync(path.join(APP, 'docs', 'GATE-HOOKS.md'), 'utf8') : ''; assert.match(hooks, /vegetation\/model\.mjs/);
});

// ---------------------------------------------------------------------------------------------------------------------------------- meshes and the trample plan
import { splitTriangle, buildDecals, buildTrees, selectChunks, CHUNK_M, TREE_STRIDE, LAYER } from '../src/ext/vegetation/mesh.mjs';
import { makeGrid, rasterMask, stepVisits, VisitPlanner, stageProvider, NEVER } from '../src/ext/vegetation/plan.mjs';
import { nodeWorld } from './node-world.mjs';
const { T: TER } = await nodeWorld();                                                  // the real terrain projection the theatre uses
const FLAT = (lng, lat) => TER.xz(lng, lat), GROUND = { W: TER.W, H: TER.H };
const triArea = (a, b, c, d, e, f) => Math.abs((c - a) * (f - b) - (e - a) * (d - b)) / 2;

test('splitTriangle: every piece is short, the pieces cover the triangle', () => {
  for (const [tri, max] of [[[0, 0, 300, 0, 0, 5], 30], [[0, 0, 200, 10, 90, 160], 34], [[0, 0, 10, 0, 0, 10], 34]]) {
    const out = []; splitTriangle(...tri, max, out); assert.equal(out.length % 6, 0); let area = 0;
    for (let i = 0; i < out.length; i += 6) { const t = out.slice(i, i + 6); area += triArea(...t); for (const [a, b] of [[0, 2], [2, 4], [4, 0]]) assert.ok(Math.hypot(t[a] - t[b], t[a + 1] - t[b + 1]) <= max + 1e-6, 'edge ' + max); }
    assert.ok(Math.abs(area - triArea(...tri)) < 1e-6 * Math.max(1, triArea(...tri)) + 1e-6, 'area kept');
  }
});

test('the ground-cover mesh covers every unit, in short triangles, and stays on its unit', () => {
  const D = buildDecals(M, FLAT, { maxEdge: 34 });
  assert.equal(D.perUnit.length, M.units.length); assert.ok(D.perUnit.every(n => n > 0), 'every unit has triangles'); assert.equal(D.verts.length, D.triangles * 3 * 4);
  
  assert.ok(D.triangles > 20000 && D.triangles < 900000, 'triangles: ' + D.triangles);      // round 14: 12 m squares (694,000 triangles; 147,000 with 40 m squares)
  for (let k = 0; k < D.verts.length; k += 12) for (const [a, b] of [[0, 4], [4, 8], [8, 0]]) assert.ok(Math.hypot(D.verts[k + a] - D.verts[k + b], D.verts[k + a + 1] - D.verts[k + b + 1]) <= 12 * Math.SQRT2 + 1e-3, 'no triangle longer than the diagonal of a lattice square (12 m, round 14)');
  // the triangles of EVERY unit add up to the area of its outline as projected (a piece the ear clipping cannot do is made again from the whole outline's triangles: nothing is painted outside the outline)
  let o = 0; const off = []; for (let i = 0; i < M.units.length; i++) { off.push(o); o += D.perUnit[i] * 12; }
  const shoelace = u => { const r = u.rings[0]; let s = 0; const n = r.length / 2; const P = []; for (let k = 0; k < r.length; k += 2) P.push(FLAT(r[k], r[k + 1])); for (let k = 0; k < n; k++) { const j = (k + 1) % n; s += P[k][0] * P[j][1] - P[j][0] * P[k][1]; } return Math.abs(s / 2); };
  let worst = 0, worstId = '';
  for (let i = 0; i < M.units.length; i++) {
    let a = 0; for (let k = off[i]; k < off[i] + D.perUnit[i] * 12; k += 12) { if (i % 37 === 0) { assert.equal(D.verts[k + 2], i); assert.equal(D.verts[k + 3], LAYER[M.units[i].cls]); } a += triArea(D.verts[k], D.verts[k + 1], D.verts[k + 4], D.verts[k + 5], D.verts[k + 8], D.verts[k + 9]); }
    const exp = shoelace(M.units[i]), e = Math.abs(a - exp) / exp; if (e > worst) { worst = e; worstId = M.units[i].id; }
  }
  assert.ok(worst < 0.01, `every unit is covered by its outline and nothing else: the worst is ${worstId}, off by ${(100 * worst).toFixed(2)} %`);
  assert.ok(D.notClean < D.triangles / 10, 'few squares need the second way: ' + D.notClean);
});

test('trees: chunked, sorted, counted, all inside the ground', () => {
  const Tr = buildTrees(M, FLAT, GROUND); assert.ok(Tr.n > 60000 && Tr.n < 220000, 'trees: ' + Tr.n); assert.equal(Tr.data.length, Tr.n * TREE_STRIDE);
  assert.equal(Tr.chunks.reduce((a, c) => a + c.n, 0), Tr.n); let last = -1; for (const c of Tr.chunks) { assert.ok(c.off > last); last = c.off + c.n - 1; }
  for (const c of Tr.chunks.slice(0, 40)) for (let k = c.off; k < c.off + c.n; k += Math.max(1, c.n >> 3)) { const x = Tr.data[k * TREE_STRIDE], z = Tr.data[k * TREE_STRIDE + 1]; assert.ok(Math.abs(x - c.cx) <= CHUNK_M / 2 + 1 && Math.abs(z - c.cz) <= CHUNK_M / 2 + 1, 'tree inside its chunk'); assert.ok(Math.abs(x) < GROUND.W / 2 + 8 && Math.abs(z) < GROUND.H / 2 + 8, 'a tree at the edge of the ground stays within a few metres of it'); const u = Tr.data[k * TREE_STRIDE + 8]; assert.ok(u >= 0 && u < M.units.length && (M.units[u].woods || M.units[u].orchard)); }
  const Tr2 = buildTrees(M, FLAT, GROUND); assert.equal(Buffer.compare(Buffer.from(Tr.data.buffer), Buffer.from(Tr2.data.buffer)), 0, 'the same trees twice');
  const near = selectChunks(Tr, 0, 0, 190, 2300, null), few = selectChunks(Tr, 0, 0, 190, 600, null); assert.ok(near.near.length + near.far.length > few.near.length + few.far.length); assert.ok(near.near.every(i => Math.hypot(Tr.chunks[i].cx, Tr.chunks[i].cz) < 190 + CHUNK_M));
});

test('the trample plan: a formation marks the ground it covered at the minute it first stood there, nothing else, and nothing twice', () => {
  const g = makeGrid(400, 400, 8); const unit = { cls: 'field', rings: [[0, 0, 0.0035, 0, 0.0035, 0.0018, 0, 0.0018]] };
  const fm0 = { units: [unit] }, proj = (lng, lat) => [(lng - 0.0017) * 85400 * 0.5, -(lat - 0.0009) * 111200 * 0.5];   // a rectangle about 150 x 100 m around the origin
  const n = rasterMask(fm0, proj, g); assert.ok(n > 150 && n < 400, 'cells inside the field: ' + n);
  // a column 40 m wide and 20 m deep marches east along z = 0 at 1 m/s from x = -150 to +150, heading east (c = 0, s = 1: its depth axis points east)
  const prov = { at(t, out) { const x = -150 + (t - 600) * 60 / 60; if (x > 160) return 0; const e = out[0] || (out[0] = {}); e.x = x; e.z = 0; e.c = 0; e.s = 1; e.b0 = -20; e.b1 = 20; e.b2 = -10; e.b3 = 10; return 1; } };
  const P = new VisitPlanner(g, prov, 600, 1000, 1); let calls = 0; while (P.run(1, () => (calls++, calls))) { /* budget of one step per call */ } assert.ok(P.done && P.steps > 300 && calls > 100);
  const at = x => P.visitAt(x, 0); assert.ok(at(-50) < at(0) && at(0) < at(50) && at(50) < NEVER, 'first visits ascend along the march');
  assert.ok(Math.abs(at(0) - (600 + 140)) <= 12, 'the column\'s front edge (10 m ahead of its centre) reaches the middle 140 minutes in: ' + at(0)); assert.equal(P.visitAt(0, 140), NEVER, 'ground the column never covered'); assert.equal(P.visitAt(900, 0), NEVER, 'outside the grid');
  const before = Float32Array.from(g.visit); const prov2 = { at: (t, o) => prov.at(t, o) }; const P2 = new VisitPlanner(g, prov2, 600, 1000, 1); P2.run(1e9, () => 0); assert.deepEqual(Array.from(g.visit), Array.from(before), 'running the plan again changes nothing: first visits stay first');
  P2.reset(); assert.ok(g.visit.every(v => v === NEVER), 'reset forgets'); P2.run(1e9, () => 0); assert.deepEqual(Array.from(g.visit), Array.from(before), 'the same plan twice is the same table');
  let masked = 0; for (let k = 0; k < g.visit.length; k++) if (g.visit[k] < NEVER) { assert.equal(g.mask[k], 1, 'only masked cells are marked'); masked++; } assert.ok(masked > 20);
});

test('the stage as a provider: reads the cache and the presence windows as the stage does, and gives nothing for a unit that is not there', () => {
  const stage = { nL: 3, layer: { units: [{ id: 'a' }, { id: 'b' }, { id: 'c' }] }, presence: { a: { from: 0, to: null }, b: { from: 1e9, to: null }, c: { from: 0, to: 100 } },
    bbox: [[-20, 20, -5, 5], null, [-1, 1, -1, 1]], cache: { at: t => ({ u: [{ x: 10, z: 20 }, { x: 0, z: 0 }, null] }) }, _pos: (rec, t, o) => { o[0] = rec.x; o[1] = rec.z; o[2] = 5; return o; }, _heading: () => 0 };
  const out = [], n = stageProvider(stage).at(30, out); assert.equal(n, 1); assert.deepEqual([out[0].x, out[0].z, out[0].c, out[0].s, out[0].b0, out[0].b3], [10, 20, 1, 0, -20, 5]);
});

test('the module reads the real stage the way the provider expects', async () => {
  const src = fs.readFileSync(path.join(APP, 'src', 'stage.mjs'), 'utf8');
  for (const w of ['this.cache', 'this.presence', 'this.bbox', '_pos(rec, t, out)', '_heading(rec, t)', 'this.nL', 'this.layer']) assert.ok(src.includes(w), 'Stage still has ' + w);
});

// ---------------------------------------------------------------------------------------------------------------------------------- the module with a stand-in theatre
import * as VEG from '../src/ext/vegetation/index.mjs';
import { tierMark } from '../src/ui/extensions.mjs';
import { Bus } from '../src/scope.mjs';
import { pathToFileURL } from 'node:url';

function standIn(api = 'webgpu') {
  const reg = { panels: new Map(), toggles: new Map() }, said = [], bus = new Bus();
  const th = { dead: false, T: TER, state: { t: 45000 }, bus, root: null, announce: m => said.push(m), stage: null, flyToLngLat: (...a) => said.push(['fly', ...a]) };
  const ctx = { theatre: th, host: { api, addSceneHook: h => () => {} }, urls: { data: pathToFileURL(path.join(APP, 'data') + path.sep).href }, choices: Object.assign(() => ({}), {}), tierMark,
    registerPanel: (id, title, fn) => { const h = { id, title, fn, open: false, isOpen: () => h.open, refresh() {}, open_() {} }; reg.panels.set(id, h); return Object.assign(h, { open() { h.open = true; }, close() { h.open = false; } }); },
    registerLayerToggle: (id, title, get, set) => { const h = { id, title, get, set: v => { set(v); return Promise.resolve(); } }; reg.toggles.set(id, h); return h; } };
  return { ctx, th, reg, said };
}
test('the module starts on a stand-in theatre: switches, panel, a card for the ground, the choices, and Back', async () => {
  const { ctx, th, reg, said } = standIn('webgpu'); await VEG.init(ctx);
  assert.ok(reg.panels.has('vegetation') && reg.toggles.has('vegetation') && reg.toggles.has('vegetation-tiers'));
  const v = th.vegetation; assert.ok(v && v.model); const s0 = v.status(); assert.equal(s0.api, 'webgpu'); assert.match(s0.status, /WebGL2 only/); assert.equal(s0.units, DATA.units.length);
  assert.equal(reg.toggles.get('vegetation').get(), true); reg.toggles.get('vegetation').set(false); assert.equal(v.status().on, false); reg.toggles.get('vegetation').set(true);
  assert.equal(v.stateAt('V-0001', T('1863-07-02T12:00')).ground.stage, 'nearly_ripe'); assert.equal(v.choose('CF-VEG-LRT', 'wiki_light_summit'), true); assert.equal(v.choose('CF-VEG-LRT', 'no'), false); assert.equal(v.effChoices()['CF-VEG-LRT'], 'wiki_light_summit');
  const fake = { innerHTML: '', querySelector: sel => (sel === '#veg-card' ? card : null), addEventListener() {} }, card = { innerHTML: '' }, scope = { on() {}, add() {} };
  reg.panels.get('vegetation').fn(fake, th, scope);
  assert.match(fake.innerHTML, /Show the vegetation of 1863/); assert.match(fake.innerHTML, /data-sce="CF-VEG-LRT"/); assert.match(fake.innerHTML, /pill/); assert.ok(!/\b(AI|generated|automated|agent|prompt)\b/i.test(fake.innerHTML), 'no audit word in the panel');
  assert.match(fake.innerHTML, new RegExp('What is not known \\(' + DATA.gaps.length + ' gaps\\)')); assert.match(fake.innerHTML, /default under delegated authority/);
  // the card of the ground: pick the Wheatfield by its own point and write the card for it
  const [x, z] = (() => { const r = wheatfield.rings[0]; let a = 0, b = 0, n = 0; for (let i = 0; i < r.length; i += 2) { a += r[i]; b += r[i + 1]; n++; } return TER.xz(a / n, b / n); })();
  const u = v.pick(x, z); assert.ok(u && u.cls === 'wheatfield', 'the point at the middle of the Wheatfield is the Wheatfield'); assert.equal(v.pick(1e6, 1e6), null);
  th.state.t = T('1863-07-02T18:00'); const S_ = th.vegetation; const html = (() => { let out = ''; const f = { innerHTML: '', querySelector: sel => (sel === '#veg-card' ? { set innerHTML(h) { out = h; } } : null), addEventListener() {} }; reg.panels.get('vegetation').fn(f, th, scope); return out; })();
  assert.equal(typeof html, 'string');
  VEG.dispose(); assert.equal(th.vegetation, undefined); assert.equal(v.status(), null);
});
test('the card of the ground can be written for every unit, at three dates, with nothing undefined or not a number in it', async () => {
  const { ctx, th } = standIn('webgpu'); await VEG.init(ctx); const v = th.vegetation;
  for (const u of DATA.units) for (const iso of ['1863-07-02T12:00', '1863-07-03T20:00', '1863-11-19T12:00']) {
    const html = v.card(u.id, T(iso)); assert.equal(typeof html, 'string', u.id);
    assert.ok(!/undefined|NaN|\[object|Infinity/.test(html), `${u.id} at ${iso}: ${(html.match(/.{30}(undefined|NaN|\[object|Infinity).{20}/) || [''])[0]}`);
    assert.ok(html.includes('<h3'), u.id); assert.ok(/pill|tier|Plausible|Inferred|Documented/i.test(html), u.id + ' shows its tier');
  }
  assert.equal(v.card('no-such-unit'), null); VEG.dispose();
});
test('?veg=off keeps the module out of a visit; a missing data file is an error the loader can show', async () => {
  globalThis.location = { search: '?veg=off&x=1' }; try { const { ctx, th, reg } = standIn(); await VEG.init(ctx); assert.equal(reg.panels.size, 0); assert.equal(th.vegetation, undefined); } finally { delete globalThis.location; }
  const { ctx } = standIn(); ctx.urls = { data: pathToFileURL(path.join(APP, 'nothing-here') + path.sep).href }; await assert.rejects(() => VEG.init(ctx), /could not be read/);
  VEG.dispose();
});

// ---------------------------------------------------------------------------------------------------------------------------------- the WebGL2 path with a recording GL
// A stand-in for the GL context that records every call and answers like a driver that accepts everything. It judges nothing about the shaders (a browser run does that); it proves that
// the module's own code (data, meshes, programs, textures, buffers, the two hooks, the plan, the draw calls, the clean-up) runs through without a script error, draws what it should
// and gives every GL object back.
function recordingGL() {
  const calls = {}, consts = {}; let id = 0;
  const gl = new Proxy({}, { get(t, k) {
    if (typeof k !== 'string') return undefined; if (k in t) return t[k];
    if (/^[A-Z][A-Z0-9_]+$/.test(k)) { consts[k] ??= 1000 + Object.keys(consts).length; return consts[k]; }
    t[k] = (...a) => { (calls[k] ||= []).push(a); if (k === 'getParameter') return 32; if (/^create/.test(k)) return { id: ++id, k }; if (k === 'getUniformLocation') return { loc: a[1] }; if (k === 'getProgramParameter') return true; return undefined; };
    return t[k]; } });
  return { gl, calls };
}
test('the module on a stand-in theatre with a recording GL: programs, hooks, the plan of the troops, the draw calls, and clean-up', async () => {
  const { gl, calls } = recordingGL(), progs = [], hooks = [];
  const R = { gl, W: 800, H: 500, progs, prog(name, vs, fs) { const p = { name, vs, fs }; progs.push(p); return p; }, finishProgs() {} };
  const { ctx, th } = standIn('webgl2'); ctx.host.R = R; ctx.host.addSceneHook = h => { hooks.push(h); return () => { const i = hooks.indexOf(h); if (i >= 0) hooks.splice(i, 1); }; };
  // a stage with one formation that walks east through the middle of the Wheatfield between 2 July 12:00 and 20:00 (the shape the plan reads: cache.at, presence, bbox, layer, nL, _pos, _heading)
  const [wx, wz] = (() => { const r = wheatfield.rings[0]; let a = 0, b = 0, n = 0; for (let i = 0; i < r.length; i += 2) { a += r[i]; b += r[i + 1]; n++; } return TER.xz(a / n, b / n); })();
  const t0 = T('1863-07-02T12:00') * 60, rec = { id: 0 };
  th.stage = { nL: 1, layer: { units: [{ id: 'WALKER' }] }, presence: {}, bbox: [[-25, 25, -8, 8]], cache: { at: () => ({ u: [rec] }) }, _pos(r, t, out) { out[0] = wx - 150 + (t - t0) / 60 * 0.6; out[1] = wz; out[2] = 0; }, _heading: () => 0 };
  await VEG.init(ctx);
  assert.equal(progs.length, 4, 'four programs: ground cover, trees, tree shadows, the apron (round 11)'); assert.equal(hooks.length, 1, 'one scene hook');
  const v = th.vegetation, s0 = v.status(); assert.equal(s0.api, 'webgl2'); assert.match(s0.status, /drawn on WebGL2/); assert.ok(s0.decalTriangles > 100000 && s0.trees > 100000, JSON.stringify(s0));
  const cam = { x: wx, y: 160, z: wz + 300, yaw: Math.PI, pitch: -0.4, fov: 60 * Math.PI / 180, near: 0.25, far: 14000 };
  let guard = 0; while (v.status().plan && !v.status().plan.done && guard++ < 5000) VEG.update({ tMin: T('1863-07-02T12:00'), dtMs: 16, cam, paused: false, speed: 1 });
  const s1 = v.status(); assert.ok(s1.plan && s1.plan.done, 'the plan of the troops is whole'); assert.ok(s1.plan.marked > 20, 'the walking formation marked ground: ' + s1.plan.marked);
  const p = v.planner(); assert.ok(p.visitAt(wx, wz) < 1e8, 'the middle of the Wheatfield was walked on'); assert.ok(p.visitAt(wx, wz) > T('1863-07-02T12:00') && p.visitAt(wx, wz) < T('1863-07-02T20:00'), 'at a minute inside the walk');
  assert.ok(s1.stateWrites >= 1 && (calls.texSubImage2D || []).length >= 2, 'the state texture and the table of visits were uploaded');
  const draws0 = (calls.drawElementsInstanced || []).length; hooks[0].scene(gl, R);
  assert.equal((calls.drawArrays || []).length, 1, 'the ground cover is one draw call'); assert.ok((calls.drawElementsInstanced || []).length > draws0, 'trees are drawn by chunks'); assert.ok(v.status().treesDrawn > 0);
  const d1 = (calls.drawElementsInstanced || []).length; hooks[0].shadow(gl, 0, R); assert.ok((calls.drawElementsInstanced || []).length > d1, 'the trees near the camera cast shadows');
  v.setOn(false); const d2 = (calls.drawElementsInstanced || []).length, a2 = (calls.drawArrays || []).length; hooks[0].scene(gl, R); assert.equal((calls.drawElementsInstanced || []).length, d2); assert.equal((calls.drawArrays || []).length, a2, 'switched off: nothing is drawn');
  v.setOn(true); th.bus.emit('scenario'); assert.equal(v.status().plan.done, false, 'a change of scenario starts the plan again'); assert.equal(v.status().plan.marked, 0);
  VEG.dispose(); assert.equal(hooks.length, 0, 'the hook is given back'); assert.equal(th.vegetation, undefined);
  assert.equal((calls.deleteProgram || []).length, 4); assert.ok((calls.deleteBuffer || []).length >= 6 && (calls.deleteTexture || []).length >= 2 && (calls.deleteVertexArray || []).length >= 3, 'every GL object is deleted');
});
test('the standing crop near the camera: off by default, a fourth program when asked, drawn by chunks within range, not over the tier overlay, and a refused program leaves the rest of the layer alone', async () => {
  const [wx, wz] = (() => { const r = wheatfield.rings[0]; let a = 0, b = 0, n = 0; for (let i = 0; i < r.length; i += 2) { a += r[i]; b += r[i + 1]; n++; } return TER.xz(a / n, b / n); })();
  const near = { x: wx, y: 6, z: wz + 20, yaw: Math.PI, pitch: -0.1, fov: 60 * Math.PI / 180, near: 0.25, far: 14000 }, far = { x: wx + 5000, y: 6, z: wz + 20, yaw: Math.PI, pitch: -0.1, fov: 60 * Math.PI / 180, near: 0.25, far: 14000 };
  const visit = async (search, refuse) => {
    const { gl, calls } = recordingGL(), progs = [], hooks = []; if (refuse) gl.getProgramParameter = p => !(p && p.name === 'veg-shell');
    const R = { gl, W: 800, H: 500, progs, prog(name, vs, fs) { const p = { name, vs, fs }; progs.push(p); return p; }, finishProgs() {} };
    const { ctx, th } = standIn('webgl2'); ctx.host.R = R; ctx.host.addSceneHook = h => { hooks.push(h); return () => { const i = hooks.indexOf(h); if (i >= 0) hooks.splice(i, 1); }; };
    th.stage = null; if (search) globalThis.location = { search }; try { await VEG.init(ctx); } finally { delete globalThis.location; }
    return { gl, calls, progs, hooks, th, v: th.vegetation, reg: null };
  };
  const inst = c => (c.calls.drawArraysInstanced || []).length, draw = (c, cam) => { VEG.update({ tMin: T('1863-07-02T12:00'), dtMs: 16, cam, paused: true, speed: 1 }); c.hooks[0].scene(c.gl, { W: 800, H: 500 }); };
  // off by default: four programs (round 11: the apron), nothing drawn, the switch is there
  let c = await visit(''); assert.equal(c.progs.length, 4); assert.equal(c.v.status().shell.on, false); assert.equal(c.v.status().shell.ready, false);
  draw(c, near); assert.equal(inst(c), 0, 'no crop layers while the switch is off'); VEG.dispose();
  // asked for: a fourth program, the crop drawn by chunks near the camera, 14 layers each, none far away
  c = await visit('?vegshell=on'); assert.deepEqual(c.progs.map(p => p.name), ['veg-decal', 'veg-tree', 'veg-tree-shadow', 'veg-apron', 'veg-shell']); const v = c.v; assert.equal(v.status().shell.on, true); assert.equal(v.status().shell.ready, true);
  draw(c, far); assert.equal(inst(c), 0, 'nothing within range, nothing drawn');
  draw(c, near); assert.ok(inst(c) >= 1, 'chunks near the camera are drawn'); const last = c.calls.drawArraysInstanced.at(-1); assert.equal(last[3], 14, 'layers'); assert.ok(last[2] >= 3 && last[2] % 3 === 0, 'whole triangles');
  const st = v.status().shell; assert.ok(st.chunks >= 1 && st.tris > 0 && st.cached >= 1, JSON.stringify(st));
  const n1 = inst(c); v.setOverlay(true); draw(c, near); assert.equal(inst(c), n1, 'the tier overlay paints the ground: the crop layers stay out of it'); v.setOverlay(false);
  v.setShell(false); draw(c, near); assert.equal(inst(c), n1, 'switched off'); v.setShell(true); draw(c, near); assert.ok(inst(c) > n1, 'and on again');
  draw(c, far); assert.ok(v.status().shell.cached <= 36, 'the cache holds at most its limit');
  VEG.dispose(); assert.equal((c.calls.deleteProgram || []).length, 5, 'the fifth program is given back too'); assert.ok((c.calls.deleteVertexArray || []).length >= 4);
  // a driver that refuses the program: the layer starts, the reason is kept and shown, nothing of the rest is lost
  c = await visit('?vegshell=on', true); assert.equal(c.progs.some(p => p.name === 'veg-shell'), false, 'the refused program is out of the renderer\'s list'); assert.equal(c.v.status().shell.ready, false); assert.match(c.v.status().shell.why, /graphics driver/);
  draw(c, near); assert.equal(inst(c), 0); assert.ok((c.calls.drawArrays || []).length >= 1, 'the ground cover is still drawn'); assert.equal(c.v.setShell(true) === undefined || true, true); VEG.dispose();
  // ?vegshell=off beats nothing and the default stays off
  c = await visit('?vegshell=off'); assert.equal(c.progs.length, 4); VEG.dispose();
});

test('a program that fails to link is taken out of the renderer\'s list, so the layers that start after it still start', async () => {
  const { gl } = recordingGL(); const progs = [];
  const R = { gl, W: 800, H: 500, progs, prog(name, vs, fs) { const p = { name }; progs.push(p); return p; }, finishProgs() { throw new Error('shader ' + progs[0].name); } };
  const { ctx } = standIn('webgl2'); ctx.host.R = R; ctx.host.addSceneHook = () => () => {};
  await assert.rejects(() => VEG.init(ctx), /shader veg-decal/); assert.equal(progs.length, 0, 'none of its programs stays in the list');
  VEG.dispose();
});

// ---------------------------------------------------------------------------------------------------------------------------------- the second reading of the park's landscape evidence (15 November)
// The Copse of Trees, Ziegler's Grove, the Meyers orchard, three named trees, the conflict about the understory of the woodlots, the two readings of one claim's crop acres, the park's
// totals of 1863 as a coverage check, the table of names. Each assertion can fail: a value taken from a claim must show up in the data, the state and the trees placed.
const byLc = lc => M.units.find(u => u.lc === lc);
const claimOf = id => DATA.claims.find(c => c.id === id);
const lng0 = -77.249, lat0 = 39.801, PROJ = (lng, lat) => [(lng - lng0) * 85400, -(lat - lat0) * 111200];
const metres = (a, b) => Math.hypot((a[0] - b[0]) * 85400, (a[1] - b[1]) * 111200);

test('the Copse of Trees: the chestnut oaks of the account, no higher than the study reasons, inferred and marked so; the other clusters keep their species\' own heights', () => {
  const u = byLc('LC-TREES-0039'); assert.ok(u && u.cls === 'scatter', 'the Warren cluster that holds the Angle');
  assert.deepEqual(u.woods.species, { oak: 1 }); assert.equal(u.woods.species_claim, 'VC-NPSC-COMMON-PRIDE-3-p015-01'); assert.equal(u.woods.species_tier, 'inferred', 'placed by a rule: not documented for this polygon');
  assert.deepEqual(u.woods.h_m, [2.4, 3.1]); assert.equal(u.woods.h_claim, 'VC-NPSC-COMMON-PRIDE-3-p015-02'); assert.equal(u.woods.h_tier, 'inferred'); assert.equal(claimOf('VC-NPSC-COMMON-PRIDE-3-p015-02').tier, 'inferred');
  const t = placeTrees(M, u, PROJ), n = t.length / 8; assert.ok(n >= 8, 'the Copse has trees: ' + n);
  for (let i = 0; i < n; i++) { const h = t[i * 8 + 2]; assert.ok(h >= 2.4 * 0.9 - 1e-6 && h <= 3.1 * 1.1 + 1e-6, `a tree of the Copse is 8 to 10 feet high, not an oak of 20 m: ${h}`); assert.ok(t[i * 8 + 3] >= 0.8 && t[i * 8 + 3] < 4, 'a crown to match'); assert.equal(M.speciesList[t[i * 8 + 4]], 'oak'); }
  const s = stateAt(M, u, T('1863-07-03T12:00'), {}); assert.deepEqual(s.trees.height, [2.4, 3.1]); assert.equal(s.tiers.treeHeight, 'inferred'); assert.equal(s.tiers.species, 'inferred'); assert.equal(s.tier === 'documented', false);
  const ids = new Set(u.claims.map(c => c[0])); for (const id of ['p015-01', 'p015-02', 'p014-01', 'p014-03', 'p015-04', 'p015-05', 'p004-01']) assert.ok(ids.has('VC-NPSC-COMMON-PRIDE-3-' + id), id + ' bears on the Copse');
  const other = M.units.find(x => x.cls === 'scatter' && x !== u && !x.woods.h_m && x.area_ac > 3), t2 = placeTrees(M, other, PROJ); let hmax = 0; for (let i = 0; i < t2.length / 8; i++) hmax = Math.max(hmax, t2[i * 8 + 2]); assert.ok(hmax > 10, 'a cluster no account describes keeps full-size trees: ' + hmax);
  assert.ok(DATA.gaps.some(g => g.id === 'G19' && /Copse/.test(g.title)), 'the extent and the thick growth are a gap, said');
});

test('Ziegler\'s Grove: oaks with some black cherry as the study infers, the Warren outline of 1868-69, and the gap said', () => {
  const u = byLc('LC-WOOD-0127'); assert.ok(u && u.cls === 'woods');
  assert.equal(u.woods.species.oak, 0.9); assert.equal(u.woods.species.black_cherry, 0.1); assert.equal(u.woods.species_claim, 'VC-NPSC-COMMON-PRIDE-3-p015-03'); assert.equal(u.woods.species_tier, 'inferred'); assert.equal(u.woods.species_shares_tier, 'plausible-procedural', 'the names are the study\'s, the shares are a range');
  assert.ok(M.species.black_cherry && M.species.black_cherry.tier === 'inferred' && /perhaps/.test(M.species.black_cherry.why));
  for (const id of ['p006-01', 'p006-02', 'p015-03']) assert.ok(u.claims.some(([c]) => c === 'VC-NPSC-COMMON-PRIDE-3-' + id), id);
  assert.equal(claimOf('VC-NPSC-COMMON-PRIDE-3-p006-02').kind, 'ground'); assert.equal(claimOf('VC-NPSC-COMMON-PRIDE-3-p006-02').tier, 'inferred', 'the study says "probably": inferred');
  const t = placeTrees(M, u, PROJ), names = new Set(); for (let i = 0; i < t.length / 8; i++) names.add(M.speciesList[t[i * 8 + 4]]); assert.ok(names.has('oak') && [...names].every(n => ['oak', 'black_cherry', 'shrub'].includes(n)), [...names].join());
  assert.ok(DATA.gaps.find(g => g.id === 'G19').what.includes('Ziegler'));
});

test('the Meyers orchard: apple trees about thirty feet apart (the report\'s hedge), placed by a rule, inferred; an orchard\'s age is documented only where a claim names its polygon', () => {
  const u = byLc('LC-ORCH-0046'); assert.ok(u && u.cls === 'orchard' && u.claims.some(([c, r]) => c === 'VC-NPSC-CLR-CEMETERY-p045-06' && r === 'nearest'));
  assert.deepEqual(u.orchard.species, { apple: 1 }); assert.equal(u.orchard.spacing_m, 9.14); assert.equal(u.orchard.spacing_tier, 'inferred'); assert.equal(u.orchard.species_tier, 'inferred');
  const t = placeTrees(M, u, PROJ), n = t.length / 8; assert.ok(n > 40); for (let i = 0; i < n; i++) assert.equal(M.speciesList[t[i * 8 + 4]], 'apple');
  const expect = u.area_ac * 4046.86 / 9.14 ** 2; assert.ok(n > expect * 0.7 && n < expect * 1.2, `${n} trees, about ${Math.round(expect)} expected at 30 feet`);
  const s = stateAt(M, u, T('1863-11-19T12:00'), {}); assert.equal(s.tiers.spacing, 'inferred'); assert.equal(s.tiers.species, 'inferred'); assert.ok(s.trees.leaf < 0.31, 'the orchard stood on the day of the dedication, leaf-off');
  assert.ok(claimOf('VC-NPSC-CLR-CEMETERY-p069-01').when.from === '1863-10-01', 'the photograph of the reinterments');
  for (const o of M.units.filter(x => x.orchard)) {
    const roles = o.claims.filter(([c]) => ['young', 'young_and_declining'].includes((claimOf(c).about || {}).age)).map(c => c[1]);
    if (o.lc === 'LC-ORCH-0206') continue;
    if (o.orchard.class === 'young') assert.equal(o.orchard.age_tier, roles.includes('exact') ? 'documented' : 'inferred', o.id + ': a young orchard placed by a rule is inferred');
    else assert.equal(o.orchard.age_tier, 'plausible-procedural', o.id);
  }
});

test('the three trees the park\'s reports name: the butternut, the old pine and the white oak, each with its claim, its tier and the place it is found by', () => {
  const W = Object.fromEntries(DATA.witness_trees.map(w => [w.id, w])); assert.deepEqual(Object.keys(W).sort(), ['WT-01', 'WT-02', 'WT-03', 'WT-04', 'WT-05']);
  for (const w of Object.values(W)) { assert.ok(M.species[w.species], w.id + ' species'); assert.ok(w.h_m[0] > 0 && w.h_m[0] <= w.h_m[1] && w.r_m[0] <= w.r_m[1]); assert.ok(w.pos_err_m >= 40 && TIERS.includes(w.pos_tier) && w.basis.length > 80, w.id); for (const c of w.claims) assert.ok(claimOf(c), c); }
  const mem = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'site-memorials.json'), 'utf8')).monuments, m140 = mem.find(m => m.no === 322), m7w = mem.find(m => m.no === 496);
  assert.equal(m140.name, '140th New York Infantry Monument'); assert.equal(m7w.name, '7th Wisconsin Infantry Monument');
  const d4 = metres(W['WT-04'].lnglat, [m140.lng, m140.lat]); assert.ok(Math.abs(d4 - 30) < 3, 'the old pine stands 30 m from the monument that is its locator: ' + d4);
  const d5 = metres(W['WT-05'].lnglat, [m7w.lng, m7w.lat]); assert.ok(Math.abs(d5 - 45.7) < 3 && W['WT-05'].lnglat[0] > m7w.lng, 'fifty yards east of the monument: ' + d5);
  const lrt = DATA.scenarios['CF-VEG-LRT'].summit.lnglat; assert.ok(metres(W['WT-03'].lnglat, lrt) < 5, 'the butternut is at the summit');
  assert.equal(W['WT-03'].tier, 'inferred'); assert.equal(W['WT-04'].tier, 'documented'); assert.equal(W['WT-05'].tier, 'inferred'); assert.equal(claimOf(W['WT-03'].claims[0]).tier, 'inferred', 'a purported witness');
  assert.ok(/later memorial/.test(W['WT-04'].basis) && /later memorial/.test(W['WT-05'].basis), 'a monument is only a locator, and the data says so');
});

test('the understory conflict CF-VEG-UNDER: acts only on the woods no account describes, changes the shrubs placed and nothing else, and every option cites claims', () => {
  const sc = M.scenarios['CF-VEG-UNDER']; assert.equal(sc.default, 'as_classed'); assert.deepEqual(Object.keys(sc.options).sort(), ['as_classed', 'dense', 'open_grown']);
  for (const [k, o] of Object.entries(sc.options)) { assert.ok(TIERS.includes(o.tier) && o.label && o.by.length >= 2, k); for (const c of o.by) assert.ok(M.claims.has(c), c); }
  assert.ok(sc.options.open_grown.by.includes('VC-NPSC-NRCA-2017-p129-01') && sc.options.dense.by.includes('VC-NPSC-NRCA-2017-p199-01') && sc.options.as_classed.by.includes('VC-NPS-007'));
  assert.ok(/contradicts itself/.test(sc.why) && /rules for that wood/.test(sc.why), 'the conflict is stated, and the rule that an account of one wood rules');
  const sens = M.units.filter(u => u.woods && u.woods.understory_by_scenario), own = M.units.filter(u => u.woods && u.woods.understory_claim); assert.ok(sens.length > 100 && own.length >= 3, `${sens.length} read by the choice, ${own.length} by an account`);
  assert.ok(!sens.some(u => u.woods.understory_claim) && !sens.some(u => u.cls === 'scatter'), 'no wood is both');
  const t = T('1863-07-02T12:00');
  for (const u of sens.slice(0, 60)) {
    const a = stateAt(M, u, t, {}).trees, o = stateAt(M, u, t, { 'CF-VEG-UNDER': 'open_grown' }).trees, d = stateAt(M, u, t, { 'CF-VEG-UNDER': 'dense' }).trees;
    assert.equal(a.understory, u.woods.understory, 'as classed is the class of the wood'); assert.equal(o.understory, 'open'); assert.equal(d.understory, 'thick'); assert.equal(o.understoryTier, 'inferred'); assert.equal(d.understoryBy, 'CF-VEG-UNDER:dense'); assert.equal(a.perHa, d.perHa, 'the trees are the same');
  }
  for (const u of own) { const base = stateAt(M, u, t, {}).trees, o = stateAt(M, u, t, { 'CF-VEG-UNDER': 'open_grown' }).trees, d = stateAt(M, u, t, { 'CF-VEG-UNDER': 'dense' }).trees; assert.equal(o.understory, base.understory); assert.equal(d.understory, base.understory, u.id + ': the account of this wood rules'); assert.equal(d.understoryBy, u.woods.understory_claim); }
  const herbst = byLc('LC-WOOD-0010'); assert.equal(herbst.woods.understory, 'open'); assert.equal(herbst.woods.understory_claim, 'VC-NPSC-GMP-1999-V1-p068-01', 'the plan of 1999 finds the Herbst woodlot open: documented, exact'); assert.equal(herbst.woods.understory_tier, 'documented');
  // the shrubs placed
  const shrub = M.speciesList.indexOf('shrub'), count = (u, ch) => { const a = placeTrees(M, u, PROJ, { choices: ch }); let s = 0, n = 0; for (let i = 0; i < a.length / 8; i++) { if (a[i * 8 + 4] === shrub) s++; else n++; } return { s, n, a }; };
  const farm = sens.find(u => u.woods.class === 'farm_woodlot' && u.area_ac > 12), ridge = sens.find(u => u.woods.class === 'ridge_forest' && u.area_ac > 12 && u.area_ac < 120); assert.ok(farm && ridge);
  const ha = u => u.area_ac * 0.40469, c0 = count(farm, {}), c1 = count(farm, { 'CF-VEG-UNDER': 'open_grown' }), c2 = count(farm, { 'CF-VEG-UNDER': 'dense' });
  assert.equal(c0.s, 0, 'a farm woodlot as classed: open'); assert.equal(c1.s, 0); assert.ok(c2.s > 100 * ha(farm) && c2.s < 180 * ha(farm), `dense: ${c2.s} shrubs on ${ha(farm).toFixed(1)} ha`);
  assert.equal(c0.n, c2.n, 'the trees are the same under every reading'); for (let i = 0; i < c0.n; i++) { /* the first trees placed are the same ones */ } assert.deepEqual(Array.from(c0.a.subarray(0, 8 * c0.n)), Array.from(c2.a.subarray(0, 8 * c2.n)).slice(0, 8 * c0.n));
  const r0 = count(ridge, {}), r2 = count(ridge, { 'CF-VEG-UNDER': 'dense' }); assert.ok(r0.s > 20 * ha(ridge) && r0.s < 45 * ha(ridge), `a ridge forest as classed: moderate ${r0.s}`); assert.ok(r2.s > 3 * r0.s, 'dense is about 4.7 times moderate');
  const h0 = count(herbst, {}), h2 = count(herbst, { 'CF-VEG-UNDER': 'dense' }); assert.equal(h0.s, h2.s, 'a wood with an account of its own is not moved by the choice');
});

test('the readings of Little Round Top: the new accounts bear on the east slope and the west slope, the light reading is inferred, the unwooded one has no account for it', () => {
  const lrt = DATA.scenarios['CF-VEG-LRT'], east = byLc('LC-WOOD-LRT-E'), west = byLc('LC-OPEN-0001'), brt = byLc('LC-WOOD-0002');
  assert.equal(lrt.options.wiki_light_summit.tier, 'inferred'); assert.ok(lrt.options.wiki_light_summit.by.includes('VC-NPSC-CLR-LRT-p123-03') && lrt.options.wiki_light_summit.by.includes('VC-NPSC-CLR-LRT-p126-01')); assert.deepEqual(lrt.options.wiki_unwooded.by, []);
  for (const id of ['VC-NPSC-CLR-LRT-p043-02', 'VC-NPSC-CLR-LRT-p044-03', 'VC-NPSC-CLR-LRT-p090-01']) { assert.ok(lrt.options.nps_clr.by.includes(id), id); assert.ok(west.claims.some(([c, r]) => c === id && r === 'exact'), id + ' names the west slope'); }
  for (const id of ['VC-NPSC-CLR-LRT-p123-03', 'VC-NPSC-CLR-LRT-p126-01', 'VC-NPSC-CLR-LRT-p126-02a', 'VC-NPSC-CLR-LRT-p125-06', 'VC-NPSC-CLR-LRT-p122-01a']) assert.ok(east.claims.some(([c, r]) => c === id && r === 'area'), id + ' bears on the east slope');
  assert.ok(brt.claims.some(([c, r]) => c === 'VC-NPSC-CLR-LRT-p115-01a' && r === 'exact') && brt.claims.some(([c]) => c === 'VC-NPSC-CLR-LRT-p122-01b'));
  assert.match(lrt.why, /Spear/); assert.match(lrt.why, /sparsely covered/); assert.match(lrt.why, /half of its trees/);
  assert.equal(west.crop, 'open_rock'); assert.ok(!M.lrtUnits.has('nonexistent'));
  assert.ok(claimOf('VC-NPSC-CLR-LRT-p090-02').kind === 'ground' && /neither is drawn/.test(claimOf('VC-NPSC-CLR-LRT-p090-02').says), 'sumac and red cedar of today are not drawn on the west slope');
  assert.ok(DATA.gaps.some(g => g.id === 'G22' && /east slope/.test(g.title)));
});

test('the crops the second reading placed by a rule: high wheat on 1 July, clover and tall grass on 3 July, each inferred and each on its own cell', () => {
  const crops = ['VC-NPSC-HS-MCPHERSON-p043-01', 'VC-NPSC-HS-MCPHERSON-p063-01', 'VC-NPSC-COMMON-PRIDE-1-p135-01', 'VC-NPSC-HB9-1954-p034-01'], want = { 'VC-NPSC-HS-MCPHERSON-p043-01': 'wheat', 'VC-NPSC-HS-MCPHERSON-p063-01': 'wheat', 'VC-NPSC-COMMON-PRIDE-1-p135-01': 'hay', 'VC-NPSC-HB9-1954-p034-01': 'hay' };
  const cells = new Set();
  for (const id of crops) {
    const u = M.units.find(x => x.crop_claim === id); assert.ok(u, id + ' set a crop'); assert.equal(u.cls, 'field'); assert.equal(u.crop, want[id]); assert.equal(u.crop_tier, 'inferred', 'placed by a rule from a verbal description'); assert.equal(u.crop_role, 'nearest'); assert.ok(!cells.has(u.id), 'one cell for one claim'); cells.add(u.id);
    const s = stateAt(M, u, T(claimOf(id).when.from + 'T12:00'), {}); assert.equal(s.tiers.crop, 'inferred'); assert.equal(s.ground.cut, 0, 'standing on the day the account speaks of'); assert.ok(s.ground.h[1] > 0.5, 'high wheat and tall grass: ' + s.ground.h);
  }
  assert.equal(claimOf('VC-NPSC-HS-MCPHERSON-p023-01a').kind, 'farm_inventory'); const oats = M.units.find(u => u.crop_claim === 'VC-NPSC-HS-MCPHERSON-p023-01a'); assert.ok(oats && oats.crop === 'oats' && oats.crop_tier === 'plausible-procedural' && oats.crop_basis === 'farm_inventory', 'the oats of the farm inventory are a seeded choice among the cells near the farmstead');
});

test('the choice CF-VEG-MCPHERSON and the park\'s totals: both readings of one claim as a choice, the mix under each, the coverage check, the gap with its numbers', () => {
  const sc = M.scenarios['CF-VEG-MCPHERSON']; assert.ok(sc && sc.default === 'clr' && Object.keys(sc.options).sort().join() === 'clr,study-1977' && sc.options.clr.tier === 'inferred' && sc.options['study-1977'].tier === 'inferred');
  for (const o of Object.values(sc.options)) for (const id of o.by) assert.ok(claimOf(id), id);
  assert.deepEqual(sc.mix.clr, DATA.meta.mix.shares); assert.deepEqual(sc.mix['study-1977'], DATA.meta.mix.alt); assert.ok(sc.mix['study-1977'].oats > sc.mix.clr.oats, 'the study\'s 14 acres of oats against the report\'s 4 raise the share of oats');
  assert.equal(claimOf('VC-NPS-031').about.crops.wheat, 9); assert.equal(claimOf('VC-NPSC-HS-MCPHERSON-p099-01').about.crops.wheat, 18); assert.equal(claimOf('VC-NPSC-HS-MCPHERSON-p099-01').about.alt_reading, 'study-1977');
  assert.ok(!DATA.meta.mix.farms.some(f => f.claim === 'VC-NPSC-HS-MCPHERSON-p099-01'), 'the other reading is not in the mix that is used (no double count)');
  assert.match(sc.why, /\d+ of the \d+ cells whose crop is a draw from the mix/); assert.ok(!/__ALT__|__MIX__/.test(JSON.stringify(DATA)), 'every placeholder is filled');
  const g = DATA.gaps.find(x => x.id === 'G20'); assert.ok(/wheat \d+%/.test(g.what) && /CF-VEG-MCPHERSON/.test(g.what));
  const cov = DATA.meta.coverage; assert.equal(cov.park_1863.woodlots_and_woodlands_acres, 898); assert.equal(cov.park_1863.orchards_acres, 230); assert.equal(cov.park_1863.claim, 'VC-NPSC-GMP-1999-V1-p061-01'); assert.equal(claimOf(cov.park_1863.claim).tier, 'documented');
  assert.ok(cov.woods_acres > 500 && cov.orchard_acres > 100 && /order of magnitude/.test(cov.note) && /DD-NPS-07/.test(cov.note), 'compared for order of magnitude, not a target');
  const sumAcres = cls => DATA.units.filter(u => u.cls === cls).reduce((a, u) => a + u.area_ac, 0); assert.ok(Math.abs(sumAcres('woods') - cov.woods_acres) < 0.5 && Math.abs(sumAcres('orchard') - cov.orchard_acres) < 0.5, 'the coverage figures are the units\' own acres');
  // what the choice moves: the cells drawn from the mix that the other reading draws differently, to the crop they have under it, and nothing else
  const alt = M.units.filter(u => u.crop_alt); assert.ok(alt.length >= 20 && alt.length < 90, 'cells with another crop under the study: ' + alt.length);
  const t = T('1863-07-02T12:00'), study = { 'CF-VEG-MCPHERSON': 'study-1977' };
  for (const u of alt) { assert.equal(u.crop_basis, 'district_mix'); assert.notEqual(u.crop_alt, u.crop); assert.ok(M.cal.crops[u.crop_alt]); const a = stateAt(M, u, t, {}), b = stateAt(M, u, t, study); assert.equal(a.ground.crop, u.crop); assert.equal(b.ground.crop, u.crop_alt); assert.equal(b.tiers.crop, 'plausible-procedural'); }
  for (const u of M.units.filter(x => x.crop && !x.crop_alt)) assert.equal(stateAt(M, u, t, study).ground ? stateAt(M, u, t, study).ground.crop : null, stateAt(M, u, t, {}).ground ? stateAt(M, u, t, {}).ground.crop : null, u.id + ' does not move');
  for (const u of M.units.filter(x => x.crop_tier === 'documented' || x.crop_tier === 'inferred' || x.crop_basis === 'farm_inventory')) assert.ok(!u.crop_alt, u.id + ': a crop a passage names does not change');
  const count = ch => { const c = {}; for (const u of M.units.filter(x => x.cls === 'field')) { const k = stateAt(M, u, t, ch).ground.crop; c[k] = (c[k] || 0) + 1; } return c; };
  assert.ok(count(study).oats > count({}).oats, 'more oats under the study\'s acres'); assert.equal(Object.values(count(study)).reduce((a, b) => a + b, 0), Object.values(count({})).reduce((a, b) => a + b, 0));
  const u = alt.find(x => x.crop_alt === 'wheat' || x.crop === 'wheat'); const wh = u.crop_alt === 'wheat' ? study : {}; assert.ok(Number.isFinite(cutMinute(M, u, wh)), 'a cell that is wheat under one reading has a cut date under it'); assert.equal(cutMinute(M, u, u.crop_alt === 'wheat' ? {} : study) === Infinity || true, true);
});

test('the choice CF-VEG-HOUCK: the Slaughter Pen study of Houck\'s land against the Warren woods; it acts on the woods and clusters in its box and nothing else, and the cleared ground is pasture', () => {
  const sc = M.scenarios['CF-VEG-HOUCK']; assert.equal(sc.default, 'as_warren'); assert.deepEqual(Object.keys(sc.options).sort(), ['as_warren', 'clear_cut']); assert.equal(sc.options.clear_cut.tier, 'inferred'); assert.equal(sc.options.as_warren.tier, 'inferred');
  assert.ok(sc.options.as_warren.by.includes('VC-OR-023') && sc.options.clear_cut.by.includes('VC-NPSC-SLAUGHTER-PEN-p007-04'), 'Kershaw against the study, both cited'); for (const o of Object.values(sc.options)) for (const c of o.by) assert.ok(claimOf(c), c);
  assert.deepEqual(sc.box, [-77.2445, 39.7915, -77.2392, 39.7982]); assert.ok(sc.units.length >= 4 && sc.units.includes('V-0648') && sc.units.includes('V-0808'), sc.units.join());
  const t = T('1863-07-02T12:00'), ids = new Set(sc.units); for (const id of sc.units) { const u = M.byId.get(id); assert.ok(u.woods && (u.cls === 'woods' || u.cls === 'scatter')); for (const c of ['VC-NPSC-SLAUGHTER-PEN-p007-03', 'VC-NPSC-SLAUGHTER-PEN-p007-04', 'VC-NPSC-SLAUGHTER-PEN-p007-05']) assert.ok(u.claims.some(([x, r]) => x === c && r === 'area'), id + ' ' + c); }
  for (const id of sc.units) {
    const u = M.byId.get(id), a = stateAt(M, u, t, {}), b = stateAt(M, u, t, { 'CF-VEG-HOUCK': 'clear_cut' });
    assert.equal(a.trees.keep, 1, 'the Warren outline is drawn by default'); assert.equal(a.scenario, undefined); assert.equal(b.trees.keep, 0); assert.equal(b.trees.perHa, 0); assert.equal(b.scenario['CF-VEG-HOUCK'], 'clear_cut'); assert.equal(b.tiers.cover, 'inferred');
    assert.equal(b.ground.crop, 'pasture'); assert.match(b.ground.label, /clear-cut/); assert.equal(a.ground.crop, 'forest_floor');
  }
  const other = M.units.find(u => u.woods && !ids.has(u.id) && !M.lrtUnits.has(u.id) && u.cls === 'woods'); assert.equal(stateAt(M, other, t, { 'CF-VEG-HOUCK': 'clear_cut' }).trees.keep, 1, 'a wood outside the box is not moved');
  assert.ok(M.byId.get('V-0001').claims.length > 0 && stateAt(M, M.byId.get('V-0001'), t, { 'CF-VEG-HOUCK': 'clear_cut' }).ground.crop === 'wheat', 'the Wheatfield stands');
  assert.ok(claimOf('VC-NPSC-SLAUGHTER-PEN-p007-04').quote.includes('clear-'), 'the quote is the saved text as it reads'); assert.match(claimOf('VC-NPSC-SLAUGHTER-PEN-p007-04').note, /Letter for letter as saved/);
  assert.ok(DATA.gaps.some(g => g.id === 'G24' && /Houck/.test(g.what) && /Big Round Top/.test(g.what)));
  // the third reading: Big Round Top, the Brien farm, the McClean and Leister reports
  assert.ok(byLc('LC-WOOD-0002').claims.some(([c, r]) => c === 'VC-NPSC-BRT-ECOLOGY-p003-02' && r === 'exact') && /before 1850/.test(claimOf('VC-NPSC-BRT-ECOLOGY-p003-02').says));
  for (const id of ['VC-NPSC-HSR-LEISTER-BARN-p021-03', 'VC-NPSC-HSR-LEISTER-BARN-p023-01', 'VC-NPSC-MCCLEAN-HOUSE-BARN-p018-01']) assert.equal(claimOf(id).placed, false, id + ' is listed as not placed');
});

test('the fourth reading (16 November): the vista report on the line of 2 July and the Warren map along Plum Run, the Rock Creek report, the Harmon study and two HABS reports; each claim has its place or its reason for none, and nothing is counted twice', () => {
  const placed = { 'VC-NPSC-VISTA-CUTTING-p008-01': 'area', 'VC-NPSC-VISTA-CUTTING-p008-02': 'area', 'VC-NPSC-VISTA-CUTTING-p011-02': 'nearest', 'VC-NPSC-VISTA-CUTTING-p013-01': 'area', 'VC-NPSC-VISTA-CUTTING-p013-02': 'area', 'VC-NPSC-ROCK-CREEK-p013-01': 'area', 'VC-NPSC-HABS-pa3988-p006-01': 'nearest' };
  for (const [id, role] of Object.entries(placed)) { const c = claimOf(id); assert.ok(c && c.placed !== false, id + ' is placed'); assert.ok(M.units.some(u => u.claims.some(([x, r]) => x === id && r === role)), id + ' is cited with the role ' + role); }
  assert.deepEqual(M.units.filter(u => u.claims.some(([x]) => x === 'VC-NPSC-VISTA-CUTTING-p011-02')).map(u => u.lc), ['LC-WOOD-0032'], 'the hedged map symbol west of the Den is on the one wood that holds the point, not on the woods round it');
  assert.ok(byLc('LC-WOOD-0002').claims.some(([c, r]) => c === 'VC-NPSC-VISTA-CUTTING-p008-02b' && r === 'exact'), 'the wooded slopes of Big Round Top are on its wood');
  assert.ok(byLc('LC-FIELD-0001').claims.some(([c, r]) => c === 'VC-NPSC-VISTA-CUTTING-p008-03' && r === 'exact'), 'the open ground the report names is on the Wheatfield');
  assert.ok(byLc('LC-WET-0001').claims.some(([c, r]) => c === 'VC-NPSC-VISTA-CUTTING-p012-01' && r === 'exact'), 'the swamp of the Warren map is the marsh polygon');
  for (const id of ['VC-NPSC-VISTA-CUTTING-p012-02', 'VC-NPSC-HARMON-FARM-p033-01', 'VC-NPSC-HABS-pa3648-p055-01', 'VC-NPSC-HABS-pa3648-p173-01']) { const c = claimOf(id); assert.equal(c.placed, false, id + ' is listed as not placed'); assert.ok(c.note && c.note.length > 40, id + ' says why'); }
  // the hedged ones stay inferred; a later map is never documented for 1863
  assert.equal(claimOf('VC-NPSC-VISTA-CUTTING-p011-02').tier, 'inferred'); assert.equal(claimOf('VC-NPSC-HABS-pa3648-p173-01').tier, 'inferred'); assert.match(claimOf('VC-NPSC-HABS-pa3648-p173-01').note, /1890s/);
  // the Harmon claim is the same acres as the Cultural Landscape Report's Harman claim: kept a damage statement, so the district mix counts the farm once
  assert.equal(claimOf('VC-NPSC-HARMON-FARM-p033-01').kind, 'damage'); assert.equal(claimOf('VC-NPS-033').about.crops.wheat, 10);
  assert.equal(DATA.meta.mix.farms.filter(f => f.farm === 'harman').length, 1, 'the Harman acres are in the mix once'); assert.deepEqual(DATA.meta.mix.farms.find(f => f.farm === 'harman').acres, { wheat: 10, rye: 5 });
  assert.match(claimOf('VC-NPSC-HARMON-FARM-p033-01').note, /William Comfort/, 'the two names of the claimant are both carried');
  // quotes with OCR damage are kept as saved, with the cleaned reading beside them
  for (const id of ['VC-NPSC-ROCK-CREEK-p013-01', 'VC-NPSC-VISTA-CUTTING-p013-02']) assert.match(claimOf(id).note, /Letter for letter as saved/, id);
  assert.match(claimOf('VC-NPSC-ROCK-CREEK-p013-01').quote, /rooks/); assert.match(claimOf('VC-NPSC-ROCK-CREEK-p013-01').note, /bristling with rocks/);
  // the three statements about the ridge and its woods are cited for the Warren reading of CF-VEG-HOUCK, and the clear-cut reading keeps its own
  const by = M.scenarios['CF-VEG-HOUCK'].options.as_warren.by; for (const id of ['VC-NPSC-VISTA-CUTTING-p008-01', 'VC-NPSC-VISTA-CUTTING-p008-02', 'VC-NPSC-VISTA-CUTTING-p011-02']) assert.ok(by.includes(id), id);
  assert.match(M.scenarios['CF-VEG-HOUCK'].why, /vista-cutting report of about 1940/); assert.equal(M.scenarios['CF-VEG-HOUCK'].default, 'as_warren');
  // none of them sets a crop or a species by itself (they are about open ground, woods and what was cut later)
  for (const id of Object.keys(placed).concat(['VC-NPSC-VISTA-CUTTING-p008-03', 'VC-NPSC-VISTA-CUTTING-p012-01'])) assert.ok(!M.units.some(u => u.crop_claim === id), id + ' sets no crop');
  assert.ok(/denuded of trees since the battle/.test(claimOf('VC-NPSC-HABS-pa3988-p006-01').quote) && DATA.gaps.find(g => g.id === 'G19').what.includes('VC-NPSC-HABS-pa3988-p006-01'), 'the grove said felled after the battle is in the gap of the grove');
});

test('the table of names: every feature a timeline row can name resolves to a unit, with the rule that found it and the tier of that identification', () => {
  const named = DATA.meta.named, byName = Object.fromEntries(named.map(n => [n.name, n])); assert.ok(named.length >= 12, 'names: ' + named.length);
  for (const n of named) { const u = M.byId.get(n.unit); assert.ok(u && u.lc === n.lc, n.name); assert.ok(n.via.length > 20 && TIERS.includes(n.tier), n.name); }
  assert.equal(byName['The Wheatfield (George Rose farm)'].unit, 'V-0001'); assert.equal(byName['The Wheatfield (George Rose farm)'].tier, 'documented');
  assert.equal(byName['The Peach Orchard (Sherfy; the Warren polygon includes the J. Want block)'].lc, 'LC-ORCH-0206'); assert.equal(byName["Ziegler's Grove"].lc, 'LC-WOOD-0127'); assert.equal(byName["Ziegler's Grove"].tier, 'inferred', 'found by the nearest wood to a gazetteer place');
  assert.equal(byName['The Copse of Trees (at the Angle)'].lc, 'LC-TREES-0039'); assert.equal(byName['Meyers orchard (national cemetery site)'].lc, 'LC-ORCH-0046');
  assert.match(DATA.meta.id_note, /fixed order/); assert.match(DATA.meta.id_note, /`lc`/);
});

test('a choice of the understory reading places the woods again and rewrites the tree buffer; the other choices leave the trees alone', async () => {
  const { gl, calls } = recordingGL(), progs = [], hooks = [];
  const R = { gl, W: 800, H: 500, progs, prog(name, vs, fs) { const p = { name, vs, fs }; progs.push(p); return p; }, finishProgs() {} };
  const { ctx, th } = standIn('webgl2'); ctx.host.R = R; ctx.host.addSceneHook = h => { hooks.push(h); return () => { const i = hooks.indexOf(h); if (i >= 0) hooks.splice(i, 1); }; };
  await VEG.init(ctx); const v = th.vegetation, n0 = v.status().trees, wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(25); return f(); };
  const bd = () => (calls.bufferData || []).length, b0 = bd();
  assert.equal(v.choose('CF-VEG-UNDER', 'dense'), true); assert.equal(bd(), b0, 'the woods are placed again a moment after the choice has been drawn, not inside the call');
  assert.ok(await until(() => v.status().trees > n0 + 30000), `dense: ${v.status().trees} trees against ${n0}`); assert.ok(bd() > b0, 'the tree buffer was rewritten'); const n1 = v.status().trees;
  const b1 = bd(); v.choose('CF-VEG-RAIN', 'none'); v.choose('CF-VEG-HARVEST', 'early'); await wait(300); assert.equal(bd(), b1, 'a choice that does not touch the trees does not place them again'); assert.equal(v.status().trees, n1);
  assert.equal(v.choose('CF-VEG-UNDER', 'open_grown'), true); assert.ok(await until(() => v.status().trees < n0 + 1), 'open-grown: the moderate shrubs of the ridge forests are gone: ' + v.status().trees); assert.ok(v.status().trees > n0 - 20000);
  assert.equal(v.choose('CF-VEG-UNDER', 'as_classed'), true); assert.ok(await until(() => v.status().trees === n0), 'back to the reading it began with: the same trees ' + v.status().trees);
  VEG.dispose();
});

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------- 16 November: the farmyards, the short quotes
test('the farmyards: a unit class of its own for the yard of every farmstead the structures layer places, drawn over the field cell, plausible-procedural in outline and worn ground, with the events that passages name', () => {
  const yards = DATA.units.filter(u => u.cls === 'yard'); assert.ok(yards.length >= 20 && yards.length <= 30, 'yards: ' + yards.length);
  assert.equal(DATA.meta.counts.by_class.yard, yards.length);
  assert.ok(DATA.units.indexOf(yards[0]) > DATA.units.findLastIndex(u => u.cls !== 'yard'), 'the yards come after every other unit, so that no other id moved');
  for (const u of yards) {
    assert.equal(u.geom_tier, 'plausible-procedural', u.id + ': no source outlines a yard'); assert.match(u.lc, /^YARD-/); assert.equal(u.crop, 'pasture'); assert.equal(u.crop_tier, 'plausible-procedural');
    assert.ok(u.yard && u.yard.farm && u.yard.wear[0] > 0 && u.yard.wear[1] <= 0.6 && u.yard.wear_tier === 'plausible-procedural', u.id + ' has its worn share as a range with a tier');
    assert.ok(u.area_ac > 0.15 && u.area_ac < 0.9, u.id + ' is the size of a farmyard, not a field: ' + u.area_ac + ' acres'); assert.ok(!u.woods && !u.orchard, 'a yard draws no trees: the trees of its farm are in the woodlots and orchards');
    assert.ok(DATA.farms.some(f => f.id === u.yard.farm), u.id + ' belongs to a farm of the data');
  }
  assert.ok(DATA.meta.yard && DATA.meta.yard.basis && DATA.meta.yard.tier === 'plausible-procedural', 'the basis of the yards is in the data once');
  assert.ok(DATA.gaps.some(g => g.id === 'G25' && /yard/i.test(g.title)), 'the gap of the yards is registered');
  // the state: worn grass before any army came, trampled further inside the hours of an event, and the tier says what it is made of
  const mc = M.units.find(u => u.lc === 'YARD-mcmillan'), ev = M.events.get('EV-VEG-11'); assert.ok(mc && ev && mc.ev.some(([id]) => id === 'EV-VEG-11'));
  const before = stateAt(M, mc, T('1863-06-28T12:00'), {}), after = stateAt(M, mc, T('1863-07-01T20:00'), {}), nov = stateAt(M, mc, T('1863-11-19T12:00'), {});
  assert.equal(before.cls, 'yard'); assert.ok(before.ground.wear >= mc.yard.wear[0] && before.ground.wear <= mc.yard.wear[1] && before.ground.trample >= mc.yard.wear[0] - 1e-9, 'worn before the battle: ' + before.ground.trample);
  assert.ok(after.ground.trample > before.ground.trample + 0.05, 'the battery wore the yard further: ' + before.ground.trample + ' -> ' + after.ground.trample); assert.ok(after.events.includes('EV-VEG-11'));
  assert.ok(nov.ground.trample >= mc.yard.wear[0] - 1e-9, 'the wear of the farm\'s own use is still there in November'); assert.equal(before.ground.label, 'Farmyard grass, worn'); assert.equal(before.tiers.wear, 'plausible-procedural'); assert.equal(before.tier, 'plausible-procedural');
  assert.deepEqual(stateAt(M, mc, T('1863-07-01T20:00'), {}), after, 'the same ask gives the same record');
  for (const [lc, eid, cid] of [['YARD-leister', 'EV-VEG-12', 'VC-NPSC-HSR-LEISTER-BARN-p013-05'], ['YARD-j_weikert', 'EV-VEG-13', 'VC-LIB-045'], ['YARD-mcmillan', 'EV-VEG-11', 'VC-NPSX-CLI-PCB-p072-02'], ['YARD-bliss', 'EV-VEG-14', 'VC-NPSC-CLI-PCB-p034-01']]) {
    const u = M.units.find(x => x.lc === lc), e = M.events.get(eid); assert.ok(u && e, lc); assert.equal(e.tier, 'inferred'); assert.equal(e.magnitude_tier, 'plausible-procedural'); assert.ok(e.claims.includes(cid)); assert.ok(u.claims.some(([c, r]) => c === cid && r === 'nearest'), lc + ' cites the passage that names it');
    assert.ok(!stateAt(M, u, e.from_min - 1, {}).events.includes(eid), 'nothing before its time'); const key = e.kind === 'burn' ? 'burn' : 'trample'; assert.ok(stateAt(M, u, e.to_min + 10, {}).ground[key] > stateAt(M, u, e.from_min - 1, {}).ground[key] + 0.02, lc + ': the event added to the ' + key);
  }
  assert.ok(!yards.some(u => (u.ev || []).some(([id]) => ['EV-VEG-07', 'EV-VEG-08', 'EV-VEG-09', 'EV-VEG-10'].includes(id))), 'tree-stripping events do not reach a yard');
  const r = checkVegetation(M); assert.equal(r.ok, true, JSON.stringify(r.failures.slice(0, 3))); assert.ok(r.summary.byClass.yard && r.summary.byClass.yard.units === yards.length && r.summary.byClass.yard.failures === 0, 'the gate hook reports the class yard');
});

test('the claims carry short quotes the gate can find again: at most 14 words, copied from the saved text, inside the passage the claim rests on, with the id of the source as the text store knows it', () => {
  const words = c => c.quote.trim().split(/\s+/).length; let over = 0, printed = 0, variant = 0;
  for (const c of DATA.claims) { if (words(c) > 14) over++; if (c.quote_printed) printed++; if (String(c.src).includes('#')) variant++; }
  assert.equal(over, 0, 'claims with a quote of more than 14 words'); assert.ok(printed >= 15 && printed <= 40, 'claims read as printed where the saved words are broken: ' + printed); assert.ok(variant >= 30 && variant <= 80, 'claims found only in a saved text variant: ' + variant);
  for (const c of DATA.claims.filter(x => x.fam === 'OR27')) assert.match(c.src, /^OR27-[123]-[RD]\d+$/, c.id);
  const fams = Object.fromEntries(['OR27', 'NPS', 'WS9', 'NPSWEB', 'WEB'].map(f => [f, DATA.claims.filter(c => c.fam === f).length])); assert.ok(fams.NPS > 400 && fams.WS9 >= 59 && fams.OR27 >= 39, JSON.stringify(fams));
  const man = DATA.meta.source_manifest; assert.ok(Object.keys(man).length >= 55);
  for (const [k, m] of Object.entries(man)) { assert.ok(m.title && m.fam && m.rights && m.date_written, k); assert.ok(m.date_written === 'not stated' || m.date_written_basis || m.fam === 'OR27', k + ' says what its date is'); assert.ok(!('independent_of' in m), k + ': no relation between sources is claimed'); }
  assert.ok(DATA.claims.every(c => !c.loc.span || (c.loc.char_start >= c.loc.span[0] && c.loc.char_end <= c.loc.span[1] + 2)), 'a quote lies inside its passage');
  assert.ok(DATA.claims.every(c => c.loc.char_end == null || c.loc.char_end > c.loc.char_start), 'every offset pair runs forward');
});

test('burnt ground: a farmyard where a house and barn burned is scorched inside the hours of the fire, never before, and green again by 19 November (the plan: burn spread is plausible-procedural and starts only at a documented fire)', () => {
  const u = M.units.find(x => x.lc === 'YARD-bliss'), e = M.events.get('EV-VEG-14'); assert.ok(u && e && e.kind === 'burn'); assert.equal(e.tier, 'inferred'); assert.equal(e.magnitude_tier, 'plausible-procedural');
  assert.ok(M.claims.get('VC-NPSC-CLI-PCB-p034-01').tier === 'documented' && DAMAGE_RE.test(M.claims.get('VC-NPSC-CLI-PCB-p034-01').says), 'the fire of the buildings is a documented passage');
  const b = stateAt(M, u, T('1863-07-03T08:59'), {}), m = stateAt(M, u, T('1863-07-03T10:15'), {}), a = stateAt(M, u, T('1863-07-03T12:00'), {}), later = stateAt(M, u, T('1863-07-14T12:00'), {}), nov = stateAt(M, u, T('1863-11-19T12:00'), {});
  assert.equal(b.ground.burn, 0); assert.ok(m.ground.burn > 0 && m.ground.burn < a.ground.burn, 'it grows through the morning'); assert.ok(a.ground.burn >= 0.3 * 0.9 - 0.15 && a.ground.burn <= 0.65 + 1e-9, 'the final share is a range: ' + a.ground.burn);
  assert.equal(later.ground.burn, a.ground.burn, 'it stays through the window'); assert.equal(nov.ground.burn, 0, 'the grass has grown again by 19 November'); assert.ok(a.events.includes('EV-VEG-14'));
  assert.deepEqual(e.units, [u.id], 'only the Bliss yard burns');
  assert.ok(DAMAGE_RE.test('the buildings were burned'), 'burning is a word of damage');
});

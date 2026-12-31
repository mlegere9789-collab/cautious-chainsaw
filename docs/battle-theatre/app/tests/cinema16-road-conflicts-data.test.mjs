// Round 16 Phase B engine round (DEC-CIN16-ENGINE-1): the DATA of the two decided road conflicts (DEC-CIN16-ROADS-1, -2, -3) and what they do to the layer, on the tree the freeze writes. The mechanism is tested by
// tests/cinema16-road-conflicts.test.mjs (fixtures, loader refusals); here the real rows are read against the held text, the starting views and labels, every alternative road, the cards, the nine cavalry units and unitDeps.
//   CF-ROAD-2C-RESERVE  cs-2c-res-art-1vaartbn, cs-2c-res-art-nelson   starting view Chambersburg Pike (Pendleton OR27-2-R428 p. 349, claim tier documented), Harrisburg Road and Carlisle Road selectable
//   CF-ROAD-2C-JONES    cs-2c-early-jones                              starting view Harrisburg Road (the division's road), York Pike selectable (Brown OR27-2-R468, printed p. 456 on the scan)
//   node --test docs/battle-theatre/app/tests/cinema16-road-conflicts-data.test.mjs      (builds the layer a few times: about 1 minute)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { buildProduct, unitDeps, unitBehaviours, conflictOptions, interactionGroups, buildScenarioSet } from '../../../../tools/bt/gates/q456_lib.mjs';
import { roadConflictsToConflicts, pdfChoices, DELEGATED_KEY, DELEGATED_NOTE } from '../src/scenario-defaults.mjs';
import { ROAD_CONFLICT_LABEL } from '../src/history/placement.mjs';

const BT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), ROOT = path.resolve(BT, '..', '..'), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const PC = J('app/data/placement-claims.json'), SA = J('app/data/sibling-approach.json'), REV = J('app/data/sibling-review.json'), CUR = J('app/data/claim-curation.json');
const RC = Object.fromEntries((PC.road_conflicts || []).map(r => [r.id, r]));
const RESERVE = 'CF-ROAD-2C-RESERVE', JONES = 'CF-ROAD-2C-JONES', R2 = ['cs-2c-res-art-1vaartbn', 'cs-2c-res-art-nelson'], J1 = 'cs-2c-early-jones';
const NINE = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv', 'us-cav-3d-custer-1mi', 'us-cav-3d-custer-5mi', 'us-cav-3d-custer-6mi', 'us-cav-3d-custer-7mi', 'us-cav-art'];      // the eighth is a formation of eight batteries now (LCA)
// DEC-RECON-ROSTER-2: the units of the three conflicts are FORMATIONS of batteries in the roster now (the conflicts name them with `formation_units`); the layer draws and the gates count their batteries.
const UNITS_ALL = J('history/units.json').units, KIDS = id => (UNITS_ALL.find(u => u.id === id) || {}).children || [], L2 = R2.flatMap(KIDS), LJ = KIDS(J1), LCA = KIDS('us-cav-art');
const norm = s => String(s).replace(/-\s*\n\s*/g, '').replace(/\s+/g, ' ').trim();

test('the two conflicts are in the data with the decided starting views and readings, each reading with its road, tier, evidence and (for a non-starting view) why it is not the default', () => {
  assert.deepEqual(Object.keys(RC).sort(), [JONES, RESERVE]);
  const r = RC[RESERVE], j = RC[JONES];
  assert.deepEqual(r.units, R2); assert.equal(r.start, 'chambersburg-pike'); assert.deepEqual(r.readings.map(x => [x.key, x.road]), [['chambersburg-pike', 'Chambersburg Pike'], ['harrisburg-road', 'Harrisburg Road'], ['carlisle-road', 'Carlisle Road']]);
  assert.deepEqual(j.units, [J1]); assert.equal(j.start, 'harrisburg-road'); assert.equal(j.supersedes_block, true); assert.deepEqual(j.readings.map(x => [x.key, x.road]), [['harrisburg-road', 'Harrisburg Road'], ['york-pike', 'York Pike']]);
  for (const c of [r, j]) { assert.equal(c.class, 'weighted'); assert.ok(c.class_why.length > 30); assert.equal(c.register, 'EG-0947'); for (const x of c.readings) { assert.ok(['inferred', 'plausible-procedural'].includes(x.tier)); assert.ok(x.words.length >= 1, x.key); if (x.key !== c.start) assert.ok(x.why_not_default.length > 30, x.key); } }
  assert.equal(r.readings[0].tier, 'inferred'); assert.equal(j.readings[0].tier, 'plausible-procedural', 'the attachment of the battalion to the division road is modelled');
  assert.deepEqual(CUR.road_conflicts.map(x => x.id), [RESERVE, JONES], 'the data of the product is the curation table, rebuilt');
  assert.equal(CUR.approach_block.some(b => b.unit === J1), true, 'the block row stays in the data (listed on the card); the conflict supersedes it');
});

test('the Pendleton and Brown rows are read against the held text: the quotation is in the OR record, the claim says exactly what it supports and nothing more', () => {
  const D = Object.fromEntries(fs.readFileSync(path.join(BT, 'history/positions/positions_D.jsonl'), 'utf8').split(/\r?\n/).filter(Boolean).map(l => JSON.parse(l)).map(c => [c.claim_id, c]));
  const text = ['cu31924077728255_djvu.txt'].map(f => path.join(ROOT, 'tmp/library/or27', f)).filter(f => fs.existsSync(f)).map(f => norm(fs.readFileSync(f, 'utf8')))[0];
  for (const u of ['1vaartbn', 'nelson']) {
    const p = D[`PD-2c-res-art-${u}-02`], b = D[`PD-2c-res-art-${u}-03`];
    for (const c of [p, b]) { assert.equal(c.unit_id, 'cs-2c-res-art-' + u); assert.equal(c.claim_support_verified, true); assert.equal(c.fidelity_check, c === b ? 'corrected' : 'passed_full_read'); assert.equal(c.tier, 'documented'); assert.ok(c.fidelity_note.length > 60); assert.ok(c.source.quote.trim().split(/\s+/).length < 15, 'a quote of under 15 words'); }
    assert.equal(p.source.report_id, 'OR27-2-R428'); assert.equal(p.source.printed_page, '349'); assert.equal(p.source.interpolated, false); assert.match(p.source.quote, /two reserve battalions, Second Corps, came up with Johnson's division on the Cashtown road/);
    assert.equal(b.source.report_id, 'OR27-2-R468'); assert.equal(b.source.printed_page, '456'); assert.equal(b.source.interpolated, false); assert.equal(b.ocr_uncertain, true); assert.equal(b.place.direction_or_road, null, 'Brown prints no road for the reserve battalions');
    assert.equal(p.kind, 'arrival_road'); assert.equal(b.kind, 'movement');
    assert.ok(!/\bhour\b|\bat \d/.test(p.activity), 'no hour is claimed'); assert.equal(p.when.t_iso, null); assert.equal(b.when.t_iso, null);
    if (text) for (const c of [p, b]) assert.ok(text.includes(norm(c.source.quote)), `${c.claim_id}: the quotation is in the OR text`); else console.log('# the OR text (tmp/library/or27) is absent: the quotations were not re-found');
  }
  assert.equal(CUR.approach.some(a => /^PD-2c-res-art-/.test(a.claim)), false, 'the reserve battalions have NO claim-approach record of their own: their road is the starting view of the conflict (one mechanism)');
});

test('the layer: the starting view is drawn with its label and tier; every alternative road is a selectable scenario that draws the unit on its road; the other units do not move', async () => {
  const P = await buildProduct({ stage: false }), L = P.layer, u = id => L.units.find(x => x.id === id);
  const j = u(LJ[0]); assert.equal(j.drawn, true); assert.equal(j.approach.kind, 'conflict'); assert.equal(j.approach.road, 'Harrisburg Road'); assert.equal(j.approach.tier, 'plausible-procedural'); assert.equal(j.approach.road_conflict.label, ROAD_CONFLICT_LABEL);
  assert.match(j.approach.text, /Default chosen under delegated authority, reversible by the owner/); assert.match(j.approach.text, /York Pike/); assert.match(j.approach.text, /456-458|page 456/);
  const base = L.both({}), alt = L.both({ choices: { [JONES]: 'york-pike' }, optionText: {} }), enter = (r, id) => r.events.find(e => e.unit === id && e.type === 'enter').at;
  for (const l of LJ) { assert.notDeepEqual(enter(base, l), enter(alt, l), l); assert.equal(L.plansFor({ choices: { [JONES]: 'york-pike' } }).get(l).road, 'York Pike', l); }
  // the reserve battalions: the road is carried (three readings), the record gives them no place on the ground (Nelson's only label is outside the ground, the First Virginia battalion has none): nothing is drawn, whichever road
  // round 17 (DEC-RECON-ARRIVALS-2, DEC-ARRIVALS-RULE2-1): the battalions now have places named in their reports' words (stops RC-NELSON-1..3, RC-1VAART-1): drawn on every reading, each on its road; before: not drawn, 'nothing is drawn where no place exists'
  for (const id of L2) { const x = u(id); assert.equal(x.drawn, true, id); assert.equal(x.render.status, 'moving'); assert.equal(x.approach.kind, 'conflict'); for (const k of ['chambersburg-pike', 'harrisburg-road', 'carlisle-road']) { const p = L.plansFor({ choices: { [RESERVE]: k } }).get(id); assert.equal(p.status, 'moving', id + k); assert.equal(p.road, { 'chambersburg-pike': 'Chambersburg Pike', 'harrisburg-road': 'Harrisburg Road', 'carlisle-road': 'Carlisle Road' }[k]); } assert.ok(base.arrivals.some(a => a.unit === id && a.entry)); }
  const key = (r, id) => JSON.stringify([r.arrivals.filter(a => a.unit === id), r.events.filter(e => e.unit === id)]), RCU = new Set(L.placement.rc.flatMap(r => r.units || []));
  for (const [c, ks, own] of [[JONES, ['york-pike'], LJ], [RESERVE, ['harrisburg-road', 'carlisle-road'], L2]]) for (const k of ks) { const o = L.both({ choices: { [c]: k }, optionText: {} }); for (const x of L.units) if (!own.includes(x.id) && !RCU.has(x.id)) assert.equal(key(o, x.id), key(base, x.id), `${x.id} must not change with ${c}=${k}`); }      // round 17: the units of the other road conflicts queue behind the conflicts ahead of them on a shared road (unitDeps lists those: the Stuart conflicts sort after CF-ROAD-2C-*)
  assert.ok(P.layer.meta.linkedConflicts.includes(RESERVE) && P.layer.meta.linkedConflicts.includes(JONES));
});

test('the product offers both conflicts: starting view delegated and labelled, every alternative road an option with page and words, no PDF value; the picker data (loadConflicts) holds them', async () => {
  const P = await buildProduct({ stage: false }), byId = new Map(P.conflicts.map(c => [c.id, c]));
  for (const [id, start, alts] of [[RESERVE, /Chambersburg Pike/, ['harrisburg-road', 'carlisle-road']], [JONES, /Harrisburg Road/, ['york-pike']]]) {
    const c = byId.get(id); assert.ok(c, id); assert.equal(c.kind, 'road'); assert.equal(c.noPdfDefault, true); assert.equal(c.delegated.note, DELEGATED_NOTE); assert.match(c.options[0].label, start); assert.equal(c.options[0].key, DELEGATED_KEY);
    assert.deepEqual(c.options.slice(1).map(o => o.key), alts); assert.ok(c.options.every(o => o.key !== 'recommended' && o.key !== 'range')); assert.ok(c.printed.values.length > 200 && /p\. /.test(c.printed.values), 'the reading list carries pages and words');
    for (const o of c.options.slice(1)) assert.ok(o.reason && o.reason.length > 30, o.key);
  }
  assert.match(byId.get(RESERVE).printed.values, /349/); assert.match(byId.get(RESERVE).printed.values, /Cashtown road/); assert.match(byId.get(JONES).printed.values, /York road/);
  const cs = [...byId.values()].filter(c => c.kind === 'road'); assert.deepEqual(pdfChoices(cs), { [JONES]: DELEGATED_KEY, [RESERVE]: DELEGATED_KEY, 'CF-ROAD-11C-ARTY': DELEGATED_KEY, 'CF-ROAD-CAV-ART': DELEGATED_KEY, 'CF-ROAD-CUSTER': DELEGATED_KEY, 'CF-ROAD-STUART-FLEE': DELEGATED_KEY, 'CF-ROAD-STUART-WLEE': DELEGATED_KEY });      // round 17: five conflicts of reconstructed readings (tests/recon-arrivals2.test.mjs) join the two
});

test('unitDeps lists the road conflicts for their units (and for the units queued after them), the groups follow, and the factorisation holds measured for every option', async () => {
  const P = await buildProduct({ stage: false }), deps = unitDeps(P), opts = conflictOptions(P), U = P.layer.units;
  assert.deepEqual(opts[RESERVE].map(o => o.key), [DELEGATED_KEY, 'harrisburg-road', 'carlisle-road']); assert.deepEqual(opts[JONES].map(o => o.key), [DELEGATED_KEY, 'york-pike']);
  for (const id of L2) assert.ok(deps.get(id).includes(RESERVE), id); for (const id of LJ) assert.ok(deps.get(id).includes(JONES), id);
  const first = buildScenarioSet(P, { mode: 'default' }).list[0], base = unitBehaviours(P.layer, first).hashes; let changed = 0;
  for (const c of [RESERVE, JONES]) for (const o of opts[c]) { const sc = { id: 'one:' + c + '=' + o.key, choices: { ...first.choices, [c]: o.key }, optionText: { ...first.optionText, [c]: o.text } }, h = unitBehaviours(P.layer, sc).hashes; for (const x of U) if (h.get(x.id) !== base.get(x.id)) { changed++; assert.ok(deps.get(x.id).includes(c), `${x.id} changes with ${c}=${o.key} and does not list it`); } }
  assert.ok(changed >= 1, 'a unit changes with a road conflict: ' + changed);
  const g = interactionGroups(P, deps).filter(x => x.some(c => c.startsWith('CF-ROAD-'))); assert.ok(g.length >= 1);
  const total = g.reduce((a, gr) => a + gr.reduce((p, c) => p * opts[c].length, 1), 0); assert.ok(total >= 3, 'the road groups hold ' + total + ' scenarios');      // round 17: the five reconstructed conflicts add readings and groups (before: 3 and 2 values, 3 + 2 scenarios or 6 when one group)
});

test('the nine cavalry units are NOT drawn from corps sibling roads (DEC-CIN16-ROADS-1): siblings_disagree stays, the formations are listed as own-route formations, and a single record under the 3rd Division cannot draw the rest', async () => {
  for (const id of [...NINE.filter(x => x !== 'us-cav-art'), ...LCA]) { assert.equal(SA.leaves[id].status, 'open', id); assert.equal(SA.leaves[id].code, 'siblings_disagree', id); }
  assert.deepEqual(Object.keys(REV.own_route_formations).sort(), ['us-cav-3d', 'us-cav-art']); assert.deepEqual(Object.keys(SA.own_route_formations).sort(), ['us-cav-3d', 'us-cav-art']); assert.ok(SA.codes.own_route_formation);
  const P = await buildProduct({ stage: false }); for (const id of [...NINE.filter(x => x !== 'us-cav-art'), ...LCA]) { const x = P.layer.units.find(y => y.id === id); assert.equal(x.drawn, true, id); assert.ok(['conflict', 'reconstructed'].includes(x.approach.kind), id + ': a road of its own (a reconstructed road or a road conflict of reconstructed readings, DEC-RECON-ARRIVALS-2), never a sibling road'); }      // round 17: drawn by the division's own words, not by a sibling road
});

test('the sibling records do not rest on a road conflict, and the units of the conflicts are not leaves of the sibling rule', () => {
  assert.ok(!JSON.stringify(SA.approach).includes('ARC-')); for (const l of LJ) assert.equal(SA.leaves[l], undefined, l + ': a battery of Jones\' battalion has a road of its own now (the conflict) and a place: it is drawn, no open leaf of the rule');
  // DEC-GROUND-EXTEND-1 (2026-12-30) placed Nelson's battalion (RP-NELSON-AM, a marked reconstruction from the printed words of the report): its batteries are no open leaf; the Virginia battalion's batteries still have no place.
  for (const id of L2) { const v = SA.leaves[id]; if (!v) continue; assert.equal(v.status, 'open', id); assert.equal(v.code, 'road_conflict_no_place', id + ': the road is carried, no sibling road is taken, and nothing is drawn where no place exists'); }      // the First Virginia Artillery's four batteries are open leaves of the rule; Nelson's three have a place of their own (the claim stop) and are no open leaf
  assert.ok(KIDS('cs-2c-res-art-1vaartbn').every(id => SA.leaves[id] && SA.leaves[id].code === 'road_conflict_no_place'), 'the four batteries of the First Virginia Artillery are open leaves of the rule'); assert.ok(SA.codes.road_conflict_no_place);
  for (const a of SA.approach) assert.ok(a.kind === 'sibling' && a.modelled === true);
});

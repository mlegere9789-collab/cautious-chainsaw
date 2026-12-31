// Round 16 (DEC-CIN16-ENGINE-1): ROAD CONFLICTS. The engine mechanism by which a source conflict varies the road of approach of a unit (placement-claims.json `road_conflicts`, read by placement.mjs, drawn per scenario by real.mjs,
// offered as a conflict of the product by scenario-defaults.mjs / data.mjs, listed by unitDeps of tools/bt/gates/q456_lib.mjs, never a "documented sibling" of tools/sibling-rule.mjs).
// These tests run on the data of the tree WITHOUT the freeze: the conflict is a fixture injected into the raw inputs of the layer (it replaces the file's own `road_conflicts`, so the tests hold the same on the frozen tree), built from
// the real units, the real gazetteer and a real claim of the ledger (PD-2c-early-jones-05: Brown, OR27-2-R468 pp. 456-458, "coming up on the York road with Early's division", Jones' battalion). The data of DEC-CIN16-ROADS-1/-2/-3 is
// tested by tests/cinema16-road-conflicts-data.test.mjs, which the freeze (round16/staging/freeze_apply.py) copies in.
// Each rule has a NEGATIVE CONTROL: the same input with the defect injected must be refused or must change the outcome.
//   node --test docs/battle-theatre/app/tests/cinema16-road-conflicts.test.mjs      (builds the layer a few times: about 1 minute)
import test from 'node:test'; import assert from 'node:assert/strict';
import { buildProduct, unitDeps, unitBehaviours, conflictOptions, interactionGroups } from '../../../../tools/bt/gates/q456_lib.mjs';
import { roadConflictsToConflicts, pdfChoices, defaultChoices, scenarioKind, currentKey, hasDefaults, DELEGATED_KEY, PDF_KEY, DELEGATED_NOTE } from '../src/scenario-defaults.mjs';
import { ROAD_CONFLICT_LABEL } from '../src/history/placement.mjs';
import { buildSibling } from '../tools/build-sibling-approach.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { isDocumentedAp } from '../tools/sibling-rule.mjs';

// DEC-RECON-ROSTER-2: Jones' battalion is a FORMATION of four batteries in the roster now. The fixture names it and opts it in (`formation_units`), so the conflict applies to its four batteries (the leaves); the claim that carries the evidence is the battalion's own.
const JONES = 'cs-2c-early-jones', LEAVES = ['cs-2c-early-jones-charlottesville', 'cs-2c-early-jones-courtney', 'cs-2c-early-jones-louisianaguard', 'cs-2c-early-jones-staunton'], LEAF = 'cs-2c-early-jones-courtney', CID = 'CF-ROAD-TEST-JONES';
const fixture = () => ({
  id: CID, topic: 'Road of approach of Jones’ battalion of artillery: the road of the division, or the York road as Brown prints it (test fixture)', units: [JONES], formation_units: [JONES], start: 'harrisburg-road', supersedes_block: true, register: 'EG-0947', decision: 'DEC-TEST-FIXTURE', class: 'weighted', class_why: 'the best-supported reading is the starting view and every other stays selectable (fixture)', note: 'fixture',
  readings: [
    { key: 'harrisburg-road', road: 'Harrisburg Road', label: 'the road of Early’s division (the Heidlersburg road)', basis: 'formations', from: ['cs-2c-early'], tier: 'plausible-procedural', why: 'Early, Hays and Hoke print the Heidlersburg road for the division; the battalion came up with it.',
      evidence: [{ unit: JONES, claim: 'PD-2c-early-jones-05', role: 'attachment', phrase: "with Early's division", phrase_in: 'quote' }] },
    { key: 'york-pike', road: 'York Pike', label: 'the York road as Brown prints it', basis: 'claims', tier: 'inferred', why: 'Brown prints that the battalion came up on the York road with Early’s division.', why_not_default: 'One passage of a summary against three reports from inside the division; Brown subordinates the route to the division’s.',
      evidence: [{ unit: JONES, claim: 'PD-2c-early-jones-05', role: 'road', phrase: 'the York road', phrase_in: 'quote', identification: 'printed as the York road: the gazetteer’s York Pike (alias York Road, GZ-044), a road other than the Harrisburg Road' }] }] });
const rawWith = (rcs, edit = null) => { const raw = loadRawFromDisk(); raw.placementClaims = { ...raw.placementClaims, road_conflicts: rcs }; raw.reconstructions = { ...raw.reconstructions, road_conflicts: [] }; /* round 17 (DEC-RECON-ARRIVALS-2): the mechanism tests run on their fixtures alone: the five reconstructed conflicts of reconstructions.json are tested in tests/recon-arrivals2.test.mjs */ if (edit) edit(raw); return raw; };
const layerOf = raw => createRealHistory({ raw, T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } });
const refused = (rcs, re, edit) => assert.throws(() => layerOf(rawWith(rcs, edit)), re);

const L = layerOf(rawWith([fixture()])), unit = id => L.units.find(u => u.id === id);

test('a unit with a road conflict is drawn on the STARTING reading, labelled as a delegated choice, with its tier and every reading listed with page and words', () => {
  const u = unit(LEAF), a = u.approach;
  assert.ok(u.drawn && L.plans.get(LEAF).status === 'moving', 'the battery has places (the stops of its battalion), so it is drawn');
  assert.equal(a.kind, 'conflict'); assert.equal(a.road, 'Harrisburg Road'); assert.equal(a.tier, 'plausible-procedural'); assert.equal(a.road_conflict.label, ROAD_CONFLICT_LABEL); assert.equal(ROAD_CONFLICT_LABEL, DELEGATED_NOTE);
  assert.match(a.text, /Default chosen under delegated authority, reversible by the owner/); assert.match(a.text, /STARTING VIEW: Harrisburg Road/); assert.match(a.text, /selectable: York Pike/);
  const rs = a.road_conflict.readings; assert.deepEqual(rs.map(r => r.key), ['harrisburg-road', 'york-pike']); assert.equal(rs.filter(r => r.start).length, 1);
  const york = rs.find(r => r.key === 'york-pike'); assert.equal(york.evidence[0].page, '456-458'); assert.equal(york.evidence[0].claim_tier, 'documented'); assert.match(york.evidence[0].phrase, /York road/); assert.ok(york.why_not_default.length > 30);
  const har = rs.find(r => r.key === 'harrisburg-road'); assert.ok(har.docs.length >= 3, 'the documented records of the division are listed with their pages and words: ' + har.docs.length); assert.ok(har.docs.every(d => d.road === 'Harrisburg Road' && d.phrase));
});

test('every other reading is selectable: the scenario re-draws the unit on its road (entry, first leg, arrival record) and no other unit moves', () => {
  const base = L.both({}), alt = L.both({ choices: { [CID]: 'york-pike' }, optionText: {} }), unknown = L.both({ choices: { [CID]: 'delegated' }, optionText: {} }), pdf = L.both({ choices: { [CID]: 'recommended' }, optionText: {} });
  const key = (r, id) => JSON.stringify([r.arrivals.filter(x => x.unit === id), r.events.filter(e => e.unit === id)]);
  assert.equal(key(unknown, LEAF), key(base, LEAF), 'the delegated key is the starting view'); assert.equal(key(pdf, LEAF), key(base, LEAF), 'an unknown key (recommended) is the starting view too: no reading is chosen by accident');
  assert.notEqual(key(alt, LEAF), key(base, LEAF), 'the other reading draws another path');
  const ent = r => r.arrivals.find(x => x.unit === LEAF).entry; assert.notEqual(`${ent(base).lng},${ent(base).lat}`, `${ent(alt).lng},${ent(alt).lat}`);
  assert.match(alt.arrivals.find(x => x.unit === LEAF).entry_status, /York Pike/); assert.match(alt.arrivals.find(x => x.unit === LEAF).entry_status, new RegExp(CID));
  const enter = r => r.events.find(e => e.unit === LEAF && e.type === 'enter').at; assert.notDeepEqual(enter(base), enter(alt));
  let others = 0; for (const u of L.units) if (!LEAVES.includes(u.id)) { others++; assert.equal(key(alt, u.id), key(base, u.id), `${u.id} must not change with ${CID}`); }
  assert.ok(others > 700, 'units compared: ' + others);
  const legs = r => r.events.filter(e => e.unit === LEAF && e.type !== 'enter' && e.type !== 'activity').length; assert.ok(legs(alt) > 0 && legs(base) > 0, 'the unit moves in both readings');
});

test('the product offers the conflict: the starting view is the delegated option (label, tier), every other reading is an option under its own key, nothing is "pending the owner as the plan\'s value"', () => {
  const doc = L.roadConflicts.map(r => ({ ...r, readings: r.readings.map(x => ({ ...x, words: [{ source: 'OR27 report OR27-2-R468 (Col. J. Thompson Brown)', page: '456-458', ref: 'PD-2c-early-jones-05', phrase: x.key }] })) }));
  const cs = roadConflictsToConflicts(doc); assert.equal(cs.length, 1); const c = cs[0];
  assert.equal(c.id, CID); assert.equal(c.kind, 'road'); assert.equal(c.noPdfDefault, true); assert.deepEqual(c.options.map(o => o.key), [DELEGATED_KEY, 'york-pike']);
  assert.equal(c.options[0].delegated, true); assert.match(c.options[0].label, /Harrisburg Road/); assert.equal(c.options[0].tier, 'plausible-procedural'); assert.equal(c.delegated.note, DELEGATED_NOTE); assert.equal(c.status, 'DELEGATED_DEFAULT_REVERSIBLE');
  assert.ok(!c.options.some(o => o.key === PDF_KEY || o.key === 'range'), 'no PDF value and no "show every value" for a road: there is none in the plan, and two roads cannot both be the unit\'s path');
  assert.match(c.printed.values, /Harrisburg Road/); assert.match(c.printed.values, /York Pike/); assert.match(c.printed.values, /456-458/); assert.match(c.printed.values, /starting view/);
  assert.equal(c.delegated.cls, 'weighted'); assert.match(c.delegated.clsWord, /^Weighted/); assert.match(c.delegated.clsWhy, /starting view/); assert.ok(c.delegated.panel.length > 50);
  assert.ok(c.delegated.positions.every(p => p.label && p.tier) && c.delegated.positions.some(p => p.stance === 'default' && /Harrisburg/.test(p.label)));
  // the "switch to the plan's values" control leaves a road conflict on its starting view (nothing else is its PDF value); a choice of another road is a custom view
  assert.deepEqual(pdfChoices(cs), { [CID]: DELEGATED_KEY }); assert.deepEqual(defaultChoices(cs), { [CID]: DELEGATED_KEY }); assert.equal(scenarioKind({ choices: pdfChoices(cs) }, cs).kind, 'delegated'); assert.equal(currentKey({ choices: {} }, c), DELEGATED_KEY);
  assert.equal(scenarioKind({ choices: { [CID]: 'york-pike' } }, cs).kind, 'custom');
  assert.equal(hasDefaults(cs), false, 'a road conflict alone is not "the register\'s delegated defaults were read": without the defaults file the view still falls back to the plan\'s values, and says so'); assert.equal(hasDefaults([...cs, { id: 'C-004', delegated: { tier: 'documented' }, options: [] }]), true);
});

test('unitDeps lists the conflict for its unit and for no other, and the factorisation holds measured: every unit that changes with the conflict lists it (DEC-CIN14-1 pattern)', async () => {
  const P = await buildProduct({ stage: false, mutate: { mutateRaw: raw => { raw.placementClaims = { ...raw.placementClaims, road_conflicts: [fixture()] }; raw.reconstructions = { ...raw.reconstructions, road_conflicts: [] }; } } });      // round 17: the fixture alone (the reconstructed conflicts are tested in recon-arrivals2.test.mjs)
  P.conflicts = [...P.conflicts, ...roadConflictsToConflicts(P.layer.roadConflicts.map(r => ({ ...r, readings: r.readings.map(x => ({ ...x, words: [] })) })))];
  const deps = unitDeps(P), opts = conflictOptions(P);
  assert.ok(P.layer.meta.linkedConflicts.includes(CID), 'the conflict is linked: the panel marks it used and the gates vary it (S*)'); assert.deepEqual(opts[CID].map(o => o.key), [DELEGATED_KEY, 'york-pike']);
  for (const l of LEAVES) assert.ok(deps.get(l).includes(CID), l); assert.deepEqual([...deps].filter(([, d]) => d.includes(CID)).map(([id]) => id).sort(), LEAVES, 'no other unit depends on it');
  assert.ok(interactionGroups(P, deps).some(g => g.length === 1 && g[0] === CID), 'the conflict is its own interaction group: S* grows by its number of values less one');
  const first = { id: 'delegated', choices: Object.fromEntries(Object.keys(opts).map(c => [c, opts[c][0].key])), optionText: {} }, base = unitBehaviours(P.layer, first).hashes; let changed = 0;
  for (const o of opts[CID]) { const sc = { id: 'one:' + o.key, choices: { ...first.choices, [CID]: o.key }, optionText: {} }, h = unitBehaviours(P.layer, sc).hashes; for (const u of P.layer.units) if (h.get(u.id) !== base.get(u.id)) { changed++; assert.ok(deps.get(u.id).includes(CID), `${u.id} changes with ${CID}=${o.key} and does not list it`); } }
  assert.ok(changed >= 1, 'the unit changes with the york-pike reading (else the measurement proves nothing)');
  // negative control: a gate that dropped the road-conflict line of unitDeps would be caught by the measurement above (the unit changes and is not listed)
  const lacking = new Map([...deps].map(([id, d]) => [id, d.filter(c => c !== CID)])); assert.ok(!lacking.get(LEAF).includes(CID), 'the control list omits the conflict, so the measured assertion would fail for ' + LEAF);
});

test('NEGATIVE CONTROLS of the loader: every defect in a road conflict is refused (nothing is drawn from data that does not hold)', () => {
  const mut = f => { const r = fixture(); f(r); return [r]; };
  refused(mut(r => { r.readings[1].evidence[0].phrase = 'the Baltimore road'; }), /not in the quote of claim PD-2c-early-jones-05/);                                          // a phrase the claim does not carry
  refused(mut(r => { r.readings[1].evidence[0].claim = 'PD-NO-SUCH-CLAIM'; }), /not in placement-claims\.json/);                                                                // a claim that is not in the file
  refused(mut(r => { r.start = 'carlisle-road'; }), /starting reading carlisle-road is not one of the readings/);                                                            // a starting view that is no reading
  refused(mut(r => { r.readings.pop(); }), /at least two readings/);                                                                                                         // one reading is no conflict
  refused(mut(r => { r.readings[1].road = 'Black Horse Tavern Road'; }), /does not cross into the loaded ground|is not a gazetteer line/);                                  // a road that does not reach the ground
  refused(mut(r => { r.readings[0].road = 'Carlisle Road'; }), /names Harrisburg Road, not Carlisle Road/);                                                                  // a formation reading whose records say another road
  refused(mut(r => { r.readings[0].from = ['cs-2c-no-such']; }), /formations a reading is taken from exist/);                                                                  // a formation that does not exist
  refused(mut(r => { delete r.formation_units; r.units = ['cs-2c-early-hays']; r.readings[0].evidence[0].unit = 'cs-2c-early-hays'; r.readings[1].evidence[0].unit = 'cs-2c-early-hays'; }), /approach record of its own/);   // a unit that already has a road of its own
  refused(mut(r => { r.supersedes_block = false; }), /supersedes_block is required|approach_block that this conflict does not supersede/);                                    // the block of the unit is not superseded: two statements about one unit
  refused(mut(r => { r.readings[1].why_not_default = ''; }), /why this reading is not the starting view is required/);                                                       // a reading that does not say why it is not the starting view
  refused(mut(r => { r.readings[1].tier = 'documented'; }), /tier documented/);                                                                                              // a road reading is never "documented": the claim's tier is on the claim
  refused(mut(r => { r.id = 'C-999'; }), /CF-ROAD-/);
  refused(mut(r => { r.class = 'settled'; }), /the class of the conflict/);                                                                                                  // a road conflict is weighted or irreducible, never settled
  refused(mut(r => { delete r.class_why; }), /the class of the conflict/);
  refused(mut(r => { r.readings[1].evidence[0].identification = ''; }), /names its identification/);
  refused([fixture(), { ...fixture(), id: 'CF-ROAD-TEST-2' }], /is also in CF-ROAD-TEST-JONES/);                                                                           // one unit in two conflicts
  refused([fixture()], /may not be used/, raw => { raw.placementClaims.claims['PD-2c-early-jones-05'] = { ...raw.placementClaims.claims['PD-2c-early-jones-05'], verified: false }; });      // a claim the ledger reader did not confirm
  // DEC-RECON-ROSTER-2: a formation is accepted only where the conflict says so (`formation_units`, each also in `units`), and the refusal of a unit that has children stays everywhere else
  refused(mut(r => { delete r.formation_units; }), /cs-2c-early-jones is not a leaf unit/);                                                                                  // the same data without the opt-in: refused as before
  refused(mut(r => { r.formation_units = []; }), /formation_units is a non-empty list/);
  refused(mut(r => { r.formation_units = [JONES, 'cs-2c-no-such']; }), /formation_units names unknown unit cs-2c-no-such/);                                                 // an opt-in for a unit that does not exist
  refused(mut(r => { r.formation_units = [JONES, 'cs-2c-early-hays']; }), /formation_units names cs-2c-early-hays, which is not one of the units of the conflict/);          // an opt-in for a unit the conflict does not name
  refused(mut(r => { r.units = [LEAF]; r.formation_units = [LEAF]; r.readings[0].evidence[0].unit = LEAF; r.readings[1].evidence[0].unit = LEAF; }), /formation_units names cs-2c-early-jones-courtney, which is a leaf unit/);   // a leaf needs no opt-in
  refused(mut(r => { r.units = [JONES, 'cs-2c-early-hays']; r.readings[0].evidence.push({ unit: 'cs-2c-early-hays', claim: 'PD-2c-early-jones-05', role: 'attachment', phrase: "with Early's division", phrase_in: 'quote' }); }), /cs-2c-early-hays is not a leaf unit|is not the unit of claim/);      // a second formation that is not opted in is refused
  assert.doesNotThrow(() => layerOf(rawWith([fixture()])), 'the unmodified fixture holds (so the refusals above are the defects, not the fixture)');
});

test('NO PLACE, NO MARKER: a unit with a road conflict but no place on the ground is not drawn (no invented place); with a place it is (the negative control)', () => {
  const NOPLACE = 'us-cav-3d-custer-1mi';      // round 17: the reserve battalions have places now (named in their reports' words); round 18: so has Custer's regiment (the fixture below removes its stop)
  const rc = { id: 'CF-ROAD-TEST-NOPLACE', topic: 'Road of approach of a battalion that has no place on the loaded ground (test fixture)', units: [NOPLACE], start: 'chambersburg-pike', register: 'EG-0947', decision: 'DEC-TEST-FIXTURE', class: 'weighted', class_why: 'the best-supported reading is the starting view and every other stays selectable (fixture)', note: 'fixture',
    readings: [{ key: 'chambersburg-pike', road: 'Chambersburg Pike', label: 'the road of Johnson’s division', basis: 'formations', from: ['cs-2c-johnson'], tier: 'plausible-procedural', why: 'Nicholls’ brigade and Andrews’ battalion are documented on it.' },
      { key: 'harrisburg-road', road: 'Harrisburg Road', label: 'the road of Early’s division', basis: 'formations', from: ['cs-2c-early'], tier: 'plausible-procedural', why: 'Early’s division is documented on it.', why_not_default: 'No report attaches the battalion to Early’s division (fixture).' }] };
  const L2 = layerOf(rawWith([rc], raw => { raw.reconstructions = { ...raw.reconstructions, positions: raw.reconstructions.positions.filter(e => !e.units.includes('us-cav-3d-custer')) }; })), u = L2.units.find(x => x.id === NOPLACE), p = L2.plans.get(NOPLACE);   // DEC-GROUND-EXTEND-1: the ground now holds the East Cavalry Field and Custer's stop (RC-CUSTER-1); the fixture removes that stop so that the regiment has no place again
  assert.equal(u.drawn, false); assert.equal(p.status, 'unresolved'); assert.equal(p.no_place, true); assert.equal(p.road_conflict, rc.id); assert.match(u.render.reason, /nothing is drawn where no place exists/); assert.equal(u.render.status, 'not_drawn');
  for (const k of ['harrisburg-road', 'chambersburg-pike']) { const P = L2.plansFor({ choices: { [rc.id]: k } }); assert.equal(P.get(NOPLACE).status, 'unresolved', k); }
  assert.ok(!L2.both({}).arrivals.some(a => a.unit === NOPLACE && a.entry), 'no entry (no marker) in any scenario'); assert.equal(L2.drawnIds.has(NOPLACE), false);
  assert.equal(L.plans.get(LEAF).status, 'moving', 'negative control: the same mechanism draws a unit that has a place (a battery of Jones\' battalion)');
});

test('the columns of a conflict queue behind every other column of their road: choosing a reading moves no other unit, whichever road it takes', () => {
  // (the measured test above shows no other unit changes; here: the conflict's column is the LAST of the queue of the road it is on, in every reading)
  for (const k of ['harrisburg-road', 'york-pike']) {
    const P = L.plansFor({ choices: { [CID]: k } }), mine = P.get(LEAF), sameRoad = [...P.values()].filter(p => !LEAVES.includes(p.unit) && p.road === mine.road && p.approach && p.status !== 'unresolved');
    assert.ok(sameRoad.length >= 1 || k === 'york-pike', `${k}: other columns on ${mine.road}: ${sameRoad.length}`);
    for (const o of sameRoad) assert.ok(o.queueOffsetM < mine.queueOffsetM, `${k}: ${o.unit} (${o.queueOffsetM} m) is queued behind the conflict column (${mine.queueOffsetM} m)`);
  }
});

test('a road conflict is never a "documented sibling" of the sibling rule, and a formation listed in own_route_formations is never given a sibling road (negative control: without the list the same data draws it)', () => {
  assert.equal(isDocumentedAp({ kind: 'conflict' }), false); assert.equal(isDocumentedAp({ kind: 'sibling' }), false); assert.equal(isDocumentedAp({ kind: 'claim' }), true); assert.equal(isDocumentedAp({}), true);
  const T = terrainMeta(), rev = loadReview();
  const nine = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv', 'us-cav-3d-custer-1mi', 'us-cav-3d-custer-5mi', 'us-cav-3d-custer-6mi', 'us-cav-3d-custer-7mi', 'us-cav-art-1useg', 'us-cav-art-1usk', 'us-cav-art-2usa', 'us-cav-art-2usbl', 'us-cav-art-2usm', 'us-cav-art-4use', 'us-cav-art-6ny', 'us-cav-art-9mi'];      // DEC-RECON-ROSTER-2: the cavalry artillery is a formation of eight batteries
  // (1) the data as it is: the corps siblings disagree (Emmitsburg Road, Hanover Road): the nine stay open with siblings_disagree, and no sibling row cites a conflict entry
  const A = buildSibling({ raw: prune2(loadRawFromDisk({ reconstructions: false }), false), T, review: { ...rev, own_route_formations: ownRoute() } });
  assert.deepEqual(A.errors, []); for (const id of nine) assert.equal(A.doc.leaves[id].code, 'siblings_disagree', id);
  assert.ok(!JSON.stringify(A.doc.approach).includes('ARC-'), 'no sibling record rests on a conflict entry');
  // (2) the hole this closes: where the other division's record is gone the corps siblings AGREE (Emmitsburg Road); without the guard the units with a day position are drawn on a road their own reports contradict
  const raw2 = prune2(loadRawFromDisk({ reconstructions: false }), true);
  const free = buildSibling({ raw: raw2, T, review: { ...rev, own_route_formations: {} } });
  const drawnFree = nine.filter(id => free.doc.leaves[id].status === 'drawn'); assert.ok(drawnFree.length >= 1, 'control: without the guard the siblings that agree draw cavalry units (' + drawnFree.join(', ') + ')');
  // (3) with the guard none of the nine is drawn, whatever the siblings say, and the code says why
  const guarded = buildSibling({ raw: prune2(loadRawFromDisk({ reconstructions: false }), true), T, review: { ...rev, own_route_formations: ownRoute() } });
  for (const id of nine) { assert.equal(guarded.doc.leaves[id].status, 'open', id); assert.ok(['own_route_formation', 'no_sibling_road', 'sibling_road_no_day_position'].includes(guarded.doc.leaves[id].code), id + ' ' + guarded.doc.leaves[id].code); }
  assert.ok(nine.some(id => guarded.doc.leaves[id].code === 'own_route_formation'), 'the guard names itself');
  assert.equal(guarded.doc.own_route_formations && Object.keys(guarded.doc.own_route_formations).sort().join(), 'us-cav-3d,us-cav-art'); assert.ok(guarded.doc.codes.own_route_formation);
  function prune2(raw, dropGregg) { raw.placementClaims = { ...raw.placementClaims, road_conflicts: [fixture(), ...(raw.placementClaims.road_conflicts || []).filter(r => r.id === 'CF-ROAD-2C-RESERVE')] /* the fixture replaces the file's own conflicts but the real RESERVE conflict (when the freeze wrote it) stays: its Pendleton claims are reviewed rows that only a conflict covers */, approach: dropGregg ? raw.placementClaims.approach.filter(a => !a.unit.startsWith('us-cav-2d')) : raw.placementClaims.approach }; if (dropGregg) raw.placement = { ...raw.placement, approach: raw.placement.approach.filter(a => !a.unit.startsWith('us-cav-2d')) }; return raw; }
  function ownRoute() { return { 'us-cav-3d': 'test: the division’s own reports contradict the sibling roads', 'us-cav-art': 'test: position statements only' }; }
});

import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
function loadReview() { return JSON.parse(fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data', 'sibling-review.json'), 'utf8')); }

test('a conflict that names a formation applies to every leaf of it (DEC-RECON-ROSTER-2): the four batteries of Jones\' battalion carry the entry with the battalion\'s own evidence, the formation carries none, and the loaded document is not changed', () => {
  const rc = L.placement.rcBy.get(CID); assert.deepEqual(rc.units, LEAVES); assert.deepEqual(rc.units_authored, [JONES]); assert.deepEqual(Object.keys(rc.formation_of).sort(), LEAVES);
  for (const l of LEAVES) {
    const u = unit(l); assert.equal(u.approach.kind, 'conflict', l); assert.equal(u.approach.road, 'Harrisburg Road', l);
    const york = u.approach.road_conflict.readings.find(r => r.key === 'york-pike'); assert.ok(york.evidence.length >= 1 && york.evidence.every(e => e.unit === JONES), l + ' carries the claim of the battalion for the York road');
  }
  assert.ok(!(unit(JONES).approach && unit(JONES).approach.kind === 'conflict'), 'the formation itself has no entry: its batteries carry it');
  const raw = rawWith([fixture()]); layerOf(raw); assert.deepEqual(raw.placementClaims.road_conflicts[0].units, [JONES], 'the expansion works on a copy (negative control: a mutated document would list four batteries)');
});

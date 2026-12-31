// Round 16 freeze rehearsal: the decisions about roads of approach (DEC-CIN16-ROUTES-1, -3, DEC-CIN16-ROADS-1) as tests on the data the freeze writes.
// They read app/data/sibling-approach.json, sibling-review.json, reconstructions.json and the layer; nothing is written. The rule patch (sibling-rule-nearest-formation.patch) must not draw
// the nine cavalry units from corps sibling roads (their own records contradict every sibling road: DEC-CIN16-ROADS-1); the 17 units of Johnson's division are drawn on the Chambersburg Pike
// by a MODELLED record of tier plausible-procedural, attached below the division; the 8 units of the First Cavalry Division get the road and no place.
//   node --test docs/battle-theatre/app/tests/cinema16-roads.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { siblingRule, chainOf } from '../tools/sibling-rule.mjs';
import { buildSibling } from '../tools/build-sibling-approach.mjs';
import { approachAudit } from '../tools/approach-audit.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';

const BT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const CAV_ART = ['us-cav-art-1useg', 'us-cav-art-1usk', 'us-cav-art-2usa', 'us-cav-art-2usbl', 'us-cav-art-2usm', 'us-cav-art-4use', 'us-cav-art-6ny', 'us-cav-art-9mi'];      // DEC-RECON-ROSTER-2: the cavalry artillery is a formation of these eight batteries; the sibling rule judges the batteries
const CAVALRY_NOT_DRAWN = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv', 'us-cav-3d-custer-1mi', 'us-cav-3d-custer-5mi', 'us-cav-3d-custer-6mi', 'us-cav-3d-custer-7mi', ...CAV_ART];
const FIRST_CAV = ['us-cav-1d-devin-6ny', 'us-cav-1d-devin-9ny', 'us-cav-1d-devin-17pa', 'us-cav-1d-devin-3wvaandc', 'us-cav-1d-gamble-8il', 'us-cav-1d-gamble-12il', 'us-cav-1d-gamble-3in', 'us-cav-1d-gamble-8ny'];
const SA = J('app/data/sibling-approach.json'), REC = J('app/data/reconstructions.json'), REV = J('app/data/sibling-review.json');
const helpers = { civilDawn: m => m + 4 * 60 + 3 };

test('the nine cavalry units of DEC-CIN16-ROADS-1 take no corps sibling road: not drawn, the reason stays siblings_disagree', () => {
  for (const id of CAVALRY_NOT_DRAWN) { const v = SA.leaves[id]; assert.ok(v, id); assert.notEqual(v.status, 'drawn', id); assert.equal(v.code, 'siblings_disagree', id); }
});

test('the 17 units of Johnson\'s division are drawn on the Chambersburg Pike by modelled records attached below the division, tier plausible-procedural', () => {
  const ids = Object.keys(SA.leaves).filter(id => id.startsWith('cs-2c-johnson-') && SA.leaves[id].status === 'drawn');
  assert.equal(ids.length, 17);
  const recs = SA.approach.filter(a => a.formation === 'cs-2c-johnson');
  assert.deepEqual(recs.map(a => a.unit).sort(), ['cs-2c-johnson-jones', 'cs-2c-johnson-steuart', 'cs-2c-johnson-stonewall']);
  for (const a of recs) { assert.equal(a.road, 'Chambersburg Pike'); assert.equal(a.tier, 'plausible-procedural'); assert.equal(a.modelled, true); assert.ok(a.siblings.length >= 2, 'the siblings of the division are listed'); }
  for (const id of ids) assert.equal(SA.leaves[id].road, 'Chambersburg Pike', id);
});

test('the First Cavalry Division has a road of its own (round 17, DEC-RECON-ARRIVALS-1: Bachelder 1904 p. 9, a second-read ledger row): the eight units are no longer open leaves of the sibling rule', () => {
  for (const id of FIRST_CAV) assert.equal(SA.leaves[id], undefined, id);      // round 16: they stayed open with sibling_road_no_day_position (a modelled road and no place)
});

test('approach record ids are unique across sibling-approach.json and reconstructions.json (the reconstruction builder numbers after the highest sibling id)', () => {
  const ids = [...SA.approach.map(a => a.id), ...REC.approach.map(a => a.id)];
  assert.equal(new Set(ids).size, ids.length, ids.join(','));
  assert.ok(Math.min(...REC.approach.map(a => +a.id.slice(3))) > Math.max(...SA.approach.map(a => +a.id.slice(3))));
});

test('POS-E-US-CAV-1D-003 is read as an earlier march (29 June), not as a second road: class earlier, and the reason in the curation table says so', () => {
  assert.equal(REV.claims['POS-E-US-CAV-1D-003'].class, 'earlier');
  assert.match(J('app/data/claim-curation.json').approach_exclude['POS-E-US-CAV-1D-003'], /^an earlier march \(29 June\)/);
});

test('the rule patch is HARDENED (DEC-CIN16-ENGINE-1): one documented record under the 3rd Division cannot draw the rest of the division on its road; the own-route list and the two-sub-formation rule each stop it, and a control shows the record WOULD draw them without both', () => {
  const raw = loadRawFromDisk({ reconstructions: false }), T = terrainMeta(), raw5 = { ...raw, siblingApproach: null }, A5 = approachAudit({ raw: raw5, T }), L5 = createRealHistory({ raw: raw5, T, helpers });
  const gateOf = id => { const e = L5.model.effective(id, {}, helpers); return e ? e.earliest : -Infinity; };
  const by = new Map(L5.units.map(u => [u.id, u])), farns = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv'];
  assert.equal(L5.placement.ap.filter(a => a.kind !== 'sibling' && a.kind !== 'conflict' && chainOf(by, a.unit).includes('us-cav-3d') && a.unit !== 'us-cav-3d').length, 0, 'no documented approach record sits under the 3rd Division today');
  const run = review => siblingRule({ L5, rows: A5.rows, review, leafReason: A5.leafReason, gateOf });
  // today's data: the nine are open, whatever the review says
  for (const rv of [REV, { ...REV, own_route_formations: {} }]) { const r = run(rv); for (const id of CAVALRY_NOT_DRAWN) assert.notEqual(r.verdict.get(id).status, 'sibling', id); }
  // the day a documented record is added for ONE brigade of the 3rd Division (the case the rehearsal called fragile): a fixture record on Custer's brigade (it is not data: nothing is written)
  const fake = { id: 'AP-99', unit: 'us-cav-3d-custer', road: 'Hanover Road', tier: 'inferred', phrase: 'fixture' }; L5.placement.ap.push(fake);
  try {
    const plain = { ...REV, own_route_formations: {}, nearest_formation_corroborated: {} };
    let r = run(plain); for (const id of farns) { assert.equal(r.verdict.get(id).status, 'open', id); assert.equal(r.verdict.get(id).code, 'siblings_disagree', id); }       // (1) one sub-formation is not enough: the other brigade's regiments do NOT take its road
    // (2) CONTROL: with the corroboration named (the formation is declared to have evidence of its own) the same record draws them: the hole the hardening closes
    r = run({ ...plain, nearest_formation_corroborated: { 'us-cav-3d': 'control' } }); const drawn = farns.filter(id => r.verdict.get(id).status === 'sibling'); assert.ok(drawn.length >= 1, 'control: without the two-sub-formation rule the single record draws ' + drawn.length + ' regiments'); for (const id of drawn) assert.equal(r.verdict.get(id).road, 'Hanover Road');
    // (3) the own-route list stops it even with the corroboration
    r = run({ ...plain, nearest_formation_corroborated: { 'us-cav-3d': 'control' }, own_route_formations: { 'us-cav-3d': 'control' } }); for (const id of farns) assert.notEqual(r.verdict.get(id).status, 'sibling', id);
    // (4) the real review (own_route_formations: us-cav-3d, us-cav-art) with the fixture record: the nine stay open
    r = run(REV); for (const id of CAVALRY_NOT_DRAWN) assert.notEqual(r.verdict.get(id).status, 'sibling', id);
  } finally { L5.placement.ap.pop(); }
  // Johnson's division is still drawn by the same rule: documented records on TWO of its sub-formations (Nicholls' brigade, Andrews' battalion)
  const jr = run(REV); assert.equal([...jr.verdict].filter(([id, v]) => id.startsWith('cs-2c-johnson-') && v.status === 'sibling').length, 17); assert.equal(jr.verdict.get('cs-2c-johnson-steuart-1nc').scope, 'cs-2c-johnson');
  // the First Cavalry Division keeps its modelled road through the named corroboration (the division's own reports: both brigades "via Emmitsburg"): without it the single record of Merritt's brigade would not draw them
  assert.ok(REV.nearest_formation_corroborated && REV.nearest_formation_corroborated['us-cav-1d']);
  // round 17 (DEC-RECON-ARRIVALS-1): the eight units now have a documented road of their own (Bachelder 1904, inferred), so the rule no longer has a verdict for them, with or without the corroboration
  const nc = run({ ...REV, nearest_formation_corroborated: {} }); for (const id of FIRST_CAV) assert.equal(nc.verdict.has(id), false, id + ' without the corroboration');
  const wc = run(REV); for (const id of FIRST_CAV) assert.equal(wc.verdict.has(id), false, id + ' with it');
});

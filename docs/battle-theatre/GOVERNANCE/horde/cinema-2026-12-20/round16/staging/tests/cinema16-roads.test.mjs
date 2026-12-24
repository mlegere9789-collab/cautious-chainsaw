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
const CAVALRY_NOT_DRAWN = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv', 'us-cav-3d-custer-1mi', 'us-cav-3d-custer-5mi', 'us-cav-3d-custer-6mi', 'us-cav-3d-custer-7mi', 'us-cav-art'];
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

test('the First Cavalry Division has the road and no place: the eight units stay open with sibling_road_no_day_position (R16-5 gives them places)', () => {
  for (const id of FIRST_CAV) { assert.equal(SA.leaves[id].status, 'open', id); assert.equal(SA.leaves[id].code, 'sibling_road_no_day_position', id); }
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

test('the rule patch is guarded: a unit whose only documented neighbours are another division\'s is not drawn (mutation: the corps siblings of the nine cavalry units are never used when they disagree and no nearer formation has a documented road)', () => {
  const raw = loadRawFromDisk({ reconstructions: false }), T = terrainMeta(), raw5 = { ...raw, siblingApproach: null }, A5 = approachAudit({ raw: raw5, T }), L5 = createRealHistory({ raw: raw5, T, helpers });
  const gateOf = id => { const e = L5.model.effective(id, {}, helpers); return e ? e.earliest : -Infinity; };
  const run = review => siblingRule({ L5, rows: A5.rows, review, leafReason: A5.leafReason, gateOf });
  const r = run(REV);
  for (const id of CAVALRY_NOT_DRAWN) assert.notEqual(r.verdict.get(id).status, 'sibling', id);
  // an approach record documented for a brigade of the 3rd Division would make the nearest formation with documented siblings the division: the other brigade's units WOULD then take its road
  // (this is the rule working as written, and the reason the nine are listed here: such a record must be a decision, not a side effect)
  const by = new Map(L5.units.map(u => [u.id, u])), ch = chainOf(by, 'us-cav-3d-custer-1mi');
  assert.ok(ch.includes('us-cav-3d') && ch.length > 3, ch.join('>'));
  assert.equal(L5.placement.ap.filter(a => a.kind !== 'sibling' && chainOf(by, a.unit).includes('us-cav-3d') && a.unit !== 'us-cav-3d').length, 0, 'no documented approach record sits under the 3rd Division today');
});

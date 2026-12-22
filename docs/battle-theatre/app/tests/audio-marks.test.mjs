// The "modern recording" mark and the tier of every audio ledger entry (PDF S.1, C.10, gate Q23.4; DEC-001..005 settled by delegation, owner order of 2026-12-04: the PDF governs).
//   node --test docs/battle-theatre/app/tests/audio-marks.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import * as Pv from '../src/audio3d/provenance.mjs';
import * as Cat from '../src/audio3d/catalog.mjs';

const SRC = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/audio3d/sources.json'), 'utf8')), ENT = SRC.sources;
const REGDIR = path.join(BT, 'GOVERNANCE/register');
const famTier = Object.fromEntries(Cat.FAMILIES.flatMap(f => f.ledger.map(id => [id, f.tier])));

test('every one of the 42 ledger entries carries the "modern recording" mark', () => {
  assert.equal(ENT.length, 42);
  for (const e of ENT) assert.match(e.provenanceMark || '', /^modern recording$/i, e.ledgerId);
});
test('every entry states a tier the product reads: the tier of the family it stands in for, or an open gap "tier not stated" with a register entry', () => {
  for (const e of ENT) {
    assert.ok(Pv.TIERS.includes(e.tier), e.ledgerId + ' tier ' + e.tier);
    if (famTier[e.ledgerId]) { assert.equal(e.tier, famTier[e.ledgerId], e.ledgerId); assert.ok(e.tierBasis && /catalog\.mjs/.test(e.tierBasis), e.ledgerId); }
    else {
      assert.equal(e.tier, 'open gap', e.ledgerId); assert.equal(e.tierNote, 'tier not stated', e.ledgerId); assert.ok(e.register && fs.existsSync(path.join(REGDIR, e.register + '.md')), e.ledgerId);
      assert.match(fs.readFileSync(path.join(REGDIR, e.register + '.md'), 'utf8'), new RegExp(e.ledgerId));
    }
  }
  assert.ok(ENT.some(e => e.tier === 'open gap') && ENT.some(e => e.tier !== 'open gap'));
});
test('a recording is never called documented evidence of the 1863 sound', () => { for (const e of ENT) assert.notEqual(e.tier, 'documented', e.ledgerId); });
test('the shipped default is the PDF label mode: every sound shows its mark, the badge says modern recording, the panel lists the same rows', () => {
  assert.equal(Pv.AUDIO_CONFIG.labelMode, 'pdf');
  assert.match(Pv.audioBadge(), /modern recording/i); assert.match(Pv.audioBadge(), /No recording of 1863 exists/);
  const by = Object.fromEntries(ENT.map(s => [s.ledgerId, s]));
  const live = Cat.resolveFamilies(by, new Set(ENT.map(s => s.ledgerId))), P = Pv.buildPanel(live);
  assert.equal(P.labelMode, 'pdf'); assert.ok(P.rows.every(r => r.onSound), 'every row carries an on-sound mark');
  for (const r of P.rows) if (r.recordings.length) { assert.match(r.onSound, /modern recording/i, r.id); for (const x of r.recordings) { assert.match(x.mark, /modern recording/i); assert.ok(Pv.TIERS.includes(x.tier)); } }
  assert.match(P.badge, /modern recording/i);
});
test('the panel lists the entries no family uses as reference recordings: modern recording, tier not stated (open gap), register link', async () => {
  const by = Object.fromEntries(ENT.map(s => [s.ledgerId, s])), P = Pv.buildPanel(Cat.resolveFamilies(by, new Set()), { reference: Cat.referenceEntries(by) });
  assert.equal(P.reference.length, 7); for (const r of P.reference) { assert.match(r.mark, /modern recording/i); assert.equal(r.tier, 'open gap'); assert.equal(r.tierNote, 'tier not stated'); assert.equal(r.register, 'EG-AUD-G01'); assert.ok(r.what); }
  assert.deepEqual(Pv.buildPanel(Cat.resolveFamilies(by, new Set())).reference, []);
});
test('no claim of period audio anywhere in the provenance code or the disclosure', () => {
  const t = fs.readFileSync(path.join(BT, 'app/src/audio3d/provenance.mjs'), 'utf8') + Pv.PANEL_DISCLOSURE + JSON.stringify(Pv.PROVENANCE_KINDS);
  assert.doesNotMatch(Pv.PANEL_DISCLOSURE + JSON.stringify(Pv.PROVENANCE_KINDS), /period[- ]accurate|authentic|as heard in 1863|recorded in 1863/i);
  assert.match(Pv.PANEL_DISCLOSURE, /No recording of the 1863 battle exists/); assert.match(t, /never called period sound/);
});
test('the sound panel prints the mark and the tier of each recording (and "tier not stated" for an open gap)', () => {
  const t = fs.readFileSync(path.join(BT, 'app/src/ui/sound-panel.mjs'), 'utf8'); assert.match(t, /x\.mark/); assert.match(t, /x\.tier/); assert.match(t, /tier not stated/);
});

// The epilogue chapter (PDF B.12, R22): rows E-001 to E-014 with tier, status and sources; every missing fact is a marked gap with a register entry; no speech text, no crowd count.
//   node --test docs/battle-theatre/app/tests/epilogue.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { epilogueRows, gapsOf, timeState, jumpTime, latestPlaced, rowMarks, evidenceOf, TIME_NOTE } from '../src/epilogue.mjs';
import { epilogueCard, epilogueGapsBlock, gapMarker } from '../src/ui/epilogue-ui.mjs';
import { minOf, chapterOf, EPILOGUE } from '../src/clock.mjs';

const DATA = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/epilogue.json'), 'utf8'));
const SEED = fs.readFileSync(path.join(BT, 'GOVERNANCE/epilogue_seed.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l));
const REG = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/register_index.json'), 'utf8'));
const ROWS = epilogueRows(DATA), byId = new Map(ROWS.map(r => [r.id, r]));
const norm = s => String(s).replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/\|/g, ' ').toLowerCase().match(/[a-z0-9]+/g) || [];
const bag = a => { const m = new Map(); for (const w of a) m.set(w, (m.get(w) || 0) + 1); return [...m].sort(); };

test('the chapter has the 14 rows E-001 to E-014 of the plan, in the printed order', () => {
  assert.deepEqual(ROWS.map(r => r.id), SEED.map(s => s.id)); assert.equal(ROWS.length, 14);
  assert.deepEqual(DATA.rows.map(r => r.seq), [...Array(14).keys()].map(i => i + 1));
});
test('every field of every row is the plan\'s own wording: no word is added or dropped (compared with the seed text of B.12.2)', () => {
  for (const r of DATA.rows) {
    const s = SEED.find(x => x.id === r.id), got = [r.when, r.place, r.who, r.what, r.tier, r.tier_basis || '', r.notes || '', r.sources.join('; ')].join(' ');
    // the seed's cells wrap in the PDF; the multiset of words must be equal
    assert.deepEqual(bag(norm(got)), bag(norm(s.text_raw)), r.id);
  }
});
test('each row carries the tier the plan prints, the unverified status of the seed, and its sources', () => {
  for (const r of ROWS) {
    const s = SEED.find(x => x.id === r.id);
    assert.equal(r.tier, s.tier); assert.ok(['documented', 'inferred', 'plausible-procedural', 'open gap'].includes(r.tier));
    assert.equal(r.status, s.status); assert.equal(r.status, 'seeded_unverified');
    assert.ok(r.epilogue.sources.sources.length >= 1, r.id); for (const x of r.epilogue.sources.sources) assert.ok(DATA.sources[x.key], r.id + ' ' + x.key);
    assert.ok(r.registers.length >= 1 && r.registers.every(g => REG.some(e => e.id === g && e.status === 'open')), r.id);
  }
});
test('the sources are leads: a documented tier with only lead sources is shown as lead only, never as source-checked', () => {
  for (const r of ROWS) { assert.equal(r.epilogue.sources.leadOnly, true, r.id); assert.match(r.epilogue.sources.label, /Lead only/); }
  assert.equal(evidenceOf({ sources: ['W-CONS', 'GC-COMP'] }, DATA).single, false); assert.equal(evidenceOf({ sources: ['W-CONS'] }, DATA).single, true);
});
test('time: a clock time only where the plan prints one; a window has no default; the rest are not placed on the minute scale', () => {
  const st = Object.fromEntries(DATA.rows.map(r => [r.id, timeState(r)]));
  assert.deepEqual(['E-001', 'E-002', 'E-003', 'E-013'].map(i => st[i]), ['clock', 'clock', 'clock', 'clock']);
  assert.deepEqual(['E-004', 'E-005'].map(i => st[i]), ['window', 'window']);
  for (const i of ['E-006', 'E-007', 'E-008', 'E-009', 'E-010', 'E-011', 'E-012', 'E-014']) { assert.equal(st[i], 'not-established', i); assert.equal(byId.get(i).t, null, i); assert.equal(byId.get(i).phrase, byId.get(i).raw); }
  assert.equal(byId.get('E-001').t, minOf(11, 18, 18, 0)); assert.equal(byId.get('E-002').t, minOf(11, 18, 23, 0)); assert.equal(byId.get('E-013').t, minOf(11, 19, 16, 0));
  assert.equal(byId.get('E-004').t, null); assert.equal(byId.get('E-004').earliest, minOf(11, 19, 9, 30)); assert.equal(byId.get('E-004').latest, minOf(11, 19, 11, 0));
  assert.equal(jumpTime(byId.get('E-004')), minOf(11, 19, 9, 30)); assert.equal(jumpTime(byId.get('E-009')), minOf(11, 19)); assert.equal(jumpTime(byId.get('E-001')), minOf(11, 18, 18));
  for (const r of ROWS) { const t = jumpTime(r); assert.ok(t >= EPILOGUE.from && t < EPILOGUE.to, r.id); assert.equal(chapterOf(t), 'epilogue'); }
  for (const k of ['clock', 'window', 'not-established']) assert.ok(TIME_NOTE[k]);
  assert.equal(latestPlaced(ROWS, minOf(11, 19, 10)).id, 'E-004'); assert.equal(latestPlaced(ROWS, minOf(11, 17)), null);
});
test('conflicts are carried as values with their source and none is chosen', () => {
  for (const i of ['E-004', 'E-007', 'E-010', 'E-011']) { const v = byId.get(i).epilogue.values; assert.ok(v.length >= 2, i); for (const x of v) assert.ok(x.value && DATA.sources[x.source], i); }
  assert.ok(DATA.rows.every(r => !('default' in r) && !('selected' in r)));
});
test('no speech text and no crowd count anywhere in the chapter\'s data or cards', () => {
  const all = JSON.stringify(DATA) + ROWS.map(r => epilogueCard(r, DATA)).join('') + epilogueGapsBlock(DATA);
  assert.doesNotMatch(all, /four score|fourscore|conceived in liberty|new birth of freedom|dedicated to the proposition|of the people, by the people/i);
  assert.doesNotMatch(all, /\b\d{1,3}(,\d{3})+\s*(people|persons|spectators|attend)|\b\d{2,3},000\b/i);
  assert.doesNotMatch(all, /\b(top hat|stovepipe|white gloves|black suit|6 ?feet 4|six feet four)\b/i);
});
test('gaps: each is an open gap with its register entry (open) and a reason; the card of a row prints the gaps that bear on it', () => {
  const G = gapsOf(DATA); assert.ok(G.length >= 10);
  for (const g of G) { assert.equal(g.tier, 'open gap'); assert.ok(g.subject && g.what && g.basis, g.id); assert.ok(REG.some(e => e.id === g.register && e.status === 'open'), g.id); assert.ok(fs.existsSync(path.join(BT, 'GOVERNANCE/register', g.register + '.md'))); for (const r of g.rows) assert.ok(byId.has(r), g.id + r); }
  const need = ['words Lincoln spoke', 'wore', 'height, face', 'voice', 'sat on the platform', 'crowd', 'Start time of the ceremony', 'Weather and foliage', 'photographers', 'front row'];
  for (const n of need) assert.ok(G.some(g => g.subject.includes(n)), n);
  const m = rowMarks(byId.get('E-011'), DATA); assert.ok(m.gaps.some(g => /words Lincoln spoke/.test(g.subject)));
  const card = epilogueCard(byId.get('E-011'), DATA);
  assert.match(card, /data-tier="open gap"/); assert.match(card, /words Lincoln spoke/); assert.match(card, /EG-0022/);
});
test('the card shows the printed tier, the unverified marker, the lead-only evidence, the sources and the time note', () => {
  const card = epilogueCard(byId.get('E-004'), DATA);
  assert.match(card, /data-tier="documented"/); assert.match(card, /Seeded, unverified/); assert.match(card, /Lead only/); assert.match(card, /W-CONS/); assert.match(card, /GC-COMP/);
  assert.match(card, /no default is chosen/i); assert.match(card, /planned 10:00/); assert.match(card, /event/);
  const c2 = epilogueCard(byId.get('E-009'), DATA); assert.match(c2, /data-time-gap/); assert.match(c2, /not placed on the minute scale/);
});
test('the gap block lists every gap with the gap glyph (square) and a register link', () => {
  const html = epilogueGapsBlock(DATA); assert.equal((html.match(/data-gap="EPG-/g) || []).length, DATA.gaps.length); assert.match(html, /data-epilogue-gaps/);
  const one = gapMarker(DATA.gaps[0]); assert.match(one, /<svg/); assert.match(one, /data-tier="open gap"/); assert.match(one, /register\/EG-0022\.md/);
});
test('the content-class census has the epilogue class present, with the module and the mark code it names', () => {
  const cc = JSON.parse(fs.readFileSync(path.join(BT, '../../tools/bt/gates/content_classes.json'), 'utf8')), c = cc.classes.find(x => x.id === 'epilogue');
  assert.equal(c.present, true); assert.ok(c.modules.length >= 1 && c.mark_evidence.length >= 1);
  for (const m of c.modules) assert.ok(fs.existsSync(path.join(BT, 'app/src', m)), m);
  for (const e of c.mark_evidence) { const t = fs.readFileSync(path.join(BT, '../..', e.file), 'utf8'); for (const p of e.patterns) assert.ok(t.includes(p), e.file + ': ' + p); }
});

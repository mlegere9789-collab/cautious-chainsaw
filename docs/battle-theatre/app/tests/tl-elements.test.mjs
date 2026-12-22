// The per-part result of a timeline row (ui/tl-elements.mjs) and its loading (data.mjs loadTimeline): no browser.
//   node --test docs/battle-theatre/app/tests/tl-elements.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import './node-world.mjs';
import { loadTimeline } from '../src/data.mjs';
import { elementsPill, elementsBlock, elementCounts, hasElements, ELEMENT_LABEL } from '../src/ui/tl-elements.mjs';

const TL = await loadTimeline(), by = new Map(TL.map(e => [e.id, e]));
const mk = (els, extra = {}) => ({ elements: { claim_scope: 'seed', source: 'record', counts: els.reduce((a, x) => (a[x.status] = (a[x.status] || 0) + 1, a), {}), elements: els, seed_residue: [], ...extra } });
const el = (n, status, over = {}) => ({ n, claim: 'claim ' + n, tier: 'documented', support: 'supported', status, why: status === 'verified' ? '' : 'no held source states it', cites: [], ...over });

test('every row of the 691 loads its element result', () => {
  assert.equal(TL.length, 691); for (const e of TL) { assert.ok(hasElements(e), e.id); assert.ok(elementCounts(e).total > 0, e.id); }
});
test('a row is Source-checked in the viewer only if every element is verified', () => {
  for (const e of TL) if (e.status === 'verified') { const k = elementCounts(e); assert.equal(k.verified, k.total, e.id); }
});
test('pill: counts verified parts and marked gaps; absent without an element result', () => {
  assert.equal(elementsPill({}), ''); assert.equal(elementsPill({ elements: null }), '');
  const p = elementsPill(mk([el(1, 'verified'), el(2, 'gap'), el(3, 'conflict'), el(4, 'verified'), el(5, 'inferred')]));
  assert.match(p, /2 of 5 parts verified/); assert.match(p, /2 gaps/); assert.match(p, /1 not verified otherwise/); assert.match(p, /data-elements="gap"/);
  const vr = { status: 'verified', ...mk([el(1, 'verified')]) }; assert.match(elementsPill(vr), /data-elements="verified"/); assert.match(elementsPill(vr), /1 of 1 part verified/);
});
test('block: a gap is a marked, visible row with its words, its register entry and its search record', () => {
  const h = elementsBlock(mk([el(1, 'verified', { facet: 'place', cites: [{ source_id: 'OR27', report_id: 'OR27-1-R010', printed_page: '284', reread: 'ok' }] }),
    el(2, 'gap', { facet: 'time', register: 'EG-TL-T9-001', search: [{ what: 'OR27 part 1 for the hour', hits: 0, result: 'no passage' }] })]), { regLink: (id, t) => `<a>${t}</a>` });
  assert.match(h, /data-element-status="verified"/); assert.match(h, /data-element-status="gap" data-gap="true"/); assert.match(h, /Gap: no held source states it/);
  assert.match(h, /OR27 OR27-1-R010, p\. 284/); assert.match(h, /Searched: OR27 part 1 for the hour · 0 hit\(s\)/); assert.match(h, /Open the gap entry EG-TL-T9-001/);
  assert.equal(elementsBlock({}), '');
});
test('block: a corrected claim says it is not the printed row; residue words are listed; markup is escaped', () => {
  const h = elementsBlock(mk([el(1, 'gap', { claim: '<script>x</script>' })], { claim_scope: 'corrected', seed_residue: ['nightfall'] }));
  assert.match(h, /different claim than the plan row as printed/); assert.match(h, /data-seed-residue/); assert.match(h, /nightfall/); assert.doesNotMatch(h, /<script>/);
});
test('every status the merge tool emits has a label', () => {
  for (const e of TL) for (const x of e.elements.elements) assert.ok(ELEMENT_LABEL[x.status], x.status);
});
test('T1-025 (verified) shows only verified parts', () => { const e = by.get('T1-025'); assert.equal(e.status, 'verified'); assert.match(elementsPill(e), /data-elements="verified"/); assert.doesNotMatch(elementsBlock(e), /data-gap/); });
test('a row whose recorded parts are all verified but which stays open does not read as a verified row', () => {
  const e = { status: 'seeded_unverified', ...mk([el(1, 'verified'), el(2, 'verified')], { record_caveat: { verdict: 'partially_supported', remains_unsupported: ['the hour of the move'], scenarios: 2 } }) };
  assert.match(elementsPill(e), /data-elements="open"/); assert.match(elementsPill(e), /2 of 2 parts verified/); assert.match(elementsPill(e), /row still open/);
  const h = elementsBlock(e); assert.match(h, /data-record-caveat/); assert.match(h, /partially_supported/); assert.match(h, /the hour of the move/); assert.match(h, /2 scenarios/);
  assert.doesNotMatch(elementsPill({ status: 'verified', ...mk([el(1, 'verified')]) }), /row still open/);
});

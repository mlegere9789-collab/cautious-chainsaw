// Label placement (src/label-placer.mjs): no two text labels overlap, a long label is cut with an ellipsis, a label outside the picture is refused, and the order of the calls is the priority.
// Tier marks are not labels and are not routed through the placer (checked against the overlay source: the marks are drawn before any label call and never conditional on it).
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { LabelPlacer, ellipsize } from '../src/label-placer.mjs';
const measure = t => t.length * 6;
test('first claim wins and overlapping boxes are refused', () => {
  const p = new LabelPlacer(800, 600); assert.ok(p.claim(10, 10, 100, 14)); assert.ok(!p.claim(60, 12, 100, 14)); assert.ok(p.claim(10, 40, 100, 14)); assert.equal(p.placed, 2); assert.equal(p.skipped, 1);
});
test('a box that leaves the picture is refused', () => {
  const p = new LabelPlacer(200, 100); assert.ok(!p.claim(-1, 10, 40, 10)); assert.ok(!p.claim(190, 10, 40, 10)); assert.ok(!p.claim(10, 95, 40, 10)); assert.ok(p.claim(10, 10, 40, 10));
});
test('no placed pair ever overlaps (randomised)', () => {
  let s = 12345; const r = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296, p = new LabelPlacer(1000, 700);
  for (let i = 0; i < 4000; i++) p.claim(r() * 1000, r() * 700, 20 + r() * 150, 12 + r() * 6);
  const B = p.boxes; assert.ok(B.length > 20);
  for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const a = B[i], b = B[j]; assert.ok(!(a[0] < b[0] + b[2] && a[0] + a[2] > b[0] && a[1] < b[1] + b[3] && a[1] + a[3] > b[1]), `boxes ${i} and ${j} overlap`); }
});
test('reset clears the frame', () => { const p = new LabelPlacer(100, 100); p.claim(0, 0, 50, 10); p.reset(); assert.equal(p.boxes.length, 0); assert.ok(p.claim(0, 0, 50, 10)); });
test('ellipsize keeps a prefix of the original and fits', () => {
  const long = 'East Cemetery Hill, the works near the gatehouse (Stewart’s Battery, Bryan’s yard and the lane)';
  const t = ellipsize(long, 260, measure); assert.ok(t.endsWith('…')); assert.ok(long.startsWith(t.slice(0, -1))); assert.ok(measure(t) <= 260);
  assert.equal(ellipsize('16 VT', 260, measure), '16 VT'); assert.equal(ellipsize('abcdef', 3, measure), '');
});
test('the overlay draws every mark before and independent of its label (the placer decides words only)', () => {
  const src = fs.readFileSync(new URL('../src/overlay.mjs', import.meta.url), 'utf8');
  const i = src.indexOf('if (!drawn) {'), j = src.indexOf('this.label(c, units[i].short');
  assert.ok(i > 0 && j > i, 'the glyph for a unit without a footprint is drawn before its label call');
  assert.ok(!/placer\.claim[^;]*stroke\(/.test(src), 'the placer is not wired into any outline');
});
test('the structure markers share the placer of the overlay (no second label system printing over the first)', () => {
  const src = fs.readFileSync(new URL('../src/structures/overlay.mjs', import.meta.url), 'utf8'); assert.match(src, /ov\.placer\.claim\(/);
});

// Round 10 (DEC-CIN10-5): the fire cue of a battlefield with a hundred firing regiments in view. Round 9's cue wrote three lines of text beside every firing regiment, and the label placer skipped what collided: with 100 or more in view the lines
// printed over one another and some regiments lost their words. The rays and the ring of the window (the tier's own colour and pattern) stay on EVERY firing regiment whose window the record gives (nothing documented is hidden); the words are planned:
// nearest first, the nearest few in full, the next ones as one short line, the rest gathered by place on the screen into a count with the tiers of the windows it holds, and the words fade with distance. Pure: no canvas.
//   node --test docs/battle-theatre/app/tests/cinema10-cue-plan.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { planCues, CUE_PLAN, clusterText } from '../src/cue-plan.mjs';
const mk = (n, f = i => ({ x: (i * 37) % 1400, y: (i * 91) % 800, dist: 100 + i * 9, tier: ['documented', 'inferred', 'plausible-procedural'][i % 3] })) => Array.from({ length: n }, (_, i) => ({ i, ...f(i) }));
const members = p => [...p.full.map(c => c.i), ...p.short.map(c => c.i), ...p.clusters.flatMap(c => c.members.map(m => m.i))];
test('every firing regiment is in exactly one of full, short or a cluster: none is dropped, none is counted twice (1, 6, 40, 130, 400 in view)', () => {
  for (const n of [0, 1, 6, 40, 130, 400]) { const p = planCues(mk(n)), m = members(p).sort((a, b) => a - b); assert.deepEqual(m, Array.from({ length: n }, (_, i) => i), 'n = ' + n); }
});
test('nearest first: the full cues are the nearest ones (at most CUE_PLAN.maxFull, none beyond fullDist), the short ones the next nearest, and every clustered one is no nearer than the last short one', () => {
  const p = planCues(mk(130)); assert.ok(p.full.length <= CUE_PLAN.maxFull && p.full.length > 0); assert.ok(p.short.length <= CUE_PLAN.maxShort); for (const c of p.full) assert.ok(c.dist < CUE_PLAN.fullDist);
  const maxFull = Math.max(...p.full.map(c => c.dist)), minShort = Math.min(...p.short.map(c => c.dist)), maxShort = Math.max(...p.short.map(c => c.dist)); assert.ok(maxFull <= minShort); const minCl = Math.min(...p.clusters.flatMap(c => c.members.map(m => m.dist))); assert.ok(maxShort <= minCl);
});
test('with 130 in view the words fit: at most maxFull + maxShort lines of single regiments and a bounded number of clusters; and a lone regiment with no neighbours is never turned into a count', () => {
  const p = planCues(mk(130)); assert.ok(p.full.length + p.short.length <= CUE_PLAN.maxFull + CUE_PLAN.maxShort); assert.ok(p.clusters.length <= Math.ceil(1400 / CUE_PLAN.cell) * Math.ceil(800 / CUE_PLAN.cell));
  const q = planCues(mk(1)); assert.equal(q.full.length, 1); assert.equal(q.clusters.length, 0);
  const far = planCues([{ i: 0, x: 10, y: 10, dist: 2500, tier: 'documented' }]); assert.equal(far.full.length, 0); assert.equal(far.short.length, 0); assert.equal(far.clusters.length, 1, 'beyond the full distance a single regiment is a cluster of one, said as a count'); assert.equal(far.clusters[0].n, 1);
});
test('a cluster carries the tier of every window it holds (the counts add up to its size) and a centre inside the cell its members stand in; its text says the count and the tiers', () => {
  const p = planCues(mk(400)); let total = 0; for (const c of p.clusters) { const s = Object.values(c.tiers).reduce((a, b) => a + b, 0); assert.equal(s, c.n); assert.equal(c.members.length, c.n); total += c.n; const cx = c.members.map(m => m.x), cy = c.members.map(m => m.y); assert.ok(c.x >= Math.min(...cx) - 1e-9 && c.x <= Math.max(...cx) + 1e-9 && c.y >= Math.min(...cy) - 1e-9 && c.y <= Math.max(...cy) + 1e-9); for (const m of c.members) { assert.equal(Math.floor(m.x / CUE_PLAN.cell), c.cx); assert.equal(Math.floor(m.y / CUE_PLAN.cell), c.cy); } }
  assert.equal(total + p.full.length + p.short.length, 400);
  const t = clusterText({ n: 14, tiers: { documented: 9, inferred: 4, 'plausible-procedural': 1 } }); assert.match(t, /14 regiments firing/); assert.match(t, /9 documented/); assert.match(t, /4 inferred/); assert.match(t, /1 plausible-procedural/); assert.match(clusterText({ n: 1, tiers: { documented: 1 } }), /1 regiment firing/);
});
test('the words fade with distance and never above 1 or below 0; the tier counts of the whole frame are in the plan (so a line of totals can always be said)', () => {
  const p = planCues(mk(130)); for (const c of [...p.full, ...p.short]) assert.ok(c.alpha >= 0 && c.alpha <= 1); for (const c of p.clusters) assert.ok(c.alpha > 0 && c.alpha <= 1);
  const near = planCues([{ i: 0, x: 0, y: 0, dist: 50, tier: 'documented' }]).full[0].alpha, edge = planCues([{ i: 0, x: 0, y: 0, dist: CUE_PLAN.fullDist - 1, tier: 'documented' }]).full[0].alpha; assert.ok(near > edge); assert.equal(near, 1);
  assert.equal(p.total, 130); assert.equal(Object.values(p.tiers).reduce((a, b) => a + b, 0), 130);
});
test('deterministic: the same cues in any order give the same plan', () => {
  const a = mk(130), b = [...a].reverse(); assert.deepEqual(JSON.parse(JSON.stringify(planCues(a))), JSON.parse(JSON.stringify(planCues(b))));
});
test('the overlay draws the rays and the ring of every firing regiment in the loop, and the words from the plan (after the loop, nearest first); the old per-regiment text is gone', () => {
  const o = fs.readFileSync(new URL('../src/overlay.mjs', import.meta.url), 'utf8'); assert.ok(/import \{ planCues, clusterText \} from '\.\/cue-plan\.mjs'/.test(o)); assert.ok(/this\.cueQueue/.test(o)); assert.ok(/if \(this\.show && this\.cueQueue\.length\) this\.flushCues\(c, tMin\);/.test(o), 'the plan is flushed after the loop');
  assert.ok(!/if \(p\[2\] < 900\) \{ this\.label\(c, 'firing · ' \+ w\.tier/.test(o), 'the text is no longer written in the loop');
});

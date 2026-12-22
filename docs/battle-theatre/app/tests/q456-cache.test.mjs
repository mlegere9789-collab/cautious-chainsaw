// Round 13 (DEC-CIN13-3): the memory fix of the gates Q04, Q05 and Q06 (tools/bt/gates/q456_lib.mjs). A scenario of S* keeps only the units whose behaviour hash differs from the delegated scenario's (DeltaHashes), the deltas are stored in a
// content-hash cache (BehaviourCache, keyed by the content of every input and source file), and Q04 runs the same prepareScenarios as Q05 and Q06. What these tests hold: the compact hashes answer EXACTLY what the full per-unit hashes answered
// (computed here independently from the layer's own `both`), a cached delta gives the same answers as a computed one, a cache block is used only for the ids it was written for, and the key changes when a file's content changes.
//   node --test docs/battle-theatre/app/tests/q456-cache.test.mjs      (builds the layer once: about 10 s)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { buildProduct, buildScenarioSet, unitBehaviours, DeltaHashes, deltaOf, BehaviourCache, BLOCK, cacheKey, short } from '../../../../tools/bt/gates/q456_lib.mjs';

test('DeltaHashes answers get, has, size and iteration as the full map did; deltaOf gives back exactly the delta', () => {
  const base = new Map([['a', 'h1'], ['b', 'h2'], ['c', 'h3']]), d = new DeltaHashes(base, new Map([['b', 'x']]));
  assert.equal(d.get('a'), 'h1'); assert.equal(d.get('b'), 'x'); assert.equal(d.get('c'), 'h3'); assert.equal(d.get('zz'), undefined); assert.equal(d.has('b'), true); assert.equal(d.has('zz'), false); assert.equal(d.size, 3);
  assert.deepEqual([...d], [['a', 'h1'], ['b', 'x'], ['c', 'h3']]); assert.deepEqual(deltaOf(d), { b: 'x' }); assert.deepEqual(deltaOf(base), {});
});

const P = await buildProduct({ stage: false }), S = buildScenarioSet(P, {}), U = P.layer.units;
const fullHashes = sc => { const { arrivals, events } = P.layer.both({ choices: sc.choices, optionText: sc.optionText }), by = new Map(), ev = new Map(); for (const a of arrivals) by.set(a.unit, [a]); for (const e of events) { if (!ev.has(e.unit)) ev.set(e.unit, []); ev.get(e.unit).push(e); } return new Map(U.map(u => [u.id, short(JSON.stringify([by.get(u.id) || null, ev.get(u.id) || []]))])); };
const SAMPLE = [...S.list.filter(s => s.kind === 'named'), ...S.list.filter((s, i) => s.kind === 'group' && i % 2500 === 7)];

test('the compact hashes of a scenario equal the full per-unit hashes computed independently, for the named scenarios and a spread of the group scenarios; a delta from the cache gives the same answers; the delta is small', () => {
  assert.ok(SAMPLE.length >= 8, 'scenarios sampled: ' + SAMPLE.length); assert.equal(S.list[0].id, 'delegated');
  unitBehaviours(P.layer, S.list[0]);
  let smallest = Infinity, largest = 0;
  for (const sc of SAMPLE) {
    if (sc.id === 'delegated') continue;
    const full = fullHashes(sc), b = unitBehaviours(P.layer, sc), delta = deltaOf(b.hashes), b2 = unitBehaviours(P.layer, sc, { delta });
    for (const u of U) { assert.equal(b.hashes.get(u.id), full.get(u.id), `${sc.id}: ${u.id}`); assert.equal(b2.hashes.get(u.id), full.get(u.id), `${sc.id}: ${u.id} (from a stored delta)`); }
    const n = Object.keys(delta).length; smallest = Math.min(smallest, n); largest = Math.max(largest, n);
    assert.ok(n < U.length / 2, `${sc.id}: the delta holds ${n} of ${U.length} units`);
    assert.equal(b2.arrivalOf.size > 0, true);                          // the records are still rebuilt on demand
  }
  assert.ok(largest > 0, 'at least one scenario changes a unit (else the test proves nothing)');
});

test('the behaviour cache: a block is written when every scenario of it is in, read back for the same ids only, and a block of other ids is not used', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'q456c-')), list = [{ id: 'delegated' }, ...Array.from({ length: BLOCK + 4 }, (_, i) => ({ id: 's' + (i + 1) }))], Sx = { list };
  try {
    const c = new BehaviourCache(P, Sx, { dir });
    for (const sc of list.slice(1, BLOCK - 1)) c.put(sc, { u1: 'h' + sc.id });
    assert.deepEqual(fs.readdirSync(dir), [], 'a block that is not complete is not written');
    c.put(list[BLOCK - 1], { u1: 'last' }); assert.ok(fs.existsSync(path.join(dir, 'b0000.json')), 'the complete block is written');
    c.put(list[BLOCK], { u9: 'later block' });
    const c2 = new BehaviourCache(P, Sx, { dir });
    assert.deepEqual(c2.get(list[5]), { u1: 'hs5' }); assert.deepEqual(c2.get(list[BLOCK - 1]), { u1: 'last' }); assert.equal(c2.get(list[BLOCK]), null, 'the second block is incomplete: not read'); assert.equal(c2.get(list[0]), null, 'the delegated scenario is never cached');
    const other = { list: list.map((s, i) => (i === 3 ? { id: 'renamed' } : s)) }, c3 = new BehaviourCache(P, other, { dir });
    assert.equal(c3.get(other.list[5]), null, 'a block written for other scenario ids is not used'); assert.equal(c3.hits, 0);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

test('the cache key is a function of the content of the files it covers: unchanged content gives the same key, one changed byte another', () => {
  const f = path.join(os.tmpdir(), 'q456key-' + process.pid + '.txt');
  try {
    fs.writeFileSync(f, 'one'); const k1 = cacheKey([f]), k1b = cacheKey([f]); fs.writeFileSync(f, 'two'); const k2 = cacheKey([f]);
    assert.match(k1, /^[0-9a-f]{20}$/); assert.equal(k1, k1b); assert.notEqual(k1, k2); assert.notEqual(cacheKey([]), k1);
  } finally { fs.rmSync(f, { force: true }); }
});

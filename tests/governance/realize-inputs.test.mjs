// The inputs and the outputs of the realization harness: the digest of the inputs, the merge of a partial run, the gazetteer's unknown names, the author tools, and the documents that state facts about the
// harness. Node only (a scratch copy of the tree under tmp/ for the digest tests, tools/bt/realize/tree.mjs; it never writes into the real tree).
//   node --test tests/governance/realize-inputs.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawnSync } from 'node:child_process'; import { pathToFileURL } from 'node:url';
import { P, TL, clone, ex, examples, run } from './realize-lib.mjs';
import { ROOT, REAL, GOV, readJSON, readJSONL, readText, noteRead, trackedReads } from '../../tools/bt/realize/lib.mjs';
import { makeTree, removeTree } from '../../tools/bt/realize/tree.mjs';
import { summarize, q17Of, registerCoverage, epilogueRows } from '../../tools/bt/realize/check.mjs';
import { occurrencesOf, classifyNames, buildLexicon } from '../../tools/bt/realize/names.mjs';

const node = (root, args, opt = {}) => spawnSync('node', [path.join(root, 'tools/bt/realize', args[0]), ...args.slice(1)], { encoding: 'utf8', cwd: root, maxBuffer: 1 << 28, env: { ...process.env, BT_REALIZE_REAL_ROOT: ROOT }, ...opt });
const digests = root => { const o = node(root, ['check.mjs', '--digests']); assert.equal(o.status, 0, o.stderr); return JSON.parse(o.stdout); };

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
// other workstreams edit the shell and the governance files while this runs: a pair of runs (the scratch copy of the tree, then the same copy with one file changed) is compared back to back and retried
// when something outside the edit changed in between. Each group below is a test of its own (a few pairs, about 20 s of CPU).
const bump = t => t + (t.endsWith('\n') ? '' : '\n') + '\n', same = (a, b, except = null) => Object.keys(a.inputs_parts).every(k => k === except || a.inputs_parts[k] === b.inputs_parts[k]);
function digestPairs(name, cases) {
  const scratch = `tmp/realize/scratch-digest-${name}`, base = makeTree(scratch);
  try {
    for (const [files, except, expectChange] of cases) {
      let done = false;
      for (let attempt = 0; attempt < 4 && !done; attempt++) {
        const before = digests(base), root = makeTree(scratch + '-edit', { files }), after = digests(root); removeTree(scratch + '-edit');
        if (!same(before, after, except)) continue;                       // something else changed between the two runs: try again
        assert.equal(after.inputs_digest !== before.inputs_digest, expectChange, JSON.stringify(Object.keys(files)));
        if (except) assert.notEqual(after.inputs_parts[except], before.inputs_parts[except], `${Object.keys(files)}: the part "${except}" must change`);
        done = true;
      }
      assert.ok(done, `the inputs of the tree kept changing under the test (${Object.keys(files)})`);
    }
  } finally { removeTree(scratch); removeTree(scratch + '-edit'); }
}
const G = 'docs/battle-theatre/GOVERNANCE/';
test('the event-card and epilogue adapters work through the real module path: a module the product lists answers; one it does not list, one that throws and one without the function say why (query.mjs adapters_, _adapt)', () => {
  const EXT = 'docs/battle-theatre/app/src/ext/', index = names => () => `export default [${names.map(n => `'${n}'`).join(', ')}];\n`;       // the list of the modules the product loads is fixed by the test, whatever the real tree lists
  const CANDIDATES = ['event-cards.mjs', 'eventcards.mjs', 'cards.mjs', 'timeline-cards.mjs', 'epilogue.mjs', 'epilogue-chapter.mjs'];                     // every module name the adapters look for
  const ask = (root, expr) => { const o = spawnSync('node', ['--input-type=module', '-e', `const { openProduct } = await import(${JSON.stringify(pathToFileURL(path.join(root, 'tools/bt/realize/query.mjs')).href)}); const P = await openProduct(); console.log(JSON.stringify(await (${expr})));`], { encoding: 'utf8', cwd: root, maxBuffer: 1 << 26, env: { ...process.env, BT_REALIZE_REAL_ROOT: ROOT } }); assert.equal(o.status, 0, o.stderr); return JSON.parse(o.stdout); };
  const T0 = 31 * 1440 + 12 * 60, card = (id, rows) => `{ id: '${id}', rows: ${JSON.stringify(rows)}, title: 'a card', tier: 'documented', from_min: ${T0 - 60}, to_min: ${T0 + 60} }`;
  const without = keep => CANDIDATES.filter(c => !keep.includes(c));                                                                                       // the candidates the tree must not have (the real tree may have written some since)
  const trees = [], tree = (name, opts) => { trees.push(name); return makeTree(name, opts); };
  try {
    // 1. both modules exist and are listed: the product shows their cards, and the harness reads them
    let root = tree('tmp/realize/scratch-adapt-1', { files: { [EXT + 'index.mjs']: index(['event-cards.mjs', 'epilogue.mjs']) }, remove: without(['event-cards.mjs', 'epilogue.mjs']).filter(c => fs.existsSync(path.join(ROOT, EXT + c))).map(c => EXT + c), add: { [EXT + 'event-cards.mjs']: `export const cardsAt = tMin => (tMin >= ${T0 - 60} && tMin <= ${T0 + 60} ? [${card('EC-1', ['T2-001'])}] : []);`, [EXT + 'epilogue.mjs']: `export const epilogueAt = tMin => (tMin >= 171 * 1440 ? [{ id: 'EP-1', rows: ['E-001'], title: 'x', tier: 'documented', from_min: 171 * 1440, to_min: 172 * 1440 }] : []);` } });
    const on = ask(root, `P.cardsAt(${T0})`), off = ask(root, `P.cardsAt(${T0 + 600})`), ep = ask(root, 'P.epilogueAt(171 * 1440 + 600)');
    assert.equal(on.available, true); assert.equal(on.items.length, 1); assert.deepEqual(on.items[0].rows, ['T2-001']); assert.equal(off.available, true); assert.deepEqual(off.items, [], 'a module that shows no card at that minute is available and says none');
    assert.equal(ep.available, true); assert.deepEqual(ep.items[0].rows, ['E-001']); assert.match(on.module, /src\/ext\/event-cards\.mjs$/);
    // 2. a module that exists but is not listed (the product loads nothing else), and one that has no such function
    root = tree('tmp/realize/scratch-adapt-2', { files: { [EXT + 'index.mjs']: index(['event-cards.mjs']) }, remove: without(['event-cards.mjs', 'epilogue.mjs']).filter(c => fs.existsSync(path.join(ROOT, EXT + c))).map(c => EXT + c), add: { [EXT + 'event-cards.mjs']: 'export const somethingElse = () => [];', [EXT + 'epilogue.mjs']: 'export const epilogueAt = () => [];' } });
    const nofn = ask(root, `P.cardsAt(${T0})`), unl = ask(root, `P.epilogueAt(${T0})`);
    assert.equal(nofn.available, false); assert.match(nofn.reason, /exports none of cardsAt/); assert.equal(unl.available, false); assert.match(unl.reason, /exists but is not in src\/ext\/index\.mjs/);
    // 3. a module that throws is a reason, not a crash of the harness
    root = tree('tmp/realize/scratch-adapt-3', { files: { [EXT + 'index.mjs']: index(['event-cards.mjs']) }, remove: without(['event-cards.mjs']).filter(c => fs.existsSync(path.join(ROOT, EXT + c))).map(c => EXT + c), add: { [EXT + 'event-cards.mjs']: "export const cardsAt = () => { throw new Error('the cards are not built'); };" } });
    const thr = ask(root, `P.cardsAt(${T0})`); assert.equal(thr.available, false); assert.match(thr.reason, /cardsAt threw: the cards are not built/);
    // 4. no module at all: the product has none to ask, and the harness says so
    const none = ask(tree('tmp/realize/scratch-adapt-4', { files: { [EXT + 'index.mjs']: index([]) }, remove: CANDIDATES.filter(c => fs.existsSync(path.join(ROOT, EXT + c))).map(c => EXT + c) }), `P.cardsAt(${T0})`);
    assert.equal(none.available, false); assert.match(none.reason, /no module for event_cards/);
  } finally { for (const t of trees) removeTree(t); }
});
test('the digest of the inputs: the timeline files (seed, verified, windows) are inputs (check.mjs inputsDigest; the defect: tl-01.jsonl changed and the digest did not)', () => {
  digestPairs('a', [[{ [G + 'timeline_seed.jsonl']: bump }, 'governance', true], [{ [G + 'timeline_verified.jsonl']: bump }, 'governance', true], [{ [G + 'timeline_windows.jsonl']: bump }, 'governance', true]]);
});
test('the digest of the inputs: the correction files, the register, the requirements and the epilogue seed are inputs', () => {
  digestPairs('b', [[{ [G + 'timeline_corrections/tl-01.jsonl']: bump }, 'governance', true], [{ [G + 'register_index.json']: t => t + ' ' }, 'governance', true], [{ [G + 'requirements.json']: t => t + ' ' }, 'governance', true], [{ [G + 'epilogue_seed.jsonl']: bump }, 'governance', true]]);
});
test('the digest of the inputs: a record, the shell\'s source tree, the terrain and the weather parameters are inputs', () => {
  digestPairs('c', [[{ [G + 'realizations/EXAMPLES.jsonl']: t => t.replace('"harness": "bt-realize-1"', '"harness": "bt-realize-1", "note0": "x"') }, 'records', true], [{ 'docs/battle-theatre/app/src/clock.mjs': t => t + '\n// a changed line of the shell\n' }, 'app_src', true],
    [{ 'docs/battle-theatre/render/prototype/data/terrain.json': t => t + ' ' }, 'data', true], [{ 'docs/battle-theatre/app/data/fx3d/params.json': t => t + ' ' }, 'data', true], [{ 'docs/battle-theatre/app/data/vegetation.json': t => t + ' ' }, 'data', true]]);
});
test('the vegetation layer is asked only if the product loads it: a layer that src/ext/index.mjs does not list answers that it is not there (query.mjs loadVegetation; the product loads nothing else)', () => {
  const scratch = 'tmp/realize/scratch-veg-unlisted', ask = root => { const o = spawnSync('node', ['--input-type=module', '-e', `const { openProduct } = await import(${JSON.stringify(pathToFileURL(path.join(root, 'tools/bt/realize/query.mjs')).href)}); const P = await openProduct(); console.log(JSON.stringify({ available: P.veg.available, reason: P.veg.reason || null, ids: P.veg.ids }));`], { encoding: 'utf8', cwd: root, maxBuffer: 1 << 26, env: { ...process.env, BT_REALIZE_REAL_ROOT: ROOT } }); assert.equal(o.status, 0, o.stderr); return JSON.parse(o.stdout); };
  try {
    const IDX = 'docs/battle-theatre/app/src/ext/index.mjs', fixed = names => () => `// the list of the modules the product loads, fixed by the test\nexport default [${names.map(n => `'${n}'`).join(', ')}];\n`;
    const listed = ask(makeTree(scratch, { files: { [IDX]: fixed(['vegetation/index.mjs']) } })); assert.equal(listed.available, true, 'the layer the product lists is loaded'); assert.ok(listed.ids.includes('CF-VEG-RAIN'));
    const root = makeTree(scratch + '-edit', { files: { [IDX]: fixed(['monuments.mjs']) } }), unlisted = ask(root);
    assert.equal(unlisted.available, false, 'a module the product does not list is not loaded, so it is not asked'); assert.match(unlisted.reason, /not listed in src\/ext\/index\.mjs/); assert.deepEqual(unlisted.ids, [], 'and its conflicts are no scenarios');
  } finally { removeTree(scratch); removeTree(scratch + '-edit'); }
});
test('the digest of the inputs: the reports the harness writes and the result written back into a record are not inputs; a change of the harness changes the harness digest', () => {
  digestPairs('d', [[{ [G + 'realizations/RESULTS.json']: t => t + ' ', [G + 'realizations/gazetteer.json']: t => t + ' ' }, null, false],
    [{ [G + 'realizations/EXAMPLES.jsonl']: t => { const L = t.split('\n'); const r = JSON.parse(L[2]); r.result = { realized: true, why: 'x', digest: 'y' }; L[2] = JSON.stringify(r); return L.join('\n'); } }, null, false]]);
  const scratch = 'tmp/realize/scratch-digest-d2', base = makeTree(scratch);
  try { const root3 = makeTree(scratch + '-edit', { files: { 'tools/bt/realize/tolerances.json': t => t.replace('"clock_tolerance_min": 20', '"clock_tolerance_min": 21') } }), d3 = digests(root3), d4 = digests(base); assert.notEqual(d3.harness_digest, d4.harness_digest); assert.equal(d3.inputs_digest, d4.inputs_digest, 'the harness is not an input'); }
  finally { removeTree(scratch); removeTree(scratch + '-edit'); }
});
test('a scratch copy of the tree has the digest of the tree, and the digest is deterministic', () => {
  const scratch = 'tmp/realize/scratch-digest-e', base = makeTree(scratch);
  try { for (let i = 0; i < 3; i++) { const r1 = digests(ROOT), r2 = digests(base), r3 = digests(ROOT); if (!same(r1, r3)) continue; assert.deepEqual(r2.inputs_parts, r1.inputs_parts); assert.deepEqual(digests(base), r2, 'two runs give the same digests'); return; } assert.fail('the inputs of the tree kept changing under the test'); }
  finally { removeTree(scratch); }
});
test('every file the shell fetches and every file the harness reads is noted, and the noted files are hashed (lib.mjs noteRead, query.mjs inputsParts)', () => {
  const reads = trackedReads(); for (const f of ['docs/battle-theatre/GOVERNANCE/timeline_seed.jsonl', 'docs/battle-theatre/GOVERNANCE/timeline_verified.jsonl', 'docs/battle-theatre/GOVERNANCE/timeline_windows.jsonl']) assert.ok(reads.includes(f), `${f} is read by the harness and noted`);
  assert.ok(reads.some(f => /^docs\/battle-theatre\/app\/data\//.test(f)), 'files the shell fetches are noted'); assert.ok(reads.some(f => /^docs\/basemap1863\//.test(f)), 'the base-map layers of the gazetteer are noted');
  const probe = path.join(ROOT, 'tmp/realize/probe-read.txt'); fs.mkdirSync(path.dirname(probe), { recursive: true }); fs.writeFileSync(probe, 'one'); noteRead(probe);
  const a = P.inputsParts(true); assert.ok('tmp/realize/probe-read.txt' in a.detail.data, 'a noted file is in the manifest'); fs.writeFileSync(probe, 'two'); const b = P.inputsParts(true);
  assert.notEqual(a.digests.data, b.digests.data, 'and its change changes the part'); fs.rmSync(probe);
  assert.ok(Object.keys(a.detail.app_src).length > 100, 'the whole source tree of the shell is an input'); assert.ok(Object.keys(a.detail.governance).length >= 8);
});

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
test('check.mjs --update writes each record\'s result back into its shard file, and that does not change the digest of the inputs it was computed under (a scratch copy of the tree)', () => {
  const scratch = 'tmp/realize/scratch-update', realz = 'docs/battle-theatre/GOVERNANCE/realizations/RESULTS.json';
  try {
    const root = makeTree(scratch, { files: { [realz]: t => t + ' ' } }), dir = path.join(root, 'docs/battle-theatre/GOVERNANCE/realizations'), shard = path.join(dir, 'tl-01.jsonl'), outf = path.join(root, 'tmp/x/RESULTS.json');
    assert.ok(!fs.lstatSync(dir).isSymbolicLink(), 'the scratch copy has a private realizations folder: nothing here is written into the real tree');
    fs.writeFileSync(shard, examples.slice(0, 5).map(r => JSON.stringify(r)).join('\n') + '\n');
    const d0 = digests(root), run = node(root, ['check.mjs', '--shard', 'tl-01', '--update', '--out', outf, '--write', '--quiet']); assert.equal(run.status, 0, run.stderr);
    const back = readJSONL(shard); assert.equal(back.length, 5); for (const r of back) { assert.ok(r.result && typeof r.result.realized === 'boolean' && r.result.digest, r.id); assert.equal(r.result.realized, r.id === 'T1-003'); }
    assert.equal(digests(root).inputs_digest, d0.inputs_digest, 'writing the result back does not change the digest of the inputs');
    const again = node(root, ['check.mjs', '--shard', 'tl-01', '--out', outf, '--write', '--quiet']); assert.equal(again.status, 0); assert.equal(readJSON(outf).rows['T1-003'].realized, true, 'a stored result that agrees is not reported stale'); assert.equal(readJSON(outf).rows['T1-003'].stale_result, undefined);
  } finally { removeTree(scratch); }
});
test('a partial run written over the earlier file recomputes the totals, q17 and scope from the merged rows (check.mjs main; the defect: q17.realized stayed 4 after T1-003 failed)', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'rz-merge-')), out = path.join(dir, 'RESULTS.json'), chk = (...a) => node(ROOT, ['check.mjs', ...a]);
  try {
    // other workstreams edit the shell and the governance files while this runs (the digests of two back-to-back runs then differ and a merged file rightly says so): the pair of runs is repeated until the inputs held still between them
    let d0 = null, d1 = null;
    for (let attempt = 0; attempt < 4 && !d1; attempt++) {
      const full = chk('--out', out, '--quiet'); assert.equal(full.status, 0, full.stderr); d0 = readJSON(out);
      // the same inputs, one shard written over the file: nothing carried over is stale, everything derived is the same
      const same = chk('--shard', 'tl-01', '--write', '--out', out, '--quiet'); assert.equal(same.status, 0, same.stderr); const merged = readJSON(out);
      if (merged.inputs_digest === d0.inputs_digest) d1 = merged;
    }
    assert.ok(d1, 'the inputs of the tree kept changing under the test'); assert.equal(d0.q17.complete, true); assert.equal(d0.q17.realized, 4); assert.equal(d0.totals.timeline.realized, 4); assert.equal(Object.keys(d0.rows).length, 691);
    assert.equal(d1.rows_from_other_digests, undefined); assert.deepEqual(d1.totals, d0.totals); assert.deepEqual(d1.q17, d0.q17); assert.equal(d1.scope.partial, false); assert.equal(d1.scope.merged_over_earlier_file, true); assert.equal(Object.keys(d1.rows).length, 691);
    // T1-003 made to fail: the row and every number derived from it change
    const recs = readJSONL(path.join(REAL, 'EXAMPLES.jsonl')), bad = clone(recs.find(r => r.id === 'T1-003')); bad.checks[0].precip_kind_in = ['snow']; const f = path.join(dir, 'T1-003-fails.jsonl'); fs.writeFileSync(f, JSON.stringify(bad) + '\n');
    const part = chk('--file', f, '--write', '--out', out, '--quiet'); assert.equal(part.status, 0, part.stderr); const d2 = readJSON(out);
    assert.equal(d2.rows['T1-003'].realized, false); const realized = Object.values(d2.rows).filter(e => e.realized).length;
    assert.equal(realized, 3, 'three rows are realized now'); assert.equal(d2.q17.realized, realized, 'q17.realized follows the rows'); assert.equal(d2.totals.timeline.realized, realized); assert.equal(d2.totals.timeline.realized_by_scene, Object.values(d2.rows).filter(e => e.realization_class === 'scene').length);
    assert.equal(d2.q17.ok_strict, false); assert.equal(d2.q17.ok, false);
    assert.deepEqual(d2.totals, summarize(d2.rows, d2.epilogue), 'the totals of the file are the totals of its rows'); const again = q17Of(d2.totals, { problems: d2.record_file_problems, timelineRows: 691, epilogueRows: 14 }); assert.equal(again.realized, d2.q17.realized);
    assert.ok(d2.rows_from_other_digests && d2.rows_from_other_digests.ids.length > 600, 'the rows of the earlier run are marked: they were computed under other inputs (the extra record file)'); assert.equal(d2.q17.ok, false, 'and the verdict is false until a full run');
    assert.match(d2.q17.note || '', /earlier run/);
    // a partial run that covers only some rows, with no earlier file, is not a verdict
    const solo = path.join(dir, 'solo.json'), s = chk('--row', 'T1-003', '--write', '--out', solo, '--quiet'); assert.equal(s.status, 0, s.stderr); const d3 = readJSON(solo);
    assert.equal(d3.q17.complete, false); assert.equal(d3.q17.ok, false, 'one realized row is not the Q17 verdict'); assert.equal(d3.q17.ok_strict, false); assert.equal(d3.scope.partial, true); assert.equal(d3.totals.timeline.rows, 1);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});
// the list of mutations the tests are checked with (mutate.mjs): every snippet occurs once in its file, changes it, and leaves a file that parses. Not run inside a scratch copy that the mutation check itself made (there one snippet is gone on purpose).
test('the list of mutations is applicable: every snippet occurs exactly once, changes its file, and leaves a file that still parses (mutate.mjs --check)', { skip: !!process.env.BT_REALIZE_REAL_ROOT && path.resolve(process.env.BT_REALIZE_REAL_ROOT) !== ROOT }, () => {
  const out = node(ROOT, ['mutate.mjs', '--check']); assert.equal(out.status, 0, out.stdout + out.stderr); assert.match(out.stdout, /\d+ mutations, 0 not applicable, 0 that leave a file that does not parse/);
  const n = +/^(\d+) mutations/m.exec(out.stdout)[1]; assert.ok(n >= 200, `the list holds the rules of the harness (${n})`); const ids = readJSON(path.join(ROOT, 'tools/bt/realize/mutations.json')).map(m => m.id); assert.equal(new Set(ids).size, ids.length, 'a mutation id occurs once');
});
test('the committed RESULTS.json is consistent with itself: totals and q17 are those of its rows, scenarios and clock are reported (check.mjs)', () => {
  const p = path.join(REAL, 'RESULTS.json'); assert.ok(fs.existsSync(p), 'RESULTS.json is written by the full run'); const d = readJSON(p);
  assert.equal(Object.keys(d.rows).length, 691); assert.equal(Object.keys(d.epilogue).length, 14); assert.deepEqual(d.totals, summarize(d.rows, d.epilogue));
  const q = q17Of(d.totals, { problems: d.record_file_problems, timelineRows: 691, epilogueRows: 14 }); for (const k of Object.keys(q)) if (k !== '_doc') assert.deepEqual(d.q17[k], q[k], 'q17.' + k);
  assert.ok(d.inputs_parts && d.inputs_parts.governance && d.inputs_parts.app_src && d.inputs_parts.data && d.inputs_parts.records); assert.ok(d.inputs_files.app_src > 100);
  const ids = d.totals.outside_clock; assert.equal(ids.length, new Set(ids).size); for (const id of ['T1-001', 'T1-002']) assert.ok(ids.includes(id));
  for (const [id, e] of Object.entries(d.rows)) { assert.equal(e.in_clock, !ids.includes(id), id); for (const a of e.assertions || []) assert.ok(a.scenario, `${id}: every result names its scenario`); assert.ok(e.clock_tolerance_used === null || typeof e.clock_tolerance_used === 'boolean', id); }
  // what follows holds for the files RESULTS.json was computed from: another workstream may have changed the timeline files since (then the file is stale, which the digest says, and a full run replaces it)
  if (d.inputs_parts.governance === P.inputsParts().digests.governance) assert.deepEqual(ids, TL.outside_clock, 'RESULTS lists the rows that lie outside the theatre clock, computed from the time cells');
  else console.log('# note: GOVERNANCE changed since RESULTS.json was written; the list of rows outside the clock is not compared');
  assert.deepEqual(d.rows['T1-015'].scenarios, ['default', 'rr-bridge-jun26']); assert.deepEqual(d.rows['T1-015'].excluded_scenarios.map(x => x.id), ['rr-bridge-jun27']); assert.deepEqual(d.rows['T1-015'].assertions.map(a => a.scenario), ['default', 'rr-bridge-jun26']);
  assert.equal(d.rows['T1-015'].partial, true); assert.equal(d.rows['T1-015'].q17_covered_strict, d.rows['T1-015'].register_open.length > 0, 'a partial scene covers its row strictly only through an open register entry (check.mjs q17_covered_strict); T1-015 has EG-0401 open');
});
test('the register half of the gate agrees with tools/bt/check_coverage.py, which is run here and not recomputed (the defect: the test never read the script)', () => {
  const py = spawnSync('python3', ['-I', path.join(ROOT, 'tools/bt/check_coverage.py')], { encoding: 'utf8', cwd: ROOT }); assert.equal(py.stderr.trim(), '', py.stderr); const c = JSON.parse(py.stdout).Q17;
  const reg = registerCoverage(), rows = TL.rows.map(r => r.id), covered = rows.filter(id => (reg.get(id) || { open: [] }).open.length > 0), uncovered = rows.filter(id => !covered.includes(id));
  assert.equal(c.rows, 691); assert.equal(c.covered_by_open_register_entry, covered.length, 'the python rule and the harness rule cover the same number of rows'); assert.equal(c.uncovered, uncovered.length);
  assert.deepEqual(c.uncovered_sample, uncovered.slice(0, c.uncovered_sample.length), 'and the first uncovered rows are the same ones');
  const d = readJSON(path.join(REAL, 'RESULTS.json'));
  if (d.inputs_parts.governance === P.inputsParts().digests.governance) for (const [id, e] of Object.entries(d.rows)) assert.deepEqual(e.register_open, (reg.get(id) || { open: [] }).open, id);
  else console.log('# note: GOVERNANCE changed since RESULTS.json was written; its register_open lists are not compared');
  assert.equal(c.ok, uncovered.length === 0, 'check_coverage.py counts no visual realization (it has none), so Q17 is red there exactly while rows are uncovered by an open register entry');
});

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
test('the gazetteer lists every name with evidence of being a place that no repository file carries: the towns too (names.mjs; the defect: Taneytown, Williamsport, Falling Waters, Hagerstown, Hanover, Westminster, Greenwood were not listed)', () => {
  const rows = [...TL.rows, ...epilogueRows(TL)], lex = buildLexicon(P, rows), occ = rows.flatMap(r => occurrencesOf(r, lex, P.places)), cls = classifyNames(occ, lex, P.places), by = new Map(cls.names.map(n => [n.name, n]));
  for (const n of ['Taneytown', 'Williamsport', 'Falling Waters', 'Hagerstown', 'Hanover', 'Westminster', 'Greenwood', 'Emmitsburg', 'Chambersburg', 'Littlestown', 'Frederick', 'Dover', 'Manchester', 'Middletown', 'Carlisle', 'York', 'Harrisburg', 'Fairfield', 'Cashtown Pike', 'Bunker Hill', 'Great Round Top']) { const e = by.get(n); assert.ok(e && (e.class === 'unknown' || (n === 'Fairfield' && e.class === 'unclassified') || e.class === 'unclassified'), `${n} is listed (unknown or unclassified), found ${e && e.class}`); }
  for (const n of ['Taneytown', 'Williamsport', 'Falling Waters', 'Hagerstown', 'Hanover', 'Westminster', 'Greenwood']) { const e = by.get(n); assert.equal(e.class, 'unknown', n); assert.ok(e.evidence.length > 0 && e.rows.length > 0, `${n}: the evidence and the rows are stated`); }
  const ev = (n, re) => assert.ok((by.get(n) || { evidence: [] }).evidence.some(x => re.test(x)), `${n}: evidence ${re} (found ${by.get(n) && by.get(n).evidence.join('; ')})`);
  ev('Hagerstown', /town ending/); ev('Williamsport', /town ending/); ev('Falling Waters', /geographic word "Waters"/); ev('Greenwood', /place field of the corrected claim/); ev('Dover', /followed by a state code/); ev('Cashtown Pike', /geographic word "Pike"/);
  for (const n of ['Meade', 'Longstreet', 'Buford', 'Heth', 'Lee', 'Hancock', 'Early']) assert.ok(!by.has(n), `${n}: a commander of the order of battle is not listed as an unknown place`);
  assert.ok(by.get('Taneytown').rows_in_claim.includes('T1-038') && by.get('Greenwood').rows_in_claim.includes('T1-004'), 'Greenwood comes from the corrected claim of T1-004');
  for (const u of cls.names) { assert.ok(['unknown', 'unclassified'].includes(u.class)); assert.ok(u.rows.length > 0); assert.ok(!('center' in u) && !('lng' in u) && !('lat' in u), `${u.name}: an unknown place is never given coordinates`); if (u.class === 'unknown') assert.ok(u.evidence.length > 0 && ['structural', 'cue'].includes(u.strength), u.name); }
  for (const n of cls.names) assert.equal(P.places.resolve(n.name).status === 'resolved', false, `${n.name} is resolved by the gazetteer and must not be listed`);
  assert.ok(cls.counts.unknown >= 100 && cls.counts.person_or_unit > 100 && cls.counts.excluded > 20, JSON.stringify(cls.counts));
  assert.equal(P.places.resolve('Taneytown').status, 'unknown'); assert.equal(P.places.resolve('Taneytown Road').status, 'resolved', 'the road is known, the town is not');
  const g = path.join(REAL, 'gazetteer.json'); assert.ok(fs.existsSync(g)); const f = readJSON(g), listed = new Set(f.unknown.map(u => u.name));
  for (const n of ['Taneytown', 'Williamsport', 'Falling Waters', 'Hagerstown', 'Hanover', 'Westminster', 'Greenwood']) assert.ok(listed.has(n), `gazetteer.json lists ${n}`);
  assert.ok(f.unknown.every(u => u.evidence.length && !u.center && /not guessed/.test(u.status)) && f.unclassified.every(u => !u.center && /not claimed to be a place/.test(u.status)));
  assert.ok(f.places.every(x => x.tolerance_m > 0 && x.center && Number.isFinite(x.center.lng)));
  assert.deepEqual(Object.keys(f.tolerance_by_kind_m).sort(), Object.keys(readJSON(path.join(ROOT, 'tools/bt/realize/tolerances.json')).distance.floor_m_by_kind).sort());
  for (const n of f.first_report_names_not_carried_over.names) assert.ok(!listed.has(n), `${n} is an artefact of the first report's pattern and is not listed`);
});
test('the author tools: row names the places that are unknown, cas expands a formation to its leaf units (q.mjs; the defect: cas of a brigade printed zeros)', () => {
  const q = (...a) => node(ROOT, ['q.mjs', ...a]); const row = q('row', 'T1-004'); assert.equal(row.status, 0, row.stderr);
  assert.match(row.stdout, /unknown, never guessed\): [^\n]*Greenwood/, 'the place of the corrected claim that no file carries'); assert.match(row.stdout, /Cashtown Pike \[structural/);
  // the exact time beside the widened one, and the scenario group of a row, before any record is written (q.mjs row, group)
  assert.match(row.stdout, /^EXACT +1863-\d\d-\d\dT\d\d:\d\d\.\.1863-\d\d-\d\dT\d\d:\d\d +\(no clock margin, GATE-SPEC 6\.4 V4/m, 'the row prints the time it allows without the clock margin');
  const grp = q('group', 'T2-040', '--units', 'us-3c-2d'); assert.equal(grp.status, 0, grp.stderr); assert.match(grp.stdout, /^T2-040: \d+ scenario\(s\) in the group; units us-3c-2d; structures none; weather span none$/m); assert.match(grp.stdout, /^ {2}C-002 +reaches us-3c-2d \(gate\)$/m, 'the conflict of its ledger gate chain'); assert.match(grp.stdout, /^ {2}scenarios: default {2}C-002:recommended /m);
  assert.match(q('group', 'T1-003', '--weather').stdout, /CF-WIND-SPEED +in the weather of the span/, 'the weather conflict of the minutes of the row'); assert.match(q('group', 'T9-999').stdout, /no row T9-999/);
  const brig = JSON.parse(q('cas', '1863-07-01T10:00', '1863-07-01T16:00', 'us-1c-1d-meredith').stdout), leaf = JSON.parse(q('cas', '1863-07-01T10:00', '1863-07-01T16:00', 'us-1c-1d-meredith-6wi').stdout);
  assert.ok(brig.events > 0 && brig.killed > 0, 'the brigade has losses: a formation id is expanded'); assert.ok(brig.events > leaf.events && brig.leaves >= 2 && leaf.leaves === 1);
  const sum = P.leaves('us-1c-1d-meredith').map(l => P.scene().casualties(toMinT('1863-07-01T10:00'), toMinT('1863-07-01T16:00'), l).events).reduce((a, b) => a + b, 0); assert.equal(brig.events, sum, 'the sum of its leaves, as the casualty check counts them');
  assert.match(q('cas', '1863-07-01T10:00', '1863-07-01T16:00', 'no-such-unit').stdout, /no unit no-such-unit/);
  // the vegetation layer: the plots a name finds, the conflicts of the layer, the state of a plot, the group of a vegetation record before it is written (q.mjs veg, group --plots --where)
  const rv = q('row', 'T2-075'); assert.equal(rv.status, 0, rv.stderr); assert.match(rv.stdout, /^VEGETATION LAYER \(README section 4a/m, 'a row the vegetation layer lists says what the layer covers'); assert.match(rv.stdout, /plots of the layer whose names share a word with the row: V-0001 LC-FIELD-0001/); assert.ok(!/^VEGETATION LAYER/m.test(q('row', 'T1-003').stdout), 'and a row it has nothing to do with says nothing');
  const veg0 = q('veg'); assert.equal(veg0.status, 0, veg0.stderr); assert.match(veg0.stdout, /CF-VEG-RAIN +default bounded +values bounded, pdf_flattened, none/); assert.match(veg0.stdout, /949 plots; classes wheatfield/);
  assert.match(q('veg', 'Wheatfield').stdout, /^V-0001 +LC-FIELD-0001 +\[wheatfield, wheat, [\d.]+ ac\] +Wheatfield \(George Rose farm\)/m); assert.match(q('veg', 'xyzzy').stdout, /no plot of the layer is named by "xyzzy"/);
  const st = JSON.parse(q('veg', 'LC-FIELD-0001', '1863-07-02T08:00').stdout); assert.equal(st.id, 'V-0001'); assert.equal(st.ground.crop, 'wheat'); assert.equal(st.ground.cut, 0);
  const st2 = JSON.parse(q('veg', 'V-0927', '1863-07-02T08:00', '--scenario', 'CF-VEG-LRT:wiki_unwooded').stdout); assert.equal(st2.trees.keep, 0); assert.equal(st2.choices_asked['CF-VEG-LRT'], 'wiki_unwooded');
  const vg = q('group', 'T2-075', '--plots', 'LC-FIELD-0001', '--where', 'cls=woods', '--from', '1863-07-02T06:00', '--to', '1863-07-02T12:00'); assert.equal(vg.status, 0, vg.stderr); assert.match(vg.stdout, /vegetation LC-FIELD-0001, \{"cls":"woods"\} over 1863-07-02T06:00\.\.1863-07-02T12:00/); assert.match(vg.stdout, /^ {2}CF-VEG-HARVEST +changes the vegetation \(early, late; V-0001 at /m); assert.match(vg.stdout, /CF-VEG-LRT:wiki_unwooded/);
  assert.equal(JSON.parse(q('cas', '1863-06-26T00:00', '1863-06-30T00:00').stdout).events, 0, 'no man falls before the battle');
});
const toMinT = s => { const m = /^1863-(\d\d)-(\d\d)T(\d\d):(\d\d)$/.exec(s); const d = { 6: 0, 7: 30 }[+m[1]]; return (d + +m[2] - 1) * 1440 + +m[3] * 60 + +m[4]; };

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
test('the documents state facts about the harness that are true (README.md; the defect: it said 9 rows lie outside the theatre clock, the time cells give 10)', async () => {
  const readme = readText(path.join(ROOT, 'tools/bt/realize/README.md')), out = TL.outside_clock;
  assert.ok(out.includes('T1-001') && out.includes('T1-002'), 'the rows of 19 and 25 Jun lie before the theatre clock (26 Jun 00:00)'); assert.equal(out.length, TL.rows.filter(r => !r.window.in_clock).length, 'the list is the rows whose whole allowed window is outside the clock');
  for (const id of out) assert.ok(TL.byId.get(id).window.intervals.every(([a, b]) => !TL.clock.some(([x, y]) => Math.min(b, y) - Math.max(a, x) >= 1)), `${id}: no minute of its allowed window is on the clock`);
  for (const r of TL.rows) if (!out.includes(r.id)) assert.ok(r.window.intervals.some(([a, b]) => TL.clock.some(([x, y]) => Math.min(b, y) - Math.max(a, x) >= 1)), `${r.id}: some minute of its allowed window is on the clock`);
  for (const m of readme.matchAll(/\b(\d+|nine|ten|eleven)\b[^.\n]{0,40}\brows?\b[^.\n]{0,60}outside the theatre clock/gi)) { const n = { nine: 9, ten: 10, eleven: 11 }[m[1].toLowerCase()] ?? +m[1]; assert.equal(n, out.length, `the README says ${m[0]}`); }
  assert.match(readme, /totals\.outside_clock/, 'the README says where the list is');
  const shown = [...readme.matchAll(/```json\n(\{ "id"[\s\S]*?)\n```/g)].map(m => JSON.parse(m[1])); assert.ok(shown.length >= 1, 'the README shows a record');
  for (const r of shown) { const res = await run(r); assert.equal(res.realized, true, `the record the README shows (${r.id}) is valid and realized: ${res.why}`); }
  assert.ok(!/structure_scenario/.test(readme.replace(/`structure_scenario` (?:is )?(?:gone|removed|replaced)[^\n]*/g, '')), 'the removed field is not documented as a field');
  for (const f of fs.readdirSync(path.join(ROOT, 'tools/bt/realize')).filter(f => /\.mjs$/.test(f))) assert.ok(readme.includes(f), `the README names its file ${f}`);
});
test('the worked example T1-001 is a record of the scene (GATE-SPEC 6.2 names the row: two wagons a brigade shown as the train of each brigade), with the card beside it', async () => {
  const r = ex('T1-001'); assert.equal(r.kind, 'not_realized'); assert.ok(['unit_activity', 'unit_motion', 'arrival', 'artillery'].includes(r.intended_kind), 'a scene kind, not event_card: ' + r.intended_kind);
  assert.ok(r.checks.some(c => c.type === 'unit_in_layer'), 'the probe is the scene'); assert.ok(r.checks.some(c => c.type === 'card_shown') && r.entities.cards.includes('T1-001'), 'the card is listed beside it');
  assert.ok(r.missing.some(m => m.code === 'unit_not_in_layer') && !r.missing.some(m => m.code === 'adapter_missing'), 'the declared reasons are those of the scene');
  const note = path.join(GOV, 'horde/requests/bt-realizations-t1-001-scene-class.md'); assert.ok(fs.existsSync(note), 'the change from the first mapping is recorded in a request note'); assert.match(readText(note), /GATE-SPEC/);
  const spec = readText(path.join(GOV, 'gate_results/GATE-SPEC.md')); assert.match(spec, /T1-001: two wagons per brigade shows as the train of each brigade/);
});
test('the numbers in the worked examples are the numbers the checks report (T1-006 Cashtown, T1-011 Hunterstown, T1-009 Marsh Creek; the defect: "about 9 km west of its edge" had no support)', async () => {
  const { outsideGround } = await import('../../tools/bt/realize/gazetteer.mjs'), at = n => outsideGround(P.places.resolve(n).place, P.places.box);
  const c = at('Cashtown'), h = at('Hunterstown'), m = at('Marsh Creek');
  assert.match(c.text, /^9\.1 km from the nearest point of the ground \(7\.5 km west and 5\.2 km north/); assert.match(h.text, /^6\.0 km .*3\.4 km east and 4\.9 km north/); assert.ok(m.d_m < 300 && m.d_m > 100, 'Marsh Creek lies just outside: ' + m.text);
  const detail = (id, code) => ex(id).missing.find(x => x.code === code).detail;
  assert.ok(detail('T1-006', 'place_off_ground').includes('9.1 km') && detail('T1-006', 'place_off_ground').includes('7.5 km west and 5.2 km north'));
  for (const id of ['T1-011', 'T1-012']) assert.ok(detail(id, 'place_off_ground').includes('6.0 km') && detail(id, 'place_off_ground').includes('3.4 km east and 4.9 km north'), id);
  assert.ok(detail('T1-009', 'place_off_ground').includes('0.2 km'));
  for (const id of ['T1-006', 'T1-009', 'T1-011', 'T1-012']) assert.ok(!/about 9 km west|lies north of the loaded ground/.test(JSON.stringify(ex(id))), id + ': no loose direction or distance left');
  const S = P.scene(), first = id => Math.min(...P.leaves(id, { onField: false }).filter(l => P.unit(l).drawn).map(l => S.stage.presence[l].from)) / 60;
  assert.equal(isoOfT(first('cs-2c-early')), '1863-07-01T15:00'); assert.equal(isoOfT(first('cs-cav-hampton')), '1863-07-02T19:32');
  assert.ok(detail('T1-004', 'unit_not_on_field').includes('1 Jul 15:00') && detail('T1-002', 'unit_not_on_field').includes('2 Jul 19:32'));
});
const isoOfT = m => { const d = Math.floor(m / 1440), t = Math.round(m - d * 1440), mo = d < 30 ? 6 : 7, dd = d < 30 ? d + 1 : d - 29, p = n => String(n).padStart(2, '0'); return `1863-${p(mo)}-${p(dd)}T${p(Math.floor(t / 60))}:${p(t % 60)}`; };

// Self-test of tools/bt/verify_staging.mjs: the checks that decide "the staging build is honest" are proved on made-up folders and made-up request logs, so that a failure of the real run
// means something. The walk of the real theatre needs a browser, the machine lock and minutes: it is not here. The walk of a static section (a small page set) is, when a browser starts.
//   node --test tests/bt-pack/verify.test.mjs            (the last test starts a browser for a few seconds: run it through tools/horde/bench.sh, or set BT_PACK_NO_BROWSER=1 to skip it)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url';
import { pack, trace, BT, EXCLUDE } from '../../tools/bt/pack_theatre.mjs';
import { parseHeaders, headersFor, serveDir, logOf, checkManifest, checkZip, checkNoNotes, checkLeftOut, checkDataPipeline, recordVerdict, checkInternalLinks, readZipDirectory, compareRuns, snapshotTree, SNAPSHOT_EXCLUDE, walk, crawlSections, checkPortableNames, makeShooter, renderStagingBlock, writeStagingBlock, findRequestNotes, censusVerdict, lookAhead, rosterHits, STAGING_DOC, BLOCK_START, BLOCK_END } from '../../tools/bt/verify_staging.mjs';
import { makeFixture, FIXTURE_CFG } from './fixture.mjs';

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'btverify-')); test.after(() => fs.rmSync(tmp, { recursive: true, force: true }));
const build = name => { const root = makeFixture(path.join(tmp, name + '-src')); return { root, ...pack({ root, cfg: FIXTURE_CFG, out: path.join(tmp, name, 'dist'), zipDir: path.join(tmp, name) }) }; };
const files = dist => new Set(walk(dist).map(f => '/' + path.relative(dist, f).split(path.sep).join('/')));

test('_headers: rules are read the way Netlify reads them and applied to a path', () => {
  const r = parseHeaders(`# a comment\n/*\n  X-Robots-Tag: noindex, nofollow\n  Cache-Control: public, max-age=0, must-revalidate\n\n/*.mjs\n  Content-Type: text/javascript; charset=utf-8\n/docs/:page\n  X-Page: yes\n`);
  assert.equal(r.length, 3); assert.deepEqual(headersFor(r, '/app/src/main.mjs'), { 'x-robots-tag': 'noindex, nofollow', 'cache-control': 'public, max-age=0, must-revalidate', 'content-type': 'text/javascript; charset=utf-8' });
  assert.deepEqual(Object.keys(headersFor(r, '/app/data/a.json')).sort(), ['cache-control', 'x-robots-tag']); assert.equal(headersFor(r, '/docs/intro')['x-page'], 'yes'); assert.equal(headersFor(r, '/docs/a/b')['x-page'], undefined);
  const packed = build('hdr'); const rules = parseHeaders(fs.readFileSync(path.join(packed.out, '_headers'), 'utf8')); assert.ok(rules.length >= 3, 'the packer\'s own _headers parses'); assert.match(headersFor(rules, '/app/src/main.mjs')['content-type'], /javascript/);
});
test('the server answers 404 for a missing file, records every request (HEAD too) and applies _headers', async () => {
  const packed = build('srv'), s = await serveDir(packed.out);
  try {
    const base = `http://127.0.0.1:${s.port}`, ok = await fetch(base + '/app/src/main.mjs'), gone = await fetch(base + '/app/src/nothing.mjs'), head = await fetch(base + '/app/src/ext/index.mjs', { method: 'HEAD' }), root = await fetch(base + '/');
    assert.equal(ok.status, 200); assert.match(ok.headers.get('content-type'), /javascript/); assert.equal(ok.headers.get('x-robots-tag'), 'noindex, nofollow'); assert.equal(gone.status, 404); assert.equal(head.status, 200); assert.equal(await head.text(), ''); assert.equal(root.status, 200); assert.match(await root.text(), /url=app\/index\.html/);
    const esc = await fetch(base + '/..%2f..%2fetc/passwd'); assert.equal(esc.status, 404, 'no way out of the folder');
    const log = logOf(s.events); assert.equal(log['/app/src/main.mjs'], 200); assert.equal(log['/app/src/nothing.mjs'], 404); assert.equal(log['/app/src/ext/index.mjs'], 200); assert.ok(s.events.some(e => e.m === 'HEAD'));
  } finally { await s.close(); }
});
test('manifest check: a clean dist passes; a changed byte, a missing file and a stray file each fail it', () => {
  const p = build('mf'); assert.deepEqual(checkManifest(p.out).problems, []); assert.equal(checkManifest(p.out).version, p.version);
  const f = path.join(p.out, 'app/data/monuments.json'), keep = fs.readFileSync(f); fs.writeFileSync(f, keep.toString().replace('1', '9')); assert.ok(checkManifest(p.out).problems.some(x => /monuments\.json/.test(x))); fs.writeFileSync(f, keep);
  fs.rmSync(f); assert.ok(checkManifest(p.out).problems.some(x => /listed but missing: app\/data\/monuments\.json/.test(x))); fs.writeFileSync(f, keep);
  fs.writeFileSync(path.join(p.out, 'stray.txt'), 'x'); assert.ok(checkManifest(p.out).problems.some(x => /not in the manifest: stray\.txt/.test(x))); fs.rmSync(path.join(p.out, 'stray.txt')); assert.equal(checkManifest(p.out).ok, true);
});
test('zip check: the zip of a pack matches its dist; a different dist, a damaged .sha256 file and a wrong name each fail it', () => {
  const p = build('zp'), z = checkZip(p.zip, p.out); assert.deepEqual(z.problems, []); assert.equal(z.entries, checkManifest(p.out).files + 1); assert.equal(z.sha256, p.zipSha256);
  assert.equal(readZipDirectory(fs.readFileSync(p.zip)).length, z.entries);
  const f = path.join(p.out, 'app/data/doc-relative.json'), keep = fs.readFileSync(f); fs.writeFileSync(f, '{"a":2}\n'); assert.ok(checkZip(p.zip, p.out).problems.some(x => /doc-relative\.json/.test(x))); fs.writeFileSync(f, keep);
  fs.writeFileSync(path.join(p.out, 'extra.txt'), 'x'); assert.ok(checkZip(p.zip, p.out).problems.some(x => /in the dist, not in the zip: extra\.txt/.test(x))); fs.rmSync(path.join(p.out, 'extra.txt'));
  const side = p.zip + '.sha256', sv = fs.readFileSync(side, 'utf8'); fs.writeFileSync(side, '0'.repeat(64) + '  ' + path.basename(p.zip) + '\n'); assert.ok(checkZip(p.zip, p.out).problems.some(x => /\.sha256 file says/.test(x))); fs.writeFileSync(side, sv);
  const wrong = path.join(path.dirname(p.zip), 'gettysburg-BT-staging-deadbeef.zip'); fs.copyFileSync(p.zip, wrong); fs.copyFileSync(side, wrong + '.sha256'); assert.ok(checkZip(wrong, p.out).problems.some(x => /does not carry the build version/.test(x)));
  const bad = Buffer.from(fs.readFileSync(p.zip)); bad.fill(0, bad.length - 30); fs.writeFileSync(path.join(tmp, 'broken.zip'), bad); assert.ok(checkZip(path.join(tmp, 'broken.zip'), p.out).problems.length > 0);
  assert.equal(checkZip(path.join(tmp, 'absent.zip'), p.out).ok, false);
});
test('link check of the finished folder: every relative import, style-sheet address and link exists; a deleted module and a link out of the folder are found', () => {
  const p = build('lk'); const c = checkInternalLinks(p.out); assert.deepEqual(c.problems, []); assert.ok(c.checked > 10, 'it looked at something: ' + c.checked); assert.deepEqual(c.notes, ['app/src/theatre.mjs: import() of ./missing-optional.mjs (a guarded optional load)'], 'a missing import() target is a note, as in the trace');
  const f = path.join(p.out, 'app/src/shim.mjs'), keep = fs.readFileSync(f); fs.rmSync(f); assert.ok(checkInternalLinks(p.out).problems.some(x => /import map target .*shim\.mjs/.test(x)), 'an import map target'); fs.writeFileSync(f, keep);
  fs.rmSync(path.join(p.out, 'app/img/bg.png')); assert.ok(checkInternalLinks(p.out).problems.some(x => /bg\.png/.test(x)), 'a style-sheet address'); fs.writeFileSync(path.join(p.out, 'app/img/bg.png'), 'x');
  fs.rmSync(path.join(p.out, 'app/src/ext/a.mjs')); fs.writeFileSync(path.join(p.out, 'app/src/x2.mjs'), "import './gone.mjs';\nexport {};\n"); assert.ok(checkInternalLinks(p.out).problems.some(x => /x2\.mjs: import \.\/gone\.mjs/.test(x)));
  fs.writeFileSync(path.join(p.out, 'app/roster/index.html'), '<html><body><a href="../../../">main site</a></body></html>'); assert.ok(checkInternalLinks(p.out).problems.some(x => /leaves the dist/.test(x)));
});

test('no notes in the dist: a README, a source map, a log, a backup or a dot file fails; the dist of a pack passes; a zip comment fails the zip check', () => {
  const p = build('nn'); assert.deepEqual(checkNoNotes(p.out).problems, []);
  for (const f of ['README.md', 'app/src/main.mjs.map', 'app/notes.txt', 'app/data/old.json.bak', '.hidden', 'app/debug.log']) { fs.writeFileSync(path.join(p.out, f), 'x'); assert.ok(checkNoNotes(p.out).problems.some(x => x.endsWith(f)), f); fs.rmSync(path.join(p.out, f)); }
  assert.equal(checkNoNotes(p.out).ok, true);
  const buf = Buffer.from(fs.readFileSync(p.zip)), withComment = Buffer.concat([buf.subarray(0, buf.length - 2), Buffer.from([4, 0]), Buffer.from('note')]); fs.writeFileSync(path.join(tmp, 'commented.zip'), withComment); fs.copyFileSync(p.zip + '.sha256', path.join(tmp, 'commented.zip.sha256'));
  assert.ok(checkZip(path.join(tmp, 'commented.zip'), p.out).problems.some(x => /carries a comment/.test(x)));
});
// What the packer leaves out on purpose (EXCLUDE: the files of the shipped folders that no page loads, and the work folder rosters/data2/qa of the roster sample; request note bt-rosters-roster-qa-work-files.md) is
// looked for in the finished dist by the real run, independently of the rule that kept it out.
test('left-out paths: a dist that carries a file of EXCLUDE or of the work folder rosters/data2/qa fails the check (and the "Current build" row says so); a clean pack, a sibling that only starts like the folder and either spelling of a rule pass', () => {
  assert.ok(EXCLUDE.some(e => e.path === 'rosters/data2/qa'), 'the real list holds the rule for the work folder of the roster sample');
  const p = build('lo'), c = checkLeftOut(p.out); assert.deepEqual(c.problems, []); assert.equal(c.ok, true); assert.equal(c.rules, EXCLUDE.length);
  const ok = b => { assert.match(b, /none of the \d+ paths the build leaves out on purpose \(work folders such as `rosters\/data2\/qa`\) ships ok;/); return b; }; ok(renderStagingBlock({ dist: p.out, zip: p.zip }));
  for (const f of ['rosters/data2/qa/stats.json', 'rosters/data2/qa/pages/p1.verdict.json', 'app/data/audio3d/gaps.json']) {
    const abs = path.join(p.out, f); fs.mkdirSync(path.dirname(abs), { recursive: true }); fs.writeFileSync(abs, '{}'); const r = checkLeftOut(p.out); assert.equal(r.ok, false, f); assert.deepEqual(r.problems, ['a path the build leaves out on purpose ships: ' + f]);
    assert.match(renderStagingBlock({ dist: p.out, zip: p.zip }), /\) ships FAILED;/, 'the Current build block says so: ' + f); fs.rmSync(abs); }
  fs.rmSync(path.join(p.out, 'rosters/data2/qa'), { recursive: true, force: true }); assert.deepEqual(checkLeftOut(p.out).problems, [], 'the files are gone again');
  fs.writeFileSync(path.join(p.out, 'rosters/data2/qa'), '{}'); assert.deepEqual(checkLeftOut(p.out).problems, ['a path the build leaves out on purpose ships: rosters/data2/qa'], 'a file named like the folder'); fs.rmSync(path.join(p.out, 'rosters/data2/qa'));
  fs.mkdirSync(path.join(p.out, 'rosters/data2/qa-summary'), { recursive: true }); fs.writeFileSync(path.join(p.out, 'rosters/data2/qa-summary/summary.json'), '{}');
  assert.deepEqual(checkLeftOut(p.out).problems, [], 'rosters/data2/qa-summary is not under rosters/data2/qa');
  fs.mkdirSync(path.join(p.out, 'rosters/data2/qa'), { recursive: true }); fs.writeFileSync(path.join(p.out, 'rosters/data2/qa/x.json'), '{}');
  assert.equal(checkLeftOut(p.out, ['rosters/data2/qa/']).problems.length, 1, 'a plain path with a trailing slash'); assert.equal(checkLeftOut(p.out, [{ path: 'rosters/data2/qa', why: 'x' }]).problems.length, 1, 'an entry with a reason'); assert.equal(checkLeftOut(p.out, []).ok, true, 'no rule, nothing to find');
});
test('data pipeline in node: the loaders of the real shell run from the packed dist alone; a missing data file is found and named', () => {
  const real = pack({ out: path.join(tmp, 'real-pipe/dist'), zipDir: path.join(tmp, 'real-pipe'), zip: false }), ok = checkDataPipeline(real.out);
  assert.deepEqual(ok.problems, [], ok.problems.join('; ')); assert.ok(ok.requests > 20, 'it read the data: ' + ok.requests); assert.ok(ok.steps.some(x => /real history layer.*"units":\d+/.test(x)), ok.steps.join(' | '));
  fs.rmSync(path.join(real.out, 'history/units.json')); fs.rmSync(path.join(real.out, 'app/data/site-bookmarks.json'), { force: true });
  const bad = checkDataPipeline(real.out); assert.equal(bad.ok, false); assert.ok(bad.problems.some(x => /history\/units\.json/.test(x)), bad.problems.join('; '));
});
test('what a run leaves in deliver/bt-staging: a failed run touches nothing but LAST-VERIFY.txt; a passing run replaces dist (copy, swap) and copies the trace report', () => {
  const a = build('rv-a'), home = path.join(tmp, 'rv-home'); fs.mkdirSync(path.join(home, 'dist'), { recursive: true }); fs.writeFileSync(path.join(home, 'dist/OLD.txt'), 'older build');
  const rep = { when: '2026-11-13T00:00:00Z', static: { manifest: { version: a.version } }, ok: false, walkOk: true, official: true, auditHits: 3 };
  let r = recordVerdict({ home, dist: a.out, zip: a.zip, rep, failures: ['copy audit: 3 hit(s)'] }); assert.equal(r.published, false); assert.ok(fs.existsSync(path.join(home, 'dist/OLD.txt')), 'the older dist is untouched');
  let note = fs.readFileSync(path.join(home, 'LAST-VERIFY.txt'), 'utf8'); assert.match(note, /NOT ACCEPTABLE/); assert.match(note, /walk and comparison: passed; copy audit hits: 3/); assert.match(note, /was NOT touched/); assert.match(note, /copy audit: 3 hit/);
  rep.ok = true; rep.auditHits = 0; r = recordVerdict({ home, dist: a.out, zip: a.zip, rep }); assert.equal(r.published, true);
  assert.ok(!fs.existsSync(path.join(home, 'dist/OLD.txt')), 'the older dist is gone'); assert.deepEqual(checkManifest(path.join(home, 'dist')).problems, []); assert.equal(checkManifest(path.join(home, 'dist')).version, a.version); assert.ok(!fs.existsSync(path.join(home, 'dist.new')), 'no half-written folder is left');
  assert.ok(fs.existsSync(path.join(home, 'trace-report.json')), 'the trace report is copied beside it'); note = fs.readFileSync(path.join(home, 'LAST-VERIFY.txt'), 'utf8'); assert.match(note, /STAGING VERIFIED/); assert.match(note, /was refreshed/);
  rep.ok = true; r = recordVerdict({ home, dist: a.out, zip: a.zip, rep, publish: false }); assert.equal(r.published, false, 'publish can be switched off');
});
// ---- the comparison of the two runs
const base = () => ({ log: { '/app/index.html': 200, '/app/src/main.mjs': 200, '/app/data/a.json': 200 }, errors: [], failed: [], entered: true, info: { sound: true }, steps: [{ name: 'sound starts', ok: true }, { name: 'play at 2x', ok: true }], ext: { index: 'read', modules: [{ path: 'monuments.mjs', state: 'running' }] }, crawl: { pages: [] } });
const D = new Set(['/app/index.html', '/app/src/main.mjs', '/app/data/a.json', '/app/data/b.json', '/index.html']);
test('compare: the same walk at both ends is verified', () => { const r = compareRuns(base(), base(), D); assert.equal(r.ok, true, r.failures.join('; ')); assert.deepEqual(r.failures, []); });
test('compare: a 404 in the packed site fails; so does a request the browser could not make (an aborted one does not)', () => {
  const A = base(); A.log['/app/data/c.json'] = 404; let r = compareRuns(A, base(), D); assert.equal(r.ok, false); assert.match(r.failures[0], /404 \/app\/data\/c\.json/);
  const A2 = base(); A2.failed = [{ url: '/app/data/a.json', failure: 'net::ERR_CONNECTION_RESET' }]; assert.equal(compareRuns(A2, base(), D).ok, false);
  const A3 = base(); A3.failed = [{ url: '/app/data/a.json', failure: 'net::ERR_ABORTED' }]; assert.equal(compareRuns(A3, base(), D).ok, true);
});
test('compare: a URL the source run loaded that the dist does not hold fails, a directory address is answered by its index page, a 404 at the source is not required in the dist', () => {
  const B = base(); B.log['/app/data/never-shipped.json'] = 200; let r = compareRuns(base(), B, D); assert.equal(r.ok, false); assert.deepEqual(r.missingInDist, ['/app/data/never-shipped.json']);
  const B2 = base(); B2.log['/app/roster/'] = 200; assert.deepEqual(compareRuns(base(), B2, new Set([...D, '/app/roster/index.html'])).missingInDist, []); assert.deepEqual(compareRuns(base(), B2, D).missingInDist, ['/app/roster/']);
  const B3 = base(); B3.log['/withheld/entry.md'] = 404; assert.equal(compareRuns(base(), B3, D).ok, true);
});
test('compare: an error only in the packed site fails; one at both ends is a note about the product', () => {
  const A = base(), B = base(); A.errors = [{ kind: 'console', text: 'Failed to load resource: the server responded with a status of 404 (http://127.0.0.1:1234/x.json)' }]; let r = compareRuns(A, B, D); assert.equal(r.ok, false); assert.equal(r.errorsOnlyInDist.length, 1);
  B.errors = [{ kind: 'console', text: 'Failed to load resource: the server responded with a status of 404 (http://127.0.0.1:9999/x.json)' }]; r = compareRuns(A, B, D); assert.equal(r.ok, true); assert.equal(r.errorsInBoth.length, 1); assert.ok(r.notes.some(n => /source run too/.test(n)));
});
test('compare: steps, sound and the added layers must agree between the two runs', () => {
  let A = base(), B = base(); A.steps[1] = { name: 'play at 2x', ok: false, error: 'boom' }; let r = compareRuns(A, B, D); assert.equal(r.ok, false); assert.match(r.failures[0], /play at 2x/);
  B.steps[1] = { name: 'play at 2x', ok: false, error: 'boom' }; r = compareRuns(A, B, D); assert.equal(r.ok, true); assert.ok(r.notes.some(n => /failed in both runs/.test(n)));
  A = base(); B = base(); A.info.sound = false; r = compareRuns(A, B, D); assert.equal(r.ok, false); B.info.sound = false; assert.equal(compareRuns(A, B, D).ok, true);
  A = base(); B = base(); A.ext.modules[0].state = 'failed'; r = compareRuns(A, B, D); assert.equal(r.ok, false); assert.match(r.failures[0], /monuments\.mjs: failed in the packed site, running at the source/);
  A = base(); A.entered = false; assert.equal(compareRuns(A, base(), D).ok, false);
});
test('compare: every page of a static section must load, and a page the source walk reached must be reached in the packed site', () => {
  const A = base(), B = base(); A.crawl.pages = [{ url: '/app/roster/index.html', status: 200 }, { url: '/app/roster/units.html', status: 404 }]; B.crawl.pages = [{ url: '/app/roster/index.html', status: 200 }, { url: '/app/roster/units.html', status: 200 }, { url: '/app/roster/more.html', status: 200 }];
  const r = compareRuns(A, B, D); assert.equal(r.ok, false); assert.ok(r.failures.some(f => /did not load in the packed site \(404\).*units\.html/.test(f))); assert.ok(r.failures.some(f => /visited at the source and not in the packed site.*more\.html/.test(f)));
});

test('snapshot: the copy leaves out the folders no page can load and keeps the rest', () => {
  const src = path.join(tmp, 'snap-src'), put = (r, t) => { const p = path.join(src, r); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, t); };
  put('app/index.html', 'x'); put('app/src/a.mjs', 'x'); put('app/tests/big.png', 'x'); put('rosters/data/huge.json', 'x'); put('rosters/data2/small.json', 'x'); put('terrain/h.bin', 'x'); put('GOVERNANCE/a.json', 'x');
  const dst = snapshotTree(src, path.join(tmp, 'snap-dst')), got = walk(dst).map(f => path.relative(dst, f).split(path.sep).join('/')).sort();
  assert.deepEqual(got, ['GOVERNANCE/a.json', 'app/index.html', 'app/src/a.mjs', 'rosters/data2/small.json']); assert.ok(SNAPSHOT_EXCLUDE.includes('rosters/data') && !SNAPSHOT_EXCLUDE.includes('rosters/data2'), 'the new roster data (rosters/data2) is kept');
});

test('snapshot of the real tree: leaving out the folders of SNAPSHOT_EXCLUDE loses no file the packer ships (same file list as the tree itself), and the trace of the copy has no problem', () => {
  const snap = snapshotTree(BT, path.join(tmp, 'real-snap/bt')), a = trace({ root: snap }), b = trace({ root: BT });
  assert.deepEqual(a.problems, []); assert.deepEqual(a.files, b.files, 'the same files are traced in the copy and in the tree: ' + JSON.stringify({ onlyCopy: a.files.filter(f => !b.files.includes(f)), onlyTree: b.files.filter(f => !a.files.includes(f)) }));
  fs.rmSync(snap, { recursive: true, force: true });
});
// ---- names the owner's machine can unpack
test('portable names: the dist of a pack passes (the made-up site and the real tree); a device name, a trailing dot or space, a character a URL cannot carry, two paths that differ only by letter case and a very long path each fail', () => {
  const p = build('pn'); assert.deepEqual(checkPortableNames(p.out).problems, []); assert.ok(checkPortableNames(p.out).checked > 10);
  const real = pack({ out: path.join(tmp, 'pn-real/dist'), zipDir: path.join(tmp, 'pn-real'), zip: false }); assert.deepEqual(checkPortableNames(real.out).problems, [], 'every name of the real build is portable'); assert.equal(checkPortableNames(real.out).checked, real.files);
  const bad = (rel, re, o) => { const d = fs.mkdtempSync(path.join(tmp, 'pn-')); for (const r of [].concat(rel)) { const f = path.join(d, r); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, 'x'); } const r = checkPortableNames(d, o); assert.equal(r.ok, false, String(rel)); assert.ok(r.problems.some(x => re.test(x)), `${rel}: ${r.problems.join(' | ')}`); };
  bad('app/data/CON.json', /device name/); bad('app/data/aux', /device name/); bad('app/data/nul.tar.gz', /device name/); bad('app/data/COM3.txt', /device name/); bad('app/data/trail.', /ends in a dot or a space/); bad('app/data/gap ', /ends in a dot or a space/);
  for (const c of ['what?.json', 'a#b.json', '50%.json', 'q"x.json', 'a<b.json', 'p|q.json', 'a:b.json', 'st*r.json']) bad('app/data/' + c, /cannot carry/);
  bad(['app/data/Case.json', 'app/data/case.json'], /differ only by letter case/); bad('app/' + 'x'.repeat(160) + '.json', /longer than 150/); bad('app/data/ab.json', /longer than 8/, { maxPath: 8 });
  const ok = fs.mkdtempSync(path.join(tmp, 'pn-')); for (const r of ['app/data/figures3d/flag-mean-colours.json', 'rosters/data2/union/ma/1st-massachusetts-infantry.flags.json.gz', 'app/src/ext/vegetation/index.mjs', 'a.b-c_d/e+f.json']) { const f = path.join(ok, r); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, 'x'); } assert.deepEqual(checkPortableNames(ok).problems, [], 'plain names, dots inside a name, a plus sign and the long roster names pass');
});

// ---- the pictures of a walk (mock page: no browser)
const mockPage = (o = {}) => { const bound = {}; return { bound, async exposeFunction(name, fn) { if (o.noExpose) throw new Error('bindings are not available'); bound[name] = fn; }, async screenshot({ path: p }) { if (o.fail) throw new Error('boom'); if (o.slow) await new Promise(r => setTimeout(r, 400)); fs.writeFileSync(p, Buffer.from('89504e470d0a1a0a', 'hex')); } }; };
test('pictures: one numbered PNG per request (from the page and from outside), a failing or slow screenshot is listed and never throws, no folder means no pictures', async () => {
  const said = [], sink = { print: s => said.push(s) }, dir = path.join(tmp, 'shots'), sh = makeShooter(dir, 'dist', sink), page = mockPage();
  assert.equal(await sh.install(page), true); assert.equal(typeof page.bound.__verifyShot, 'function', 'the page calls window.__verifyShot(name)');
  await page.bound.__verifyShot('3 July 13:30 overview'); await sh.take(page, 'landing page'); await page.bound.__verifyShot('Fly to a unit, the soldiers close up!');
  assert.deepEqual(fs.readdirSync(dir).sort(), ['dist-01-3-july-13-30-overview.png', 'dist-02-landing-page.png', 'dist-03-fly-to-a-unit-the-soldiers-close-up.png']);
  assert.equal(sh.list.length, 3); assert.ok(sh.list.every(x => x.file && x.bytes === 8)); assert.ok(said.some(s => /picture dist-01-/.test(s)));
  const bad = makeShooter(path.join(tmp, 'shots2'), 'source', sink, { limitMs: 60 }); assert.equal(await bad.take(mockPage({ fail: true }), 'x'), null); assert.equal(await bad.take(mockPage({ slow: true }), 'y'), null);
  assert.equal(bad.list.length, 2); assert.ok(bad.list.every(x => x.file === null && x.error)); assert.match(bad.list[0].error, /boom/); assert.match(bad.list[1].error, /no picture within/);
  const none = makeShooter(null, 'dist', sink); assert.equal(await none.install(mockPage()), false); assert.equal(await none.take(mockPage(), 'z'), null); assert.deepEqual(none.list, []);
  const off = makeShooter(path.join(tmp, 'shots3'), 'dist', sink); assert.equal(await off.install(mockPage({ noExpose: true })), false); assert.ok(said.some(s => /pictures of the walk are off/.test(s)));
});
test('the walk keeps its pictures and its sound: a picture at each step that shows something, and the sound started with the button of Settings before the call of the audio host', () => {
  const src = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '../../tools/bt/verify_staging.mjs'), 'utf8');
  assert.deepEqual([...src.matchAll(/await shot\('([^']+)'\)/g)].map(m => m[1]), ['3 July 13:30 overview', 'fly to a unit, the soldiers close up', '3 July 04:30 dawn', '3 July 19:30 dusk', '3 July 23:00 night', '4 July 15:00 rain', 'a unit selected', 'every added layer on']);
  const i = src.indexOf("step('sound starts'"), j = src.indexOf("step('3 July 13:30'"); const body = src.slice(i, j); assert.ok(i > 0 && j > i);
  assert.ok(body.indexOf('#sd-start') > 0 && body.indexOf('#sd-start') < body.indexOf('th.audio.start()'), 'the button first, then the call that joins the start'); assert.match(body, /data-panel="settings"/);
});

// ---- the walk of a static section, in a real browser (skipped when no browser starts)
// ---- the "Current build" block of NETLIFY-STAGING.md: written from files, every number checked against the pack, flagged builds say so, the markers are the only part of the document that changes
const flaggedBuild = name => { const root = makeFixture(path.join(tmp, name + '-src')); fs.writeFileSync(path.join(root, 'app/data/doc-relative.json'), '{"a":1,"note":"built by Claude"}\n'); return { root, ...pack({ root, cfg: FIXTURE_CFG, out: path.join(tmp, name, 'dist'), zipDir: path.join(tmp, name) }) }; };
const fakeRun = () => { const r = base(); r.requests = 12; r.seconds = 61; r.info = { sound: true, soundVia: 'the Start sound button in Settings' }; r.shots = [{ name: 'a', file: 'a.png' }, { name: 'b', file: null, error: 'x' }]; r.steps = [{ name: 'a', ok: true }, { name: 'Back', ok: true }]; return r; };
const fakeReport = (version, dist, over = {}) => ({ when: '2026-11-14T00:08:53.631Z', minutes: 36.47, frames: 20, viewport: { width: 640, height: 360 }, official: true, dist, static: { manifest: { version } }, distRun: fakeRun(), sourceRun: fakeRun(), compare: { missingInDist: [], errorsOnlyInDist: [], errorsInBoth: [] }, walkOk: true, ok: true, auditHits: 0, distFiles: 5, shippedNeverRequested: ['/app/src/x.mjs'], failures: [], ...over });
test('the Current build block: a clean pack names its plain zip, size and SHA-256 as they are on disk, and says no real run has happened', () => {
  const p = build('blk-a'), b = renderStagingBlock({ dist: p.out, zip: p.zip, now: new Date('2026-11-14T01:02:03Z') }), size = fs.statSync(p.zip).size.toLocaleString('en-US');
  assert.match(b, /^Written 2026-11-14 01:02 UTC\./); assert.ok(b.includes(`**Newest pack: build \`${p.version}\`**`)); assert.ok(b.includes('| Zip | `deliver/' + path.basename(p.zip) + '` |'), 'a clean zip is named without a warning'); assert.ok(!/flagged|do not upload/.test(b));
  assert.ok(b.includes(`| Size | ${size} bytes`)); assert.ok(b.includes('`' + p.zipSha256 + '`')); assert.ok(b.includes(`certutil -hashfile ${path.basename(p.zip)} SHA256`)); assert.match(b, /\| Copy audit \| \*\*0 hits\*\*/); assert.match(b, /\*\*none has run for this build\*\*/); assert.match(b, /\*\*No real-browser verification has run\.\*\*/);
  assert.match(b, /manifest ok \(\d+ files\); zip against dist ok/); assert.ok(b.includes('`unzip -t`: ok'));
  assert.throws(() => renderStagingBlock({ dist: p.out, zip: path.join(path.dirname(p.zip), 'gettysburg-BT-staging-deadbeef.zip') }), /ENOENT|does not carry the build/, 'a zip of another build is refused');
});
test('the Current build block: a build with audit hits is flagged "do not upload" and the hit lines and their requests are listed', () => {
  const p = flaggedBuild('blk-b'); assert.ok(p.audit.length >= 1 && /AUDIT-HITS-\d+/.test(p.zip)); const rd = path.join(tmp, 'blk-b-req'); fs.mkdirSync(rd, { recursive: true });
  fs.writeFileSync(path.join(rd, 'owner-note.md'), '# copy audit: app/data/doc-relative.json line 1 says how it was made\n'); fs.writeFileSync(path.join(rd, 'unrelated.md'), '# copy audit of another file: app/data/other.json\n'); fs.writeFileSync(path.join(rd, 'no-audit-words.md'), 'app/data/doc-relative.json is large\n');
  const b = renderStagingBlock({ dist: p.out, zip: p.zip, requestsDir: rd }); assert.match(b, /\(\*\*flagged: the copy audit found hits, so this is not an acceptable build; do not upload it\*\*\)/); assert.ok(b.includes('`app/data/doc-relative.json:')); assert.match(b, /\*\*\d+ hits?\*\* in 1 file/);
  assert.ok(b.includes('`owner-note.md`') && !b.includes('unrelated.md') && !b.includes('no-audit-words.md'), 'only a note that names the file and speaks of the audit is listed');
  assert.deepEqual(findRequestNotes('app/data/doc-relative.json', rd), ['owner-note.md']); assert.deepEqual(findRequestNotes('app/data/none.json', rd), []); assert.deepEqual(findRequestNotes('x', path.join(tmp, 'no-such-folder')), []);
});
test('request notes of the hit files: the note that names most of them comes first (one note may carry the whole fix), then the newest; a note that does not speak of the audit is never listed', () => {
  const rd = path.join(tmp, 'rank-req'); fs.mkdirSync(rd, { recursive: true });
  fs.writeFileSync(path.join(rd, 'all-three.md'), '# copy audit: app/a.json, app/b.mjs and app/c.json in one script\n'); fs.writeFileSync(path.join(rd, 'one-newer.md'), '# copy audit of app/a.json only\n'); fs.writeFileSync(path.join(rd, 'no-audit.md'), 'app/a.json app/b.mjs app/c.json are large\n');
  fs.utimesSync(path.join(rd, 'all-three.md'), new Date('2026-11-14T00:00:00Z'), new Date('2026-11-14T00:00:00Z')); fs.utimesSync(path.join(rd, 'one-newer.md'), new Date('2026-11-15T00:00:00Z'), new Date('2026-11-15T00:00:00Z'));
  assert.deepEqual(findRequestNotes(['app/a.json', 'app/b.mjs', 'app/c.json'], rd), ['all-three.md', 'one-newer.md']); assert.deepEqual(findRequestNotes(['app/a.json'], rd), ['one-newer.md', 'all-three.md'], 'with one hit file both name one: the newest first'); assert.deepEqual(findRequestNotes(['app/a.json', 'app/b.mjs', 'app/c.json'], rd, 1), ['all-three.md']);
});
test('the Current build block: the numbers of a real run come from its report; a report of another build is called that, with the files that differ', () => {
  const p = build('blk-c'), same = renderStagingBlock({ dist: p.out, zip: p.zip, report: { ...fakeReport(p.version, p.out), reportFile: path.join(tmp, 'rep.json') } });
  assert.match(same, /\| Real-browser run \| this very build was walked \(below\) \|/); assert.match(same, /\*\*Newest real-browser verification: build `/); assert.ok(same.includes('| Requests | 12 (3 different URLs) | 12 (3 different URLs) |')); assert.ok(same.includes('| Not answered 2xx (404s) | 0 | 0 |')); assert.ok(same.includes('| Steps passed | 2 of 2 | 2 of 2 |'));
  assert.ok(same.includes('true, started: true (the Start sound button in Settings)')); assert.ok(same.includes('| Added layers | monuments.mjs running | monuments.mjs running |')); assert.ok(same.includes('| Pictures | 1 | 1 |'), 'a picture that could not be taken is not counted');
  assert.match(same, /\*\*Walk and comparison: passed\*\*/); assert.match(same, /36\.47 minutes/); assert.ok(!/is not the verified build/.test(same), 'the same build: nothing differs');
  // a report with an official=false run and a failing walk says so
  const bad = fakeReport(p.version, p.out, { official: false, query: 'history=stub', walkOk: false, failures: ['1 request(s) to the packed site did not answer 2xx: 404 /app/x.json', 'copy audit: 2 hit(s)'] }); bad.distRun.log['/app/x.json'] = 404; bad.distRun.steps.push({ name: 'play at 2x', ok: false, error: 'boom' }); bad.distRun.failed = [{ url: '/app/src/ext/index.mjs', failure: 'net::ERR_ABORTED' }];
  const t = renderStagingBlock({ dist: p.out, zip: p.zip, report: bad }); assert.match(t, /NOT the official run: the address carried \?history=stub/); assert.match(t, /\*\*Walk and comparison: FAILED\*\*: 1 request\(s\) to the packed site did not answer 2xx: 404 \/app\/x\.json\./); assert.ok(!/copy audit: 2 hit/.test(t), 'the audit line is the audit row, not a walk failure');
  assert.ok(t.includes('| Not answered 2xx (404s) | 1 | 0 |')); assert.match(t, /Steps that failed in a walk: play at 2x \(packed\): boom\./); assert.match(t, /requestfailed.*net::ERR_ABORTED \/app\/src\/ext\/index\.mjs.*The two walks differ: look at it\./);
  // another build was walked: the block says which files differ (a build that differs by one data file)
  const q = flaggedBuild('blk-d'), old = fakeReport(q.version, q.out); assert.notEqual(q.version, p.version);
  const diff = renderStagingBlock({ dist: p.out, zip: p.zip, report: old });
  assert.ok(diff.includes('| Real-browser run | **not this build**: the last one that ran walked build `' + q.version + '`'));
  assert.match(diff, /\*\*The newest pack is not the verified build\.\*\* Against build `\w+` it differs in 1 files? .*1 changed \(app\/data\/doc-relative\.json\)/);
  const gone = renderStagingBlock({ dist: p.out, zip: p.zip, report: fakeReport(q.version, path.join(tmp, 'no-such-dist')) }); assert.match(gone, /is not on disk any more/);
});
test('the Current build block: the load census has a row of its own, from the trace report of the pack', () => {
  const p = build('blk-census'), b = renderStagingBlock({ dist: p.out, zip: p.zip }), row = b.split('\n').find(l => l.startsWith('| Load census |'));
  assert.ok(row, 'a pack by this packer carries the census'); assert.match(row, /the syntax trees of \d+ modules and \d+ pages? were read, independently of the patterns of the trace/); assert.match(row, /\d+ loads? \(.*resolved.*\); 0 findings; files in the build only because the census found a load of them: none\./);
  // a report that says the census could not run is shown as NOT RUN, and a finding is named
  const rep = path.join(path.dirname(p.out), 'trace-report.json'), j = JSON.parse(fs.readFileSync(rep, 'utf8'));
  fs.writeFileSync(rep, JSON.stringify({ ...j, loadCensus: { available: false, reason: 'the load census could not run: acorn is not installed (x); run npm ci' } })); assert.match(renderStagingBlock({ dist: p.out, zip: p.zip }), /\| Load census \| \*\*NOT RUN\*\*: the load census could not run: acorn is not installed/);
  fs.writeFileSync(rep, JSON.stringify({ ...j, loadCensus: { ...j.loadCensus, findings: [{ status: 'dangling', file: 'app/src/a.mjs', line: 3 }] }, shippedByCensus: [{ path: 'app/data/z.json', why: 'x' }] })); const r2 = renderStagingBlock({ dist: p.out, zip: p.zip }); assert.match(r2, /\*\*1 finding\*\*: dangling `app\/src\/a\.mjs:3`/); assert.match(r2, /only because the census found a load of them: `app\/data\/z\.json`/);
  fs.writeFileSync(rep, JSON.stringify((({ loadCensus, shippedByCensus, ...rest }) => rest)(j))); assert.ok(!renderStagingBlock({ dist: p.out, zip: p.zip }).includes('| Load census |'), 'an older report without a census has no row');
});
test('the census verdict of the verification: a load the build does not answer fails; a form it cannot evaluate and a file only the census found are notes; no result and no acorn are said, not hidden', () => {
  const f = (status, extra = {}) => ({ status, file: 'app/src/a.mjs', line: 7, how: 'fetch()', address: "URLS.data + 'x.json'", target: 'app/data/x.json', ...extra }), census = findings => ({ available: true, scanned: 190, loads: 80, counts: { resolved: 79, [findings[0] ? findings[0].status : 'resolved']: 1 }, findings, parseErrors: [], entries: findings });
  assert.deepEqual(censusVerdict(census([])).failures, []); assert.deepEqual(censusVerdict(census([])).notes, []);
  for (const st of ['missing', 'dangling', 'excluded', 'outside']) { const v = censusVerdict(census([f(st)])); assert.equal(v.failures.length, 1, st); assert.match(v.failures[0], new RegExp(`^LOAD CENSUS: 1 load\\(s\\) of the shipped code that the build does not answer: ${st} app/src/a\\.mjs:7`)); }
  const u = censusVerdict(census([f('unreviewed', { target: undefined })])); assert.deepEqual(u.failures, []); assert.match(u.notes[0], /1 load\(s\) of a form it cannot evaluate, to be looked at: unreviewed app\/src\/a\.mjs:7/);
  const by = censusVerdict(census([]), [{ path: 'app/data/q.json', why: 'x' }]); assert.deepEqual(by.failures, []); assert.match(by.notes[0], /1 file\(s\) are in the build only because the census found a load of them .*: app\/data\/q\.json/); assert.deepEqual(by.summary.shippedByCensus, ['app/data/q.json']);
  const pe = censusVerdict({ ...census([]), parseErrors: ['app/src/b.mjs: Unexpected token'] }); assert.match(pe.failures[0], /a module does not parse: app\/src\/b\.mjs/);
  assert.match(censusVerdict(null).notes[0], /no result/); const off = censusVerdict({ available: false, reason: 'acorn is not installed' }); assert.deepEqual(off.failures, []); assert.match(off.notes[0], /acorn is not installed/); assert.equal(off.summary.available, false);
});
test('the Current build block: the words that are only counted have a row of their own, and the words of the working process are said to be hits', () => {
  const root = makeFixture(path.join(tmp, 'blk-words-src')); fs.writeFileSync(path.join(root, 'app/data/doc-relative.json'), '{"a":1,"note":"no source was opened by this workstream; ws10: riders; a render pass: this pass draws; a horde of stragglers"}\n');
  const p = { root, ...pack({ root, cfg: FIXTURE_CFG, out: path.join(tmp, 'blk-words/dist'), zipDir: path.join(tmp, 'blk-words') }) }; assert.equal(p.audit.length, 1); assert.equal(p.audit[0].kind, 'process');
  const row = renderStagingBlock({ dist: p.out, zip: p.zip }).split('\n').find(l => l.startsWith('| Copy audit, what is only counted |')); assert.ok(row, 'the row exists');
  assert.match(row, /ws label 1/); assert.match(row, /this pass 1/); assert.match(row, /horde 1/); assert.match(row, /1 of the 1 hit above is of that kind/); assert.match(row, /they fail nothing/); assert.doesNotMatch(row, /workstream 1|shard 1/, 'a failing word is not counted a second time');
  const clean = build('blk-words-clean'), r2 = renderStagingBlock({ dist: clean.out, zip: clean.zip }).split('\n').find(l => l.startsWith('| Copy audit, what is only counted |')); assert.ok(r2 && !/are of that kind|is of that kind/.test(r2), 'a build with no hit makes no claim about hits');
});
test('look ahead: the copy audit of today over the roster data and the data files that no page loads, run in place; the document row is written from it and a build without it has no such row', () => {
  const root = makeFixture(path.join(tmp, 'la-src')), put = (rel, body) => { const f = path.join(root, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, body); };
  put('rosters/data2/INDEX.json', '{"about": "Built from the unit files under data2/ by pipeline2/build_index.py."}\n');                                    // a hit (says how it was made)
  put('rosters/data2/units.json', '{"generated": "2026-11-04", "units": []}\n');                                                                       // the publication filter's member: not counted
  put('rosters/data2/union/nh/5th.jsonl.gz', zlib.gzipSync('{"f":"roster2/2","u":"u-nh-5th"}\n[218,"Mansfield, Claude.","","Co. I",12]\n'));           // a printed given name: data
  put('rosters/data2/confederate/nc/2nd.jsonl.gz', zlib.gzipSync('{"f":"roster2/2","u":"u-nc-2"}\n[40,"Walker, Jesse","","e. June 18th, \'61. AI.",22]\n')); // two capital letters standing alone in the remarks: a hit (in the name field they are OCR data, DEC-REGRESS-1)
  put('app/data/never-loaded.json', '{"note":"read by shard terrain-1"}\n');                                                                           // no page loads it: a hit that does not count for this build
  put('app/data/also-never-loaded.json', '{"plain":"history"}\n');
  const p = { root, ...pack({ root, cfg: FIXTURE_CFG, out: path.join(tmp, 'la/dist'), zipDir: path.join(tmp, 'la') }) }; assert.ok(!fs.existsSync(path.join(p.out, 'rosters/data2/INDEX.json')), 'the roster data is not in this build'); assert.equal(p.audit.length, 0);
  const a = lookAhead({ btDir: root, dist: p.out });
  assert.equal(a.roster.files, 4, 'the fixture ships x.jsonl through its section: a shipped file is not counted'); assert.equal(a.roster.gzip, 2); assert.deepEqual(a.roster.hits.map(h => h.file).sort(), ['rosters/data2/INDEX.json', 'rosters/data2/confederate/nc/2nd.jsonl.gz']);
  assert.equal(a.roster.hits.find(h => /2nd/.test(h.file)).line, 2); assert.equal(a.roster.hits.find(h => /2nd/.test(h.file)).match, 'AI');
  assert.deepEqual(a.unshipped.hits.map(h => [h.file, h.kind]), [['app/data/never-loaded.json', 'process']]); assert.ok(a.unshipped.files >= 2 && a.unshipped.dir === 'app/data');
  assert.deepEqual(rosterHits([{ file: 'rosters/data2/units.json', text: ' "generated": "2026-11-04"' }, { file: 'rosters/data2/units.json', text: ' "about": "built by tools/x.mjs"' }, { file: 'rosters/data2/sources/a.json', text: '"generated"' }]).map(h => h.text), [' "about": "built by tools/x.mjs"']);
  const rd = path.join(tmp, 'la-req'); fs.mkdirSync(rd, { recursive: true }); fs.writeFileSync(path.join(rd, 'to-rosters.md'), '# copy audit: rosters/data2/confederate/nc/2nd.jsonl.gz line 2 has two capital letters\n');
  const b = renderStagingBlock({ dist: p.out, zip: p.zip, lookAhead: a, requestsDir: rd }), row = b.split('\n').find(l => l.startsWith('| Copy audit, look ahead'));
  assert.ok(row, 'the row exists'); assert.match(row, /Roster data \(`rosters\/data2`, 4 files, 2 of them gzip\): \*\*2 hits\*\* in 2 files: `rosters\/data2\/INDEX\.json:1`/); assert.ok(row.includes('`rosters/data2/confederate/nc/2nd.jsonl.gz:2`'));
  assert.ok(row.includes('requests: `to-rosters.md`') && row.includes('no request note names these files yet'), 'the note that names the file is listed; the file with none says so');
  assert.match(row, /Data files that no page loads \(`app\/data`, \d+ files\): \*\*1 hit\*\* in 1 file: `app\/data\/never-loaded\.json:1`/); assert.match(row, /run at \d{4}-\d\d-\d\d \d\d:\d\d UTC/); assert.match(row, /do not ship|does not ship/);
  assert.ok(!renderStagingBlock({ dist: p.out, zip: p.zip }).includes('look ahead'), 'without a look ahead there is no row (the tests and the callers that give none)');
  // a clean tree says 0 hits for what it has, and a tree without a roster folder has no roster sentence
  const clean = makeFixture(path.join(tmp, 'la2-src')); fs.writeFileSync(path.join(clean, 'app/data/never-loaded.json'), '{"plain":"history"}\n'); const q = { root: clean, ...pack({ root: clean, cfg: FIXTURE_CFG, out: path.join(tmp, 'la2/dist'), zipDir: path.join(tmp, 'la2') }) }, a2 = lookAhead({ btDir: clean, dist: q.out });
  assert.equal(a2.roster, null); assert.ok(a2.unshipped && a2.unshipped.hits.length === 0); const r2 = renderStagingBlock({ dist: q.out, zip: q.zip, lookAhead: a2 }).split('\n').find(l => l.startsWith('| Copy audit, look ahead'));
  assert.ok(r2 && !/Roster data/.test(r2) && /\*\*0 hits\*\*/.test(r2), r2);
  assert.deepEqual(lookAhead({ btDir: path.join(tmp, 'no-such-tree') }), { at: lookAhead({ btDir: path.join(tmp, 'no-such-tree') }).at, roster: null, unshipped: null }, 'a tree without the folders gives nothing and does not throw');
});
test('NETLIFY-STAGING.md: outside the generated block the document states no result of the audit of one day (a count of hits, of files, "as they are today"); those live in the block, written from a run', () => {
  const doc = fs.readFileSync(STAGING_DOC, 'utf8'), i = doc.indexOf(BLOCK_START), j = doc.indexOf(BLOCK_END); assert.ok(i > 0 && j > i, 'the markers are in the document');
  const outside = doc.slice(0, i) + doc.slice(j + BLOCK_END.length);
  for (const [re, what] of [[/\b\d+ gzip files?\b/i, 'a count of roster files'], [/\b(?:have|has|hold|holds|with) \d+ (?:hits?|lines?)\b/i, 'a count of hits'], [/\bas they are today\b/i, '"as they are today"'], [/\b(?:a )?look ahead on \d{4}-\d\d-\d\d\b/i, 'a dated look ahead'], [/\b\d+ files? of `?app\/data`? that this build does not ship\b/i, 'a count of unshipped data files'], [/\bthe \d+ gzip\b/i, 'a count of gzip files']])
    assert.doesNotMatch(outside, re, `a result of one day outside the block (${what}): it goes stale; the block is written from a run`);
  assert.match(outside, /Copy audit, look ahead/, 'the document says where the look ahead is');
});
test('the Current build block: only the text between the two markers of the document changes, and a document without them is refused', () => {
  const p = build('blk-e'), doc = path.join(tmp, 'blk-e-doc.md'), before = `# Title\n\nintro line\n\n${BLOCK_START}\nold block\n${BLOCK_END}\n\n## Build\nthe rest of the document\n`; fs.writeFileSync(doc, before);
  const b = renderStagingBlock({ dist: p.out, zip: p.zip, now: new Date('2026-11-14T00:00:00Z') }); assert.equal(writeStagingBlock(b, doc), doc); const after = fs.readFileSync(doc, 'utf8');
  assert.ok(after.startsWith('# Title\n\nintro line\n\n' + BLOCK_START + '\n' + b + '\n' + BLOCK_END + '\n\n## Build\nthe rest of the document\n')); assert.ok(!after.includes('old block')); assert.ok(!fs.existsSync(doc + '.new'), 'no half-written copy is left');
  writeStagingBlock(b, doc); assert.equal(fs.readFileSync(doc, 'utf8'), after, 'writing twice gives the same document');
  fs.writeFileSync(doc, '# no markers here\n'); assert.throws(() => writeStagingBlock(b, doc), /markers/); assert.equal(fs.readFileSync(doc, 'utf8'), '# no markers here\n', 'a refused write leaves the document as it was');
  // the real document keeps its markers (the tool is the way the block is updated)
  const real = fs.readFileSync(path.join(BT, 'app/docs/NETLIFY-STAGING.md'), 'utf8'); assert.ok(real.includes(BLOCK_START) && real.includes(BLOCK_END) && real.indexOf(BLOCK_START) < real.indexOf(BLOCK_END));
});
test('section walk: every page is visited, links inside the section are followed, a dead link is reported, other sites are left alone', async t => {
  if (process.env.BT_PACK_NO_BROWSER) return t.skip('BT_PACK_NO_BROWSER is set: no browser is started (run it through tools/horde/bench.sh to include this test)');
  let br; try { const { chromium } = await import('../../node_modules/playwright-core/index.mjs'); try { br = await chromium.launch({ channel: 'chrome', headless: true }); } catch { br = await chromium.launch({ headless: true }); } } catch (e) { return t.skip('no browser starts here: ' + e.message.split('\n')[0]); }
  const root = makeFixture(path.join(tmp, 'walk-src')); fs.writeFileSync(path.join(root, 'app/roster/units.html'), '<!doctype html><html><head><meta charset="utf-8"><title>U</title></head><body><a href="index.html">Back</a> <a href="gone.html">dead</a> <a href="https://example.invalid/x.html">other site</a> <a href="../index.html">the shell</a> <button type="button" id="b">press</button></body></html>');
  const s = await serveDir(root); try {
    const ctx = await br.newContext(), sink = { errors: [], failed: [], origin: `http://127.0.0.1:${s.port}`, print: () => { } };
    const c = await crawlSections(ctx, sink.origin, [{ path: 'app/roster', pages: ['app/roster/index.html'] }], sink, { max: 10 }), by = Object.fromEntries(c.pages.map(p => [p.url, p.status]));
    assert.equal(by['/app/roster/index.html'], 200); assert.equal(by['/app/roster/units.html'], 200, 'found by following the link of the first page'); assert.equal(by['/app/roster/gone.html'], 404, 'the dead link is visited and reported'); assert.ok(!('/app/index.html' in by), 'a link out of the section is not followed');
    assert.ok(c.interactions.some(x => /units\.html: pressed control 1/.test(x)), 'the control was pressed'); const log = logOf(s.events); assert.equal(log['/app/roster/roster.js'], 200); assert.equal(log['/app/roster/gone.html'], 404);
  } finally { await s.close(); await br.close(); }
});

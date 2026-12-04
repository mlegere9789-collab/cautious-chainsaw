// T0-SB suite (train R1h, group SHELL@R1h): the Extra Features / Ask the Historian pills on the desktop layout never overlap the day badge,
// whatever height the badge has. MFIX-11 on R1g (docs/accept/R1G-TRIAGE-2026-12-04.md): the badge (z 88, top 56, left 16) grows from 44 to 59 px
// whenever the app's own "NN fps" warning line shows (`c && M < 55`), and the pills, pinned at top 108 by the POLISH layout rule, then overlap it by 7 px.
//
//   node tests/t0/shellbadge.spec.mjs --dist release/R1h/dist                 must be green
//   node tests/t0/shellbadge.spec.mjs --dist release/R1g/dist --expect-red    red-first proof: exits 0 when SB-01 and SB-03 FAIL on the tree without the fix
//
// The warning line is the app's own element (a <div> added under the badge's text column); the test adds the same kind of element, so the shell sees
// exactly what it sees when the frame rate falls (a deterministic stand-in for a slow machine). No product code is touched by the test.
// Env: T0_CHROME (browser), T0_TILE_CAP, T0_AGENT, T0_PORT_BASE. Heavy browser job: run it through tools/horde/bench.sh.
process.env.T0_AGENT ||= 'shellbadge';
process.env.T0_PORT_BASE ||= '9380';
process.env.T0_TILE_CAP ||= '3000';
const L = await import('./lib.mjs');
const fs = await import('node:fs');
const path = await import('node:path');
const { REPO, TMP, PORT_BASE, openSession, createStaticServer, createSuite, sleep, emulateViewport, waitForApp } = L;

const argv = process.argv.slice(2);
const opt = (name, dflt) => { const i = argv.indexOf(`--${name}`); return i >= 0 ? (argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[i + 1] : true) : dflt; };
const DIST = path.resolve(REPO, opt('dist', 'release/R1h/dist'));
const FILTER = opt('filter', null);
const EXPECT_RED = !!opt('expect-red', false);
const OUT = path.resolve(REPO, opt('out', path.join(TMP, 'shellbadge.json')));
if (!fs.existsSync(DIST)) { console.error(`dist not found: ${DIST}`); process.exit(2); }

const VIEWPORTS = [{ id: '1440x900', width: 1440, height: 900, dpr: 1, mobile: false }, { id: '1280x720', width: 1280, height: 720, dpr: 1, mobile: false }];
const srv = await createStaticServer({ root: DIST, port: PORT_BASE });
const S = await openSession({ profile: 'shellbadge', cdpPort: PORT_BASE + 1, tiles: 'inject' });
const cleanup = async () => { await S.close().catch(() => {}); await srv.close().catch(() => {}); };
process.on('SIGINT', () => { cleanup().finally(() => process.exit(130)); });
const fail = (lines, t) => { if (t) t.note('problems', lines); if (lines.length) { console.log(`      --- ${lines.length} problem(s):\n      ${lines.join('\n      ')}`); throw new Error(`${lines.length} problem(s), listed above`); } };

async function open(vp) {
  const page = await S.newPage();
  await emulateViewport(page, vp);
  await page.goto(`${srv.url}/?t=10`, { waitUntil: 'load' });
  await waitForApp(page, 45000);
  await sleep(3000);
  return page;
}
// the day badge: a fixed or absolute layer (z >= 80) in the top-left band of the map, narrower than the toolbar, whose text names the speed
const BOXES = () => {
  const root = document.getElementById('root'), ef = document.getElementById('extra-features');
  let badge = null;
  for (const e of root.querySelectorAll('div')) {
    const cs = getComputedStyle(e); if (!(cs.position === 'absolute' || cs.position === 'fixed') || !(parseInt(cs.zIndex, 10) >= 80)) continue;
    const r = e.getBoundingClientRect(); if (r.width < 90 || r.width > 400 || r.left > 40 || r.top > 80 || r.top < 40) continue;
    if (/\((base speed|slow|fast)\)/.test(e.textContent || '')) { badge = e; break; }
  }
  const p = ef.getBoundingClientRect(), b = badge && badge.getBoundingClientRect();
  const hit = b && !(p.right <= b.left || p.left >= b.right || p.bottom <= b.top || p.top >= b.bottom);
  return { pills: [p.left, p.top, p.width, p.height].map(Math.round), badge: b ? [b.left, b.top, b.width, b.height].map(Math.round) : null, overlap: !!hit, pillsVisible: getComputedStyle(ef).visibility !== 'hidden' };
};
const addLine = (page, tall) => page.evaluate(([tallLine]) => {
  const root = document.getElementById('root');
  for (const e of root.querySelectorAll('div')) {
    const cs = getComputedStyle(e); if (!(cs.position === 'absolute' || cs.position === 'fixed') || !(parseInt(cs.zIndex, 10) >= 80)) continue;
    const r = e.getBoundingClientRect(); if (r.width < 90 || r.width > 400 || r.left > 40 || r.top > 80 || r.top < 40) continue;
    if (!/\((base speed|slow|fast)\)/.test(e.textContent || '')) continue;
    const col = e.children[1]; const d = document.createElement('div'); d.id = 'zz-sb-line';
    d.style.cssText = `font-size:10px;font-family:monospace;color:#ff8844;${tallLine ? 'height:60px' : ''}`; d.textContent = '30 fps'; col.appendChild(d); return true;
  }
  return false;
}, [!!tall]);
const dropLine = (page) => page.evaluate(() => { const d = document.getElementById('zz-sb-line'); if (d) d.remove(); });

const suite = createSuite('shellbadge');

suite.test('T0-SB-01', 'the "NN fps" warning line makes the day badge taller (44 -> 59 px) and the pills still do not overlap it once the shell has re-checked (<= 2.5 s)', async (t) => {
  const lines = [], seen = {};
  for (const vp of VIEWPORTS) {
    const page = await open(vp);
    const before = await page.evaluate(BOXES); seen[`${vp.id} before`] = before;
    if (!before.badge) { lines.push(`${vp.id}: the day badge was not found`); continue; }
    if (before.overlap) lines.push(`${vp.id}: pills ${before.pills} overlap the badge ${before.badge} before any warning line`);
    if (!(await addLine(page, false))) { lines.push(`${vp.id}: could not add the warning line`); continue; }
    await sleep(2500);
    const after = await page.evaluate(BOXES); seen[`${vp.id} after`] = after;
    if (after.badge[3] <= before.badge[3]) lines.push(`${vp.id}: the badge did not grow (${before.badge[3]} -> ${after.badge[3]} px): the premise of the test is not met`);
    if (after.overlap) lines.push(`${vp.id}: with the warning line the pills ${after.pills} overlap the badge ${after.badge}`);
    if (!after.pillsVisible) lines.push(`${vp.id}: the pills are hidden while the warning line shows`);
    await page.close().catch(() => {});
  }
  t.note('seen', seen);
  fail(lines, t);
});

suite.test('T0-SB-02', 'when the warning line goes away the pills return to their home place (no hopping, no lasting displacement)', async (t) => {
  const lines = [], seen = {};
  for (const vp of VIEWPORTS) {
    const page = await open(vp);
    const home = await page.evaluate(BOXES); seen[`${vp.id} home`] = home;
    await addLine(page, false); await sleep(2500);
    await dropLine(page); await sleep(2500);
    const back = await page.evaluate(BOXES); seen[`${vp.id} back`] = back;
    if (back.pills.join() !== home.pills.join()) lines.push(`${vp.id}: pills are at ${back.pills}, were at ${home.pills} before the warning line`);
    if (back.overlap) lines.push(`${vp.id}: overlap after the line went away`);
    await page.close().catch(() => {});
  }
  t.note('seen', seen);
  fail(lines, t);
});

suite.test('T0-SB-03', 'whatever the height of the badge (a 60 px line added), the pills clear it', async (t) => {
  const lines = [], seen = {};
  for (const vp of VIEWPORTS) {
    const page = await open(vp);
    await addLine(page, true); await sleep(2500);
    const o = await page.evaluate(BOXES); seen[vp.id] = o;
    if (!o.badge || o.badge[3] < 100) lines.push(`${vp.id}: the badge did not grow enough (${o.badge})`);
    else if (o.overlap) lines.push(`${vp.id}: pills ${o.pills} overlap the badge ${o.badge}`);
    if (o.pills[1] + o.pills[3] > VIEWPORTS.find((v) => v.id === vp.id).height) lines.push(`${vp.id}: pills ${o.pills} leave the viewport`);
    await page.close().catch(() => {});
  }
  t.note('seen', seen);
  fail(lines, t);
});

suite.test('T0-SB-04', 'the Help modal still hides the pills and they come back afterwards (the fix does not undo MFIX-11)', async (t) => {
  const lines = [];
  const vp = VIEWPORTS[0];
  const page = await open(vp);
  await addLine(page, false); await sleep(2000);
  await page.keyboard.press('?'); await sleep(1500);
  let o = await page.evaluate(BOXES);
  if (o.pillsVisible) lines.push('pills visible over the Help modal');
  await page.evaluate(() => { const b = document.querySelector('.gtbg-modal-overlay button[aria-label^="Close"]'); b && b.click(); }); await sleep(1500);
  o = await page.evaluate(BOXES);
  if (!o.pillsVisible) lines.push('pills did not come back after Help closed');
  if (o.overlap) lines.push(`pills ${o.pills} overlap the badge ${o.badge} after Help closed`);
  await page.close().catch(() => {});
  fail(lines, t);
});

let summary;
try {
  summary = await suite.run({ filter: FILTER, outFile: OUT, extra: () => ({ dist: path.relative(REPO, DIST) }) });
} finally { await cleanup(); }
const failed = summary.failed;
if (EXPECT_RED) { console.log(failed ? 'expect-red: failing as expected' : 'expect-red: UNEXPECTEDLY GREEN'); process.exit(failed ? 0 : 1); }
process.exit(failed ? 1 : 0);

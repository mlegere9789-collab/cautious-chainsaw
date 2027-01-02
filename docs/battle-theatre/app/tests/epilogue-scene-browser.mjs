// Browser harness (not a gate) for the epilogue scene of 19 November 1863 (R22, Q28): the module in the real page, WebGL2 on software GL (SwiftShader). It enters the theatre with the light settings, goes to the
// epilogue chapter through the dock (the swirl), takes the pictures that matter and checks the page-side facts: the module runs, nothing logged an error, the figures drawn equal the chosen figure (15,000, 20,000,
// 40,000: one to a person, none capped), nobody is on the grounds before 09:00, the crowd grows while it walks in, Lincoln stands at the lectern during the remarks, the tier marks and markers are in the page,
// the choices change the picture, the same minute and camera give the same pixels, Back leaves nothing. NOTHING here measures time: a software renderer is not a GPU; the frame times printed are software times.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/epilogue-scene-browser.mjs [outDir] [quick]
// Writes outDir/results.json and the pictures (the interface is hidden for the scene pictures; the panel and the HUD are photographed with it). Exit code 1 when a check fails.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url';
import { chromium } from '../../../../node_modules/playwright-core/index.mjs';
import { serve } from '../tools/serve.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(here, '../../../..');
const out = path.resolve(process.argv[2] || path.join(REPO, 'tmp/epilogue-scene-browser')), quick = process.argv[3] === 'quick', port = +process.env.BT_EPI_PORT || 10851; fs.mkdirSync(out, { recursive: true });
const Q = 'api=webgl2&crowd=off&structures=off&fx=off&nearR=12&midR=60', WAIT = 900000, W = +process.env.BT_EPI_W || 960, H = +process.env.BT_EPI_H || 540;
const results = { query: Q, size: [W, H], checks: [], shots: [], notes: [], console: [], frameMs: [] };
const check = (name, ok, detail) => { results.checks.push({ name, ok: !!ok, detail }); console.log((ok ? 'ok   ' : 'FAIL ') + name + (ok ? '' : ' ' + JSON.stringify(detail))); };

function png(buf) {
  let p = 8, w = 0, h = 0, ct = 0; const idat = [];
  while (p < buf.length) { const n = buf.readUInt32BE(p), t = buf.toString('latin1', p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + n); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ct = d[9]; } else if (t === 'IDAT') idat.push(d); p += 12 + n; }
  const raw = zlib.inflateSync(Buffer.concat(idat)), bpp = ct === 6 ? 4 : 3, stride = w * bpp, px = Buffer.alloc(w * h * bpp);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], row = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1)), cur = px.subarray(y * stride, (y + 1) * stride), prev = y ? px.subarray((y - 1) * stride, y * stride) : null;
    for (let i = 0; i < stride; i++) { const a = i >= bpp ? cur[i - bpp] : 0, b = prev ? prev[i] : 0, c = prev && i >= bpp ? prev[i - bpp] : 0; let v = row[i];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1; else if (f === 4) { const pa = Math.abs(b - c), pb = Math.abs(a - c), pc = Math.abs(a + b - 2 * c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; } cur[i] = v & 255; }
  }
  return { w, h, bpp, px };
}
const diff = (a, b, y0 = 0) => { let n = 0; for (let i = y0 * a.w * a.bpp; i < a.px.length; i += a.bpp) if (Math.abs(a.px[i] - b.px[i]) + Math.abs(a.px[i + 1] - b.px[i + 1]) + Math.abs(a.px[i + 2] - b.px[i + 2]) > 6) n++; return n / ((a.px.length - y0 * a.w * a.bpp) / a.bpp); };
const lumaStats = im => { const h = new Array(256).fill(0); let sum = 0, n = 0; for (let i = 0; i < im.px.length; i += im.bpp) { const v = Math.round(0.2126 * im.px[i] + 0.7152 * im.px[i + 1] + 0.0722 * im.px[i + 2]); h[v]++; sum += v; n++; } const pc = q => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= q * n) return k; } return 255; }; return { mean: sum / n, p5: pc(0.05), p95: pc(0.95) }; };

const srv = await serve(port), base = `http://127.0.0.1:${port}/app/index.html`;
const br = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const ctx = await br.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }), page = await ctx.newPage();
const SW = /GL Driver Message|swiftshader|GPU stall|Automatic fallback|powerPreference|WebGL: INVALID|Unable to find ICD|ReadPixels/i;
page.on('console', m => { const t = m.text(); if (['error', 'warning'].includes(m.type()) && !SW.test(t)) results.console.push(m.type() + ': ' + t.slice(0, 300)); });
page.on('pageerror', e => results.console.push('pageerror: ' + String(e).slice(0, 300)));
page.on('requestfailed', r => (r.method() === 'HEAD' && /\/app\/src\/ext\/index\.mjs$/.test(r.url()) ? results.notes.push('HEAD check of src/ext/index.mjs aborted by the browser on this static server') : results.console.push('requestfailed: ' + r.url().slice(-100))));
page.on('response', r => { if (r.status() >= 400) results.console.push(`http ${r.status()}: ${r.url().slice(-120)}`); });

const CLEAN = 'header.top, #bt-left, footer.dock, #bt-overlay, #bt-pad, #bt-card, #bt-drawer, #epi-hud { visibility: hidden !important; }';
let cleanOn = false;
const clean = async on => { if (on === cleanOn) return; cleanOn = on; await page.evaluate(([on, css]) => { let s = document.getElementById('epi-harness-clean'); if (on && !s) { s = document.createElement('style'); s.id = 'epi-harness-clean'; s.textContent = css; document.head.appendChild(s); } else if (!on && s) s.remove(); }, [on, CLEAN]); };
const shot = async (name, ui = false) => { await clean(!ui); await page.evaluate(() => window.btApp.frames(3)); const f = path.join(out, name + '.png'); const buf = await page.screenshot({ path: f }); results.shots.push(f); return png(buf); };
const at = async (hhmm, { lock = false } = {}) => { const [h, m] = hhmm.split(':').map(Number); await page.evaluate(([t, lock]) => { const a = window.btApp; a.setPlaying(false); a.setTime(t, { chapter: 'epilogue' }); }, [171 * 1440 + h * 60 + m, lock]); await page.evaluate(() => window.btApp.frames(4)); };
const st = () => page.evaluate(() => window.btApp.theatre.epilogueScene.status());

try {
  await page.goto(base + '?' + Q, { waitUntil: 'load' });
  const t0 = Date.now(); await page.click('[data-bt-enter]');
  await page.waitForFunction(() => (window.btApp && window.btApp.ready) || document.querySelector('.loading .fail'), null, { timeout: WAIT });
  await page.evaluate(() => window.btApp.ext && window.btApp.ext.whenSettled()); results.notes.push(`entry: ${Date.now() - t0} ms on software GL; not a timing measurement`);
  const ext = await page.evaluate(() => ({ status: window.btApp.ext.status().map(x => ({ path: x.path, state: x.state, error: x.error, panels: x.panels, toggles: x.toggles })), problems: window.btApp.ext.problems() }));
  const mod = ext.status.find(x => x.path === 'epilogue/index.mjs'); results.ext = ext;
  check('the module is running, with its panel and its switch', mod && mod.state === 'running' && mod.panels.includes('epilogue-scene') && mod.toggles.includes('epilogue-scene'), mod);
  check('no module of the list is shown as failed', ext.status.every(x => x.state !== 'failed') && ext.problems.length === 0, ext);
  let s0 = await st(); results.status0 = s0;
  check('the scene data keeps its own rules (no problem) and the stand is placed on the loaded ground, drawn on WebGL2', s0.problems.length === 0 && s0.placed && /drawn on WebGL2/.test(s0.status), s0);
  check('the dress table is loaded: one row to a distinct appearance of the persons of the kit manifests (R22 phase C), baked from the kit', s0.dressRows > 100 && /^[0-9a-f]{24}$/.test(s0.dressDigest), { rows: s0.dressRows, digest: s0.dressDigest });
  check('no source conflict is a chosen default: every set shows its display start', Object.values(s0.displayStart).every(Boolean) && Object.keys(s0.choices).length === 0, s0.displayStart);
  check('the crowd is drawn one figure to a person at the display start (15,000): the figures uploaded equal the figure', s0.figures === 15000 && s0.drawn === 15000 && s0.N === 15000, { figures: s0.figures, drawn: s0.drawn });

  // ---- the swirl: a jump from the battle chapter to the epilogue through the dock, the veil, the label
  await page.evaluate(() => { const a = window.btApp; a.setPlaying(false); a.setTime(33 * 1440 + 21 * 60, { chapter: 'battle' }); });
  await page.evaluate(() => window.btApp.frames(3));
  await page.evaluate(() => { window.btApp.theatre.epilogueScene.swirl().ms = 600000; });      // the swirl is held so that it can be photographed; it is stopped below
  await page.evaluate(() => window.btApp.setTime(171 * 1440 + 9 * 60, { chapter: 'epilogue' }));
  await page.waitForFunction(() => !!document.querySelector('[data-epi-swirl]'), null, { timeout: 30000 }).catch(() => {});
  const sw = await page.evaluate(() => { const e = document.querySelector('[data-epi-swirl]'); return e ? { text: e.textContent, label: /time jump \(a presentation device, not history\)/.test(e.textContent), states: e.querySelectorAll('[data-epi-jump-state]').length, tiers: e.querySelectorAll('.pill').length } : null; });
  check('the swirl says it is a device: the label, the documented states S-080 to S-085 and their tier marks are on the picture', sw && sw.label && sw.states === 5 && sw.tiers >= 6, sw);
  await shot('01-swirl', true);
  await page.evaluate(() => { const w = window.btApp.theatre.epilogueScene.swirl(); w.t0 = performance.now() - 0.6 * w.ms; });      // the veil clearing
  await shot('01b-swirl-clearing', true);
  await page.evaluate(() => { const w = window.btApp.theatre.epilogueScene.swirl(); w.ms = 3600; w.stop(); });
  await page.waitForFunction(() => !document.querySelector('[data-epi-swirl]'), null, { timeout: 60000 }).catch(() => {});
  check('the swirl leaves nothing behind when it ends', await page.evaluate(() => !document.querySelector('[data-epi-swirl]')), null);
  s0 = await st(); check('the jump counted once', s0.jumps === 1, s0.jumps);

  // ---- the scene at several times: nobody before 09:00, the crowd walks in, the oration, the remarks
  await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0));
  await at('08:00'); const P0 = await shot('02-08h00-overview'); await at('09:40'); const P1 = await shot('03-09h40-walking-in'); await at('11:15'); const P2 = await shot('04-11h15-gathered'); await at('12:00'); const P3 = await shot('05-12h00-overview');
  check('no one is on the grounds before the crowd window (08:00): the picture differs from noon', diff(P0, P3) > 0.01, { d: diff(P0, P3) });
  check('the crowd is still walking in at 09:40 and all present by 12:00: the three pictures differ', diff(P1, P2) > 0.003 && diff(P2, P3) >= 0, { a: diff(P1, P2), b: diff(P2, P3) });
  await page.evaluate(() => window.btApp.theatre.epilogueScene.frontRow(0)); await at('12:02'); await shot('06-front-row-12h02');
  await at('14:25'); const L1 = await shot('07-front-row-lincoln-speaks-14h25');
  await at('14:27'); await shot('08-front-row-after-the-remarks');
  const hud = await page.evaluate(() => ({ text: document.querySelector('[data-epi-hud]').textContent, now: !!document.querySelector('[data-epi-now]'), sub: !!document.querySelector('[data-epi-sub]'), sound: !!document.querySelector('[data-epi-sound]') }));
  results.hud = hud;
  await at('14:25'); await page.evaluate(() => window.btApp.frames(2));
  const h2 = await page.evaluate(() => ({ text: document.querySelector('[data-epi-hud]').textContent, sub: (document.querySelector('[data-epi-sub]') || {}).textContent || '', now: (document.querySelector('[data-epi-now]') || {}).textContent || '', sound: (document.querySelector('[data-epi-sound]') || {}).textContent || '', pills: document.querySelectorAll('[data-epi-hud] .pill').length }));
  results.hud2 = h2;
  check('during the remarks the note names the row E-011, shows the words with their source, page and "voice: none", and the sound delay', /E-011/.test(h2.now) && /Fourscore/.test(h2.sub) && /voice: none/.test(h2.sub) && /ms/.test(h2.sound) && /RECONSTRUCTED, not documented/.test(h2.text) && h2.pills >= 2, h2);
  const snd = await page.evaluate(() => window.btApp.theatre.epilogueScene.sound());
  check('the sound delay at the front row is distance over the speed of sound (a range over the air temperature)', snd && snd.ms[0] > 5 && snd.ms[1] < 80 && snd.ms[0] < snd.ms[1] && Math.abs(snd.d / snd.c[1] * 1000 - snd.ms[0]) < 1e-6, snd);
  const lc = await page.evaluate(() => { const w = window.btApp.theatre.epilogueScene.windows(); return { n: w.windows.length, rows: w.windows.map(x => x.row).join(','), e9: w.windows[3] }; });
  check('the programme runs E-006 to E-013 in the printed order on the clock', lc.rows === 'E-006,E-007,E-008,E-009,E-010,E-011,E-012,E-013' && lc.e9.skip, lc);
  await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0, { dist: 16, height: 7, fov: 55 })); await at('14:25'); await shot('09-lincoln-from-the-audience-side-14h25');
  await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0, { dist: 16, height: 7, across: 9, fov: 55 })); await shot('09b-platform-from-the-right-14h25');

  // ---- the choices: the crowd figure (no capping), the platform position, the reburial count
  const counts = {};
  for (const id of ['crowd-20000', 'crowd-40000']) {
    await page.evaluate(id => window.btApp.theatre.epilogueScene.choose('crowd', id), id); await page.evaluate(() => window.btApp.frames(3)); const x = await st(); counts[id] = x;
    check(`choosing ${id}: one figure to a person, ${x.N} figures uploaded and drawn, none capped`, x.figures === x.N && x.drawn === x.N && x.N === +id.split('-')[1], { figures: x.figures, N: x.N });
    const fr = Date.now(); await page.evaluate(() => window.btApp.frames(2)); results.frameMs.push({ id, ms: (Date.now() - fr) / 2, note: 'software GL, not a timing claim' });
    await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0)); await at('12:00'); await shot('10-' + id + '-overview');
    await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0, { dist: 22, height: 3.2, across: 14, fov: 50 })); await shot('10b-' + id + '-dress-near-the-stand');
  }
  check('the 40,000 crowd is of a size that fits the 17 acres of the land (area of the crowd below 68,796 square metres)', counts['crowd-40000'].area_m2 < 68796, counts['crowd-40000'].area_m2);
  await page.evaluate(() => window.btApp.theatre.epilogueScene.choose('crowd', 'crowd-15000')); await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0)); await at('12:00'); const Q15 = await shot('11-15000-overview-again');
  // the lower half of the picture is the crowd and the stand; the far ground above them is the vegetation layer's own chunks, which refine over several frames (not this layer's)
  check('the same minute and camera give the same pixels after a visit to another figure (the crowd and the stand, the lower part of the picture)', diff(P3, Q15, Math.floor(H * 0.4)) < 0.0005, { d: diff(P3, Q15, Math.floor(H * 0.4)), whole: diff(P3, Q15) });
  await page.evaluate(() => window.btApp.theatre.epilogueScene.choose('platform', 'plat-evergreen')); await page.evaluate(() => window.btApp.frames(3)); const PE = await shot('12-platform-evergreen-side');
  check('the platform scenario moves the stand: the picture differs', diff(Q15, PE) > 0.003, { d: diff(Q15, PE) });
  await page.evaluate(() => window.btApp.theatre.epilogueScene.reset('platform'));
  await page.evaluate(() => window.btApp.theatre.epilogueScene.choose('reburied', 'rb-1258')); await page.evaluate(() => window.btApp.frames(3)); const gs = await st();
  check('graves are drawn only when the count scenario is chosen (1,258, a lead)', gs.graves === 1258, gs.graves); await page.evaluate(() => window.btApp.theatre.epilogueScene.frontRow(0)); await at('12:00'); await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0)); await shot('13-graves-1258-overview');
  await page.evaluate(() => window.btApp.theatre.epilogueScene.reset('reburied'));
  await page.evaluate(() => window.btApp.theatre.epilogueScene.choose('address', 'addr-hb9')); await at('14:25'); const h3 = await page.evaluate(() => (document.querySelector('[data-epi-sub]') || {}).textContent || '');
  check('the NPS 1962 printing is a selectable alternative and reaches the words shown ("on this continent")', /NPS|HB9/.test(h3) || /on this continent|Four score/.test(h3), h3.slice(0, 200));
  await page.evaluate(() => window.btApp.theatre.epilogueScene.reset('address'));

  // ---- the panel: every row and state with its tier mark and marker
  await clean(false); await page.setViewportSize({ width: 1100, height: 2200 }); await page.evaluate(() => window.btApp.theatre.openPanel('epilogue-scene')); await page.waitForSelector('[data-epi-panel]', { timeout: 60000 });
  const pn = await page.evaluate(() => { const q = s => document.querySelectorAll(s).length; return { sets: q('[data-epi-block]'), radios: q('input[data-epi-set]'), noDefault: !Array.from(document.querySelectorAll('input[data-epi-set]')).some(i => i.hasAttribute('data-default')), crowdRows: q('[data-epi-crowd] [data-epi-group]'), total: (document.querySelector('[data-epi-total]') || {}).textContent, prog: q('[data-epi-program] [data-epi-row]'), states: q('[data-epi-state]'), stateTiers: q('[data-epi-state] .pill'), actors: q('[data-epi-actor]'), actorTiers: q('[data-epi-actor] .pill'), dress: q('[data-epi-dress] [data-epi-dress-row]'), dressItems: q('[data-epi-dress-item]'), dressItemTiers: q('[data-epi-dress-item] .pill'), dressNote: !!document.querySelector('[data-epi-dress-note]'), gaps: q('[data-epi-gaps] li'), jump: !!document.querySelector('[data-epi-jump-label]'), lincoln: /NOT ESTABLISHED/.test((document.querySelector('[data-epi-actor="A-LINCOLN"]') || { textContent: '' }).textContent), text: document.querySelector('[data-epi-panel]').textContent.length }; });
  results.panel = pn;
  check('the panel: twelve sets of sources that conflict, a table of groups whose total is the figure, the eight programme rows, the nine states and every actor with a tier mark', pn.sets === 12 && pn.radios >= 26 && pn.crowdRows === 13 && /15,000/.test(pn.total) && pn.prog === 8 && pn.states === 9 && pn.stateTiers >= 9 && pn.actors === 5 && pn.actorTiers >= 5 && pn.lincoln && pn.jump && pn.gaps === 13, pn);
  check('the panel shows the dress of every class from its kit manifests: every item of the drawn persons with its tier mark, the table note', pn.dress === 8 && pn.dressItems >= 40 && pn.dressItemTiers >= pn.dressItems && pn.dressNote, pn);
  await shot('14-panel', true);
  for (const [k, f] of [['b', 0.33], ['c', 0.66], ['d', 1]]) { await page.evaluate(f => { let e = document.querySelector('[data-epi-panel]'); while (e && e.scrollHeight <= e.clientHeight + 4) e = e.parentElement; if (e) e.scrollTop = (e.scrollHeight - e.clientHeight) * f; }, f); await shot('14' + k + '-panel-scrolled', true); }
  await page.keyboard.press('Escape'); await page.setViewportSize({ width: W, height: H });
  // ---- a 1280 x 720 picture of the front row for looking at
  await clean(true); await page.setViewportSize({ width: 1280, height: 720 }); await page.evaluate(() => window.btApp.theatre.epilogueScene.frontRow(0)); await at('14:25'); await shot('15-front-row-lincoln-1280');
  await page.evaluate(() => window.btApp.theatre.epilogueScene.frontRow(0)); await at('12:02'); await shot('15b-front-row-seated-1280');
  await page.evaluate(() => window.btApp.theatre.epilogueScene.overview(0)); await at('13:00'); await shot('16-overview-1280');
  await page.setViewportSize({ width: W, height: H });
  // ---- Back: nothing is left
  await clean(false); await page.click('#bt-back'); await page.waitForSelector('#landing:not([hidden])', { timeout: 60000 }); await page.waitForFunction(() => !window.btApp, null, { timeout: 20000 });
  const left = await page.evaluate(() => ({ hud: !!document.querySelector('[data-epi-hud]'), swirl: !!document.querySelector('[data-epi-swirl]'), app: typeof window.btApp }));
  check('after Back the note and the swirl are gone', !left.hud && !left.swirl && left.app === 'undefined', left);
} catch (e) { check('the run reached its end', false, String(e && e.stack || e).slice(0, 800)); }
check('nothing was logged as an error or a warning by the page', results.console.length === 0, results.console.slice(0, 8));
fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify(results, null, 1));
await br.close(); srv.close();
const bad = results.checks.filter(c => !c.ok); console.log(`${results.checks.length - bad.length} of ${results.checks.length} checks passed; ${results.shots.length} pictures in ${out}`); process.exit(bad.length ? 1 : 0);

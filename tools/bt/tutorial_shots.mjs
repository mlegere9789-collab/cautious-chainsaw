// Screenshots of the Battle Theatre for the tutorial PDF (software WebGL2, one browser, read only).
//   node tools/bt/tutorial_shots.mjs --repo <checkout that holds docs/battle-theatre/app/src and node_modules> --out <dir> [--viewport 1440x810] [--frames 24]
// Serves <repo>/docs/battle-theatre as the site root (the page reads its data from there; nothing is written there), opens the page at the default address (WebGL2), and saves
// PNG files named NN-name.png plus shots.json (name, file, what it shows). The pictures are for the tutorial: they are looked at by a person before they are used.
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { pathToFileURL } from 'node:url';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const EPI = process.argv.includes('--epi-only');      // --epi-only : skip every picture step but the epilogue scene ones (use with --first N)
const ONLY = arg('only', '') ? arg('only').split(',') : null;      // --only a,b : take just these pictures (the other steps run with few frames)
const REPO = path.resolve(arg('repo', '.')), OUT = path.resolve(arg('out', 'shots')), [VW, VH] = arg('viewport', '1440x810').split('x').map(Number), FRAMES = +arg('frames', 24);
const ROOT = path.join(REPO, 'docs/battle-theatre');
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.mjs': 'text/javascript', '.js': 'text/javascript', '.json': 'application/json', '.jsonl': 'application/x-ndjson', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.md': 'text/markdown' };
const srv = http.createServer((q, s) => {
  let u; try { u = decodeURIComponent(q.url.split('?')[0]); } catch { u = '/'; } let f = path.join(ROOT, u); if (u.endsWith('/')) f = path.join(f, 'index.html');
  if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { s.writeHead(404); return s.end('not found'); }
  s.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(s);
});
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}`;
const { chromium } = await import(pathToFileURL(path.join(REPO, 'node_modules/playwright-core/index.mjs')).href);
const ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
fs.mkdirSync(OUT, { recursive: true }); const list = []; let n = +arg('first', 1) - 1;
const br = await chromium.launch({ channel: 'chrome', headless: true, args: ARGS }).catch(() => chromium.launch({ headless: true, args: ARGS }));
const ctx = await br.newContext({ viewport: { width: VW, height: VH }, reducedMotion: 'no-preference' }); ctx.setDefaultTimeout(600000);
const page = await ctx.newPage(); const errors = []; page.on('pageerror', e => errors.push(String(e.message || e).slice(0, 200))); page.on('console', m => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
const save = () => fs.writeFileSync(path.join(OUT, 'shots.json'), JSON.stringify({ viewport: [VW, VH], shots: list, probe, pageErrors: errors }, null, 1));
const shot = async (name, what) => { if (ONLY && !ONLY.includes(name)) return; const file = path.join(OUT, `${String(++n).padStart(2, '0')}-${name}.png`); await page.screenshot({ path: file, type: 'png' }); list.push({ name, file: path.basename(file), what }); save(); console.log('shot', path.basename(file), fs.statSync(file).size); };
let probe = null;
const fr = k => page.evaluate(k => window.btApp.frames(k), ONLY ? Math.min(k || FRAMES, 4) : (k || FRAMES));
const at = (d, h, m = 0) => page.evaluate(([d, h, m]) => import(new URL('./src/clock.mjs', document.baseURI).href).then(c => { window.btApp.setTime(c.minOf(7, d, h, m)); }), [d, h, m]);
const closeDrawer = async () => { await page.evaluate(() => { const b = document.querySelector('#bt-drawer-close'); if (b && !document.querySelector('#bt-drawer').hidden) b.click(); }); await fr(3); };
const drawer = async (name, extra) => { await closeDrawer(); await page.click(`[data-panel="${name}"]`); await fr(4); if (extra) await extra(); await page.waitForTimeout(400); };
try {
  await page.goto(base + '/app/index.html', { waitUntil: 'load' }); await page.waitForTimeout(800); if (!EPI) await shot('landing', 'The landing page of the Battle Theatre: title, the three facts and the two buttons');
  await page.click('[data-bt-enter]'); await page.waitForFunction(() => window.btApp && window.btApp.ready, null, { timeout: 900000, polling: 1000 }); console.log('entered');
  await page.evaluate(() => window.btApp.frames(6));
  probe = await page.evaluate(() => { const a = window.btApp, th = a.theatre, o = {}; const g = f => { try { return f(); } catch (e) { return 'ERR ' + e.message; } };
    o.layerCounts = g(() => th.layer.counts); o.layerMeta = g(() => ({ label: th.layer.meta.label, stub: th.layer.meta.stub, contract: th.layer.meta.contract })); o.units = g(() => th.layer.units.length); o.unplaced = g(() => th.layer.units.filter(u => u.tier === 'open gap' && !u.drawn).length);
    o.timelineRows = g(() => th.timeline.length); o.conflicts = g(() => th.conflicts.length); o.tour = g(() => th.bookmarks.tour.length); o.monuments = g(() => th.bookmarks.monuments.length);
    o.structs = g(() => th.structs.model.counts); o.header = g(() => a.stage.header()); o.stats = g(() => th.stats); o.ext = g(() => a.ext.status().map(m => ({ path: m.path, state: m.state, panels: m.panels, toggles: m.toggles }))); o.api = a.api; o.settings = g(() => th.state.settings);
    o.tlOverlay = g(() => Object.keys(th.tlOverlay || {})); o.epilogueRows = g(() => (th.epilogueRows || []).length); o.ribbon = g(() => document.querySelector('#bt-ribbon').textContent); o.tools = [...document.querySelectorAll('.tool')].map(b => ({ text: b.textContent.trim(), label: b.getAttribute('aria-label'), hidden: b.hidden })); o.chapterBtn = document.querySelector('#bt-chapter').textContent; o.stamp = g(() => document.body.innerText.match(/staging build[^\n]*/i)?.[0] || null); return o; });
  save(); console.log('probe saved');
  if (!EPI) {
  await at(3, 13, 30); await fr(); await shot('overview', 'The whole field on 3 July at 13:30: the top bar, the clock face, the conditions, the evidence marks and their legend, and the time dock');
  // a unit close up, selected
  const ui = await page.evaluate(() => { const a = window.btApp, L = a.layer, w = a.theatre.world, f = w.unitF; for (let i = 0; i < L.units.length; i++) if (a.stage.present[i] && w.units[i].count > 20) return i; return -1; });
  if (ui >= 0) {
    await page.evaluate(i => { const a = window.btApp, th = a.theatre, w = th.world, f = w.unitF, v = th.viewFor(f[i * 12], f[i * 12 + 1], { dist: 60, height: 14, yaw: f[i * 12 + 2] }); th.cam.set(v.x, v.y, v.z, v.yaw, v.pitch, 55); a.select(i); }, ui); await fr(); await shot('unit-card', 'A selected unit close up with its card at the left: evidence, tier, strength, arrival window, losses and the source key');
    await page.evaluate(() => window.btApp.select(-1)); await fr(2);
  }
  await page.evaluate(() => window.btApp.theatre.setView('overview')); await fr();
  await drawer('events'); await shot('events', 'The Events drawer: search box, tier filters, day selector and the list of timeline rows with their tier marks');
  await drawer('views'); await shot('views', 'The Views drawer: the switches for structures, and the tour stops');
  await drawer('scenario'); await shot('sources', 'The Sources drawer: a source conflict with its printed values, a drop-down and the delegated default with its tier mark');
  await drawer('info'); await shot('about', 'The About drawer: what is placed, what is an open gap, and how well the record supports a mark');
  await drawer('more'); await shot('more', 'The More drawer: the switches of the added layers (later memorials, vegetation) and the list of added panels');
  await page.evaluate(() => { const b = document.querySelector('[data-xpanel="vegetation"]'); if (b) b.click(); }); await fr(4); await page.waitForTimeout(500); await shot('vegetation-panel', 'The Vegetation of July 1863 panel opened from More: its switches, the source conflicts as choices, the tiers and the gaps');
  // the drawer is scrolled to its Picture section: the picture shows the resolution, the detail distances and the cinema-view switches (the long note on low-light adaptation above it stays out of the picture)
  await drawer('settings', async () => { await page.evaluate(() => { const h = [...document.querySelectorAll('#bt-drawer-body h3')].find(x => /^Picture/.test(x.textContent)); if (h) h.scrollIntoView({ block: 'start' }); }); });
  await shot('settings', 'The Settings drawer scrolled to Picture: resolution, detail distances and the cinema-view effects');
  await closeDrawer();
  await at(3, 13, 30); await fr();
  const oid = await page.evaluate(() => { const a = window.btApp, th = a.theatre, m = th.structs.model; for (let i = 0; i < m.objects.length; i++) if (m.objects[i].cls === 'fences') { const [x, z] = m.focusOf(m.objects[i]); const v = th.viewFor(x, z, { dist: 70, height: 22 }); th.cam.set(v.x, v.y, v.z, v.yaw, v.pitch, 55); a.selectObject(i); return i; } return -1; });
  if (oid >= 0) { await fr(); await shot('structure-card', 'A selected fence line with its card: geometry source and error, the tier, the state now, and where the record disagrees'); await page.evaluate(() => window.btApp.selectObject(-1)); await fr(2); }
  await page.evaluate(() => window.btApp.theatre.setView('overview')); await fr();
  await page.click('#bt-chapter'); await fr(6); await shot('epilogue', 'The epilogue chapter, 19 November 1863: the clock, the scrubber over 18 to 19 November, the Latest event line and the button that returns to the campaign and battle');
  await page.click('#bt-chapter'); await fr(4);
  await at(3, 23, 0); await fr(); await shot('night', 'The same field at night on 3 July: dimmed, never black, with the moon and stars');
  await at(4, 15, 0); await fr(); await shot('rain', 'The field on 4 July at 15:00 under the rain and storm conditions of the weather record');
  await at(3, 13, 30); await fr();
  await page.click('#bt-cinema'); await page.waitForTimeout(6000); await fr(6); await shot('cinema', 'The cinema view: panels hidden, the frame closed in, a caption naming the timeline row the shot is anchored to and its tier, and the chapter chips of the film');
  await page.keyboard.press('Escape'); await fr(4);
  }
  // the epilogue scene of 19 November 1863 (R22), reached the way a visitor reaches it: the dock button (the time jump veil is held for the picture), then the panel's own camera buttons. Epilogue clock minutes: 171 days x 1440 + the time of day.
  const epiAt = async (h, m = 0) => { await page.evaluate(([t]) => { const a = window.btApp; a.setPlaying(false); a.setTime(t, { chapter: 'epilogue' }); }, [171 * 1440 + h * 60 + m]); await fr(6); };
  const epiAct = async act => { await page.evaluate(a => { const b = document.querySelector(`[data-epi-act="${a}"]`); if (b) b.click(); }, act); await fr(8); };
  await page.evaluate(() => { const a = window.btApp; a.setPlaying(false); a.setTime(33 * 1440 + 21 * 60, { chapter: 'battle' }); }); await fr(3);
  await page.evaluate(() => { window.btApp.theatre.epilogueScene.swirl().ms = 600000; });      // the veil is held so that it can be photographed; it is stopped right after
  await page.click('#bt-chapter'); await page.waitForFunction(() => !!document.querySelector('[data-epi-swirl]'), null, { timeout: 30000 }).catch(() => { }); await page.waitForTimeout(500);
  await shot('time-jump', 'The time jump from the battle to the epilogue: the veil over the field with its label saying it is a presentation device and not history, and the documented states of 19 November beside their tier marks');
  await page.evaluate(() => { const w = window.btApp.theatre.epilogueScene.swirl(); w.ms = 3600; w.stop(); }); await page.waitForFunction(() => !document.querySelector('[data-epi-swirl]'), null, { timeout: 60000 }).catch(() => { }); await fr(4);
  await epiAt(13, 30);
  await drawer('more'); await page.evaluate(() => { const b = document.querySelector('[data-xpanel="epilogue-scene"]'); if (b) b.click(); }); await fr(4); await page.waitForTimeout(500);
  await shot('epilogue-panel', 'The Epilogue scene panel opened from More: the front-row and stand-from-above buttons, the source conflicts as choices with none chosen, the crowd range, the programme and the marked gaps');
  await epiAct('overview'); await closeDrawer(); await fr(6); await shot('epilogue-crowd', 'The epilogue at 13:30 on 19 November 1863 seen from above the stand: the crowd drawn one figure to a person, the platform, and the note of the scene on the picture');
  await drawer('more'); await page.evaluate(() => { const b = document.querySelector('[data-xpanel="epilogue-scene"]'); if (b) b.click(); }); await fr(3); await epiAct('front-row'); await closeDrawer(); await fr(6); await shot('epilogue-front-row', 'The front-row view of the epilogue scene: the platform party and the lectern seen from among the crowd');
  console.log('errors', errors.length);
} catch (e) { console.log('FAILED', e.message); process.exitCode = 1; }
finally { save(); await br.close().catch(() => { }); srv.close(); }

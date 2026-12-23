// Offline renderer driver for the audio audit. Starts a static server on 127.0.0.1 over the repository, opens tools/audio/harness.html in headless Chromium,
// renders (1) every dry bank buffer, (2) the engine scenes through the shipped Web Audio graph, (3) the main site's own audio code, and writes float32 WAV files
// plus manifest.json under --out. Usage:
//   node tools/audio/render_scenes.mjs --repo <repo root> --out <dir> [--site-repo <root holding legacy/dist>] [--skip dry,scenes,site]
// Needs Playwright with a Chromium (require('playwright')). The server only listens on 127.0.0.1 and serves files below --repo.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const REPO = path.resolve(arg('repo', path.resolve(here, '../..'))), OUT = path.resolve(arg('out', path.join(here, 'out'))), SITE = path.resolve(arg('site-repo', REPO));
const SKIP = new Set((arg('skip', '') || '').split(',').filter(Boolean)), ONLY = arg('only', null);
const require = createRequire(path.join(REPO, 'package.json'));
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/home/user/cautious-chainsaw/node_modules/playwright')); }

const MIME = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname), f = path.join(REPO, p);
  if (!f.startsWith(REPO + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('no'); return; }
  res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(res);
});

/** Source text of `function name(...) { ... }` found in `text` by brace matching (string literals and comments are skipped well enough for the code audited here). */
export function extractFunction(text, name) {
  const m = new RegExp(`function\\s+${name}\\s*\\(`).exec(text); if (!m) throw new Error(`function ${name} not found`);
  let i = text.indexOf('{', m.index), depth = 0, q = null;
  for (let j = i; j < text.length; j++) {
    const ch = text[j];
    if (q) { if (ch === '\\') j++; else if (ch === q) q = null; continue; }
    if (ch === '"' || ch === "'" || ch === '`') { q = ch; continue; }
    if (ch === '/' && text[j + 1] === '/') { j = text.indexOf('\n', j); if (j < 0) break; continue; }
    if (ch === '{') depth++; else if (ch === '}') { depth--; if (depth === 0) return text.slice(m.index, j + 1); }
  }
  throw new Error(`unbalanced braces in ${name}`);
}

function wavF32(name, ch, sr, frames, b64) {
  const data = Buffer.from(b64, 'base64'), hdr = Buffer.alloc(58);
  hdr.write('RIFF', 0); hdr.writeUInt32LE(50 + data.length, 4); hdr.write('WAVE', 8); hdr.write('fmt ', 12); hdr.writeUInt32LE(18, 16); hdr.writeUInt16LE(3, 20); hdr.writeUInt16LE(ch, 22);
  hdr.writeUInt32LE(sr, 24); hdr.writeUInt32LE(sr * ch * 4, 28); hdr.writeUInt16LE(ch * 4, 32); hdr.writeUInt16LE(32, 34); hdr.writeUInt16LE(0, 36);
  hdr.write('fact', 38); hdr.writeUInt32LE(4, 42); hdr.writeUInt32LE(frames, 46); hdr.write('data', 50); hdr.writeUInt32LE(data.length, 54);
  return Buffer.concat([hdr, data]);
}
const safe = (s) => s.replace(/[^A-Za-z0-9._-]+/g, '_');

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port, base = `http://127.0.0.1:${port}`;
const browser = await chromium.launch({ args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
const manifest = { generated: 'tools/audio/render_scenes.mjs', userAgent: null, sr: 48000, dry: [], scenes: [], site: [], errors: [] };
try {
  const page = await browser.newPage(); page.on('pageerror', (e) => manifest.errors.push('pageerror: ' + e.message)); page.on('console', (m) => { if (m.type() === 'error') manifest.errors.push('console: ' + m.text()); });
  for (let attempt = 1; ; attempt++) {
    try { await page.goto(`${base}/tools/audio/harness.html`); await page.waitForFunction('window.auditReady === true', null, { timeout: 90000 }); break; }
    catch (e) { manifest.errors.push(`harness load attempt ${attempt}: ${e.message.split('\n')[0]}`); if (attempt >= 3) throw e; }
  }
  manifest.userAgent = await page.evaluate('navigator.userAgent'); manifest.hrtfWarmTries = await page.evaluate('window.hrtfWarmTries');
  const save = (dir, r) => { if (r.none || r.error || !r.b64) return { name: r.name, soundId: r.soundId, variant: r.variant, none: !!r.none, error: r.error || r.err || null }; fs.mkdirSync(path.join(OUT, dir), { recursive: true }); const rel = path.join(dir, safe(r.name) + '.wav'); fs.writeFileSync(path.join(OUT, rel), wavF32(r.name, r.channels, r.sr, r.frames, r.b64)); const { b64, ...rest } = r; return { ...rest, file: rel }; };
  fs.mkdirSync(OUT, { recursive: true });
  if (!SKIP.has('dry')) for (const r of await page.evaluate('window.audit.bankDry()')) manifest.dry.push(save('dry', r));
  if (!SKIP.has('scenes')) for (const r of await page.evaluate(`window.audit.engineScenes(${ONLY ? JSON.stringify(ONLY.split(',')) : 'null'})`)) manifest.scenes.push(save('scenes', r));
  if (!SKIP.has('hrtf')) manifest.hrtfStability = await page.evaluate('window.audit.hrtfStability(6)');
  if (!SKIP.has('site')) {
    const html = fs.readFileSync(path.join(SITE, 'legacy/dist/immersive.html'), 'utf8'), assets = path.join(SITE, 'baseline/dist/assets'), bundleName = fs.readdirSync(assets).find((n) => /^index-.*\.js$/.test(n)), bundle = fs.readFileSync(path.join(assets, bundleName), 'utf8');
    const immersive = { initAudio: extractFunction(html, 'initAudio'), cannonBoom: extractFunction(html, 'cannonBoom'), musketCrackle: extractFunction(html, 'musketCrackle') };
    const payload = { immersive, bundleJk: extractFunction(bundle, 'jk'), bundleUk: extractFunction(bundle, 'Uk') };
    manifest.siteSources = { immersive: 'legacy/dist/immersive.html', bundle: 'baseline/dist/assets/' + bundleName };
    for (const r of await page.evaluate((p) => window.audit.siteScenes(p), payload)) manifest.site.push(save('site', r));
  }
} finally { await browser.close(); server.close(); }
fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 1));
console.log(`rendered: dry ${manifest.dry.length}, scenes ${manifest.scenes.length}, site ${manifest.site.length}, errors ${manifest.errors.length}`);
if (manifest.errors.length) console.log(manifest.errors.slice(0, 10).join('\n'));

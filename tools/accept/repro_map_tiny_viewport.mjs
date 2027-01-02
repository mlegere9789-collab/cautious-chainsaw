#!/usr/bin/env node
// tools/accept/repro_map_tiny_viewport.mjs - deterministic reproduction of the WebGL errors the browser lane's check 7 sometimes logs on /ground-remembers
// (pass 3: "glTexStorage2D: image dimensions are not positive", "Framebuffer is incomplete: Attachment has zero size").
//
//   node tools/accept/repro_map_tiny_viewport.mjs <dist-dir> [--route /ground-remembers] [--widths 1,3,4,360] [--port 8900]
//
// Cause shown by this script: Mapbox GL's heatmap layer renders into a framebuffer a quarter of the map's size, so a map container narrower than 4 CSS px
// gives a zero-size attachment. The page itself never makes its map that narrow (#map has min-height 420 px, width = the window). The lane reaches it only
// through the transient 1x1 window that Chrome reports while Playwright's fullPage screenshot (Page.captureScreenshot captureBeyondViewport) is taken
// under load. Widths 1 and 3 must log the errors, width 4 and 360 must not; the same holds for the published build.  Exit 0 = behaviour as described.
import path from 'node:path';
import { REPO, parseArgs } from './lib/util.mjs';
import { startNetlifyServer } from './lib/netlify_server.mjs';

const args = parseArgs(process.argv.slice(2), {});
const dist = args._ && args._[0];
if (!dist) { console.error('usage: node tools/accept/repro_map_tiny_viewport.mjs <dist-dir> [--route /ground-remembers] [--widths 1,3,4,360]'); process.exit(2); }
const route = args.route || '/ground-remembers';
const widths = String(args.widths || '1,3,4,360').split(',').map(Number);
const port = Number(args.port || 8900);
process.env.T0_AGENT = path.relative(path.join(REPO, 'tmp'), path.join(REPO, 'tmp', 'repro-tiny-map'));
process.env.T0_PORT_BASE = String(port); process.env.T0_TILE_CAP = '300';
const lib = await import('../../tests/t0/lib.mjs');
const srv = await startNetlifyServer({ root: path.resolve(dist), port });
const sess = await lib.openSession({ profile: 'tiny', reset: true, cdpPort: port + 15, headless: true, onboarded: true, tiles: 'inject' });
let bad = 0;
try {
  for (const w of widths) {
    const page = await sess.newPage(); const errs = [];
    page.on('console', (m) => { const t = m.text(); if (/GL_INVALID|Framebuffer is incomplete/.test(t)) errs.push(t.replace(/^\[[^\]]*\]\s*/, '').slice(0, 100)); });
    await lib.emulateViewport(page, { width: 1024, height: 768, dpr: 1, mobile: false });
    await page.goto(srv.url + route, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(4000);
    errs.length = 0;
    await lib.emulateViewport(page, { width: w, height: 420, dpr: 1, mobile: true });   // mobile emulation has no minimum layout width
    await page.waitForTimeout(1500);
    const mapW = await page.evaluate(() => document.getElementById('map').clientWidth);
    const expectErr = w < 4;
    const ok = expectErr ? errs.length > 0 : errs.length === 0;
    if (!ok) bad++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} window ${w}px (map ${mapW}px): ${errs.length} GL error(s)${errs[0] ? ', first: ' + errs[0] : ''}${expectErr ? ' [expected: map narrower than 4 px]' : ' [expected: none]'}`);
    await page.close();
  }
} finally { await sess.close(); await srv.close(); }
process.exit(bad ? 1 : 0);

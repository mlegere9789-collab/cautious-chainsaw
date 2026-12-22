// Summer canopy before/after for the leafless-shadow change of cinema round 2 (src/ext/vegetation/gl.mjs: the shadow pass drops fragments by the leaf-cover curve; a full summer canopy keeps every fragment, "exactly as before").
// The same views are drawn twice by the same live tree: once as it stands, once with gl.mjs served as it was before the change (git show <BEFORE_REV>:...), so the only difference is the shadow shader. Then the two frames are compared pixel by pixel.
// A summer frame should differ by (almost) nothing; the November epilogue frame (bare crowns) is the control that must differ. Software GL: a real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-canopy.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { startServer, launch, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-canopy'); fs.mkdirSync(OUT, { recursive: true });
const BEFORE_REV = process.env.BEFORE_REV || '814d456f', GL = 'docs/battle-theatre/app/src/ext/vegetation/gl.mjs', ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../../..');
const git = (...a) => execFileSync('git', a, { cwd: ROOT, maxBuffer: 1 << 26 }).toString();
const oldSrc = git('show', `${BEFORE_REV}:${GL}`), live = fs.readFileSync(path.join(ROOT, GL), 'utf8');
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }[m] + d - 1) * 1440 + h * 60 + mm;
const VIEWS = [
  { name: 'summer-biesecker-1845', t: minOf(7, 2, 18, 45), place: "Biesecker's Woods", dist: 320, height: 110, yaw: Math.PI * .75 },
  { name: 'summer-pitzer-1830', t: minOf(7, 2, 18, 30), place: "Pitzer's Woods", dist: 300, height: 100, yaw: Math.PI * .6 },
  { name: 'summer-culps-1845', t: minOf(7, 2, 18, 45), place: "Culp's Hill", dist: 360, height: 120, yaw: Math.PI * .8 },
  { name: 'summer-wheatfield-1900', t: minOf(7, 2, 19, 0), place: 'The Wheatfield', dist: 300, height: 90, yaw: Math.PI * .9 },
  { name: 'epilogue-bare-control', t: minOf(11, 19, 12), place: 'Evergreen Cemetery gatehouse', dist: 300, height: 50, yaw: Math.PI * .75, chapter: 'epilogue' },
];
const S = await startServer(10799), B = await launch(); const res = { before_rev: BEFORE_REV, live_gl_equals_head: git('diff', '--stat', 'HEAD', '--', GL).trim() === '', live_gl_bytes: live.length, old_gl_bytes: oldSrc.length, views: {} };
const shot = {};
for (const mode of ['after', 'before']) {
  const ctx = await B.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }); const page = await ctx.newPage();
  let served = 0; if (mode === 'before') await ctx.route(/ext\/vegetation\/gl\.mjs/, r => { served++; r.fulfill({ status: 200, contentType: 'text/javascript', headers: { 'cache-control': 'no-store' }, body: oldSrc }); });
  await page.goto(S.base, { waitUntil: 'load' });
  try {
    await enter(page, 240000); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    const gz = await (await fetch(`${S.base.replace('index.html', '')}data/gazetteer.json`)).json(), place = n => gz.places.find(p => p.name === n)?.center;
    const shaderInPage = await page.evaluate(async () => (await (await fetch('./src/ext/vegetation/gl.mjs')).text()).includes('TREE_SHADOW_FS')); res[`${mode}_page_has_new_shadow_shader`] = shaderInPage;
    for (const v of VIEWS) {
      await page.evaluate(([t, ch]) => window.btApp.theatre.setTime(t, { chapter: ch || 'battle' }), [v.t, v.chapter]); await frames(3);
      const c = place(v.place); if (!c) { res.views[v.name] = { error: 'place not in gazetteer: ' + v.place }; continue; }
      await page.evaluate(([lng, lat, o]) => { const th = window.btApp.theatre, [x, z] = th.geo.xz(lng, lat); th.controls.flyTo(th.viewFor(x, z, o), 0); }, [c.lng, c.lat, { dist: v.dist, height: v.height, yaw: v.yaw }]);
      await frames(4); await wait(page, 800); await frames(2);
      const buf = await page.screenshot({ path: path.join(OUT, `${v.name}-${mode}.png`) }); (shot[v.name] ||= {})[mode] = buf;
      res.views[v.name] ||= {}; res.views[v.name][mode] = await page.evaluate(() => { const th = window.btApp.theatre; return { sunAlt: +th.sample.sunAlt.toFixed(1), sunAz: +th.sample.sunAz.toFixed(0), cam: [Math.round(th.cam.x), Math.round(th.cam.y), Math.round(th.cam.z)] }; });
    }
    res[`${mode}_route_served`] = served;
  } catch (e) { res[`${mode}_error`] = String(e && e.stack || e).slice(0, 600); console.error(e); }
  await ctx.close();
}
// pixel comparison in a page (no image library needed)
const ctx = await B.newContext(), page = await ctx.newPage(); await page.goto('about:blank');
for (const [name, p] of Object.entries(shot)) if (p.after && p.before) {
  res.views[name].diff = await page.evaluate(async ([a, b]) => { const load = async s => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + s)).blob()), c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); return g.getImageData(0, 0, bm.width, bm.height).data; };
    const A = await load(a), Bd = await load(b), n = A.length / 4; let sum = 0, over6 = 0, over24 = 0, mA = 0, mB = 0; for (let i = 0; i < A.length; i += 4) { const ya = .2126 * A[i] + .7152 * A[i + 1] + .0722 * A[i + 2], yb = .2126 * Bd[i] + .7152 * Bd[i + 1] + .0722 * Bd[i + 2], d = Math.abs(ya - yb); sum += d; if (d > 6) over6++; if (d > 24) over24++; mA += ya; mB += yb; }
    return { meanAbsDiff: +(sum / n).toFixed(3), shareOver6: +(over6 / n).toFixed(5), shareOver24: +(over24 / n).toFixed(5), meanLumaAfter: +(mA / n).toFixed(2), meanLumaBefore: +(mB / n).toFixed(2) }; }, [p.after.toString('base64'), p.before.toString('base64')]);
  console.log(name, JSON.stringify(res.views[name].diff));
}
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();

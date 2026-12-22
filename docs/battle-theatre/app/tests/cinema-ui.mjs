// Round 2: the cinema view, the Film button and the playlist at narrow widths, the loading card and the folded vegetation notice. Pictures for a person to LOOK at; also checks the page does not scroll sideways.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-ui.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-ui'); fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(10798), B = await launch(); const res = {};
const SIZES = [{ n: 'phone', w: 390, h: 844, touch: true }, { n: 'tablet', w: 768, h: 1024, touch: true }, { n: 'desk', w: 1440, h: 900, touch: false }];
for (const z of SIZES) {
  const { ctx, page } = await open(B, S.base, { w: z.w, h: z.h, touch: z.touch, scale: 1 });
  try {
    await page.click('[data-bt-enter]'); await page.waitForTimeout(1500); await page.screenshot({ path: path.join(OUT, `${z.n}-loading.png`) });
    await page.waitForFunction(() => window.btApp && window.btApp.theatre, null, { timeout: 240000 }); await wait(page, 3000);
    await page.screenshot({ path: path.join(OUT, `${z.n}-theatre.png`) });
    await page.evaluate(() => { const th = window.btApp.theatre; th.setCinema(true); return th.playFilm(0); });
    await wait(page, 4000); await page.screenshot({ path: path.join(OUT, `${z.n}-cinema.png`) });
    await page.evaluate(() => document.getElementById('bt-cine-list').classList.add('on')); await wait(page, 800); await page.screenshot({ path: path.join(OUT, `${z.n}-cinema-chips.png`) });
    await page.evaluate(() => window.btApp.theatre.director && window.btApp.theatre.director.pause(true));
    await wait(page, 1500); await page.screenshot({ path: path.join(OUT, `${z.n}-cinema-paused.png`) });
    res[z.n] = await page.evaluate(() => ({ scrollW: document.documentElement.scrollWidth, innerW: innerWidth, bar: getComputedStyle(document.documentElement).getPropertyValue('--bar-h'), list: (() => { const l = document.getElementById('bt-cine-list'); if (!l) return null; const r = l.getBoundingClientRect(); return { x: Math.round(r.x), w: Math.round(r.width), h: Math.round(r.height), chips: l.children.length }; })() }));
    await page.evaluate(() => window.btApp.theatre.director && window.btApp.theatre.director.stop('review')); await page.evaluate(() => window.btApp.theatre.setCinema(false));
  } catch (e) { res[z.n] = { error: String(e).slice(0, 400) }; console.error(z.n, e); }
  await ctx.close();
}
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res)); await B.close(); await S.close();

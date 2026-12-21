// Round 7, item 1: before and after pictures of the per-man mark on the REAL bare frames of tests/cinema-mark-measure.mjs, painted with the product's own painter (overlay.mjs paintMark) at the centres the real overlay reported:
// <scene>-full.png (the normal mark, replayed) and <scene>-film.png (the film view's mark), each with a 3x crop of the men beside the whole frame. A check that the replay IS the real thing: the replayed full mark is compared with the
// real screenshot with the full mark (<scene>-full.png of the measure run) and the mean absolute difference over the marks' region is printed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-mark-compose.mjs <dir of the measure run> <outdir> [scene,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch } from './lib.mjs';
const IN = path.resolve(process.argv[2]), OUT = path.resolve(process.argv[3] || IN), ONLY = process.argv[4] ? process.argv[4].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(10794), B = await launch(), ctx = await B.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }), page = await ctx.newPage(); await page.goto(S.base.replace('index.html', 'styles.css'));
const scenes = fs.readdirSync(IN).filter(f => /^pts-.*\.json$/.test(f)).map(f => f.slice(4, -5)).filter(n => !ONLY || ONLY.includes(n)), res = {};
for (const sc of scenes) {
  const pts = JSON.parse(fs.readFileSync(path.join(IN, 'pts-' + sc + '.json'), 'utf8')), bare = fs.readFileSync(path.join(IN, sc + '-bare.png')).toString('base64'), real = fs.readFileSync(path.join(IN, sc + '-full.png')).toString('base64');
  const r = await page.evaluate(async ([pts, bareB, realB]) => {
    const { paintMark, FILM_MARK } = await import('/app/src/overlay.mjs'); const load = async b => { const im = new Image(); im.src = 'data:image/png;base64,' + b; await im.decode(); return im; };
    const bare = await load(bareB), real = await load(realB), W = bare.width, H = bare.height, seen = new Set(), P = []; for (let k = 0; k < pts.pts.length; k += 2) { const x = pts.pts[k] + pts.ox, y = pts.pts[k + 1] + pts.oy, key = Math.round(x * 2) + ',' + Math.round(y * 2); if (!seen.has(key)) { seen.add(key); P.push([x, y]); } }
    const halo = (c, w) => { c.setLineDash([]); c.strokeStyle = 'rgba(8,10,18,.6)'; c.lineWidth = w; c.stroke(); c.lineWidth = 1.4; };
    const paint = F => { const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d', { willReadFrequently: true }); c.drawImage(bare, 0, 0); const r = F ? F.r : 3; c.beginPath(); for (const [x, y] of P) { c.moveTo(x, y - r); c.lineTo(x + r * .95, y + r * .8); c.lineTo(x - r * .95, y + r * .8); c.closePath(); } paintMark(c, F, halo); return cv; };
    const full = paint(null), film = paint(FILM_MARK);
    // the replay against the real frame, over the pixels within 4 px of a mark
    const rc = document.createElement('canvas'); rc.width = W; rc.height = H; const rg = rc.getContext('2d', { willReadFrequently: true }); rg.drawImage(real, 0, 0); const A = rg.getImageData(0, 0, W, H).data, Bf = full.getContext('2d').getImageData(0, 0, W, H).data, bg = (() => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bare, 0, 0); return g.getImageData(0, 0, W, H).data; })();
    let sum = 0, n = 0, base = 0; for (const [x, y] of P) for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { const X = Math.round(x) + dx, Y = Math.round(y) + dy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const i = (Y * W + X) * 4; sum += (Math.abs(A[i] - Bf[i]) + Math.abs(A[i + 1] - Bf[i + 1]) + Math.abs(A[i + 2] - Bf[i + 2])) / 3; base += (Math.abs(A[i] - bg[i]) + Math.abs(A[i + 1] - bg[i + 1]) + Math.abs(A[i + 2] - bg[i + 2])) / 3; n++; }
    // the crop: the densest 220 x 124 window of marks, 3x
    let best = [0, 0, -1]; for (let wy = 60; wy < H - 124; wy += 20) for (let wx = 0; wx < W - 220; wx += 20) { let c = 0; for (const [x, y] of P) if (x >= wx && x < wx + 220 && y >= wy && y < wy + 124) c++; if (c > best[2]) best = [wx, wy, c]; }
    const sheet = document.createElement('canvas'); sheet.width = 660 * 2 + 10; sheet.height = 372 * 2 + 10; const sc = sheet.getContext('2d'); sc.fillStyle = '#000'; sc.fillRect(0, 0, sheet.width, sheet.height); sc.imageSmoothingEnabled = false;
    sc.drawImage(bare, best[0], best[1], 220, 124, 0, 0, 660, 372); sc.drawImage(full, best[0], best[1], 220, 124, 670, 0, 660, 372); sc.drawImage(film, best[0], best[1], 220, 124, 670, 382, 660, 372); sc.drawImage(real, best[0], best[1], 220, 124, 0, 382, 660, 372);
    return { full: full.toDataURL('image/png'), film: film.toDataURL('image/png'), sheet: sheet.toDataURL('image/png'), marks: P.length, replayVsRealMeanAbs: +(sum / n).toFixed(2), realVsBareMeanAbs: +(base / n).toFixed(2), crop: best };
  }, [pts, bare, real]);
  for (const k of ['full', 'film', 'sheet']) fs.writeFileSync(path.join(OUT, `${sc}-${k === 'sheet' ? 'crops' : 'replay-' + k}.png`), Buffer.from(r[k].split(',')[1], 'base64'));
  res[sc] = { marks: r.marks, replayVsRealMeanAbs: r.replayVsRealMeanAbs, realVsBareMeanAbs: r.realVsBareMeanAbs, crop: r.crop }; console.log(sc, JSON.stringify(res[sc]));
}
fs.writeFileSync(path.join(OUT, 'compose.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();

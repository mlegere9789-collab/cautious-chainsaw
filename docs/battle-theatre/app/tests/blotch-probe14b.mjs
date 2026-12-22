// Round 14: which vegetation unit lies under a pale patch of the frame `mass-cemetery-ridge` (3 July 12:50)? The camera of that shot is set, the pixels of the patches are unprojected to the terrain, and the unit the layer picks there
// (its class, crop, stage, colour, outline) is printed with the other units within 60 m.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/blotch-probe14b.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/blotch-probe14b'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(+(process.env.PORT || 10871)), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); const res = {};
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [minOf(7, 3, 12, 50)]); await frames(3);
  await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === 'us-2c-2d-hall-19ma'); const v = th.viewFor(st.cx[k], st.cz[k], { dist: 650, height: 220, yaw: st.ch[k] + Math.PI * .5 }); v.fov = 34; th.controls.flyTo(v, 0); });
  await frames(6); await wait(page, 1200); await frames(3);
  res.picks = await page.evaluate((pix) => {
    const th = window.btApp.theatre, cam = th.cam, vp = Array.from(cam.vp), out = [];
    const inv = (m) => { const a = m, b = new Array(16); const s0 = a[0]*a[5]-a[4]*a[1], s1 = a[0]*a[9]-a[8]*a[1], s2 = a[0]*a[13]-a[12]*a[1], s3 = a[4]*a[9]-a[8]*a[5], s4 = a[4]*a[13]-a[12]*a[5], s5 = a[8]*a[13]-a[12]*a[9], c5 = a[10]*a[15]-a[14]*a[11], c4 = a[6]*a[15]-a[14]*a[7], c3 = a[6]*a[11]-a[10]*a[7], c2 = a[2]*a[15]-a[14]*a[3], c1 = a[2]*a[11]-a[10]*a[3], c0 = a[2]*a[7]-a[6]*a[3]; const id = 1/(s0*c5 - s1*c4 + s2*c3 + s3*c2 - s4*c1 + s5*c0);
      b[0]=(a[5]*c5-a[9]*c4+a[13]*c3)*id; b[1]=(-a[1]*c5+a[9]*c2-a[13]*c1)*id; b[2]=(a[1]*c4-a[5]*c2+a[13]*c0)*id; b[3]=(-a[1]*c3+a[5]*c1-a[9]*c0)*id; b[4]=(-a[4]*c5+a[8]*c4-a[12]*c3)*id; b[5]=(a[0]*c5-a[8]*c2+a[12]*c1)*id; b[6]=(-a[0]*c4+a[4]*c2-a[12]*c0)*id; b[7]=(a[0]*c3-a[4]*c1+a[8]*c0)*id;
      b[8]=(a[7]*s5-a[11]*s4+a[15]*s3)*id; b[9]=(-a[3]*s5+a[11]*s2-a[15]*s1)*id; b[10]=(a[3]*s4-a[7]*s2+a[15]*s0)*id; b[11]=(-a[3]*s3+a[7]*s1-a[11]*s0)*id; b[12]=(-a[6]*s5+a[10]*s4-a[14]*s3)*id; b[13]=(a[2]*s5-a[10]*s2+a[14]*s1)*id; b[14]=(-a[2]*s4+a[6]*s2-a[14]*s0)*id; b[15]=(a[2]*s3-a[6]*s1+a[10]*s0)*id; return b; };
    const I = inv(vp), mul = (m, v) => { const x = m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+m[12]*v[3], y = m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+m[13]*v[3], z = m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+m[14]*v[3], w = m[3]*v[0]+m[7]*v[1]+m[11]*v[2]+m[15]*v[3]; return [x/w, y/w, z/w]; };
    const W = 1440, H = 900, T = th.T;
    for (const [px, py] of pix) {
      const nx = (px / W) * 2 - 1, ny = 1 - (py / H) * 2, p0 = mul(I, [nx, ny, -1, 1]), p1 = mul(I, [nx, ny, 1, 1]); let hit = null;
      for (let s = 0; s <= 4000; s++) { const f = s / 4000, x = p0[0] + (p1[0] - p0[0]) * f, y = p0[1] + (p1[1] - p0[1]) * f, z = p0[2] + (p1[2] - p0[2]) * f; if (y <= T.h(x, z)) { hit = [x, z]; break; } }
      const unit = hit && th.vegetation.pick ? th.vegetation.pick(hit[0], hit[1]) : null; out.push({ pixel: [px, py], ground: hit && hit.map(Math.round), pick: unit && JSON.parse(JSON.stringify(unit, (k, v) => (typeof v === 'object' && v && v.length > 40 ? undefined : v))) });
    }
    return out;
  }, [[790, 615], [915, 595], [470, 330], [150, 460]]);
} catch (e) { res.err = String(e && e.stack || e).slice(0, 800); }
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res).slice(0, 3000)); await ctx.close(); await B.close(); await S.close();

// Round 11 (DEC-CIN11-5, gap G4): the ground beyond the loaded ground. The apron is the renderer's clamped height carried outward (what the figures there have always stood on) with a relief that fades in beyond 1.5 km; the mesh covers every
// cell outside the box, none inside, with no gap and no overlap; the colour pattern is in the shader and the switch and the notice are in the panel.
//   node --test docs/battle-theatre/app/tests/cinema11-apron.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { APRON, apronHeight, axisLines, buildApron, outside, APRON_NOTICE } from '../src/ext/vegetation/apron.mjs';
const W = 6160, H = 6120, h = (x, z) => 30 + 20 * Math.sin(Math.max(-W / 2, Math.min(W / 2, x)) / 900) * Math.cos(Math.max(-H / 2, Math.min(H / 2, z)) / 700);       // a clamped height, as T.h is
test('the lines of an axis: strictly increasing, from -half - extent to half + extent, a line on each edge of the box, the first step outside is the near step, the steps grow by the factor', () => {
  const xs = axisLines(W / 2); for (let i = 1; i < xs.length; i++) assert.ok(xs[i] > xs[i - 1]); assert.ok(xs[0] < -W / 2 - APRON.extent + 1 && xs[xs.length - 1] > W / 2 + APRON.extent - 1);
  assert.ok(xs.some(x => Math.abs(x + W / 2) < 1e-9) && xs.some(x => Math.abs(x - W / 2) < 1e-9)); const i = xs.findIndex(x => Math.abs(x - W / 2) < 1e-9); assert.ok(Math.abs(xs[i + 1] - xs[i] - APRON.near) < 1e-9); assert.ok(Math.abs((xs[i + 3] - xs[i + 2]) / (xs[i + 2] - xs[i + 1]) - APRON.grow) < 1e-9);
});
test('the ring covers every cell outside the box and none wholly inside it: area equals the grid minus the box, no overlap', () => {
  const A = buildApron(W, H, h), xs = axisLines(W / 2), zs = axisLines(H / 2); let area = 0, inside = 0;
  for (let t = 0; t < A.tris; t++) { const p = [0, 1, 2].map(k => A.idx[t * 3 + k] * 3), x = [0, 1, 2].map(k => A.verts[p[k]]), z = [0, 1, 2].map(k => A.verts[p[k] + 2]); area += Math.abs((x[1] - x[0]) * (z[2] - z[0]) - (x[2] - x[0]) * (z[1] - z[0])) / 2; const cx = (x[0] + x[1] + x[2]) / 3, cz = (z[0] + z[1] + z[2]) / 3; if (Math.abs(cx) < W / 2 - 1 && Math.abs(cz) < H / 2 - 1) inside++; }
  const full = (xs[xs.length - 1] - xs[0]) * (zs[zs.length - 1] - zs[0]); assert.ok(Math.abs(area - (full - W * H)) / full < 1e-6, `${area} vs ${full - W * H}`); assert.equal(inside, 0, 'no triangle inside the box'); assert.ok(A.tris > 8000 && A.tris < 60000, 'triangles: ' + A.tris);
});
test('the height is the clamped height of the ground up to 1.5 km out (the figures there stand on it), the relief fades in to its amplitude and no further, and the vertices on the box edge carry the box\'s own height', () => {
  assert.equal(apronHeight(h, W / 2 + 700, 100, W, H), h(W / 2 + 700, 100)); assert.equal(apronHeight(h, -W / 2 - 1000, -H / 2 - 900, W, H), h(-W / 2 - 1000, -H / 2 - 900));
  let mx = 0, mn = 1e9; for (let i = 0; i < 400; i++) { const x = W / 2 + 4000 + i * 4.5, z = -H / 2 - 4400 + i * 7, d = apronHeight(h, x, z, W, H) - h(x, z); mx = Math.max(mx, d); mn = Math.min(mn, d); } assert.ok(mx <= APRON.reliefAmp * 1.5 + 1e-9 && mn >= -APRON.reliefAmp * 1.5 - 1e-9 && mx - mn > 3, `relief ${mn}..${mx}`);
  const A = buildApron(W, H, h); let edge = 0; for (let v = 0; v < A.verts.length; v += 3) if (Math.abs(Math.abs(A.verts[v]) - W / 2) < 1e-6 && Math.abs(A.verts[v + 2]) <= H / 2) { edge++; assert.ok(Math.abs(A.verts[v + 1] - h(A.verts[v], A.verts[v + 2])) < 1e-4); } assert.ok(edge > 50);
  assert.ok(APRON.reliefAmp <= 30 && APRON.reliefAmp >= 10, 'a gentle relief: 10 to 30 m at most (the data decides the real one)'); assert.equal(outside(0, 0, W, H), 0); assert.ok(Math.abs(outside(W / 2 + 300, H / 2 + 400, W, H) - 500) < 1e-9);
});
test('the layer draws it before the ground cover, behind its switch, marked in the panel, and carries nothing else on it', () => {
  const gl = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8'), ix = fs.readFileSync(new URL('../src/ext/vegetation/index.mjs', import.meta.url), 'utf8');
  assert.ok(gl.indexOf('this.P.apron') < gl.indexOf('if (o.ground && this.decals.triangles)')); assert.match(gl, /apron: true/); assert.match(gl, /o\.apron !== false && this\.apron && !o\.overlay/); assert.match(ix, /veg-apron/); assert.match(ix, /APRON_NOTICE/);
  assert.match(APRON_NOTICE, /Plausible-procedural: no record; no tree, road or structure/);
});

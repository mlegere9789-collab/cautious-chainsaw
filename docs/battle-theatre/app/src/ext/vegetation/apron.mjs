// THE GROUND BEYOND THE LOADED GROUND (round 11, DEC-CIN11-5, gap G4). The terrain of the product is the 6.16 by 6.12 km of the loaded height field; its edge is a cliff over nothing, and the first day's western units (Heth's division on and
// beyond Herr Ridge, the Chambersburg Pike approach) and every column that marches in from outside stand in the void. The apron is a ring of ground round it: the SAME clamped height the figures already stand on outside the box (the renderer
// clamps its height lookups at the edge, on the CPU and on the GPU: a man outside the box has always stood at the edge height), so nothing moves; plus, beyond 1.5 km, a gentle relief that fades in (plausible-procedural, no record). Its colour is the
// colour of the edge texel of the aerial near the edge and a procedural field / pasture / wood pattern farther out. It carries no tree, no ground cover, no road and no structure; the notice of the layer says so and a switch turns it off.
// Pure functions, no GPU.
import { clamp } from './model.mjs';
export const APRON = Object.freeze({ extent: 6000, near: 40, grow: 1.12, inside: 60, reliefFrom: 1500, reliefFull: 4000, reliefAmp: 22 });
const fr = x => x - Math.floor(x), h2 = (i, j, s) => fr(Math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453);
function vnoise(x, z, s) { const i = Math.floor(x), j = Math.floor(z), fx = x - i, fz = z - j, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz); return (h2(i, j, s) * (1 - u) + h2(i + 1, j, s) * u) * (1 - v) + (h2(i, j + 1, s) * (1 - u) + h2(i + 1, j + 1, s) * u) * v; }
/** how far (m) a point is outside the box (0 inside) */
export const outside = (x, z, W, H) => Math.hypot(Math.max(Math.abs(x) - W / 2, 0), Math.max(Math.abs(z) - H / 2, 0));
/** the height of the apron at (x, z): the clamped height of the ground plus the relief that fades in far out */
export function apronHeight(h, x, z, W, H, o = APRON) {
  const d = outside(x, z, W, H), t = clamp((d - o.reliefFrom) / (o.reliefFull - o.reliefFrom), 0, 1), s = t * t * (3 - 2 * t);
  return h(x, z) + (s > 0 ? o.reliefAmp * s * ((vnoise(x * 0.0011, z * 0.0011, 3) - 0.5) * 2 + (vnoise(x * 0.0043, z * 0.0043, 9) - 0.5)) : 0);
}
/** the grid lines of one axis: from -half - extent to half + extent, geometric outside the box (near, grown by grow), `inside` metres apart over the box */
export function axisLines(half, o = APRON) {
  const out = []; let d = 0, step = o.near; const side = []; while (d < o.extent) { d += step; side.push(d); step *= o.grow; }
  for (const k of side.slice().reverse()) out.push(-half - k); const n = Math.max(1, Math.round(2 * half / o.inside)); for (let i = 0; i <= n; i++) out.push(-half + 2 * half * i / n); for (const k of side) out.push(half + k); return out;
}
/** { verts: Float32Array (x, y, z per vertex), idx: Uint32Array, tris } the ring: every cell of the grid except the cells that lie wholly inside the box; `h` = (x, z) => ground height (the renderer's clamped T.h) */
export function buildApron(W, H, h, o = APRON) {
  const xs = axisLines(W / 2, o), zs = axisLines(H / 2, o), nx = xs.length, nz = zs.length, verts = new Float32Array(nx * nz * 3), eps = 1e-3;
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const p = (j * nx + i) * 3; verts[p] = xs[i]; verts[p + 2] = zs[j]; verts[p + 1] = apronHeight(h, xs[i], zs[j], W, H, o); }
  const idx = []; const inBox = (a, b, half) => a >= -half - eps && b <= half + eps;
  for (let j = 0; j + 1 < nz; j++) for (let i = 0; i + 1 < nx; i++) { if (inBox(xs[i], xs[i + 1], W / 2) && inBox(zs[j], zs[j + 1], H / 2)) continue; const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1; idx.push(a, c, b, b, c, d); }
  return { verts, idx: Uint32Array.from(idx), tris: idx.length / 3, nx, nz };
}
export const APRON_NOTICE = 'Ground beyond the loaded terrain: the height of the edge carried outward (the height the figures there have always stood on), a gentle relief beyond 1.5 km and a pattern of field parcels (pasture, hay, stubble, crop, ploughed ground), hedgerow lines and woodlots for the colour (the edge colour of the aerial, averaged, holds only for the first 60 m, where it blends in). Plausible-procedural: no record; no tree, road or structure is drawn on it, and no parcel, hedge or wood is a place of 1863.';

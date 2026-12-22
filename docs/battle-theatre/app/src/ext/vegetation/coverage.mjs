// The feather of the ground cover (round 10, DEC-CIN10-7, gap G6). Pure functions, no GPU. The fields and woodlot floors of the layer are drawn as polygons with the hard edge of the unit's outline. The edge stays where the data puts it; what changes is how the colour
// meets the ground beside it: inside the outline the cover's opacity rises from 0 at the outline to 1 about 10 m in. How deep inside a fragment is comes from a coverage raster of the UNION of the ground-cover outlines (so that two grounds that touch do not
// feather into each other, only the outer edge of the cover does), 4 m cells, blurred by three box passes of one cell (about 12 m); the outline is where the blurred coverage is one half. Nothing outside an outline is ever drawn, no colour, state or outline is changed,
// and the tier overlay (which paints the polygons in the colour of their tier) turns the feather off. Plausible-procedural, marked in the layer's notice.
import { clamp } from './model.mjs';
export const FEATHER = Object.freeze({ cell: 4, passes: 3, radius: 1, edge0: 0.5, edge1: 0.95, classes: Object.freeze(['field', 'wheatfield', 'cleared', 'marsh', 'boulder', 'yard', 'orchard', 'scatter', 'woods']) });
/** the shader's smoothstep(edge0, edge1, cov), cov in 0..1 */
export function featherAlpha(cov) { const t = clamp((cov - FEATHER.edge0) / (FEATHER.edge1 - FEATHER.edge0), 0, 1); return t * t * (3 - 2 * t); }
/** { tex: Uint8Array(nx * nz) (0..255), nx, nz, x0, z0, W, H, cell }; model.units[].rings (x, z pairs after project), even-odd over all rings of a unit */
export function buildCoverage(model, project, ground, o = FEATHER) {
  const cell = o.cell, W = ground.W, H = ground.H, nx = Math.ceil(W / cell), nz = Math.ceil(H / cell), x0 = -W / 2, z0 = -H / 2, tex = new Uint8Array(nx * nz), classes = o.classes;
  for (const u of model.units) {
    if (!classes.includes(u.cls) || !u.rings || !u.rings.length) continue;
    const edges = []; let zmin = 1e18, zmax = -1e18;
    for (const r of u.rings) { const n = r.length / 2; if (n < 3) continue; const P = []; for (let i = 0; i < r.length; i += 2) P.push(project(r[i], r[i + 1])); for (let i = 0; i < n; i++) { const A = P[i], B = P[(i + 1) % n]; if (A[1] === B[1]) continue; edges.push(A[1] < B[1] ? [A[0], A[1], B[0], B[1]] : [B[0], B[1], A[0], A[1]]); zmin = Math.min(zmin, A[1], B[1]); zmax = Math.max(zmax, A[1], B[1]); } }
    if (!edges.length) continue;
    const j0 = clamp(Math.floor((zmin - z0) / cell), 0, nz - 1), j1 = clamp(Math.floor((zmax - z0) / cell), 0, nz - 1);
    for (let j = j0; j <= j1; j++) {
      const z = z0 + (j + 0.5) * cell, xs = []; for (const [ax, az, bx, bz] of edges) if (z >= az && z < bz) xs.push(ax + (bx - ax) * (z - az) / (bz - az)); if (xs.length < 2) continue; xs.sort((a, b) => a - b);
      for (let k = 0; k + 1 < xs.length; k += 2) { const i0 = clamp(Math.ceil((xs[k] - x0) / cell - 0.5), 0, nx), i1 = clamp(Math.floor((xs[k + 1] - x0) / cell - 0.5), -1, nx - 1); for (let i = i0; i <= i1; i++) tex[j * nx + i] = 255; }
    }
  }
  // blur: separable box of radius o.radius cells, o.passes times (float rows, rounded at the end)
  const a = Float32Array.from(tex), b = new Float32Array(a.length), r = o.radius, w = 2 * r + 1;
  for (let p = 0; p < o.passes; p++) {
    for (let j = 0; j < nz; j++) { const row = j * nx; for (let i = 0; i < nx; i++) { let s = 0; for (let d = -r; d <= r; d++) { const q = i + d; s += q < 0 || q >= nx ? 0 : a[row + q]; } b[row + i] = s / w; } }
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { let s = 0; for (let d = -r; d <= r; d++) { const q = j + d; s += q < 0 || q >= nz ? 0 : b[q * nx + i]; } a[j * nx + i] = s / w; }
  }
  for (let i = 0; i < tex.length; i++) tex[i] = Math.round(a[i]);
  return { tex, nx, nz, x0, z0, W, H, cell };
}

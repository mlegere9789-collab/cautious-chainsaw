// The geometry of the vegetation layer, as pure functions (tested in node, no GPU): the draped ground-cover mesh of every unit (its outline cut into triangles no longer than a few
// tens of metres, so that the shader can lay each vertex on the terrain) and the trees of every unit, sorted into square chunks of the ground so that the page can draw only what
// the camera can see and thin what is far. Nothing here draws a tree where the Warren outline has none, and no tree that the data does not give a unit.
import { triangulate } from '../../structures/geom.mjs';
import { placeTrees } from './model.mjs';

export const LAYER = { field: 0, wheatfield: 0, cleared: 1, marsh: 1, boulder: 1, yard: 1, orchard: 2, scatter: 3, woods: 3 };
export const CHUNK_M = 250;
export const TREE_STRIDE = 9;        // floats per tree: x, z, height, crown radius, species, seed, strip draw, shape, unit

/** longest-edge bisection of one triangle (x,z pairs) until every edge is at most maxEdge metres; the pieces are pushed on out */
export function splitTriangle(ax, az, bx, bz, cx, cz, maxEdge, out) {
  const stack = [ax, az, bx, bz, cx, cz], max2 = maxEdge * maxEdge;
  while (stack.length) {
    const z3 = stack.pop(), x3 = stack.pop(), z2 = stack.pop(), x2 = stack.pop(), z1 = stack.pop(), x1 = stack.pop();
    const d12 = (x2 - x1) ** 2 + (z2 - z1) ** 2, d23 = (x3 - x2) ** 2 + (z3 - z2) ** 2, d31 = (x1 - x3) ** 2 + (z1 - z3) ** 2, m = Math.max(d12, d23, d31);
    if (m <= max2 || stack.length > 4000) { out.push(x1, z1, x2, z2, x3, z3); continue; }
    if (m === d12) { const mx = (x1 + x2) / 2, mz = (z1 + z2) / 2; stack.push(x1, z1, mx, mz, x3, z3, mx, mz, x2, z2, x3, z3); }
    else if (m === d23) { const mx = (x2 + x3) / 2, mz = (z2 + z3) / 2; stack.push(x2, z2, mx, mz, x1, z1, mx, mz, x3, z3, x1, z1); }
    else { const mx = (x3 + x1) / 2, mz = (z3 + z1) / 2; stack.push(x3, z3, mx, mz, x2, z2, mx, mz, x1, z1, x2, z2); }
  }
}

const clipPlane = (pts, axis, val, keepGreater) => {                                     // Sutherland-Hodgman against one half-plane: pts is a flat [x, z, x, z ...] list
  const out = []; const n = pts.length / 2; if (!n) return out;
  const inside = (x, z) => ((axis === 0 ? x : z) >= val) === keepGreater || (axis === 0 ? x : z) === val;
  let px = pts[2 * n - 2], pz = pts[2 * n - 1], pin = inside(px, pz);
  for (let i = 0; i < n; i++) {
    const x = pts[2 * i], z = pts[2 * i + 1], cin = inside(x, z);
    if (cin !== pin) { const d = axis === 0 ? x - px : z - pz, f = d === 0 ? 0 : (val - (axis === 0 ? px : pz)) / d; out.push(px + (x - px) * f, pz + (z - pz) * f); }
    if (cin) out.push(x, z); px = x; pz = z; pin = cin;
  }
  return out;
};
/** the part of a polygon (flat x, z list) inside the rectangle, as a flat list (possibly with zero-width bridges where the polygon leaves and re-enters) */
export const clipRect = (pts, x0, z0, x1, z1) => clipPlane(clipPlane(clipPlane(clipPlane(pts, 0, x0, true), 0, x1, false), 1, z0, true), 1, z1, false);
const area2 = pts => { let a = 0; const n = pts.length / 2; for (let i = 0; i < n; i++) { const j = (i + 1) % n; a += pts[2 * i] * pts[2 * j + 1] - pts[2 * j] * pts[2 * i + 1]; } return a / 2; };

// The shortest edge the cover refinement may split (an edge is split only when it is longer than twice this). Round 15 used 3 (nothing under 6 m was split): over a 6 m scarp the 6 m cover triangles stood up to 5 m under the ground
// (software-GL review 2026-12-24, frames g6-steep-cover: wedges of terrain through the cover; measured over the 100 m round the two scarp places: ground above the cover plane up to 5.06 m and 2.93 m, 3.4 and 2.3 percent of the samples).
// With 1.2 the third round may cut a 3 m edge: the same samples stand at most 0.94 m and 0.08 m above the plane (0.4 and 0.1 percent), for 8.3 percent more cover triangles (944,480 to 1,023,251; the trees draw 1.2 to 7.8 million a frame).
export const REFINE_MIN_EDGE = 1.2;
/**
 * Round 15 (DEC-CIN15-4): the cover follows the ground where the ground bends inside a square, WITHOUT cracks. `tri` is a flat list of triangles (x, z pairs) from index `from`; up to `rounds` times,
 * an EDGE is split at its middle when the ground height there departs from the straight line between its two ends by more than `tol` metres, or when a triangle that has it as its longest edge departs from
 * the ground at seven interior points by more than `tol` (the edge is then "forced"). Whether an edge is split is a function of the edge alone (its two ends, and the set of forced edges), so the two triangles
 * on either side of it agree and no T-junction opens; each triangle is cut by the pattern of its split edges (1: two triangles, 2: three, 3: four). No edge shorter than 2 x `minEdge` is split. The result replaces
 * tri[from..]. Pure: no GPU, no data; `height(x, z)` is the terrain's height function.
 */
export function refineCover(tri, from, height, tol = 0.25, minEdge = 3, rounds = 3) {
  const W = [[1 / 3, 1 / 3, 1 / 3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]], MINL2 = 4 * minEdge * minEdge;
  const key = (x1, z1, x2, z2) => { const a = x1 < x2 || (x1 === x2 && z1 <= z2); return a ? x1 + ',' + z1 + ',' + x2 + ',' + z2 : x2 + ',' + z2 + ',' + x1 + ',' + z1; };
  let cur = tri.slice(from);
  for (let round = 0; round < rounds; round++) {
    const forced = new Set(), memo = new Map();
    const edgeSplit = (x1, z1, x2, z2) => {                                    // by the edge alone: long enough and its middle is off the straight line
      if ((x2 - x1) ** 2 + (z2 - z1) ** 2 <= MINL2) return false; const k = key(x1, z1, x2, z2); let v = memo.get(k);
      if (v === undefined) { v = forced.has(k) || Math.abs(height((x1 + x2) / 2, (z1 + z2) / 2) - (height(x1, z1) + height(x2, z2)) / 2) > tol; memo.set(k, v); } return v;
    };
    for (let k = 0; k < cur.length; k += 6) {                                  // pass 1: triangles that bend inside force their longest edge
      const x1 = cur[k], z1 = cur[k + 1], x2 = cur[k + 2], z2 = cur[k + 3], x3 = cur[k + 4], z3 = cur[k + 5];
      const d12 = (x2 - x1) ** 2 + (z2 - z1) ** 2, d23 = (x3 - x2) ** 2 + (z3 - z2) ** 2, d31 = (x1 - x3) ** 2 + (z1 - z3) ** 2, m = Math.max(d12, d23, d31); if (m <= MINL2) continue;
      const h1 = height(x1, z1), h2 = height(x2, z2), h3 = height(x3, z3); let dev = 0;
      for (const b of W) { const e = Math.abs(height(b[0] * x1 + b[1] * x2 + b[2] * x3, b[0] * z1 + b[1] * z2 + b[2] * z3) - (b[0] * h1 + b[1] * h2 + b[2] * h3)); if (e > dev) dev = e; }
      if (dev > tol) forced.add(m === d12 ? key(x1, z1, x2, z2) : m === d23 ? key(x2, z2, x3, z3) : key(x3, z3, x1, z1));
    }
    const out = []; let changed = false;
    for (let k = 0; k < cur.length; k += 6) {                                  // pass 2: cut each triangle by the pattern of its split edges
      const ax = cur[k], az = cur[k + 1], bx = cur[k + 2], bz = cur[k + 3], cx = cur[k + 4], cz = cur[k + 5];
      const sAB = edgeSplit(ax, az, bx, bz), sBC = edgeSplit(bx, bz, cx, cz), sCA = edgeSplit(cx, cz, ax, az), n = (sAB ? 1 : 0) + (sBC ? 1 : 0) + (sCA ? 1 : 0);
      if (!n) { out.push(ax, az, bx, bz, cx, cz); continue; } changed = true;
      const abx = (ax + bx) / 2, abz = (az + bz) / 2, bcx = (bx + cx) / 2, bcz = (bz + cz) / 2, cax = (cx + ax) / 2, caz = (cz + az) / 2;
      if (n === 3) out.push(ax, az, abx, abz, cax, caz, abx, abz, bx, bz, bcx, bcz, cax, caz, bcx, bcz, cx, cz, abx, abz, bcx, bcz, cax, caz);
      else if (n === 1) { if (sAB) out.push(ax, az, abx, abz, cx, cz, abx, abz, bx, bz, cx, cz); else if (sBC) out.push(bx, bz, bcx, bcz, ax, az, bcx, bcz, cx, cz, ax, az); else out.push(cx, cz, cax, caz, bx, bz, cax, caz, ax, az, bx, bz); }
      else {                                                                  // two split edges: the corner they share is cut off, the rest (a quadrilateral) is cut by its shorter diagonal
        const quad = (px, pz, mx, mz, nx, nz, qx, qz) => { const d1 = (nx - px) ** 2 + (nz - pz) ** 2, d2 = (qx - mx) ** 2 + (qz - mz) ** 2; if (d1 <= d2) out.push(px, pz, mx, mz, nx, nz, px, pz, nx, nz, qx, qz); else out.push(px, pz, mx, mz, qx, qz, mx, mz, nx, nz, qx, qz); };
        if (sAB && sBC) { out.push(abx, abz, bx, bz, bcx, bcz); quad(ax, az, abx, abz, bcx, bcz, cx, cz); }         // corner B
        else if (sBC && sCA) { out.push(bcx, bcz, cx, cz, cax, caz); quad(bx, bz, bcx, bcz, cax, caz, ax, az); }    // corner C
        else { out.push(cax, caz, ax, az, abx, abz); quad(cx, cz, cax, caz, abx, abz, bx, bz); }                    // corner A
      }
    }
    cur = out; if (!changed) break;
  }
  tri.length = from; for (let k = 0; k < cur.length; k++) tri.push(cur[k]);
}

/**
 * The ground-cover mesh: vertices (x, z, unit index, layer) in triples, non-indexed. Every outline is laid over a lattice of squares fixed to the ground (opts.cell metres, default 40):
 * a square wholly inside the outline is two triangles; a square the outline passes through is cut along it, and the cut piece is triangulated and checked (the triangles must add up to the
 * piece). A piece the ear clipping cannot do exactly (the outline leaves the square and comes back, so the piece has zero-width bridges) is made again from the triangles of the whole outline,
 * each clipped to the square (every part convex, fanned without any guess). So no triangle is longer than a square, what is covered is the outline and nothing else, and the shader lays each
 * vertex on the terrain. `project(lng, lat) -> [x, z]`. notClean counts the squares made by the second way.
 */
// Round 14 (DEC-CIN14-3): the squares are 12 m (they were 40 m). A decal is a plane between its vertices, lifted over the height field there; the terrain the renderer draws is the height field itself, so a ridge or a swell inside a 40 m square rose through the cover
// (measured over the central 3.6 km: 5 percent of the ground more than 0.6 m above the plane of its square, 1 percent more than 1.3 m, against a lift of 0.03 m + 0.0011 m per metre of distance) and showed the pale base of the terrain in patches with the outline of the swell: the pale blotches of rounds 11 to 13.
// At 12 m the plane is within 0.14 m of the ground for 95 percent of it (0.32 m for 99 percent); the rest is lifted by the curvature of the ground in the vertex shader (gl.mjs DECAL_VS).
export function buildDecals(model, project, opts = {}) {
  const C = opts.cell || 12, tri = [], units = model.units, per = new Int32Array(units.length); let bad = 0, n = 0;
  const triAreaOf = (p, tr) => { let s = 0; for (let k = 0; k < tr.length; k += 3) { const A = p[tr[k]], B = p[tr[k + 1]], D = p[tr[k + 2]]; s += Math.abs((B[0] - A[0]) * (D[1] - A[1]) - (D[0] - A[0]) * (B[1] - A[1])) / 2; } return s; };
  for (let u = 0; u < units.length; u++) {
    const r = units[u].rings[0], pts = new Float64Array(r.length); let a = 1e9, b = 1e9, c = -1e9, d = -1e9;
    for (let k = 0; k < r.length; k += 2) { const p = project(r[k], r[k + 1]); pts[k] = p[0]; pts[k + 1] = p[1]; if (p[0] < a) a = p[0]; if (p[0] > c) c = p[0]; if (p[1] < b) b = p[1]; if (p[1] > d) d = p[1]; }
    const ring = Array.from(pts), i0 = Math.floor(a / C), i1 = Math.floor(c / C), j0 = Math.floor(b / C), j1 = Math.floor(d / C), before = tri.length;
    // the cells an edge passes through (a superset: the cells of its bounding box); a cell with no edge is wholly inside or wholly outside
    const nx = i1 - i0 + 1, ny = j1 - j0 + 1, edge = new Uint8Array(nx * ny), np = pts.length / 2;
    for (let k = 0; k < np; k++) { const k2 = (k + 1) % np, ex0 = Math.min(pts[2 * k], pts[2 * k2]), ex1 = Math.max(pts[2 * k], pts[2 * k2]), ez0 = Math.min(pts[2 * k + 1], pts[2 * k2 + 1]), ez1 = Math.max(pts[2 * k + 1], pts[2 * k2 + 1]);
      for (let j = Math.floor(ez0 / C); j <= Math.floor(ez1 / C); j++) for (let i = Math.floor(ex0 / C); i <= Math.floor(ex1 / C); i++) edge[(j - j0) * nx + (i - i0)] = 1; }
    // the outline in triangles, made only when a square needs them
    let whole = null;
    const wholeTris = () => { if (!whole) { const pr = []; for (let k = 0; k < np; k++) pr.push([pts[2 * k], pts[2 * k + 1]]); const T = triangulate(pr); whole = { pr, tris: T.tris }; } return whole; };
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const X0 = i * C, Z0 = j * C, X1 = X0 + C, Z1 = Z0 + C;
      if (!edge[(j - j0) * nx + (i - i0)]) {
        const cx = X0 + C / 2, cz = Z0 + C / 2; let inside = false; for (let p = 0, q = np - 1; p < np; q = p++) if ((pts[2 * p + 1] > cz) !== (pts[2 * q + 1] > cz) && cx < (pts[2 * q] - pts[2 * p]) * (cz - pts[2 * p + 1]) / (pts[2 * q + 1] - pts[2 * p + 1]) + pts[2 * p]) inside = !inside;
        if (inside) tri.push(X0, Z0, X1, Z0, X1, Z1, X0, Z0, X1, Z1, X0, Z1);
        continue;
      }
      const q = clipRect(ring, X0, Z0, X1, Z1); if (q.length < 6) continue; const A = Math.abs(area2(q)); if (A < 0.25) continue;
      if (A > C * C * 0.9999) { tri.push(X0, Z0, X1, Z0, X1, Z1, X0, Z0, X1, Z1, X0, Z1); continue; }
      const qp = []; for (let k = 0; k < q.length; k += 2) qp.push([q[k], q[k + 1]]);
      const t = triangulate(qp);
      if (t.ok && Math.abs(triAreaOf(qp, t.tris) - A) <= 1e-4 * A + 1e-6) { for (let k = 0; k < t.tris.length; k += 3) { const A1 = qp[t.tris[k]], B1 = qp[t.tris[k + 1]], C1 = qp[t.tris[k + 2]]; tri.push(A1[0], A1[1], B1[0], B1[1], C1[0], C1[1]); } continue; }
      // the second way: the pieces of the whole outline's triangles that fall inside this square
      bad++; const W = wholeTris();
      for (let k = 0; k < W.tris.length; k += 3) {
        const P = W.pr[W.tris[k]], Q = W.pr[W.tris[k + 1]], R = W.pr[W.tris[k + 2]];
        if (Math.max(P[0], Q[0], R[0]) < X0 || Math.min(P[0], Q[0], R[0]) > X1 || Math.max(P[1], Q[1], R[1]) < Z0 || Math.min(P[1], Q[1], R[1]) > Z1) continue;
        const f = clipRect([P[0], P[1], Q[0], Q[1], R[0], R[1]], X0, Z0, X1, Z1), cnt = f.length / 2;                      // convex: a fan from its first corner
        for (let m = 1; m + 1 < cnt; m++) { const x1 = f[2 * m], z1 = f[2 * m + 1], x2 = f[2 * m + 2], z2 = f[2 * m + 3]; if (Math.abs((x1 - f[0]) * (z2 - f[1]) - (x2 - f[0]) * (z1 - f[1])) / 2 < 1e-6) continue; tri.push(f[0], f[1], x1, z1, x2, z2); }
      }
    }
    if (opts.height) refineCover(tri, before, opts.height, opts.refineTol ?? 0.25, opts.refineMinEdge ?? REFINE_MIN_EDGE);      // round 15 (DEC-CIN15-4): only when the caller gives the ground's height
    per[u] = (tri.length - before) / 6; n += per[u];
  }
  const verts = new Float32Array(n * 3 * 4); let o = 0, k = 0;
  for (let u = 0; u < units.length; u++) { const layer = LAYER[units[u].cls] ?? 0; for (let j = 0; j < per[u] * 3; j++) { verts[o++] = tri[k++]; verts[o++] = tri[k++]; verts[o++] = u; verts[o++] = layer; } }
  return { verts, triangles: n, perUnit: per, notClean: bad };
}

/** every tree of every unit, sorted into chunks. out: { data (stride TREE_STRIDE), n, chunks: [{ix, iz, cx, cz, off, n}], W, H } where W, H are the sizes of the loaded ground (m) */
export function buildTrees(model, project, ground, opts = {}) {
  const parts = [], units = model.units; let total = 0;
  for (let i = 0; i < units.length; i++) {
    const u = units[i]; if (!(u.woods || u.orchard)) continue;
    const t = placeTrees(model, u, project, opts); if (!t.length) continue; parts.push([i, t]); total += t.length / 8;
  }
  const W = ground.W, H = ground.H, nx = Math.ceil(W / CHUNK_M), nz = Math.ceil(H / CHUNK_M);
  const key = new Int32Array(total), src = new Uint32Array(total), unit = new Uint16Array(total), flat = new Float32Array(total * 8); let n = 0;
  for (const [ui, t] of parts) for (let o = 0; o < t.length; o += 8) {
    const x = t[o], z = t[o + 1], ix = Math.min(nx - 1, Math.max(0, Math.floor((x + W / 2) / CHUNK_M))), iz = Math.min(nz - 1, Math.max(0, Math.floor((z + H / 2) / CHUNK_M)));
    flat.set(t.subarray(o, o + 8), n * 8); key[n] = iz * nx + ix; unit[n] = ui; src[n] = n; n++;
  }
  const order = Array.from(src).sort((a, b) => key[a] - key[b] || a - b);
  const data = new Float32Array(n * TREE_STRIDE), chunks = []; let last = -1;
  for (let i = 0; i < n; i++) {
    const s = order[i]; data.set(flat.subarray(s * 8, s * 8 + 8), i * TREE_STRIDE); data[i * TREE_STRIDE + 8] = unit[s];
    if (key[s] !== last) { last = key[s]; const ix = last % nx, iz = (last - ix) / nx; chunks.push({ ix, iz, cx: (ix + 0.5) * CHUNK_M - W / 2, cz: (iz + 0.5) * CHUNK_M - H / 2, off: i, n: 0 }); }
    chunks[chunks.length - 1].n++;
  }
  return { data, n, chunks, W, H, nx, nz };
}

/** which chunks to draw at which level: near (full tree), far (blob), none; the camera is (x, z); the planes are the six of a frustum (see sphereInFrustum). Returns lists of chunk indices. */
export function selectChunks(trees, camX, camZ, near, far, inView) {
  const A = [], B = [], r = CHUNK_M * 0.75;
  for (let i = 0; i < trees.chunks.length; i++) {
    const c = trees.chunks[i], d = Math.hypot(c.cx - camX, c.cz - camZ) - r; if (d > far) continue;
    if (inView && !inView(c.cx, c.cz, r)) continue;
    (d < near ? A : B).push(i);
  }
  return { near: A, far: B };
}

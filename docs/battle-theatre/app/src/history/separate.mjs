// Lines of different troop-map positions that cross each other (round 8, DEC-CIN8-8). Each position of a day (a claim's label anchor, with its stated uncertainty sigma_m) is laid out as a group on its own (packGroup),
// with a heading that is the bearing of its approach; nothing looked at the other groups of the same day, so lines of two brigades stood across each other (Culp's Hill at 04:30 on 3 July). Here a LATER group (the order the caller
// gives; placement.mjs gives the claims' date and id, so the result does not depend on the state items a build reads) is moved, as a whole, by the smallest translation that clears the lines of the earlier groups of the same day, by at most CAP_OF_SIGMA of its own sigma_m
// (the circle inside which the record puts the position), and is left at that cap, marked `unresolved`, when that does not clear them. Nothing is rotated, no unit changes group, no earlier group moves, nothing is invented
// outside the stated uncertainty. Pure geometry in metres (x east, y north); placement.mjs converts to and from longitude and latitude.
export const SEPARATE = Object.freeze({ clearM: 6, capOfSigma: 0.9, maxIter: 60, eps: 0.5, ringStepM: 3, ringDirs: 36 });
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
// the separating axis test of two strips (a rectangle: centre, unit long axis, half length, half thickness), each grown by margin/2: null if apart, else { pen, nx, ny } the smallest push of b along (nx, ny) that separates them
function sat(a, b, margin) {
  const m = margin / 2, A = [[a.ux, a.uy], [-a.uy, a.ux]], B = [[b.ux, b.uy], [-b.uy, b.ux]], ha = [a.half + m, a.thick + m], hb = [b.half + m, b.thick + m], d = [b.cx - a.cx, b.cy - a.cy]; let best = null;
  for (const ax of [A[0], A[1], B[0], B[1]]) {
    const ra = ha[0] * Math.abs(dot(A[0], ax)) + ha[1] * Math.abs(dot(A[1], ax)), rb = hb[0] * Math.abs(dot(B[0], ax)) + hb[1] * Math.abs(dot(B[1], ax)), dist = dot(d, ax), pen = ra + rb - Math.abs(dist);
    if (pen <= 0) return null; if (!best || pen < best.pen) { const s = dist >= 0 ? 1 : -1; best = { pen, nx: ax[0] * s, ny: ax[1] * s }; }
  }
  return best;
}
export const stripsOverlap = (a, b, margin = 0) => sat(a, b, margin) !== null;
/** groups: [{ id, key?, from?, to?, fixed?, sigma, strips: [{ cx, cy, ux, uy, half, thick }] }] in priority order; -> Map(id -> { dx, dy, moved, unresolved }) (metres).
 *  Two groups can touch each other when they have the same `key` (a day) or when their windows [from, to) (minutes) overlap; groups of different keys and disjoint windows never move each other. A `fixed` group (a place or position that is
 *  not moved by this rule: its own sigma is not the one that counts here) only stands in the way of the later ones. Round 9 (DEC-CIN9-1): the windows let the stops of the ledger places take part, with the day positions as fixed groups. */
export function separateGroups(groups, { clearM = SEPARATE.clearM, capOfSigma = SEPARATE.capOfSigma } = {}) {
  const out = new Map(), done = [];
  const circle = strips => { let mx = 0, my = 0; for (const s of strips) { mx += s.cx; my += s.cy; } mx /= strips.length || 1; my /= strips.length || 1; let r = 0; for (const s of strips) r = Math.max(r, Math.hypot(s.cx - mx, s.cy - my) + Math.hypot(s.half, s.thick)); return { x: mx, y: my, r }; };
  const meet = (a, b) => (a.key != null && a.key === b.key) || (a.from != null && b.from != null && a.from < b.to && b.from < a.to);
  for (const g of groups) {
    const cap = g.fixed ? 0 : capOfSigma * Math.max(0, g.sigma || 0), T = { dx: 0, dy: 0 }; let unresolved = false;
    const cg = g.strips.length ? circle(g.strips) : { x: 0, y: 0, r: 0 };
    // only the groups that can come within reach of this one inside its cap are looked at (their bounding circles, once)
    const near = done.filter(o => meet(o.g, g) && o.strips.length && Math.hypot(o.c.x - cg.x, o.c.y - cg.y) <= o.c.r + cg.r + cap + clearM + 2 * SEPARATE.eps);
    const hits = () => {
      let w = null;
      for (const o of near) for (const a of o.strips) for (const b0 of g.strips) {
        const b = { ...b0, cx: b0.cx + T.dx, cy: b0.cy + T.dy };
        if (Math.hypot(a.cx - b.cx, a.cy - b.cy) > Math.hypot(a.half, a.thick) + Math.hypot(b.half, b.thick) + clearM) continue;
        const r = sat(a, b, clearM); if (r && (!w || r.pen > w.pen)) w = r;
      }
      return w;
    };
    const allow = g.allow || (() => true);                                       // a move that would take part of the group off the loaded ground is never taken
    if (!g.fixed && near.length) for (let it = 0; it < SEPARATE.maxIter; it++) {
      const h = hits(); if (!h) break; let dx = T.dx + h.nx * (h.pen + SEPARATE.eps), dy = T.dy + h.ny * (h.pen + SEPARATE.eps), n = Math.hypot(dx, dy);
      if (n > cap) { dx *= cap / n; dy *= cap / n; }
      if (!allow(dx, dy)) break;
      T.dx = dx; T.dy = dy; if (n > cap) break;
    }
    // when the walk away from the worst hit does not end clear (a crowd of neighbours pushes it back), the nearest clear place inside the cap is searched on rings round the laid-out position: the smallest move that clears every line; none: the least bad of them (smallest worst penetration), marked unresolved
    if (!g.fixed && near.length && cap > 0 && hits()) {
      let best = null;
      search: for (let r = SEPARATE.ringStepM; r <= cap + 1e-9; r += SEPARATE.ringStepM) for (let k = 0; k < SEPARATE.ringDirs; k++) {
        const a = (k * 2 * Math.PI) / SEPARATE.ringDirs + 0.37, cx = Math.cos(a) * r, cy = Math.sin(a) * r; if (!allow(cx, cy)) continue; T.dx = cx; T.dy = cy; const h = hits();
        if (!h) { best = { dx: T.dx, dy: T.dy, pen: 0 }; break search; }
        if (!best || h.pen < best.pen - 1e-9) best = { dx: T.dx, dy: T.dy, pen: h.pen };
      }
      if (best) { T.dx = best.dx; T.dy = best.dy; } else { T.dx = 0; T.dy = 0; }
    }
    if (!g.fixed && near.length && hits()) unresolved = true;
    const moved = T.dx !== 0 || T.dy !== 0; out.set(g.id, { dx: T.dx, dy: T.dy, moved, unresolved });
    const placed = g.strips.map(s => ({ ...s, cx: s.cx + T.dx, cy: s.cy + T.dy }));
    done.push({ g, strips: placed, c: placed.length ? circle(placed) : cg });
  }
  return out;
}
/** the pack of a group shifted by (dx, dy) metres: `shift(slot, dx, dy)` gives a slot, `inside(id, slot)` says whether it is on the loaded ground; null (the group stays where it was laid out) if any shifted slot is not */
export function shiftedPack(pack, ids, dx, dy, shift, inside) {
  const out = new Map(); for (const id of ids) { const v = pack.get(id), slot = shift(v.slot, dx, dy); if (!inside(id, slot)) return null; out.set(id, { ...v, slot }); } return out;
}

// Lines of different troop-map positions that cross each other (round 8, DEC-CIN8-8). Each position of a day (a claim's label anchor, with its stated uncertainty sigma_m) is laid out as a group on its own (packGroup),
// with a heading that is the bearing of its approach; nothing looked at the other groups of the same day, so lines of two brigades stood across each other (Culp's Hill at 04:30 on 3 July). Here a LATER group (the order the caller
// gives; placement.mjs gives the claims' date and id, so the result does not depend on the state items a build reads) is moved, as a whole, by the smallest translation that clears the lines of the earlier groups of the same day, by at most CAP_OF_SIGMA of its own sigma_m
// (the circle inside which the record puts the position), and is left at that cap, marked `unresolved`, when that does not clear them. Nothing is rotated, no unit changes group, no earlier group moves, nothing is invented
// outside the stated uncertainty. Pure geometry in metres (x east, y north); placement.mjs converts to and from longitude and latitude.
export const SEPARATE = Object.freeze({ clearM: 6, capOfSigma: 0.9, maxIter: 60, eps: 0.5 });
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
/** groups: [{ id, key, sigma, strips: [{ cx, cy, ux, uy, half, thick }] }] in priority order; -> Map(id -> { dx, dy, moved, unresolved }) (metres). Groups of different `key` (day or window) never touch each other. */
export function separateGroups(groups, { clearM = SEPARATE.clearM, capOfSigma = SEPARATE.capOfSigma } = {}) {
  const out = new Map(), done = [];
  for (const g of groups) {
    const cap = capOfSigma * Math.max(0, g.sigma || 0), others = done.filter(o => o.g.key === g.key), T = { dx: 0, dy: 0 }; let unresolved = false;
    const placed = () => g.strips.map(s => ({ ...s, cx: s.cx + T.dx, cy: s.cy + T.dy })), hits = () => { let w = null; const P = placed(); for (const o of others) for (const a of o.strips) for (const b of P) { const r = sat(a, b, clearM); if (r && (!w || r.pen > w.pen)) w = r; } return w; };
    for (let it = 0; it < SEPARATE.maxIter; it++) {
      const h = hits(); if (!h) break; let dx = T.dx + h.nx * (h.pen + SEPARATE.eps), dy = T.dy + h.ny * (h.pen + SEPARATE.eps), n = Math.hypot(dx, dy);
      if (n > cap) { dx *= cap / n; dy *= cap / n; T.dx = dx; T.dy = dy; break; }
      T.dx = dx; T.dy = dy;
    }
    if (hits()) unresolved = true;
    const moved = T.dx !== 0 || T.dy !== 0; out.set(g.id, { dx: T.dx, dy: T.dy, moved, unresolved });
    done.push({ g, strips: placed() });
  }
  return out;
}
/** the pack of a group shifted by (dx, dy) metres: `shift(slot, dx, dy)` gives a slot, `inside(id, slot)` says whether it is on the loaded ground; null (the group stays where it was laid out) if any shifted slot is not */
export function shiftedPack(pack, ids, dx, dy, shift, inside) {
  const out = new Map(); for (const id of ids) { const v = pack.get(id), slot = shift(v.slot, dx, dy); if (!inside(id, slot)) return null; out.set(id, { ...v, slot }); } return out;
}

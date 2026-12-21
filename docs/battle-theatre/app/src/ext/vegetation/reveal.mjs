// The canopy reveal (round 8, DEC-CIN8-4). From above, a wood hides the men standing in it: at film height the crowns of Culp's Hill shut out the 12th Corps fight and only the evidence marks showed. In a disc round the ground point
// the camera looks at, the crowns are thinned (the vegetation shader drops a share of their fragments in a dither): no tree is moved, removed or counted out (the census is the data's), the trunks and the shadows stay, and the
// notice on the picture says so. A pure rule of the camera and the terrain: where the disc is, how wide, how strong. Strength rises with the pitch (a camera that looks along the ground sees between the trunks, and one that stands in
// the wood has nothing over it) and with the distance to the point looked at.
export const REVEAL = Object.freeze({ minR: 70, maxR: 190, rPerM: 0.35, r0: 40, pitchNone: -6 * Math.PI / 180, pitchFull: -13 * Math.PI / 180, distNone: 45, distFull: 80, menFull: 40 });
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** the ground point under the centre of the picture: march along the view ray until it goes under the terrain; null if it never does (the sky) */
export function groundTarget(cam, h) {
  const cp = Math.cos(cam.pitch), dx = Math.sin(cam.yaw) * cp, dy = Math.sin(cam.pitch), dz = Math.cos(cam.yaw) * cp; if (!(dy < -1e-4)) return null;
  let t0 = 0, t = 4; for (let n = 0; n < 400; n++) { if (cam.y + dy * t <= h(cam.x + dx * t, cam.z + dz * t)) { let lo = t0, hi = t; for (let q = 0; q < 14; q++) { const m = (lo + hi) / 2; if (cam.y + dy * m <= h(cam.x + dx * m, cam.z + dz * m)) hi = m; else lo = m; } return { x: cam.x + dx * hi, z: cam.z + dz * hi, d: hi }; } t0 = t; t += Math.max(6, t * 0.03); if (t > 7000) break; }
  return null;
}
/** the men standing in a disc: the sum of the strengths of the drawn regiments of the stage whose centre is within r metres of (x, z) (the stage's own arrays; a unit that has not arrived is not counted) */
export function menWithin(st, x, z, r) {
  if (!st || !st.present || !st.count) return 0; let n = 0; const n0 = st.nL != null ? st.nL : st.present.length, r2 = r * r;
  for (let i = 0; i < n0; i++) { if (st.present[i] !== 1) continue; const dx = st.cx[i] - x, dz = st.cz[i] - z; if (dx * dx + dz * dz <= r2) n += st.count[i]; }
  return n;
}
/** { x, z, r, w }: the disc (metres) and the strength (0 none, 1 full) of the thinning for this camera.
 *  Round 9 (DEC-CIN9-4): the default is no longer the view's. It is ON in every view and acts only where it is needed: where men stand under the disc (`opts.men(x, z, r)`, the men of the drawn regiments inside it; the strength rises with their number, none under 1, full at 40),
 *  so that a wood with nobody in it is not thinned and a wood with a line in it is. `opts.enabled` is the viewer's switch (null = the default above; false = never); with no `men` given (a caller that cannot count them) the gate is open. */
export function revealState(cam, h, opts = {}) {
  const none = { x: 0, z: 0, r: 0, w: 0, men: 0 }, want = opts.enabled == null ? true : !!opts.enabled; if (!want) return none;
  const g = groundTarget(cam, h); if (!g) return none;
  const r = Math.min(REVEAL.maxR, Math.max(REVEAL.minR, REVEAL.r0 + REVEAL.rPerM * g.d)), men = typeof opts.men === 'function' ? opts.men(g.x, g.z, r) : null, gate = men == null ? 1 : smooth(0, REVEAL.menFull, men - 0.5);
  const w = smooth(-REVEAL.pitchNone, -REVEAL.pitchFull, -cam.pitch) * smooth(REVEAL.distNone, REVEAL.distFull, g.d) * gate;
  return { x: g.x, z: g.z, r, w, men: men == null ? null : men };
}

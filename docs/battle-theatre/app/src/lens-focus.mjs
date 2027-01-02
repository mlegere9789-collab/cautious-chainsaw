// The film lens's autofocus (round 8, DEC-CIN8-6). The focus used to be the distance at which the centre ray of the picture meets the GROUND (never under 8 m): a low camera near a line of men focused on the field behind them, and
// the man it was framed on was out of focus. The focus now stops at the first rank of men the centre ray passes through (the ray is within MAN_H_M of the ground and inside the footprint of a present unit: the men stand on it),
// else the ground, and never under FOCUS_MIN_M. A pure function of the camera, the terrain height and the footprints ({ x, z, c, s, b: [x0, x1, z0, z1] } as stage.footprint gives them, in the unit's own frame).
export const FOCUS_MIN_M = 3, MAN_H_M = 2.2, FOCUS_MAX_M = 2500;
export function focusDistance(cam, h, fps, view) {
  const d0 = focusRay(cam, h, fps); if (!view || d0.man) return d0.t;
  const s = focusSubject(cam, h, fps, view, d0.t); return s == null ? d0.t : s;
}
// round 17 (DEC-CIN17-1): when the centre ray finds no man (it meets the far ground or the horizon) and a present unit stands in the picture nearer than that, the lens focuses on it
// (the men are the subject of the picture: a line of regiments 120 m off was smeared while the horizon was sharp). `view` = { fov (vertical, radians), aspect }. Pure function of camera, ground, footprints.
export const SUBJECT_CONE = 0.5, SUBJECT_DIST_W = 0.00035;
function focusSubject(cam, h, fps, view, groundT) {
  if (!fps || !fps.length) return null; const cp = Math.cos(cam.pitch), dx = Math.sin(cam.yaw) * cp, dy = Math.sin(cam.pitch), dz = Math.cos(cam.yaw) * cp, fov = view.fov > 0 ? view.fov : 0.8, ay = fov * SUBJECT_CONE, ax = Math.atan(Math.tan(fov / 2) * (view.aspect > 0 ? view.aspect : 1.78)) * SUBJECT_CONE * 2;
  const fr = [-1, -0.6, -0.2, 0.2, 0.6, 1]; let best = null, bestScore = Infinity;
  for (const f of fps) for (const a of fr) for (const b of fr) {
    const lx = f.b[0] + (f.b[1] - f.b[0]) * (a + 1) / 2, lz = f.b[2] + (f.b[3] - f.b[2]) * (b + 1) / 2, x = f.x + lx * f.c + lz * f.s, z = f.z - lx * f.s + lz * f.c, y = h(x, z) + 1.2;
    const vx = x - cam.x, vy = y - cam.y, vz = z - cam.z, d = Math.hypot(vx, vy, vz); if (d < FOCUS_MIN_M || d >= groundT || d > FOCUS_MAX_M) continue;
    const cosA = (vx * dx + vy * dy + vz * dz) / d; if (cosA <= 0.2) continue;
    // the angular offsets from the centre ray: horizontal (about the camera's up axis) and vertical
    const hy = Math.atan2(vx * dz - vz * dx, vx * dx + vz * dz), pit = Math.asin(Math.max(-1, Math.min(1, vy / d))) - cam.pitch;
    if (Math.abs(pit) > ay || Math.abs(hy) > ax) continue;
    const score = Math.hypot(pit, hy) + SUBJECT_DIST_W * d; if (score < bestScore) { bestScore = score; best = d; }
  }
  return best;
}
function focusRay(cam, h, fps) {
  const cp = Math.cos(cam.pitch), dx = Math.sin(cam.yaw) * cp, dy = Math.sin(cam.pitch), dz = Math.cos(cam.yaw) * cp; let t = FOCUS_MIN_M, last = FOCUS_MIN_M;
  for (; t < FOCUS_MAX_M; last = t, t += t < 120 ? 0.5 : 25) {
    const x = cam.x + dx * t, y = cam.y + dy * t, z = cam.z + dz * t, g = h(x, z), over = y - g;
    if (over <= 0) { let lo = last, hi = t; for (let q = 0; q < 12; q++) { const m = (lo + hi) / 2; if (cam.y + dy * m - h(cam.x + dx * m, cam.z + dz * m) <= 0) hi = m; else lo = m; } return { t: Math.max(FOCUS_MIN_M, hi), man: false }; }
    if (over < MAN_H_M && fps && fps.length) for (const f of fps) { const ex = x - f.x, ez = z - f.z, lx = ex * f.c - ez * f.s, lz = ex * f.s + ez * f.c; if (lx >= f.b[0] && lx <= f.b[1] && lz >= f.b[2] && lz <= f.b[3]) return { t: Math.max(FOCUS_MIN_M, t), man: true }; }
  }
  return { t: FOCUS_MAX_M, man: false };
}

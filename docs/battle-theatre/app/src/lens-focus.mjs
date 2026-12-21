// The film lens's autofocus (round 8, DEC-CIN8-6). The focus used to be the distance at which the centre ray of the picture meets the GROUND (never under 8 m): a low camera near a line of men focused on the field behind them, and
// the man it was framed on was out of focus. The focus now stops at the first rank of men the centre ray passes through (the ray is within MAN_H_M of the ground and inside the footprint of a present unit: the men stand on it),
// else the ground, and never under FOCUS_MIN_M. A pure function of the camera, the terrain height and the footprints ({ x, z, c, s, b: [x0, x1, z0, z1] } as stage.footprint gives them, in the unit's own frame).
export const FOCUS_MIN_M = 3, MAN_H_M = 2.2, FOCUS_MAX_M = 2500;
export function focusDistance(cam, h, fps) {
  const cp = Math.cos(cam.pitch), dx = Math.sin(cam.yaw) * cp, dy = Math.sin(cam.pitch), dz = Math.cos(cam.yaw) * cp; let t = FOCUS_MIN_M, last = FOCUS_MIN_M;
  for (; t < FOCUS_MAX_M; last = t, t += t < 120 ? 0.5 : 25) {
    const x = cam.x + dx * t, y = cam.y + dy * t, z = cam.z + dz * t, g = h(x, z), over = y - g;
    if (over <= 0) { let lo = last, hi = t; for (let q = 0; q < 12; q++) { const m = (lo + hi) / 2; if (cam.y + dy * m - h(cam.x + dx * m, cam.z + dz * m) <= 0) hi = m; else lo = m; } return Math.max(FOCUS_MIN_M, hi); }
    if (over < MAN_H_M && fps && fps.length) for (const f of fps) { const ex = x - f.x, ez = z - f.z, lx = ex * f.c - ez * f.s, lz = ex * f.s + ez * f.c; if (lx >= f.b[0] && lx <= f.b[1] && lz >= f.b[2] && lz <= f.b[3]) return Math.max(FOCUS_MIN_M, t); }
  }
  return FOCUS_MAX_M;
}

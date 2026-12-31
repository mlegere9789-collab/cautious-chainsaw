// Director's camera and lens effects of the cinema view (presentation only; plausible-procedural; EG-CIN-HANDHELD, EG-CIN-FLARE, EG-CIN-FRINGE; DEC-CIN-FX-1).
// Each is a labelled Settings switch ("director's effect, not a measurement"), off under reduced motion and when the clock runs faster than real time, and none adds or removes a unit, mark or gap.
// All three are pure functions of (battle time, camera, sun): no random source, no stored state, so a seek, a pause or a replay gives the same frame (Q12).
// The numbers are a director's choice; the record gives no camera, lens or glass.
import { hash01 } from './blast-shake.mjs';

export const HANDHELD_MAX_WARP = 1;       // above real time the drift would be a flutter: off
export const HANDHELD = Object.freeze({
  ampYawRad: 0.0007, ampPitchRad: 0.0005, ampY: 0.015,      // about 0.04 degree of aim, 0.03 degree of tilt, 1.5 cm of height: a held camera, not an earthquake
  // three incommensurate partials per axis (Hz, relative weight): slow sway, breath, hand tremor
  partials: Object.freeze([[0.23, 1.0], [0.61, 0.55], [1.7, 0.2]]),
});
export const HANDHELD_NORM = HANDHELD.partials.reduce((s, p) => s + p[1], 0);

/** Offset of the camera at battle second `tS` for the shot `seed`. out = {yaw, pitch, y, amp}; all zero when `on` is false or the clock runs above real time. */
export function handheldOffset(tS, seed = 0, warp = 1, on = true, out = { yaw: 0, pitch: 0, y: 0, amp: 0 }) {
  out.yaw = out.pitch = out.y = out.amp = 0; if (!on || !(warp <= HANDHELD_MAX_WARP) || !Number.isFinite(tS)) return out;
  const ax = [HANDHELD.ampYawRad, HANDHELD.ampPitchRad, HANDHELD.ampY], res = [0, 0, 0];
  for (let k = 0; k < 3; k++) { let s = 0; for (let i = 0; i < HANDHELD.partials.length; i++) { const [f, w] = HANDHELD.partials[i]; s += w * Math.sin(2 * Math.PI * f * tS + 2 * Math.PI * hash01(seed | 0, 0, 11 * k + i + 1)); } res[k] = ax[k] * s / HANDHELD_NORM; }
  out.yaw = res[0]; out.pitch = res[1]; out.y = res[2]; out.amp = Math.max(Math.abs(res[0]) / ax[0], Math.abs(res[1]) / ax[1], 1e-9);
  return out;
}

// ---- lens flare of the sun
export const FLARE = Object.freeze({
  minSunAltDeg: 2, fadeAltDeg: 12, maxAlpha: 0.5, cloudKill: 0.85, edgeFadeFrac: 0.35,
  ghosts: Object.freeze([ { u: 0.55, r: 0.030, a: 0.55, c: [150, 200, 255] }, { u: 1.35, r: 0.050, a: 0.30, c: [255, 190, 120] }, { u: 1.9, r: 0.022, a: 0.45, c: [180, 255, 190] }, { u: -0.45, r: 0.075, a: 0.18, c: [255, 160, 200] } ]),   // u: position along the sun-to-centre axis (0 sun, 1 centre, 2 the mirror point)
});
const D2R = Math.PI / 180;
/** The sun's direction (to the sun; x east, y up, z south) from its altitude and azimuth in degrees (azimuth clockwise from north), as environment.mjs builds it. */
export const sunVector = (altDeg, azDeg) => { const a = altDeg * D2R, z = azDeg * D2R; return [Math.sin(z) * Math.cos(a), Math.sin(a), -Math.cos(z) * Math.cos(a)]; };
/** Is the sun hidden by the ground? h(x, z) is the terrain height; the ray runs up to `reach` m. */
export function sunOccluded(cam, sd, h, reach = 6000, steps = 40) {
  if (typeof h !== 'function' || !(sd[1] > 0.0005)) return !(sd[1] > 0.0005);
  const hz = Math.hypot(sd[0], sd[2]) || 1e-9; for (let i = 1; i <= steps; i++) { const d = reach * (i / steps) ** 2, x = cam.x + sd[0] / hz * d, z = cam.z + sd[2] / hz * d, y = cam.y + sd[1] / hz * d; if (h(x, z) > y) return true; } return false;
}
/** Screen layout of the flare: null when none, else { x, y (0..1 from the top left), a (0..1), ghosts:[{x,y,r,a,c}] }. cam: {yaw, pitch, fov (rad, vertical)}. aspect = W / H. cloud 0..1 (null: unknown, taken as 0.3). */
export function flareLayout(cam, sunAltDeg, sunAzDeg, aspect, cloud, occluded = false) {
  if (occluded || !(sunAltDeg > FLARE.minSunAltDeg)) return null;
  const sd = sunVector(sunAltDeg, sunAzDeg), cp = Math.cos(cam.pitch), f = [Math.sin(cam.yaw) * cp, Math.sin(cam.pitch), Math.cos(cam.yaw) * cp], r = [-Math.cos(cam.yaw), 0, Math.sin(cam.yaw)], u = [-Math.sin(cam.pitch) * Math.sin(cam.yaw), Math.cos(cam.pitch), -Math.sin(cam.pitch) * Math.cos(cam.yaw)];
  const df = sd[0] * f[0] + sd[1] * f[1] + sd[2] * f[2]; if (df <= 0.05) return null;
  const ty = Math.tan(cam.fov / 2), tx = ty * aspect, nx = (sd[0] * r[0] + sd[1] * r[1] + sd[2] * r[2]) / df / tx, ny = (sd[0] * u[0] + sd[1] * u[1] + sd[2] * u[2]) / df / ty;      // -1..1, x right, y up
  const m = Math.max(Math.abs(nx), Math.abs(ny)); if (m > 1.25) return null;
  const edge = m <= 1 ? 1 : 1 - (m - 1) / 0.25, alt = Math.min(1, Math.max(0, (sunAltDeg - FLARE.minSunAltDeg) / (FLARE.fadeAltDeg - FLARE.minSunAltDeg))), c = cloud == null ? 0.3 : Math.min(1, Math.max(0, cloud));
  const a = FLARE.maxAlpha * edge * alt * (1 - FLARE.cloudKill * c) * (0.5 + 0.5 * Math.min(1, df)); if (!(a > 0.004)) return null;
  const sx = (nx + 1) / 2, sy = (1 - ny) / 2, ghosts = FLARE.ghosts.map(g => ({ x: sx + (0.5 - sx) * g.u, y: sy + (0.5 - sy) * g.u, r: g.r, a: +(a * g.a).toFixed(4), c: g.c }));
  return { x: sx, y: sy, a: +a.toFixed(4), ghosts };
}
/** CSS background of a flare layout (radial gradients; the overlay is blended with 'screen'). Empty string when there is none. Radii are fractions of the picture's height. */
export function flareCSS(L, aspect) {
  if (!L) return ''; const px = v => (v * 100).toFixed(2) + '%', rad = r => (r * 100).toFixed(2) + 'vh', g = [`radial-gradient(circle at ${px(L.x)} ${px(L.y)}, rgba(255,246,225,${(L.a * 0.9).toFixed(3)}) 0, rgba(255,236,200,${(L.a * 0.35).toFixed(3)}) 3vh, rgba(255,230,190,0) 18vh)`];
  for (const q of L.ghosts) g.push(`radial-gradient(circle at ${px(q.x)} ${px(q.y)}, rgba(${q.c[0]},${q.c[1]},${q.c[2]},${q.a}) 0, rgba(${q.c[0]},${q.c[1]},${q.c[2]},${(q.a * 0.4).toFixed(4)}) ${rad(q.r * 0.6)}, rgba(${q.c[0]},${q.c[1]},${q.c[2]},0) ${rad(q.r)})`);
  return g.join(',');
}

// ---- chromatic fringe
export const FRINGE = Object.freeze({ cornerPx1080: 1.4, alpha: 0.10, innerFrac: 0.70 });
/** Channel offset in pixels at normalised radius r (0 centre, 1 corner) on a picture H pixels high: grows as r squared (a real lens's lateral colour); the figure for a shader pass. */
export const fringeOffsetPx = (r, H) => FRINGE.cornerPx1080 * (H / 1080) * Math.min(1.2, Math.max(0, r)) ** 2;
/** CSS edge tint standing for the fringe where no shader pass can be had: red outward, blue-green inward at the frame's edge, at most FRINGE.alpha. */
export const fringeCSS = () => `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) ${Math.round(FRINGE.innerFrac * 100)}%, rgba(255,60,40,${FRINGE.alpha}) 100%), radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) ${Math.round(FRINGE.innerFrac * 100) - 8}%, rgba(40,200,255,${(FRINGE.alpha * 0.7).toFixed(3)}) ${Math.round(FRINGE.innerFrac * 100) + 12}%, rgba(0,0,0,0) 94%)`;

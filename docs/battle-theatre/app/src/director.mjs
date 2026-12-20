// The director's film: a short list of shots, each ANCHORED to a row of the printed timeline (its id, its clock time) and framed by the director's choice.
//   what the record gives:  the row (who, where, when) -- shown on the caption with the row's own status and tier, never raised
//   what the director adds: where the camera stands and how it moves. No record of a viewpoint exists for any of these moments, so every camera is plausible-procedural, and the caption says so.
// The camera paths are pure functions (the camera never leaves a smooth, eased curve, never goes below the ground), so a node test can check them. The Director class drives the
// theatre: it cuts through a veil that never goes darker than VEIL_MAX (a transition, not a night: the scene itself keeps its luminance floor), plays the clock at the shot's speed,
// and stops at once when the viewer touches the camera, the keyboard or the mouse.
import { minOf } from './clock.mjs';

export const VEIL_MAX = 0.55, VEIL_OUT_S = 0.35, VEIL_IN_S = 0.6;
const day = (m, d, h = 0, mm = 0) => minOf(m, d, h, mm);
// yaw: 0 looks south, pi/2 east, pi north, -pi/2 west (the controls' convention). dist/height in metres from the place's gazetteer centre (an inferred point with a sigma: the place is where the name sits on the map).
export const SHOTS = Object.freeze([
  { id: 'mcpherson', row: 'T1-097', t: day(7, 1, 10, 0), place: 'McPherson Ridge', title: 'McPherson Ridge: Cutler’s brigade north and south of the pike', secs: 16, speed: 2, from: { dist: 520, height: 70, yaw: -Math.PI * .5 }, to: { dist: 260, height: 26, yaw: -Math.PI * .62 } },
  { id: 'devils-den', row: 'T2-140', t: day(7, 2, 16, 30), place: "Devil's Den", title: 'Devil’s Den and Houck’s Ridge', secs: 16, speed: 2, from: { dist: 420, height: 60, yaw: Math.PI * .72 }, to: { dist: 190, height: 22, yaw: Math.PI * .86 } },
  { id: 'round-top', row: 'T2-165', t: day(7, 2, 17, 30), place: 'Little Round Top', title: 'Little Round Top: the 20th Maine and the 15th and 47th Alabama', secs: 16, speed: 2, from: { dist: 380, height: 80, yaw: Math.PI * .5 }, to: { dist: 170, height: 24, yaw: Math.PI * .38 } },
  { id: 'dusk-ech', row: 'T2-198', t: day(7, 2, 19, 30), place: 'East Cemetery Hill', title: 'East Cemetery Hill at sunset', secs: 16, speed: 1, from: { dist: 520, height: 48, yaw: Math.PI * .72 }, to: { dist: 300, height: 30, yaw: Math.PI * .6 } },
  { id: 'night-lrt', row: 'T2-222', t: day(7, 2, 22, 0), place: 'Little Round Top', title: 'Night on Little Round Top', secs: 16, speed: 1, from: { dist: 360, height: 44, yaw: -Math.PI * .1 }, to: { dist: 200, height: 26, yaw: -Math.PI * .3 } },
  { id: 'cannonade', row: 'T3-084', t: day(7, 3, 13, 0), place: 'Cemetery Ridge', title: 'The Union batteries on Cemetery Ridge at the start of the cannonade', secs: 20, speed: 1, from: { dist: 560, height: 120, yaw: -Math.PI * .5 }, to: { dist: 300, height: 44, yaw: -Math.PI * .42 } },
  { id: 'angle', row: 'T3-112', t: day(7, 3, 15, 45), place: 'The Angle', title: 'The Angle and the Copse', secs: 20, speed: 1, from: { dist: 520, height: 90, yaw: -Math.PI * .5 }, to: { dist: 240, height: 28, yaw: -Math.PI * .5 } },
  { id: 'cemetery', row: 'E-005', t: day(11, 19, 11, 0), chapter: 'epilogue', place: 'Evergreen Cemetery gatehouse', title: 'Evergreen Cemetery, 19 November 1863', secs: 16, speed: 1, from: { dist: 420, height: 70, yaw: Math.PI * .75 }, to: { dist: 240, height: 34, yaw: Math.PI * .65 } },
]);
export const FRAMING_NOTE = 'Camera, cut and pacing: the director’s choice (plausible-procedural). The record gives no viewpoint for this moment.';

export const smootherstep = u => { const x = Math.min(1, Math.max(0, u)); return x * x * x * (x * (x * 6 - 15) + 10); };
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
// the camera at parameter u (0..1) of a shot. cx, cz: the place in the terrain frame; h(x, z): ground height. Returns {x,y,z,yaw,pitch,fov}. The eye moves on a smooth curve between the two
// rigs (distance, height and yaw each eased with the same smootherstep); a small crane lift in the middle keeps it clear of trees on the way; it always looks at the place, 3 m above the ground.
export function shotCamera(shot, u, cx, cz, h, out = {}) {
  const e = smootherstep(u), a = shot.from, b = shot.to, dist = a.dist + (b.dist - a.dist) * e, yaw = a.yaw + wrap(b.yaw - a.yaw) * e, g = h(cx, cz);
  const height = a.height + (b.height - a.height) * e + Math.sin(Math.PI * e) * Math.min(14, 0.04 * dist);
  const x = cx - Math.sin(yaw) * dist, z = cz - Math.cos(yaw) * dist, y = Math.max(h(x, z) + 3, g + height);
  const dx = cx - x, dy = g + 3 - y, dz = cz - z;
  out.x = x; out.y = y; out.z = z; out.yaw = Math.atan2(dx, dz); out.pitch = Math.atan2(dy, Math.hypot(dx, dz)); out.fov = 62 - 8 * e; return out;     // a slow push-in on the lens (62 to 54 degrees)
}
// total running time and the schedule of cuts (for the tests and the caption)
export const filmSeconds = (shots = SHOTS) => shots.reduce((s, x) => s + x.secs, 0);

export class Director {
  constructor(th, shots = SHOTS) { this.th = th; this.shots = shots; this.active = false; this.i = -1; this.u = 0; this.phase = 'run'; this.pt = 0; this.veil = 0; this.pos = {}; this.cam = {}; }
  get shot() { return this.shots[this.i] || null; }
  async start(from = 0) {
    const th = this.th; if (this.active) return; await th.ensureGazetteer(); if (th.dead) return; this.active = true; th.state.film = true; th.controls.cancelAuto(); th.controls.onCancelAuto = () => this.stop('viewer');
    this.cut(from); th.bus.emit('film', { on: true });
  }
  stop(why = 'end') {
    const th = this.th; if (!this.active) return; this.active = false; th.state.film = false; this.setVeil(0); if (th.controls) th.controls.onCancelAuto = null;
    th.setPlaying(false); th.setSpeed(1); th.cam.fov = 62 * Math.PI / 180; th.bus.emit('film', { on: false, why });
  }
  setVeil(v) { this.veil = v; const el = this.th.els?.cine && this.th.els.cine.querySelector('#bt-cine-veil'); if (el) el.style.opacity = String(Math.min(VEIL_MAX, v)); }
  cut(i) {
    const th = this.th; if (i >= this.shots.length) return this.stop('end');
    const s = this.shots[i]; this.i = i; this.u = 0; this.phase = 'in'; this.pt = 0;
    const c = th.gazetteerCenter(s.place); if (!c) { return this.cut(i + 1); }            // a place the gazetteer cannot give: the shot is skipped, never guessed
    this.pos = { x: c.x, z: c.z }; th.setTime(s.t, { chapter: s.chapter || 'battle' }); th.setSpeed(s.speed); th.setPlaying(true);
    th.bus.emit('film-shot', { i, shot: s });
  }
  update(dt) {
    if (!this.active) return; const th = this.th, s = this.shot; if (!s) return;
    if (this.phase === 'in') { this.pt += dt; this.setVeil(VEIL_MAX * (1 - Math.min(1, this.pt / VEIL_IN_S))); if (this.pt >= VEIL_IN_S) { this.phase = 'run'; this.setVeil(0); } }
    else if (this.phase === 'out') { this.pt += dt; this.setVeil(VEIL_MAX * Math.min(1, this.pt / VEIL_OUT_S)); if (this.pt >= VEIL_OUT_S) return this.cut(this.i + 1); }
    if (this.phase !== 'out') { this.u += dt / s.secs; if (this.u >= 1) { this.u = 1; this.phase = 'out'; this.pt = 0; } }
    shotCamera(s, th.reduceMotion ? 0.5 : this.u, this.pos.x, this.pos.z, th.T.h.bind(th.T), this.cam); th.cam.set(this.cam.x, this.cam.y, this.cam.z, this.cam.yaw, this.cam.pitch, this.cam.fov);        // degrees, as Camera.set takes them
  }
}

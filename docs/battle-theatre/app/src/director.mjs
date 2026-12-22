// The director's film: a short list of shots, each ANCHORED to a row of the printed timeline (its id, its clock time) and framed by the director's choice.
//   what the record gives:  the row (who, where, when) -- shown on the caption with the row's own status and tier, never raised
//   what the director adds: where the camera stands and how it moves. No record of a viewpoint exists for any of these moments, so every camera is plausible-procedural, and the caption says so.
// The camera paths are pure functions (the camera never leaves a smooth, eased curve, never goes below the ground), so a node test can check them. The Director class drives the
// theatre: it cuts through a veil that never goes darker than VEIL_MAX (a transition, not a night: the scene itself keeps its luminance floor), plays the clock at the shot's speed,
// and stops at once when the viewer touches the camera, the keyboard or the mouse.
import { minOf } from './clock.mjs';

export const VEIL_MAX = 0.55, VEIL_OUT_S = 0.35, VEIL_IN_S = 0.6;
const day = (m, d, h = 0, mm = 0) => minOf(m, d, h, mm);
// units: the formations the row's own text names (ids of history/units.json); the camera aims at where the layer has placed them at the shot's minute. Absent: the units the layer places near the place.
// yaw: 0 looks south, pi/2 east, pi north, -pi/2 west (the controls' convention). dist/height in metres from the place's gazetteer centre (an inferred point with a sigma: the place is where the name sits on the map).
// Round 6: the closing rig of the shots whose men are the subject (McPherson, Devil's Den, Little Round Top, the cannonade, the Angle) comes in to 110 to 190 m (it was 170 to 300 m, where a man is 5 to 8 pixels and only the tier marks read; the Angle ends at 190 m and 30 m up: a first try at 130 m and 14 m put the Copse's crowns across the lens);
// the framing scale k, the canopy lift and the edge clamp are unchanged, so no path leaves the ground or enters a crown (tests/cinema-film.mjs scans them).
// Round 7 (DEC-CIN7-3): more than one camera language. A BEAT is a short shot at the SAME row, place and clock time (or a minute inside that row's printed window) as the chapter it follows: no event is added, only another way of
// looking at the moment the row prints. `beat: true` keeps it out of the chips (one chip per chapter) and out of [ and ]; `kw` is how much of the units' framing scale it takes (a cut-in keeps its closeness); `clear` is the
// eye's lowest height over the ground in metres and `eye` the height it keeps over the ground under it (a low ground beat: a man's eye, never below the terrain); `rack` pulls the focus from a foreground point (a fraction of the distance to the aim) to the aim over the
// given part of the shot (u0 to u1). Every beat is plausible-procedural, like every camera, and says so in the caption; the path scans of tests/cinema-film.mjs (outside the ground, inside a crown, under the ground) apply to all.
export const SHOTS = Object.freeze([
  { id: 'mcpherson', chip: 'McPherson Ridge', row: 'T1-097', t: day(7, 1, 10, 0), place: 'McPherson Ridge', units: ['us-1c-1d-cutler', 'us-1c-1d-meredith'], title: 'McPherson Ridge: Cutler’s brigade north and south of the pike', secs: 16, speed: 2, from: { dist: 520, height: 70, yaw: -Math.PI * .5 }, to: { dist: 190, height: 26, yaw: -Math.PI * .62 } },
  { id: 'devils-den', chip: 'Devil’s Den', row: 'T2-140', t: day(7, 2, 16, 30), place: "Devil's Den", units: ['cs-1c-hood-robertson-1tx', 'cs-1c-hood-robertson-3ar', 'us-3c-1d-ward', 'us-3c-art-4ny'], title: 'Devil’s Den and Houck’s Ridge', secs: 16, speed: 2, from: { dist: 420, height: 60, yaw: Math.PI * .72 }, to: { dist: 120, height: 12, yaw: Math.PI * .86 } },
  // Round 10 (DEC-CIN10-3): the chapter is aimed at the one unit the layer places on the hill at this minute (the 20th Maine): with the two Alabama regiments named, their centroid lies between the hill and the Alabamians, 1.5 km from either, over an empty slope (the frame at half the shot showed the hill and nobody on it). The Alabama regiments stay in the row's own words (the beat that follows says where the record is silent).
  { id: 'round-top', solo: true, chip: 'Little Round Top', row: 'T2-165', t: day(7, 2, 17, 30), place: 'Little Round Top', units: ['us-5c-1d-vincent-20me'], title: 'Little Round Top: the 20th Maine (the Alabama regiments are not on this ground at this minute)', secs: 16, speed: 2, from: { dist: 380, height: 80, yaw: Math.PI * .5 }, to: { dist: 110, height: 12, yaw: Math.PI * .38 } },
  // Round 9 (DEC-CIN9-8): the gap of Little Round Top, shown as a gap. The march of Law's brigade to the slope is not in the record (register proposal cinema3-law-brigade-lrt-march): at 17:30 the layer places the 20th Maine on the hill and the
  // 15th and 47th Alabama about 1.5 km west, and draws no march between. The beat stands behind the 20th Maine (the one unit placed there) and looks west over the empty slope, slowly, and pulls its focus from the line to the ground the record leaves open.
  // Round 10 (DEC-CIN10-3): the round-9 rig (11 m up, 120 m out) stood in the hill's wood and the crowns filled the frame; the eye now stands 190 m behind the line and 52 m up (130 m and 36 m at the end), over the crowns, looking down the line to the open ground in front of it (frames: round10/gap/).
  // `solo`: the units named are the whole focus (the row's own clause also names the Alabama regiments, which would put the aim between the two, in a place where nobody stands); `gap`: the sentence that stays on the picture while the shot runs.
  { id: 'round-top-gap', beat: true, solo: true, kw: 0.5, clear: 1.8, rack: { from: 0.25, to: 1, u0: 0.3, u1: 0.75 }, chip: 'Little Round Top, the gap', row: 'T2-165', t: day(7, 2, 17, 30), place: 'Little Round Top', units: ['us-5c-1d-vincent-20me'], title: 'Little Round Top at 17:30: the slope the record leaves empty', gap: 'Registered gap: the march of the 15th and 47th Alabama to this slope is not in the record. The layer places them about 1.5 km west at this minute and draws no march; the ground in front of the 20th Maine is empty here because the record is.', secs: 9, speed: 1, from: { dist: 190, height: 52, yaw: -Math.PI * .5 }, to: { dist: 130, height: 36, yaw: -Math.PI * .6 } },
  { id: 'dusk-ech', chip: 'East Cemetery Hill', row: 'T2-198', t: day(7, 2, 19, 30), place: 'East Cemetery Hill', units: ['cs-2c-early-hays', 'cs-2c-early-hoke', 'us-11c-1d-gilsa', 'us-11c-1d-ames'], title: 'East Cemetery Hill at sunset', secs: 16, speed: 1, from: { dist: 520, height: 48, yaw: Math.PI * .72 }, to: { dist: 300, height: 30, yaw: Math.PI * .6 } },
  { id: 'dusk-ech-low', beat: true, kw: 0.4, clear: 1.8, eye: 2.2, chip: 'East Cemetery Hill, low', row: 'T2-198', t: day(7, 2, 19, 30), place: 'East Cemetery Hill', units: ['cs-2c-early-hays', 'cs-2c-early-hoke', 'us-11c-1d-gilsa', 'us-11c-1d-ames'], title: 'East Cemetery Hill at sunset: a low beat at the height of a man', secs: 7, speed: 1, from: { dist: 150, height: 2.4, yaw: Math.PI * .66 }, to: { dist: 105, height: 2.2, yaw: Math.PI * .6 } },
  { id: 'night-lrt', chip: 'Night', row: 'T2-222', t: day(7, 2, 22, 0), place: 'Little Round Top', units: ['us-5c-art-5usd'], title: 'Night on Little Round Top', secs: 16, speed: 1, from: { dist: 360, height: 44, yaw: -Math.PI * .1 }, to: { dist: 200, height: 26, yaw: -Math.PI * .3 } },
  { id: 'cannonade', mass: true, chip: 'Cannonade', row: 'T3-084', t: day(7, 3, 13, 0), place: 'Cemetery Ridge', title: 'The Union batteries on Cemetery Ridge at the start of the cannonade', secs: 18, speed: 1, lens: { from: 44, to: 36 }, from: { dist: 700, height: 230, yaw: -Math.PI * .5 }, to: { dist: 170, height: 20, yaw: -Math.PI * .42 } },
  { id: 'cannonade-cutin', beat: true, kw: 0.3, chip: 'Cannonade, close', row: 'T3-084', t: day(7, 3, 13, 2), place: 'Cemetery Ridge', title: 'The Union batteries on Cemetery Ridge: a close cut-in', secs: 6, speed: 1, from: { dist: 74, height: 6, yaw: -Math.PI * .42 }, to: { dist: 50, height: 4, yaw: -Math.PI * .33 } },
  // Round 12 (DEC-CIN12-3): the charge as a mass. Pickett's three brigades (reconstructed places and hours, DEC-CIN12-1) from a raised oblique view through a long lens; the clock runs from the step-off (15:00, conflict C-030) over the advance.
  { id: 'charge', mass: true, chip: 'The charge', row: 'T3-103', t: day(7, 3, 15, 0), place: 'Seminary Ridge', units: ['cs-1c-pickett-garnett', 'cs-1c-pickett-kemper', 'cs-1c-pickett-armistead'], solo: true, title: 'The advance across the fields: Pickett’s division from the step-off (places and hours reconstructed, marked)', secs: 14, speed: 1, lens: { from: 36, to: 31 }, from: { dist: 640, height: 250, yaw: -Math.PI * .72 }, to: { dist: 520, height: 190, yaw: -Math.PI * .62 } },
  { id: 'angle', chip: 'The Angle', row: 'T3-112', t: day(7, 3, 15, 45), place: 'The Angle', title: 'The Angle and the Copse', secs: 18, speed: 1, from: { dist: 520, height: 90, yaw: -Math.PI * .5 }, to: { dist: 190, height: 30, yaw: -Math.PI * .5 } },
  { id: 'angle-rack', beat: true, kw: 0.4, clear: 2.0, eye: 2.6, rack: { from: 0.36, to: 1, u0: 0.18, u1: 0.62 }, chip: 'The Angle, rack focus', row: 'T3-112', t: day(7, 3, 15, 50), place: 'The Angle', title: 'The Angle: a low beat that pulls focus from the foreground to the wall', secs: 8, speed: 1, from: { dist: 120, height: 3.2, yaw: Math.PI * .5 }, to: { dist: 90, height: 3, yaw: Math.PI * .44 } },
  { id: 'cemetery', chip: 'Cemetery, Nov.', row: 'E-005', t: day(11, 19, 11, 0), chapter: 'epilogue', place: 'Evergreen Cemetery gatehouse', title: 'Evergreen Cemetery, 19 November 1863', secs: 16, speed: 1, from: { dist: 420, height: 70, yaw: Math.PI * .75 }, to: { dist: 240, height: 34, yaw: Math.PI * .65 } },
]);
export const FRAMING_NOTE = 'Camera, cut and pacing: the director’s choice (plausible-procedural). The record gives no viewpoint for this moment.';

export const smootherstep = u => { const x = Math.min(1, Math.max(0, u)); return x * x * x * (x * (x * 6 - 15) + 10); };
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
// ---- framing from the PLACED units. The record gives a place and a time; the layer gives, at that minute, where each unit is drawn. The director aims at those units (their centroid, their spread and the
// axis of their line), so a shot at McPherson Ridge shows the line that is there and not just the name on the map. Nothing is added: the same units, the same positions, the same tiers.
//   basis 'clause'  : the units the row's text names (the shot's `units`) or its own engagement clause names (data/engagements.json); a unit stands for the formation above it. Used when any is placed
//   basis 'near'    : else every drawn unit the layer has placed within `reach` metres of the place
//   basis 'place'   : else (fewer than MIN_PLACED placed) the gazetteer place, as before; the shot is skipped if the gazetteer cannot give it
export const FRAME_REACH_M = 650, MIN_PLACED = 3, REF_SPREAD_M = 140, LINE_ELONG = 1.8, LINE_WINDOW_M = 170;
// Round 12 (DEC-CIN12-3): a MASS shot frames the whole formation (a brigade, a division) and not a window of its line: at film distance a regiment is a thin two-rank line (the formation is the record's), so a division reads only as a mass of lines
// seen together, from a raised oblique view (the eye 0.35 to 0.45 of its distance up, 20 to 25 degrees down) through a longer lens (30 to 36 degrees against the 62 of the other shots: the depth of the field is compressed and the lines stand over one another).
// The scale is the formation's own spread over MASS_REF_M (the spread of a division of three brigades in column of lines, about 420 m), up to MASS_KMAX; nothing is moved, added or hidden.
export const MASS_REF_M = 420, MASS_KMAX = 2.6;
// the distance scale of a shot from the spread of the units it frames: a window of a long line (LINE_WINDOW_M) for an ordinary shot, the whole formation (spread over MASS_REF_M, up to MASS_KMAX) for a mass shot
export function framingK(shot, spread, elong) { if (shot && shot.mass) return Math.min(MASS_KMAX, Math.max(0.55, spread / MASS_REF_M)); return Math.min(1.8, Math.max(0.55, (elong >= LINE_ELONG ? Math.min(spread, LINE_WINDOW_M) : spread) / REF_SPREAD_M)); }
export const lensGain = fov => Math.min(1.8, Math.max(1, Math.tan(31 * Math.PI / 180) / Math.tan(fov * Math.PI / 360)));      // the blur of the depth of field grows with the focal length for a subject framed the same size: the 62 degree lens of the ordinary shots gives 1, a 44 degree lens 1.5, a lens of 36 degrees and under the cap 1.8
export function placedFocus(units, cx, cz, { reach = FRAME_REACH_M, ids = null, minN = MIN_PLACED, minNamed = 1 } = {}) {
  // units: [{x, z, id, anc}] (anc: the ids of the formations above it). Pure: a function of the list and the place.
  let pick = null, basis = 'near';
  if (ids && ids.size) {
    const named = units.filter(u => ids.has(u.id) || (u.anc && u.anc.some(a => ids.has(a)))), near = named.filter(u => Math.hypot(u.x - cx, u.z - cz) <= reach), far = named.filter(u => Math.hypot(u.x - cx, u.z - cz) <= 2.5 * reach);
    if (near.length >= Math.max(minNamed, minN) && near.length < far.length) { pick = near; basis = 'clause-near'; }       // some of the named units stand at the place and some further out (a column still marching in): the frame takes those at the place
    else if (far.length >= minNamed) { pick = far; basis = 'clause'; }
  }
  if (!pick) pick = units.filter(u => Math.hypot(u.x - cx, u.z - cz) <= reach);
  if (pick.length < minN) return { basis: 'place', n: pick.length, x: cx, z: cz, spread: REF_SPREAD_M, axis: null, elong: 1 };
  let mx = 0, mz = 0; for (const u of pick) { mx += u.x; mz += u.z; } mx /= pick.length; mz /= pick.length;
  let sxx = 0, szz = 0, sxz = 0; for (const u of pick) { const dx = u.x - mx, dz = u.z - mz; sxx += dx * dx; szz += dz * dz; sxz += dx * dz; } sxx /= pick.length; szz /= pick.length; sxz /= pick.length;
  const tr = sxx + szz, det = sxx * szz - sxz * sxz, d = Math.sqrt(Math.max(0, tr * tr / 4 - det)), l1 = tr / 2 + d, l2 = Math.max(1e-9, tr / 2 - d);
  const axis = 0.5 * Math.atan2(2 * sxz, sxx - szz);           // direction of the long axis of the placed units, in the (x east, z south) plane: the angle from +x toward +z
  return { basis, n: pick.length, x: mx, z: mz, spread: Math.max(60, 2 * Math.sqrt(l1)), axis, elong: Math.sqrt(l1 / l2) };
}
// yaw (0 looks south, pi/2 east) at which the camera looks along +dir; the long axis of a line seen broadside is crossed at right angles: the viewer then reads the line as a line
export function broadsideDelta(focus, yawA, yawB, maxTurn = Math.PI / 3, minElong = 1.7) {
  if (!focus || focus.basis === 'place' || focus.axis == null || focus.elong < minElong) return 0;
  const along = Math.atan2(Math.cos(focus.axis), Math.sin(focus.axis)), mean = yawA + wrap(yawB - yawA) * 0.5;
  let best = along + Math.PI / 2; best = mean + wrap(best - mean);                     // the two views across the line are along +- pi/2; take the one nearest to the director's own side
  const alt = mean + wrap(along - Math.PI / 2 - mean); if (Math.abs(wrap(alt - mean)) < Math.abs(wrap(best - mean))) best = alt;
  const d = wrap(best - mean); return Math.max(-maxTurn, Math.min(maxTurn, d));
}
// the camera at parameter u (0..1) of a shot. cx, cz: the aim point in the terrain frame; h(x, z): ground height. Returns {x,y,z,yaw,pitch,fov}. The eye moves on a smooth curve between the two
// rigs (distance, height and yaw each eased with the same smootherstep); a small crane lift in the middle keeps it clear of trees on the way; it always looks at the aim point, 3 m above the ground.
// fr (optional) is the framing of the placed units: { k: distance scale, dyaw: turn of both rigs, canopy(x, z): the top of the tallest tree crown the eye would be inside, or -Infinity, inside(x, z): true while the eye is on the loaded ground }.
// The eye is kept at least CLEAR_M above the ground and CROWN_CLEAR_M above any crown it is over.
export const CLEAR_M = 3, CROWN_CLEAR_M = 4, EDGE_M = 160, AIM_EDGE_M = 60;       // AIM_EDGE_M: an aim point beyond the loaded ground is held this far inside its edge       // EDGE_M: the eye stays this far inside the edge of the loaded ground (the skirt of the terrain is never in the picture)
export function shotCamera(shot, u, cx, cz, h, out = {}, fr = null) {
  const e = smootherstep(u), a = shot.from, b = shot.to, k0 = fr && fr.k ? fr.k : 1, k = 1 + (k0 - 1) * (shot.kw ?? 1), clear = shot.clear ?? CLEAR_M, dist = (a.dist + (b.dist - a.dist) * e) * k, yaw = a.yaw + wrap(b.yaw - a.yaw) * e + (fr && fr.dyaw ? fr.dyaw : 0), g = h(cx, cz);
  const height = (a.height + (b.height - a.height) * e) * (0.6 + 0.4 * k) + Math.sin(Math.PI * e) * Math.min(14, 0.04 * dist);
  let x = cx - Math.sin(yaw) * dist, z = cz - Math.cos(yaw) * dist;
  if (fr && fr.inside && !fr.inside(x, z)) { let lo = 0, hi = 1; for (let q = 0; q < 24; q++) { const m = (lo + hi) / 2; if (fr.inside(cx + (x - cx) * m, cz + (z - cz) * m)) lo = m; else hi = m; } x = cx + (x - cx) * lo; z = cz + (z - cz) * lo; }      // the eye never leaves the loaded ground: pulled in along the line to the aim point
  let y = shot.eye != null ? h(x, z) + Math.max(clear, shot.eye) : Math.max(h(x, z) + clear, g + height);           // a low ground beat (shot.eye) keeps its eye that high over the ground UNDER IT, not over the aim point's ground
  if (fr && fr.canopy) { const top = fr.canopy(x, z); if (top > -Infinity) y = Math.max(y, top + CROWN_CLEAR_M); }
  const dx = cx - x, dy = g + 3 - y, dz = cz - z;
  out.x = x; out.y = y; out.z = z; out.yaw = Math.atan2(dx, dz); out.pitch = Math.atan2(dy, Math.hypot(dx, dz)); out.fov = shot.lens ? shot.lens.from + (shot.lens.to - shot.lens.from) * e : 62 - 8 * e; return out;     // a slow push-in on the lens (62 to 54 degrees; a mass shot's own longer lens: round 12, DEC-CIN12-3)
}
// the chapter a shot belongs to (the nearest shot at or before it that is not a beat), and the previous or next chapter from a shot: what the chips and the keys [ and ] step through
export const chapterOf = (i, shots = SHOTS) => { let j = Math.max(0, Math.min(shots.length - 1, i)); while (j > 0 && shots[j].beat) j--; return j; };
export const stepChapter = (i, d, shots = SHOTS) => { let j = chapterOf(i, shots) + d; if (d > 0) { while (j < shots.length && shots[j].beat) j++; } else { j = chapterOf(Math.max(0, j), shots); } return Math.max(0, Math.min(shots.length - 1, j)); };
// the rack focus of a shot at parameter u, as a distance in metres from the eye (aimDist: the eye's distance to the aim point), or null when the shot pulls no focus. Held at `from` until u0, eased to `to` by u1, held after.
export const rackFocus = (shot, u, aimDist) => { const r = shot && shot.rack; if (!r) return null; const e = smootherstep((u - r.u0) / Math.max(1e-6, r.u1 - r.u0)); return aimDist * (r.from + (r.to - r.from) * e); };
// total running time and the schedule of cuts (for the tests and the caption)
export const filmSeconds = (shots = SHOTS) => shots.reduce((s, x) => s + x.secs, 0);

export class Director {
  constructor(th, shots = SHOTS) { this.th = th; this.shots = shots; this.active = false; this.i = -1; this.u = 0; this.phase = 'run'; this.pt = 0; this.veil = 0; this.pos = {}; this.cam = {}; this.aim = null; this.fr = { k: 1, dyaw: 0, canopy: null, inside: (x, z) => th.geo.inside(x, z, EDGE_M) }; this.framing = null; this.waited = 0; this.paused = false; this.rackM = null; this.ids = null; this.trees = null; this.treesFor = null; }
  get shot() { return this.shots[this.i] || null; }
  async start(from = 0) {
    const th = this.th; if (this.active) return; await th.ensureGazetteer(); if (th.dead) return; this.active = true; th.state.film = true; th.controls.cancelAuto(); th.controls.onCancelAuto = () => this.stop('viewer');
    this.cut(from); th.bus.emit('film', { on: true });
  }
  pause(on = !this.paused) { if (!this.active) return false; this.paused = !!on; this.th.setPlaying(!this.paused); this.th.bus.emit('film-pause', { on: this.paused }); return this.paused; }
  next(d = 1) { if (!this.active) return; const j = this.i + d; if (j < 0) this.cut(0); else this.cut(j); }
  // the viewer picks a shot from the list: the film goes on from there (or starts there)
  async goto(i) { if (!this.active) return this.start(i); this.cut(Math.max(0, Math.min(this.shots.length - 1, i))); }
  stop(why = 'end') {
    const th = this.th; if (!this.active) return; this.active = false; this.paused = false; th.state.film = false; this.setVeil(0); if (th.controls) th.controls.onCancelAuto = null;
    th.setPlaying(false); th.setSpeed(1); th.cam.fov = 62 * Math.PI / 180; th.bus.emit('film', { on: false, why });
  }
  setVeil(v) { this.veil = v; const el = this.th.els?.cine && this.th.els.cine.querySelector('#bt-cine-veil'); if (el) el.style.opacity = String(Math.min(VEIL_MAX, v)); }
  cut(i) {
    const th = this.th; if (i >= this.shots.length) return this.stop('end');
    const s = this.shots[i]; this.i = i; this.u = 0; this.phase = 'in'; this.pt = 0;
    const c = th.gazetteerCenter(s.place); if (!c) { return this.cut(i + 1); }            // a place the gazetteer cannot give: the shot is skipped, never guessed
    this.pos = { x: c.x, z: c.z }; this.place = { x: c.x, z: c.z }; this.aim = null; this.framing = null; this.waited = 0; this.fr.k = 1; this.fr.dyaw = 0; this.ids = s.solo ? new Set(s.units) : this.clauseIds(s.row, s.units); if (this.paused) { this.paused = false; th.bus.emit('film-pause', { on: false }); }
    th.setTime(s.t, { chapter: s.chapter || 'battle' }); th.setSpeed(s.speed); th.setPlaying(true);
    th.bus.emit('film-shot', { i, shot: s });
  }
  // the units the row's own engagement clauses name (data/engagements.json); null where the row has none
  clauseIds(row, named) { const ids = new Set(named || []), E = this.th.layer && this.th.layer.engagements; if (E && E.values) for (const c of E.values()) if (c.row === row) for (const u of c.units || []) ids.add(u); return ids.size ? ids : null; }
  // every drawn, placed unit of the layer at the stage's present minute, with the formations above it; null while the stage still shows the previous shot's minute
  placedUnits() {
    const th = this.th, st = th.stage, L = th.layer; if (!st || !L || !st.present || !st.cx) return null;
    if (Math.abs((st.tNow ?? NaN) - th.state.t) > 2) return null;
    if (!this._anc || this._ancFor !== L) { this._ancFor = L; const by = new Map(L.units.map(u => [u.id, u])); this._anc = L.units.map(u => { const a = []; let p = u.parent && by.get(u.parent), g = 0; while (p && g++ < 8) { a.push(p.id); p = p.parent && by.get(p.parent); } return a; }); }
    const out = []; for (let k = 0; k < L.units.length; k++) { const u = L.units[k]; if (!st.present[k] || u.drawn === false) continue; out.push({ x: st.cx[k], z: st.cz[k], id: u.id, anc: this._anc[k] }); }
    return out;
  }
  // the tops of the tree crowns near a point (the vegetation layer's own trees); -Infinity where there is none or no vegetation is loaded
  canopyFn() {
    const th = this.th, tr = th.vegetation && th.vegetation.trees && th.vegetation.trees(); if (!tr || !tr.n) return null;
    if (this.treesFor !== tr.data) { this.treesFor = tr.data; this.trees = canopyIndex(tr, th.T.h.bind(th.T)); }
    return this.trees;
  }
  update(dt) {
    if (!this.active) return; const th = this.th, s = this.shot; if (!s) return;
    if (this.paused) { /* held: the camera, the clock and the veil stand still */ } else if (this.phase === 'in') { this.pt += dt; this.setVeil(VEIL_MAX * (1 - Math.min(1, this.pt / VEIL_IN_S))); if (this.pt >= VEIL_IN_S) { this.phase = 'run'; this.setVeil(0); } }
    else if (this.phase === 'out') { this.pt += dt; this.setVeil(VEIL_MAX * Math.min(1, this.pt / VEIL_OUT_S)); if (this.pt >= VEIL_OUT_S) return this.cut(this.i + 1); }
    if (this.phase !== 'out' && !this.paused) { this.u += dt / s.secs; if (this.u >= 1) { this.u = 1; this.phase = 'out'; this.pt = 0; } }
    this.aimUpdate(s, dt); this.fr.canopy = this.canopyFn();
    shotCamera(s, th.reduceMotion ? 0.5 : this.u, this.pos.x, this.pos.z, th.T.h.bind(th.T), this.cam, this.fr); th.cam.set(this.cam.x, this.cam.y, this.cam.z, this.cam.yaw, this.cam.pitch, this.cam.fov);        // degrees, as Camera.set takes them
    { const c = this.cam; this.rackM = s.rack ? rackFocus(s, th.reduceMotion ? 0.5 : this.u, Math.hypot(this.pos.x - c.x, th.T.h(this.pos.x, this.pos.z) + 3 - c.y, this.pos.z - c.z)) : null; }       // the lens reads this (theatre.applyLens)
  }
  // an aim point beyond the loaded ground (McPherson Ridge and the pike lie outside it) is held AIM_EDGE_M inside the edge: the camera then looks out over the edge of the ground at the units meeting it (no terrain data beyond: the gap is said in the caption). Returns true if moved.
  clampAim(p) {
    const T = this.th.T; if (!T || !Number.isFinite(T.W) || !Number.isFinite(T.H)) return false;
    const mx = T.W / 2 - AIM_EDGE_M, mz = T.H / 2 - AIM_EDGE_M, x = Math.max(-mx, Math.min(mx, p.x)), z = Math.max(-mz, Math.min(mz, p.z)); const moved = x !== p.x || z !== p.z; p.x = x; p.z = z; return moved;
  }
  // the broadside turn if the whole path then stays on the loaded ground (sampled), else no turn, else the other broadside side
  chooseTurn(s, f) {
    const b = broadsideDelta(f, s.from.yaw, s.to.yaw), k = framingK(s, f.spread, f.elong), ok = d => { for (let q = 0; q <= 16; q++) { const u = q / 16, e = smootherstep(u), yaw = s.from.yaw + wrap(s.to.yaw - s.from.yaw) * e + d, dist = (s.from.dist + (s.to.dist - s.from.dist) * e) * k; if (!this.fr.inside(f.x - Math.sin(yaw) * dist, f.z - Math.cos(yaw) * dist)) return false; } return true; };
    const cand = [b, 0, b ? -b : 0]; for (const m of [0.5, 1, 1.5, 2, 2.5, 3.1]) cand.push(m, -m); for (const d of cand) if (ok(d)) return d; return 0;       // the broadside turn, none, the other broadside, then any turn that keeps the eye on the loaded ground
  }
  // the aim point follows the placed units (they march and fight during the shot): it is fixed from the first valid minute and then eased (about 1.5 s) toward the units' centroid, never jumping
  aimUpdate(s, dt) {
    const units = this.placedUnits(); if (!units) { this.waited += dt; return; }
    const f = placedFocus(units, this.place.x, this.place.z, { ids: this.ids, minN: this.shot && this.shot.solo ? 1 : MIN_PLACED }), edge = this.clampAim(f);
    if (f.basis === 'place') { if (!this.framing) this.framing = { basis: 'place', n: f.n }; return; }
    const first = !this.aim; if (first) { this.aim = { x: f.x, z: f.z, spread: f.spread, dyaw: this.chooseTurn(s, f), axis: f.axis, elong: f.elong }; this.th.bus.emit('film-framing', { i: this.i, basis: f.basis, n: f.n, spread: Math.round(f.spread), tracking: f.elong >= LINE_ELONG, edge }); }
    const a = 1 - Math.exp(-dt / 1.5), A = this.aim; if (!first) { A.x += (f.x - A.x) * a; A.z += (f.z - A.z) * a; A.spread += (f.spread - A.spread) * a; A.axis = f.axis; A.elong = f.elong; }
    // a long line is not framed whole (its men would shrink to specks): the lens takes a window of it (LINE_WINDOW_M) and the aim travels along the line during the shot, left to right as the camera sees it
    const line = !s.mass && A.elong >= LINE_ELONG, span = line ? Math.min(A.spread, LINE_WINDOW_M) : A.spread; this.fr.k = framingK(s, A.spread, A.elong); this.fr.dyaw = A.dyaw;
    let ox = 0, oz = 0;
    if (line && A.axis != null) {
      const dx = Math.cos(A.axis), dz = Math.sin(A.axis), yaw = s.from.yaw + wrap(s.to.yaw - s.from.yaw) * 0.5 + A.dyaw, rx = -Math.cos(yaw), rz = Math.sin(yaw), sg = dx * rx + dz * rz >= 0 ? 1 : -1, travel = Math.min(1.5 * A.spread, 520), e = smootherstep(this.u) - 0.5;
      ox = dx * sg * travel * e; oz = dz * sg * travel * e;
    }
    const q = { x: A.x + ox, z: A.z + oz }; this.clampAim(q); this.framing = { basis: f.basis, n: f.n, edge }; this.pos.x = q.x; this.pos.z = q.z;
  }
}
// a lookup over the tree list of the vegetation layer: canopy(x, z) = the top (m above the sea frame of the terrain) of the highest crown whose circle, grown by 2 m, contains the point; -Infinity if none
export function canopyIndex(tr, ground, stride = tr.stride || 9) {
  const CELL = 40, cells = new Map(), d = tr.data;
  for (let i = 0; i < tr.n; i++) { const o = i * stride, key = Math.floor(d[o] / CELL) * 100003 + Math.floor(d[o + 1] / CELL); let c = cells.get(key); if (!c) cells.set(key, c = []); c.push(i); }
  return (x, z) => {
    const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL); let top = -Infinity;
    for (let a = cx - 1; a <= cx + 1; a++) for (let b = cz - 1; b <= cz + 1; b++) { const c = cells.get(a * 100003 + b); if (!c) continue; for (const i of c) { const o = i * stride, r = d[o + 3] + 2, dx = d[o] - x, dz = d[o + 1] - z; if (dx * dx + dz * dz <= r * r) { const t = ground(d[o], d[o + 1]) + d[o + 2]; if (t > top) top = t; } } }
    return top;
  };
}

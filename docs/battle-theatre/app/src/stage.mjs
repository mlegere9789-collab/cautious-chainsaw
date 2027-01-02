// The stage turns history-layer events into the renderer's unit, soldier and gun tables. Everything the viewer sees about units is a PURE FUNCTION OF TIME:
// the sim EventCache (docs/battle-theatre/sim/cache.mjs) holds the events and snapshots, state(t) = reduce(snapshot <= t, events in (snapshot, t]),
// and a unit's position/heading/clip/formation/losses at t is computed from that state and t alone. A seek therefore equals sequential playback (gate Q12).
// The arrival rule (gate Q04) is enforced twice: the cache rejects events outside a unit's presence window, and the stage will not draw a unit whose
// window has not opened, whatever the events say.
//
// Contract 1.3 on the stage:
//  * 'state' events (one man leaves the line): the man's index inside the unit is his renderer figure. A killed or wounded man falls (the prototype's fall clip, then lies) at the time the solver gave him;
//    a missing man is counted in the unit's running ranges but not animated (the renderer cannot show a man leaving the line). The fall table (sold1.x, in the renderer's animation clock) is rewritten by this
//    stage; a man who has fallen STAYS WHERE HE FELL: his slot in the unit's frame is rewritten every time the unit moves or turns, so the unit marches away from him.
//  * 'formation' events: the figures of a unit blend from one slot layout (column of fours) to the other (line) over duration_s with a smoothstep: no snap. Only column_fours and line on a foot unit that has both
//    layouts are drawn; any other value is listed in `unsupported` (never dropped silently).
//  * guns and their crews (world.extra) follow their battery; limbers, caissons and teams have no model in the renderer and are not drawn.
import { BATTLE } from './clock.mjs';
import { EventCache, hashState } from '../../sim/cache.mjs';
import { fmix32 } from '../../sim/rng.mjs';
import { hsh } from '../../render/prototype/src/math.mjs';
import { soldierPlace } from '../../render/prototype/src/world.mjs';
import { ACTIVITIES } from './history/contract.mjs';
import { angleLerp } from './geo.mjs';
import { gunsOnField } from './history/guns-schedule.mjs';
import { SEED } from './config.mjs';

export const HIDDEN = 1e6;                 // hidden units and guns are parked here: far outside every frustum and culled on the CPU
export const FALL_NEVER = 1e9;             // the prototype's “never falls” time in the soldier table
const UNIT_STRIDE = 12;
export const WHEEL_FLANK_MS = 1.303867, MAX_TURN_S = 7200;      // WHEEL_FLANK_MS: the wheeling flank takes the full step, 28 in. at 110 a minute (Hardee 382, drill-timing.json wheel_flank_quick, documented): a block of radius r wheels through dA in no less than dA r / WHEEL_FLANK_MS; MAX_TURN_S: a stated ceiling (two hours) on any turn; the exact far-end rule (turnTimeFor, below) needs up to about 66 min for a wide front on a sharp bend at double-quick speed, so a lower ceiling would break the documented far-end bound (a gun piece at 36 m out reached 2.6 m/s at 600 s), which is never moved: those turns are tier plausible-procedural
export const TURN_S = 25, MAX_TURN_EDGE_MS = 2.5146;      // TURN_S: the shortest turn; MAX_TURN_EDGE_MS: the fastest the outer edge of a formation may move while it turns = the documented urgent double quick, 180 steps a minute of 33 in. (Hardee para 114; app/data/anim3d/drill-timing.json double_quick_urgent): a block cannot turn faster than a man can move (a train turned in 25 s moved its far end at 30 m/s; the earlier 4.4 m/s was an undocumented tuning value, gate Q05.3)
const NEVER = { from: Infinity, to: null };      // a unit with no arrival record (not on the field, or no gate) is never present
// the speed of the fastest segment of a path leg (seconds, metres) while t lies inside the leg; 0 outside it (the unit is not moving on that leg)
const PATH_VMAX = new WeakMap();
function pathSpeedAt(p, t) {
  if (!p || !p.t || p.t.length < 2 || t < p.t[0] - 1e-9 || t > p.t[p.t.length - 1] + 1e-9) return 0;
  let v = PATH_VMAX.get(p); if (v === undefined) { v = 0; for (let k = 0; k + 1 < p.t.length; k++) { const dt = p.t[k + 1] - p.t[k]; if (dt > 0) v = Math.max(v, Math.hypot(p.x[k + 1] - p.x[k], p.z[k + 1] - p.z[k]) / dt); } PATH_VMAX.set(p, v); }
  return v;
}
const smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const bearingToH = deg => Math.PI - deg * Math.PI / 180;
const upperBound = (a, t) => { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] <= t) lo = m + 1; else hi = m; } return lo; };
const FATE_CODE = { killed: 0, wounded: 1, missing: 2 };

export class Stage {
  constructor({ layer, world, T, geo }) {
    this.layer = layer; this.w = world; this.T = T; this.geo = geo; this.n = world.units.length; this.nL = layer.units.length; this.extra = world.extra || [];
    this.index = new Map(layer.units.map((u, i) => [u.id, i]));
    this.slots = world.units.map((u, i) => ({ x: world.unitF[i * UNIT_STRIDE], z: world.unitF[i * UNIT_STRIDE + 1], h: world.unitF[i * UNIT_STRIDE + 2] }));
    this.klass = world.units.map(u => u.klass); this.count = world.units.map(u => u.count); this.team = world.units.map(u => u.team);
    this.gunOf = new Int32Array(this.n).fill(-1); world.units.forEach((u, i) => { if (u.gun != null) this.gunOf[i] = u.gun; });
    this.gunSteps = world.units.map(u => u.gunSteps || null);      // per battery: [[from_min, guns on the field]] (history layer guns.schedule), or null
    this.gun0 = Float32Array.from(world.gunF);                        // the guns as built (period, phase, position)
    this.bbox = world.units.map(u => this._bbox(u));
    // round 12: a unit with a second layout (a printed or reconstructed change of formation) has its footprint follow the blend: the plate and the marks of the overlay read the same men the figures draw (before, a column's footprint stayed round a line of men)
    this.bboxAlt = world.units.map(u => (u.alt ? this._bboxOf(u.alt, u.count) : null)); this.fbNow = new Float32Array(world.units.length); this._bb = [0, 0, 0, 0];
    this.turnR = this._turnRadii();                                         // the radius of the figure farthest from each unit's origin (what a rigid turn swings): soldiers in either layout, and for a battery its gun pieces and their crews
    this.sold0 = Float32Array.from(world.sold);                        // the slots as built (the first layout): the rewrite restores from here
    this.turnBox = this._turnBoxes();                                      // [widest lateral reach, rearmost, foremost] of the same figures: the corners that a rigid turn swings (turnTimeFor)
    this.present = new Uint8Array(this.n); this.gunLive = new Uint8Array(this.n).fill(1); this.act = new Array(this.n).fill(null); this.pcs = new Array(this.n).fill(null); this.sig = new Float32Array(this.n); this.cx = new Float32Array(this.n); this.cz = new Float32Array(this.n); this.ch = new Float32Array(this.n);
    this.gunSince = null; this.dirtyUnits = true; this.dirtyGuns = true; this.dirtySlots = false; this.dirtyFalls = false; this.builtTo = -Infinity; this.rejected = [];
    this.animT = undefined; this.rebaseFlag = true; this.unsupported = []; this.detail = []; this.dt = new Array(this.nL).fill(null); this.track = new Array(this.nL).fill(null);
    for (let i = 0; i < this.nL; i++) { const u = world.units[i]; u.r0 = u.radius; }
    this.stats = { units: 0, soldiers: 0, union: 0, confederate: 0, mounted: 0, guns: 0, down: 0 };
  }
  _turnRadii() {
    const W = this.w, s0 = this.sold0 || W.sold, r = new Float64Array(this.nL);
    for (let i = 0; i < this.nL; i++) {
      const w = W.units[i]; let m = 0;
      for (let k = 0; k < w.count; k++) m = Math.max(m, Math.hypot(s0[(w.first + k) * 4], s0[(w.first + k) * 4 + 1]));
      if (w.alt) for (let k = 0; k < w.count; k++) m = Math.max(m, Math.hypot(w.alt[k * 2], w.alt[k * 2 + 1]));
      r[i] = m;
    }
    W.units.forEach((w, j) => {
      if (j < this.nL || !w.crew) return; const e = W.extra[j - this.nL]; let c = 0;
      for (let k = 0; k < w.count; k++) c = Math.max(c, Math.hypot(s0[(w.first + k) * 4], s0[(w.first + k) * 4 + 1]));
      r[w.parent] = Math.max(r[w.parent], Math.hypot(e.dx, e.dz) + c);
    });
    return r;
  }
  _turnBoxes() {                                                          // per unit the lateral reach |x| and the depth range [zmin, zmax] of every figure the turn swings (soldiers in either layout; a battery's gun pieces and crews: offset plus the crew's own reach, a safe bound)
    const W = this.w, s0 = this.sold0 || W.sold, b = Array.from({ length: this.nL }, () => [0, 0, 0]);
    const add = (q, x, z) => { q[0] = Math.max(q[0], Math.abs(x)); q[1] = Math.min(q[1], z); q[2] = Math.max(q[2], z); };
    for (let i = 0; i < this.nL; i++) { const w = W.units[i]; for (let k = 0; k < w.count; k++) add(b[i], s0[(w.first + k) * 4], s0[(w.first + k) * 4 + 1]); if (w.alt) for (let k = 0; k < w.count; k++) add(b[i], w.alt[k * 2], w.alt[k * 2 + 1]); }
    W.units.forEach((w, j) => {
      if (j < this.nL || !w.crew) return; const e = W.extra[j - this.nL], q = b[w.parent]; let cx = 0, czn = 0, czp = 0;
      for (let k = 0; k < w.count; k++) { cx = Math.max(cx, Math.abs(s0[(w.first + k) * 4])); czn = Math.min(czn, s0[(w.first + k) * 4 + 1]); czp = Math.max(czp, s0[(w.first + k) * 4 + 1]); }
      add(q, Math.abs(e.dx) + cx, e.dz + czn); add(q, Math.abs(e.dx) + cx, e.dz + czp);
    });
    return b;
  }
  // the peak speed of the farthest figures of a block that turns by dA (signed, radians) in T seconds while the unit moves at v along the new heading `to`: the unit's velocity plus the rotation of each corner of the block, the smoothstep turn, exact kinematics (not the gate's sqrt rule, which is a column's and is looser for a wide front: a gun 50 m out on the flank adds its swing to the unit's speed)
  _turnPeak(box, dSigned, to, v, T) {
    const [X, z0, z1] = box, corners = [[X, z0], [-X, z0], [X, z1], [-X, z1]], dx = Math.sin(to) * v, dz = Math.cos(to) * v; let peak = 0;
    for (let k = 0; k <= 24; k++) {
      const u = k / 24, th = to - dSigned * (1 - smooth(u)), w = 6 * u * (1 - u) * dSigned / T, c = Math.cos(th), sn = Math.sin(th);
      for (const [x, z] of corners) peak = Math.max(peak, Math.hypot(dx + w * (-x * sn + z * c), dz + w * (-x * c - z * sn)));
    }
    return peak;
  }
  _bboxOf(sl, n) { let a = 1e9, b = -1e9, c = 1e9, d = -1e9; if (!n) return [-1, 1, -1, 1]; for (let k = 0; k < n; k++) { const x = sl[k * 2], z = sl[k * 2 + 1]; if (x < a) a = x; if (x > b) b = x; if (z < c) c = z; if (z > d) d = z; } return [a - 1, b + 1, c - 1, d + 1]; }
  _bbox(u) { // local extents of the formation around the unit origin: [minLateral, maxLateral, minDepth, maxDepth] in metres
    const s = this.w.sold; let a = 1e9, b = -1e9, c = 1e9, d = -1e9; if (!u.count) return [-1, 1, -1, 1];
    for (let k = 0; k < u.count; k++) { const i = (u.first + k) * 4, x = s[i], z = s[i + 1]; if (x < a) a = x; if (x > b) b = x; if (z < c) c = z; if (z > d) d = z; }
    return [a - 1, b + 1, c - 1, d + 1];
  }
  // the renderer’s animation clock was reset (a seek, a scenario change, the clock’s wrap): the next apply() recomputes every fall time against the new clock
  rebase() { this.rebaseFlag = true; }

  // ---- the state of one unit: a pure step, shared by the cache reducer and by the per-unit replay used for the places where men fell
  _step(cur, e) {
    if (e.type === 'enter') return { x: e.x, z: e.z, path: null, act: 'stand', pcs: null, head: null, headFrom: null, actT: e.t, t0: e.t, loss: null, fb0: 0, fb1: 0, ft0: e.t, fdur: 1 };
    if (!cur) return cur;                                                  // events for a unit that is not on the field do nothing
    if (e.type === 'path') return { ...cur, path: e.path };
    if (e.type === 'activity') {
      if (cur.head == null) return { ...cur, act: e.activity, pcs: e.pieces || null, head: e.head ?? 0, headFrom: e.head ?? 0, actT: e.t, turnS: TURN_S };
      const from = this._heading(cur, e.t), to = e.head ?? cur.head, ui = this.index.get(e.unit), bb = this.bbox[ui] || [-1, 1, -1, 1], ext = Math.max(this.turnR[ui] || 0, Math.hypot(Math.max(Math.abs(bb[0]), Math.abs(bb[1])), Math.max(Math.abs(bb[2]), Math.abs(bb[3]))) - 1.5);
      const dA = Math.abs(((to - from + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI);
      // a block turns as a rigid body about its origin. Two times bind it. (1) The wheel: its far end, radius r, swings at the wheeling flank's documented full step at most (WHEEL_FLANK_MS, Hardee 382): T >= dA r / WHEEL_FLANK_MS; a turn at that rate is the drill's own and is tier inferred (the geometry is ours). (2) and (3) The far end also moves with the unit, and the gate's rule for a column (GATE-SPEC-B Q05.3, DD-G-Q05-03) is that its speed sqrt(v^2 + (omega r)^2) at the peak of the smoothstep turn (omega = 1.5 dA / T) stays within MAX_TURN_EDGE_MS: T >= 1.5 dA r / sqrt(MAX^2 - v^2). Where (2) is the longer, or the 25 s floor is, the time is the product's own and the turn is tier plausible-procedural (a unit on a double-quick leg has little room, so such turns are long, up to MAX_TURN_S; the card says so).
      const v = Math.max(e.vHint || 0, pathSpeedAt(cur.path, e.t)), room = Math.max(Math.sqrt(Math.max(MAX_TURN_EDGE_MS * MAX_TURN_EDGE_MS - v * v, 0)), 1e-6), tWheel = dA * ext / WHEEL_FLANK_MS, tEdge = 1.5 * dA * ext / room;
      let tMin = Math.max(TURN_S, tWheel, tEdge), turnS = Math.min(MAX_TURN_S, tMin);
      // (3) the exact speed of the corners of the block (a wide front or a line of guns adds its swing to the unit's own speed; the sqrt rule of (2) is a column's): the smallest T at which no corner exceeds the urgent double quick, found by bisection (the peak falls as T grows)
      const dS = ((to - from + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI, box = this.turnBox[ui] || [ext, -ext, ext], lim = MAX_TURN_EDGE_MS * 0.999;
      let tBox = 0;
      if (dA > 1e-9 && this._turnPeak(box, dS, to, v, turnS) > lim) { if (turnS < MAX_TURN_S) { let lo = turnS, hi = MAX_TURN_S; for (let k = 0; k < 30 && hi - lo > 0.5; k++) { const m = (lo + hi) / 2; if (this._turnPeak(box, dS, to, v, m) > lim) lo = m; else hi = m; } tBox = turnS = hi; } }
      return { ...cur, headFrom: from, act: e.activity, pcs: e.pieces || null, head: to, actT: e.t, turnS, turnTier: turnS === tWheel && tWheel >= tEdge && !tBox ? 'inferred' : 'plausible-procedural' };
    }
    if (e.type === 'state') return { ...cur, loss: e.loss };
    if (e.type === 'formation') return { ...cur, fb0: this._blend(cur, e.t), fb1: e.target, ft0: e.t, fdur: e.dur };
    if (e.type === 'leave') return null;
    return cur;
  }
  _blend(rec, t) { return rec.fb0 + (rec.fb1 - rec.fb0) * smooth((t - rec.ft0) / rec.fdur); }

  // ---- history -> event cache (seconds). Positions become render-frame metres here, once, so the cache state is final.
  loadScenario(scenario) {
    this.choices = (scenario && scenario.choices) || {};              // the scenario's choices on the source conflicts: the crowd driver reads the ones that reach it (CF-GUN-DOUBLE-CANISTER, crowd/anim.mjs)
    const { arrivals, events } = this.layer.both(scenario), n = this.n, nL = this.nL, geo = this.geo, W = this.w;
    for (const i of this.detail) this._restoreUnit(i);                // a unit the previous scenario rewrote goes back to the slots as built
    const presence = {}, lastLeave = new Map();
    for (const e of events) if (e.type === 'leave') lastLeave.set(e.unit, e.t * 60);
    // a unit with no documented leave is on the field to the end of the campaign chapter (the last minute the record covers: 15 July 00:00), and not beyond it: nothing in the record puts an army unit at Gettysburg on 18 or 19 November 1863
    // (the armies left in July), so the epilogue chapter draws none (open gap, docs/battle-theatre/GOVERNANCE/final-passes/ui-defects-2027-01-02.md)
    for (const a of arrivals) presence[a.unit] = { from: a.earliest * 60, to: lastLeave.has(a.unit) ? lastLeave.get(a.unit) : BATTLE.to * 60 };
    this.presence = presence; this.arrivals = new Map(arrivals.map(a => [a.unit, a]));
    const idx = this.index;
    const reducer = (state, e) => { const i = idx.get(e.unit), cur = state.u[i]; const nxt = this._step(cur, e); if (nxt === cur) return state; const u = state.u.slice(); u[i] = nxt; return { u }; };
    const cache = new EventCache({ init: () => ({ u: new Array(nL).fill(null) }), reducer, snapshotEvery: 1800, seed: SEED, scenario: scenario?.id || 'pdf-recommended', presence });
    this.track = new Array(nL).fill(null); this.unsupported = [];
    const falls = new Map(), lossEv = new Map(), crewLoss = new Map();       // crewLoss: crew unit index -> the falls of the men of that detachment (a crew man is one of the battery's own figures: one-to-one, none is added)
    // the legs of every unit (seconds, metres), so that a heading change dated at the very start of a leg (the unit turns as it steps off) knows the speed of that leg: events of one instant are applied in the order given, the turn before the path
    const legsBy = new Map();
    for (const e of events) if (e.type === 'path' && e.wp.length > 1) { let v = 0, prev = null; for (const w of e.wp) { const [x, z] = geo.xz(w.lng, w.lat); if (prev && w.t > prev.t) v = Math.max(v, Math.hypot(x - prev.x, z - prev.z) / ((w.t - prev.t) * 60)); prev = { x, z, t: w.t }; } if (!legsBy.has(e.unit)) legsBy.set(e.unit, []); legsBy.get(e.unit).push({ t0: e.wp[0].t * 60, t1: e.wp[e.wp.length - 1].t * 60, v }); }
    for (const e of events) {
      const i = this.index.get(e.unit), ev = { t: e.t * 60, unit: e.unit, type: e.type };
      if (e.type === 'enter') { const [x, z] = geo.xz(e.at.lng, e.at.lat); ev.x = x; ev.z = z; }
      if (e.type === 'path') { ev.path = { t: e.wp.map(w => w.t * 60), x: [], z: [], s: e.wp.map(w => w.sigma_m) }; for (const w of e.wp) { const [x, z] = geo.xz(w.lng, w.lat); ev.path.x.push(x); ev.path.z.push(z); } }
      if (e.type === 'activity') { ev.activity = e.activity; if (e.pieces) ev.pieces = e.pieces; if (e.heading_deg != null) ev.head = bearingToH(e.heading_deg); const lg = (legsBy.get(e.unit) || []).filter(l => ev.t >= l.t0 - 1e-6 && ev.t <= l.t1 + 1e-6); if (lg.length) ev.vHint = Math.max(...lg.map(l => l.v)); }
      if (e.type === 'formation') {
        const w = W.units[i], target = w && w.alt ? (e.formation === w.altFormation ? 1 : e.formation === w.baseFormation ? 0 : null) : null;
        if (target == null) { this.unsupported.push({ unit: e.unit, formation: e.formation, t: e.t, reason: w && w.alt ? `the unit has the layouts ${w.baseFormation} and ${w.altFormation} only` : 'the renderer has one slot layout for this unit (no second layout was built: the unit has no printed change of formation, or it is mounted)' }); continue; }
        ev.target = target; ev.dur = e.duration_s || 90;
      }
      if (e.type === 'state') {
        const w = W.units[i];
        if (!(e.agent < (w ? w.count : 0))) {
          const cf = w && w.guns ? this._crewFigure(i, e.agent) : null;
          if (cf) { if (!crewLoss.has(cf.ui)) crewLoss.set(cf.ui, []); crewLoss.get(cf.ui).push({ agent: cf.k, t: ev.t, fate: FATE_CODE[e.fate] }); continue; }      // a man of a drawn piece's detachment: he falls at his post (state 12 of the gun drill); the unit's loss accounting is unchanged
          this.unsupported.push({ unit: e.unit, state: e.agent, t: e.t, reason: 'the figure is not one of the unit’s drawn figures (a crew figure of a drawn gun is not given a fall)' }); continue; }
        ev.loss = { strength_now: e.strength_now, killed: e.killed, wounded: e.wounded, missing: e.missing, down: e.down };
        if (!lossEv.has(i)) lossEv.set(i, []); lossEv.get(i).push({ agent: e.agent, t: ev.t, fate: FATE_CODE[e.fate] });
      }
      if (cache.add(ev) && i != null) { if (!this.track[i]) this.track[i] = []; this.track[i].push(ev); }
    }
    this.crewLoss = new Map(); for (const [cu, le] of crewLoss) { le.sort((a, b) => a.t - b.t || a.agent - b.agent); this.crewLoss.set(cu, { t: Float64Array.from(le, x => x.t), agent: Int32Array.from(le, x => x.agent), fate: Uint8Array.from(le, x => x.fate), anim: Uint8Array.from(le, x => x.fate === 2 ? 0 : 1) }); }
    this.cache = cache; this.builtTo = -Infinity; this.rejected = cache.rejected; this.dirtyUnits = this.dirtyGuns = true;
    // fall plans per unit and the units whose slots the stage rewrites (those with men to fall, those with a second layout)
    this.dt = new Array(nL).fill(null); this.detail = [];
    for (let i = 0; i < nL; i++) {
      const w = W.units[i], le = lossEv.get(i), alt = w.alt || null; if (!le && !alt) continue;
      let L = null;
      if (le) {
        le.sort((a, b) => a.t - b.t || a.agent - b.agent);
        const m = le.length; L = { t: new Float64Array(m), agent: new Int32Array(m), fate: new Uint8Array(m), anim: new Uint8Array(m), cum: new Int32Array(m + 1), px: new Float32Array(m).fill(NaN), pz: new Float32Array(m).fill(NaN), jOf: new Int32Array(w.count).fill(-1) };
        le.forEach((x, j) => { L.t[j] = x.t; L.agent[j] = x.agent; L.fate[j] = x.fate; L.anim[j] = x.fate === 2 ? 0 : 1; L.cum[j + 1] = L.cum[j] + L.anim[j]; if (L.anim[j]) L.jOf[x.agent] = j; });
      }
      this.dt[i] = { loss: L, alt, k: 0, sig: null }; this.detail.push(i); this._restoreUnit(i);
    }
    this.rebaseFlag = true; this.dirtySlots = this.dirtyFalls = true;
    this.segs = null; this.segsVersion = (this.segsVersion || 0) + 1;                // the crowd (src/crowd) asks for the activity timelines lazily: unitSegments(i)
    this.lastKey = null; return { events: events.length, rejected: cache.rejected.length, unsupported: this.unsupported.length };
  }
  // ---- what the animation needs from the history: each unit's ACTIVITY TIMELINE in simulation seconds, from the same admitted events the cache holds (so it can never disagree with where the unit is).
  // A segment is { t0, activity, speed, night }: the ground speed is the speed of the path leg the unit is on (0 outside the path), a unit that moves is 'march' (or 'double_quick' above 2 m/s) whatever the last activity
  // event said, a unit that does not move keeps the activity the layer named. Night is the local-time convention 19:30 - 04:30 (plausible-procedural; it only chooses the camp clips: sleeping or sitting at the fire).
  unitSegments(i) {
    if (!this.segs) this.segs = new Array(this.nL).fill(undefined);
    if (this.segs[i] !== undefined) return this.segs[i];
    const tr = this.track[i]; if (!tr || !tr.length) return (this.segs[i] = []);
    const ev = tr.slice().sort((a, b) => a.t - b.t), times = new Set(); let leaveT = Infinity;
    for (const e of ev) { if (e.type === 'enter' || e.type === 'activity' || e.type === 'path' || e.type === 'leave') times.add(e.t); if (e.type === 'path') for (const t of e.path.t) times.add(t); if (e.type === 'leave') leaveT = Math.min(leaveT, e.t); }
    const T = [...times].filter(t => t <= leaveT).sort((a, b) => a - b), out = []; let act = 'stand', path = null, on = false, ei = 0, pc = null;
    for (const tb of T) {
      while (ei < ev.length && ev[ei].t <= tb) { const e = ev[ei++]; if (e.type === 'enter') { on = true; act = 'stand'; path = null; pc = null; } else if (!on) continue; else if (e.type === 'path') path = e.path; else if (e.type === 'activity') { act = e.activity; pc = e.pieces || null; } else if (e.type === 'leave') on = false; }
      if (!on) continue;
      let v = 0; if (path) { const p = path, k = p.t.length - 1; if (tb >= p.t[0] && tb < p.t[k]) { let j = 0; while (p.t[j + 1] <= tb) j++; const dt = p.t[j + 1] - p.t[j]; v = dt > 0 ? Math.hypot(p.x[j + 1] - p.x[j], p.z[j + 1] - p.z[j]) / dt : 0; } }
      const moving = v > 0.15, a = moving ? (v > 2.0 ? 'double_quick' : 'march') : (act === 'march' || act === 'double_quick' ? 'stand' : act), sp = moving ? v : 0, prev = out[out.length - 1], pcOut = a === 'serve_guns' ? pc : null;
      if (prev && prev.activity === a && Math.abs(prev.speed - sp) < 0.02 && (prev.pieces || null) === pcOut) continue;
      const tod = (tb / 60) % 1440; out.push({ t0: tb, activity: a, speed: sp, night: tod < 270 || tod >= 1170, ...(pcOut ? { pieces: pcOut } : {}) });
    }
    return (this.segs[i] = out);
  }
  // the men who fall in unit i: { t (seconds), figure index, fate (0 killed, 1 wounded), anim } sorted by time; missing men are listed with anim 0 (they do not fall in the picture)
  // the detachment of piece g of battery i is made of the battery's last 9 x guns figures (figure index >= its own count): { ui: the crew group's world index, k: the man's post }, or null
  _crewFigure(i, agent) {
    const w = this.w.units[i], cpg = this.w.crewPerGun || 9, c = agent - w.count, g = Math.floor(c / cpg); if (!(c >= 0) || g >= w.guns) return null;
    if (!this.crewUi) { this.crewUi = new Map(); this.extra.forEach((e, j) => this.crewUi.set(e.parent * 1000 + e.k, this.nL + j)); }
    const ui = this.crewUi.get(i * 1000 + g); return ui == null ? null : { ui, k: c % cpg };
  }
  // the men who fall at the guns of crew group ui (a world index >= the layer's): the same shape as fallInfo, or null
  crewFallInfo(ui) { return (this.crewLoss && this.crewLoss.get(ui)) || null; }
  fallInfo(i) { const d = this.dt[i], L = d && d.loss; if (!L) return null; return { t: L.t, agent: L.agent, fate: L.fate, anim: L.anim }; }
  _restoreUnit(i) { const w = this.w.units[i], s = this.w.sold, s1 = this.w.sold1, s0 = this.sold0; for (let a = 0; a < w.count; a++) { const g = w.first + a; s[g * 4] = s0[g * 4]; s[g * 4 + 1] = s0[g * 4 + 1]; s1[g * 4] = FALL_NEVER; } w.radius = w.r0; }
  _heading(rec, t) { return rec.head == null ? 0 : angleLerp(rec.headFrom, rec.head, smooth((t - rec.actT) / (rec.turnS || TURN_S))); }
  _pos(rec, t, out) {   // out = [x, z, sigma_m]
    const p = rec.path;
    if (!p) { out[0] = rec.x; out[1] = rec.z; out[2] = 200; return out; }
    const k = p.t.length - 1;
    if (t <= p.t[0]) { out[0] = p.x[0]; out[1] = p.z[0]; out[2] = p.s[0]; return out; }
    if (t >= p.t[k]) { out[0] = p.x[k]; out[1] = p.z[k]; out[2] = p.s[k]; return out; }
    let i = 0; while (p.t[i + 1] < t) i++;
    const f = (t - p.t[i]) / (p.t[i + 1] - p.t[i]);
    out[0] = p.x[i] + (p.x[i + 1] - p.x[i]) * f; out[1] = p.z[i] + (p.z[i + 1] - p.z[i]) * f; out[2] = p.s[i] + (p.s[i + 1] - p.s[i]) * f; return out;
  }
  // the unit's state at any time from its own events only (cheap: a unit has a handful of events)
  _replay(i, tSec) { let rec = null; const tr = this.track[i]; if (tr) for (const e of tr) { if (e.t > tSec) break; rec = this._step(rec, e); } return rec; }

  // state at a time (pure). Fills the CPU unit table the LOD code reads and marks what must be uploaded. animT: the renderer's animation clock now (see rebase()).
  apply(tMin, animT = this.animT) {
    const tSec = tMin * 60, cache = this.cache; this.tNow = tMin;
    if (tSec > this.builtTo + 3600) { cache.build(tSec + 7200); this.builtTo = tSec + 7200; }
    const st = cache.at(tSec), f = this.w.unitF, o2 = [0, 0, 0], pres = this.presence, ids = this.layer.units, nL = this.nL;
    let units = 0, soldiers = 0, uni = 0, con = 0, mounted = 0, changed = false;
    for (let i = 0; i < this.n; i++) {
      const o = i * UNIT_STRIDE; let x = HIDDEN, z = HIDDEN, h = f[o + 2], clip = f[o + 3], act = null, on = false, pcs = null;
      if (i < nL) {
        const rec = st.u[i], p = pres[ids[i].id] || NEVER; on = !!rec && tSec >= p.from && (p.to == null || tSec <= p.to);
        if (on) { this._pos(rec, tSec, o2); x = o2[0]; z = o2[1]; this.sig[i] = o2[2]; h = this._heading(rec, tSec); act = rec.act; pcs = rec.pcs || null; const a = ACTIVITIES[act] || ACTIVITIES.stand; clip = this.klass[i] === 1 ? a.mounted : a.foot; }
      } else {          // a crew figure group: follows its battery
        const e = this.extra[i - nL]; on = this.present[e.parent] === 1; this.gunLive[i] = !this.gunSteps[e.parent] || gunsOnField(this.gunSteps[e.parent], tMin) > e.k ? 1 : 0;      // the gunners are men of the strength and stay drawn while the battery is on the field (one-to-one, Q01.6); the PIECE of a battery whose count changes by date is on the field while the schedule's count is above its number (gunLive, Q14.5)
        if (on) { const c = Math.cos(this.ch[e.parent]), s = Math.sin(this.ch[e.parent]); x = this.cx[e.parent] + e.dx * c + e.dz * s; z = this.cz[e.parent] - e.dx * s + e.dz * c; h = this.ch[e.parent] + (e.dh || 0); act = this.act[e.parent]; if (act === 'serve_guns') { const pc = this.pcs[e.parent]; if (pc && pc.k && !pc.k.includes(e.k)) act = 'stand'; }      /* DEC-CIN16-VISUAL-14: a window that names its pieces: the others stand */
          clip = (ACTIVITIES[act] || ACTIVITIES.stand).foot; this.sig[i] = this.sig[e.parent]; }
      }
      if (on) { if (i < nL) units++; soldiers += this.count[i]; if (this.team[i] === 0) uni += this.count[i]; else con += this.count[i]; if (this.klass[i] === 1) mounted += this.count[i]; }
      if (f[o] !== Math.fround(x) || f[o + 1] !== Math.fround(z) || f[o + 2] !== Math.fround(h) || f[o + 3] !== clip) { f[o] = x; f[o + 1] = z; f[o + 2] = h; f[o + 3] = clip; f[o + 4] = 0; f[o + 5] = 0; f[o + 8] = 0; changed = true; }
      this.present[i] = on ? 1 : 0; this.act[i] = act; this.pcs[i] = pcs; this.cx[i] = x; this.cz[i] = z; this.ch[i] = h;
    }
    if (changed) this.dirtyUnits = true;
    const down = this._detail(st, tSec, animT);
    // guns exist while their crew is on the field and shoot only while the crew serves them
    const g = this.w.gunF, g0 = this.gun0; let guns = 0;
    for (let i = 0; i < this.n; i++) {
      const gi = this.gunOf[i]; if (gi < 0) continue; const o = gi * 8;
      const on = this.present[i] === 1 && (i < nL || this.gunLive[i] === 1), firing = on && this.act[i] === 'serve_guns';
      let np = firing ? g0[o + 4] : 1e12, ph = g0[o + 5]; const nx = on ? this.cx[i] : HIDDEN, nz = on ? this.cz[i] : HIDDEN;
      // a detachment's piece whose crew is animated recoils when ITS plan shoots (plan state 8: the carriage rolls back after the gunner's shot), not on the prototype's own period: the period is switched off and the phase is the shot's (the shader reads
      // x = (animT + phase) mod period as the time since the shot). gunSince (set by the crowd driver): seconds since the piece's latest shot, -1 none within the recoil, NaN the crew is not animated now (the prototype's period stands).
      if (firing && i >= nL && this.gunSince) { const s = this.gunSince(i, tSec); if (s === s) { np = 1e12; ph = s >= 0 ? -(animT - s) : g[o + 5]; } }
      if (on) guns++;
      if (g[o] !== Math.fround(nx) || g[o + 1] !== Math.fround(nz) || g[o + 4] !== Math.fround(np) || g[o + 5] !== Math.fround(ph)) { g[o] = nx; g[o + 1] = nz; g[o + 2] = on ? this.ch[i] : g0[o + 2]; g[o + 4] = np; g[o + 5] = ph; this.dirtyGuns = true; }
    }
    this.stats = { units, soldiers, union: uni, confederate: con, mounted, guns, down };
    return this.stats;
  }
  // The places where men lie and the blend between layouts. Returns the number of men lying now. Touches the soldier tables only for units with men to fall or a second layout.
  _detail(st, tSec, animT) {
    if (!this.detail.length) return 0;
    const seek = animT == null || this.rebaseFlag, A = animT == null ? 40 + (tSec % 7200) : animT, f = this.w.unitF, s = this.w.sold, s1 = this.w.sold1, s0 = this.sold0; this.rebaseFlag = false;
    let down = 0;
    for (const i of this.detail) {
      const d = this.dt[i], L = d.loss, alt = d.alt, w = this.w.units[i];
      if (this.present[i] !== 1) { if (d.touched) { this._restoreUnit(i); d.touched = false; d.k = 0; d.sig = null; this.dirtySlots = this.dirtyFalls = true; } continue; }      // hidden: nothing is drawn; a unit that was rewritten goes back to the tables as built (a pure function of time)
      const rec = st.u[i], k = L ? upperBound(L.t, tSec) : 0;
      if (L) {                                                                   // 1. the fall times, in the renderer's animation clock
        d.touched = true;
        if (seek) { for (let j = 0; j < L.t.length; j++) if (L.anim[j]) s1[(w.first + L.agent[j]) * 4] = j < k ? A - (tSec - L.t[j]) : FALL_NEVER; this.dirtyFalls = true; }
        else if (k !== d.k) {
          if (k > d.k) { for (let j = d.k; j < k; j++) if (L.anim[j]) s1[(w.first + L.agent[j]) * 4] = A - (tSec - L.t[j]); }
          else for (let j = k; j < d.k; j++) if (L.anim[j]) s1[(w.first + L.agent[j]) * 4] = FALL_NEVER;
          this.dirtyFalls = true;
        }
        down += L.cum[k];
      }
      const o = i * UNIT_STRIDE, x = f[o], z = f[o + 1], h = f[o + 2], b = alt ? this._blend(rec, tSec) : 0, sig = d.sig; this.fbNow[i] = b;
      if (!seek && sig && sig[0] === k && sig[1] === b && sig[2] === x && sig[3] === z && sig[4] === h) { continue; }
      d.k = k; d.sig = [k, b, x, z, h]; d.touched = true;
      // 2. the slots: the blend of the two layouts for the men standing, the place where he fell for each man lying
      const c = Math.cos(h), sn = Math.sin(h), nF = L ? k : 0; let rmax = 0;
      const lock = (a, j) => {                                                  // slot of man `a` lying where he fell (event j)
        const g = w.first + a;
        if (Number.isNaN(L.px[j])) this._fallPlace(i, a, j);
        const dx = L.px[j] - x, dz = L.pz[j] - z, sx = dx * c - dz * sn, sz = dx * sn + dz * c;
        s[g * 4] = sx - (hsh(g * 31 + 1) - 0.5) * 0.2; s[g * 4 + 1] = sz - (hsh(g * 37 + 2) - 0.5) * 0.2; const r = Math.hypot(sx, sz); if (r > rmax) rmax = r;
      };
      if (alt) {
        for (let a = 0; a < w.count; a++) {
          const g = w.first + a, j = L ? L.jOf[a] : -1;
          if (j >= 0 && j < nF) lock(a, j);
          else { s[g * 4] = s0[g * 4] + (alt[a * 2] - s0[g * 4]) * b; s[g * 4 + 1] = s0[g * 4 + 1] + (alt[a * 2 + 1] - s0[g * 4 + 1]) * b; }
        }
      } else if (L) {
        for (let j = 0; j < L.t.length; j++) { if (!L.anim[j]) continue; const a = L.agent[j]; if (j < nF) lock(a, j); else { const g = w.first + a; s[g * 4] = s0[g * 4]; s[g * 4 + 1] = s0[g * 4 + 1]; } }
      }
      const nr = Math.max(w.r0, rmax + 3); if (nr !== w.radius) w.radius = nr;
      this.dirtySlots = true;
    }
    return down;
  }
  // where man `a` (event j) lay down: the unit's pose at the time he fell plus his slot in the layout of that time. A pure function of the unit's own events.
  _fallPlace(i, a, j) {
    const d = this.dt[i], L = d.loss, w = this.w.units[i], tF = L.t[j], rec = this._replay(i, tF), g = w.first + a, o2 = [0, 0, 0];
    if (!rec) { L.px[j] = HIDDEN; L.pz[j] = HIDDEN; return; }
    this._pos(rec, tF, o2); const h = this._heading(rec, tF), b = d.alt ? this._blend(rec, tF) : 0, s0 = this.sold0;
    const sx = (d.alt ? s0[g * 4] + (d.alt[a * 2] - s0[g * 4]) * b : s0[g * 4]) + (hsh(g * 31 + 1) - 0.5) * 0.2, sz = (d.alt ? s0[g * 4 + 1] + (d.alt[a * 2 + 1] - s0[g * 4 + 1]) * b : s0[g * 4 + 1]) + (hsh(g * 37 + 2) - 0.5) * 0.2;
    const c = Math.cos(h), sn = Math.sin(h); L.px[j] = o2[0] + sx * c + sz * sn; L.pz[j] = o2[1] - sx * sn + sz * c;
  }
  // the running loss ranges of a unit at a time (null if the unit has no state events yet)
  lossAt(i, tMin) { const rec = this.cache.at(tMin * 60).u[i]; return rec ? rec.loss : null; }
  // guns only, for the effects replay after a seek (cheap): position and whether they are firing at time t
  applyGunsAt(tMin) {
    const tSec = tMin * 60, st = this.cache.at(tSec), g = this.w.gunF, g0 = this.gun0, pres = this.presence, ids = this.layer.units, tmp = [0, 0, 0], nL = this.nL;
    for (let i = 0; i < this.n; i++) {
      const gi = this.gunOf[i]; if (gi < 0) continue; const o = gi * 8;
      const pi = i < nL ? i : this.extra[i - nL].parent, rec = st.u[pi], p = pres[ids[pi].id] || NEVER;
      let on = !!rec && tSec >= p.from && (p.to == null || tSec <= p.to); if (on && i >= nL) { const gs = this.gunSteps[pi]; if (gs && gunsOnField(gs, tMin) <= this.extra[i - nL].k) on = false; }      // a piece that the guns-by-date schedule has off the field is not placed
      const firing = on && rec.act === 'serve_guns' && (i < nL || !rec.pcs || !rec.pcs.k || rec.pcs.k.includes(this.extra[i - nL].k));      // the pieces a window names (DEC-CIN16-VISUAL-14)
      if (on) { this._pos(rec, tSec, tmp); if (i < nL) { g[o] = tmp[0]; g[o + 1] = tmp[1]; } else { const e = this.extra[i - nL], hh = this._heading(rec, tSec), c = Math.cos(hh), s = Math.sin(hh); g[o] = tmp[0] + e.dx * c + e.dz * s; g[o + 1] = tmp[1] - e.dx * s + e.dz * c; } } else { g[o] = HIDDEN; g[o + 1] = HIDDEN; }
      g[o + 4] = firing ? g0[o + 4] : 1e12;
    }
    this.dirtyGuns = true;
  }
  // a hash of what is actually in the live tables (what the renderer is told), for the scrub test
  liveHash() {
    const f = this.w.unitF, g = this.w.gunF, s = this.w.sold; let h = 0x811c9dc5;
    const mix = v => { h = fmix32((h ^ (v | 0)) >>> 0); };
    for (let i = 0; i < this.n; i++) { const o = i * UNIT_STRIDE; mix(this.present[i]); if (this.present[i]) { mix(Math.round(f[o] * 100)); mix(Math.round(f[o + 1] * 100)); mix(Math.round(f[o + 2] * 1000)); mix(f[o + 3]); } }
    for (let i = 0; i < g.length / 8; i++) { mix(g[i * 8] >= HIDDEN / 2 ? 1 : 2); mix(g[i * 8 + 4] > 1e11 ? 1 : 2); }
    for (const i of this.detail) {                                                          // the men lying and the slots that were rewritten
      if (this.present[i] !== 1) continue; const d = this.dt[i], w = this.w.units[i]; mix(i); mix(d.k); mix(Math.round((d.sig ? d.sig[1] : 0) * 1000));
      for (let a = 0; a < w.count; a++) { const gi = w.first + a, j = d.loss ? d.loss.jOf[a] : -1; if (d.alt || (j >= 0)) { mix(Math.round(s[gi * 4] * 100)); mix(Math.round(s[gi * 4 + 1] * 100)); } if (j >= 0) mix(this.w.sold1[gi * 4] < FALL_NEVER / 2 ? 1 : 2); }
    }
    return (h >>> 0).toString(16).padStart(8, '0');
  }
  stateHash(tMin) { return hashState(this.cache.at(tMin * 60)); }
  header() { return this.cache.header(); }
  // unit centre at the current frame, with its formation extents, for the overlay
  // world x, z of figure g (index in the world's soldier table) at the renderer's animation clock: the renderer's own placement, so a mark sits on the man it marks
  individualPlace(g, out) { return soldierPlace(this.w, g, this.animT == null ? 40 : this.animT, out); }
  footprint(i, out) { const c = Math.cos(this.ch[i]), s = Math.sin(this.ch[i]); out.x = this.cx[i]; out.z = this.cz[i]; out.c = c; out.s = s; const A = this.bboxAlt[i], t = this.fbNow[i]; if (A && t > 0) { const B = this.bbox[i], q = this._bb; for (let k = 0; k < 4; k++) q[k] = B[k] + (A[k] - B[k]) * t; out.b = q; } else out.b = this.bbox[i]; return out; }
}

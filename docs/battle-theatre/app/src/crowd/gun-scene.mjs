// What a gun detachment can see of the scene: the range from a piece to the nearest enemy unit, over time, from the stage's own unit positions (the same positions the renderer draws). A PURE function of (stage, ui, t):
// nothing is stored that a seek could invalidate. Used by the crowd driver (crowd/anim.mjs) to choose the round a piece loads (anim3d/gun-round.mjs, state 10 of the plan's drill) and to find the minutes in which an enemy
// unit is on top of the piece (state 12, melee).
//
// The target is the nearest enemy LEAF unit that is drawn and present at that minute (its centre: a formation is tens of metres deep, the centre is what the stage holds). No source records which unit a battery fired at
// in any minute except a few episodes, so this is a plausible-procedural reading and every product element that carries it is marked inferred (gun-round.mjs).
import { OVERRUN_M } from '../anim3d/gun-round.mjs';

export const SAMPLE_S = 60, FINE_S = 10, FINE_NEAR_M = 600, MOVING_M = 15, HORIZON_S = 6 * 3600;
const NEVER = { from: Infinity, to: null };

export class GunScene {
  // record: app/data/gun-fire-record.json (or null): the windows in which a report prints the range of a battery's fire (gun-fire-record.json `windows` with a range_yd)
  // windowsFn(choices) -> the windows of the record under the scenario's choices (the layer's fireWindows: the alternative of a source conflict that the choice names, else the rule of C-028); without it the record's own windows
  constructor(stage, record = null, windowsFn = null) {
    this.st = stage; this.nL = stage.nL; this.o2 = [0, 0, 0]; this.fieldCache = new Map(); this.cands = [null, null]; this.record = record; this.windowsFn = windowsFn; this._docs = null; this._docsKey = null;
  }
  // the windows that print a range and are played (a partial window is not): re-read when the scenario's choices change
  get docs() {
    const ch = (this.st && this.st.choices) || {}, key = this.windowsFn ? JSON.stringify(ch) : 'static';
    if (this._docs && this._docsKey === key) return this._docs;
    const all = this.windowsFn ? this.windowsFn(ch) : ((this.record && this.record.windows) || []);
    this._docsKey = key; return (this._docs = all.filter(w => Array.isArray(w.range_yd) && w.range_yd.length === 2 && (!w.partial || w.play_pieces)));
  }
  // the documented range window of battery `bid` at tSec ({ id, lo_yd, hi_yd, tier }) or null: the half-open window [from, to)
  docAt(bid, tSec) { for (const w of this.docs) if (w.units.includes(bid) && tSec >= w.from_min * 60 && tSec < w.to_min * 60) return { id: w.id, lo_yd: w.range_yd[0], hi_yd: w.range_yd[1], tier: w.tier }; return null; }
  _bid(ui) { const e = this.st.extra[ui - this.nL]; return e ? this.st.layer.units[e.parent].id : null; }
  // the layer units that can be a target for a piece of team `team` (0 Union, 1 Confederate): leaf units that are drawn with figures
  _cands(team) {
    if (this.cands[team]) return this.cands[team];
    const st = this.st, U = st.layer.units, out = [];
    for (let j = 0; j < this.nL; j++) { const u = U[j]; if (st.team[j] === team || u.children.length || !(st.count[j] > 0) || !u.drawn) continue; out.push(j); }
    return (this.cands[team] = Int32Array.from(out));
  }
  // the centres of the enemy units present at tSec: { n, x, z, unit } (memoised: a battery's pieces ask the same minutes)
  field(team, tSec) {
    const key = team + ':' + tSec, c = this.fieldCache.get(key); if (c) return c;
    const st = this.st, rec = st.cache.at(tSec), pres = st.presence, U = st.layer.units, cand = this._cands(team), o2 = this.o2, f = { n: 0, x: new Float64Array(cand.length), z: new Float64Array(cand.length), s: new Float64Array(cand.length), unit: new Int32Array(cand.length) };
    for (let q = 0; q < cand.length; q++) {
      const j = cand[q], r = rec.u[j], p = pres[U[j].id] || NEVER; if (!r || !(tSec >= p.from) || (p.to != null && tSec > p.to)) continue;
      st._pos(r, tSec, o2); f.x[f.n] = o2[0]; f.z[f.n] = o2[1]; f.s[f.n] = o2[2] || 0; f.unit[f.n] = j; f.n++;
    }
    if (this.fieldCache.size > 4096) this.fieldCache.clear(); this.fieldCache.set(key, f); return f;
  }
  // where piece ui (a crew group of the world) stands at tSec: out = [x, z]; false when its battery is not on the field
  gunAt(ui, tSec, out) {
    const st = this.st, e = st.extra[ui - this.nL]; if (!e) return false;
    const rec = st.cache.at(tSec).u[e.parent], p = st.presence[st.layer.units[e.parent].id] || NEVER; if (!rec || !(tSec >= p.from) || (p.to != null && tSec > p.to)) return false;
    st._pos(rec, tSec, this.o2); const h = st._heading(rec, tSec), c = Math.cos(h), s = Math.sin(h);
    out[0] = this.o2[0] + e.dx * c + e.dz * s; out[1] = this.o2[1] - e.dx * s + e.dz * c; out[2] = this.o2[2] || 0; return true;       // out[2]: the piece's position uncertainty (1 sigma, m): the placement of its battery
  }
  // the nearest enemy unit to piece ui at tSec: { t, d (m), sig (m, the combined 1-sigma position uncertainty of the piece and that enemy: the stage's own sigma_m of the two placements), tx, tz (the enemy centre), gx, gz (the piece), unit } or null (the piece is not on the field, or no enemy unit is)
  nearest(ui, tSec) {
    const g = [0, 0, 0]; if (!this.gunAt(ui, tSec, g)) return null;
    const team = this.st.team[this.st.extra[ui - this.nL].parent], f = this.field(team, tSec); if (!f.n) return null;
    let best = Infinity, bi = -1; for (let q = 0; q < f.n; q++) { const d = Math.hypot(f.x[q] - g[0], f.z[q] - g[1]); if (d < best) { best = d; bi = q; } }
    return { t: tSec, d: best, sig: Math.hypot(g[2], f.s[bi]), tx: f.x[bi], tz: f.z[bi], gx: g[0], gz: g[1], unit: f.unit[bi] };
  }
  // samples of nearest() over [t0, t1): one a minute, and one every 10 s in a minute that starts or ends within 600 m of an enemy that is closing or opening the range by more than 15 m, or that crosses the melee distance (a column closes 100 to 400 m in a minute, so the minute in which it reaches the piece is looked at
  // closely). A sample with no enemy on the field has d = Infinity. The list always has a sample at t0.
  profile(ui, t0, t1, opt = {}) {
    const step = opt.stepS ?? SAMPLE_S, fine = opt.fineS ?? FINE_S, near = opt.nearM ?? FINE_NEAR_M, end = Math.min(t1, t0 + (opt.horizonS ?? HORIZON_S)), out = [];
    if (end < Infinity) this.st.cache.build(end);                                    // the snapshots reach the horizon: each sample replays at most one snapshot interval of events
    const bid = this._bid(ui), at = t => { const r = nearestOrNone(this, ui, t); const doc = this.docAt(bid, t); if (doc) r.doc = doc; return r; }; let prev = at(t0); out.push(prev);
    for (let t = t0 + step; t < end + 1e-9; t += step) {
      const cur = at(t);
      const lo = Math.min(prev.d, cur.d), hi = Math.max(prev.d, cur.d);
      if (lo <= near && (hi - lo > MOVING_M || (lo <= OVERRUN_M && hi > OVERRUN_M) || hi === Infinity)) for (let u = t - step + fine; u < t - 1e-9; u += fine) out.push(at(u));
      out.push(cur); prev = cur;
    }
    // the edges of a documented window are samples of their own: a run begins and ends at the printed clock
    for (const w of this.docs) if (w.units.includes(bid)) for (const e of [w.from_min * 60, w.to_min * 60]) if (e > t0 && e < end && !out.some(x => x.t === e)) out.push(at(e));
    return out.sort((a, b) => a.t - b.t);
  }
}
function nearestOrNone(S, ui, t) { return S.nearest(ui, t) || { t, d: Infinity, sig: 0, tx: NaN, tz: NaN, gx: NaN, gz: NaN, unit: -1 }; }
export { OVERRUN_M };

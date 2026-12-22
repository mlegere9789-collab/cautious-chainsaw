// What the REAL scenario makes the gun detachments play (gate Q14.7): the twelve states of plan B.6.14.3 counted over the actual pieces of the actual layer as the crowd driver animates them, never over a constructed piece.
// A state is "played" when, at some sampled instant of a piece's real serving or fighting stretch, one of the piece's figures is in it (UnitAnimator.gunState: the same segments and plans clipAt reads), or, for state 8, the piece's carriage
// is rolling back (UnitAnimator.pieceRecoil), or, for state 10, the piece's own slice loads canister and the plan has a shot in it. A capability that no piece of the scenario ever uses is NOT counted here (the machine reports it as
// capable but not in the scenario: gun-drill-states.mjs). Pure: reads a CrowdAnim, builds nothing in the world.
import { isCanister } from '../anim3d/gun-round.mjs';

export const PLAY_STEP_S = 4, PLAY_HORIZON_S = 6 * 3600;        // 4 s is under half of the shortest window of the drill (the 10 s prolonge); 6 h is the horizon the scene profile reads (gun-scene.mjs)

// crowd: a CrowdAnim over the real layer and world. Returns { states: { n: { pieces, figures, first_t, last_t } }, pieces_serving, pieces_total, batteries: [ids] }.
export function measureGunPlay(crowd, o = {}) {
  const step = o.stepS ?? PLAY_STEP_S, horizon = o.horizonS ?? PLAY_HORIZON_S, nL = crowd.nL, W = crowd.world, st = {}, bat = new Set();
  const note = (n, ui, k, t) => { const s = st[n] || (st[n] = { pieces: new Set(), figures: new Set(), first_t: Infinity, last_t: -Infinity }); s.pieces.add(ui); if (k != null) s.figures.add(ui * 16 + k); if (t < s.first_t) s.first_t = t; if (t > s.last_t) s.last_t = t; };
  let serving = 0, total = 0;
  for (let ui = nL; ui < W.units.length; ui++) {
    total++; const ua = crowd.get(ui), S = ua.segs; let active = false;
    for (let q = 0; q < S.length; q++) {
      const seg = S[q]; if (seg.kind !== 'guns' && seg.kind !== 'melee') continue;
      active = true; const t1 = Math.min(q + 1 < S.length ? S[q + 1].t0 : Infinity, seg.t0 + horizon);
      for (let t = seg.t0; t < t1; t += step) for (let k = 0; k < W.units[ui].count; k++) { const n = ua.gunState(k, t); if (n) note(n, ui, k, t); }
      const p = seg.plan;
      if (p && p.round && isCanister(p.round) && p.lastCycle(0) >= 0 && p.shotTime(0, 0) < t1) note(10, ui, null, p.shotTime(0, 0));
      if (p && seg.kind === 'guns') for (let c = 0, last = Math.min(p.lastCycle(0), 40); c <= last; c++) { const ts = p.shotTime(0, c); if (!(ts < t1)) break; if (ua.pieceRecoil(0, ts + 0.4)) note(8, ui, null, ts); }
    }
    const fT = ua.fallT; if (fT) for (let k = 0; k < fT.length; k++) if (fT[k] < Infinity && ua.gunState(k, fT[k] + 1) === 12) { note(12, ui, k, fT[k]); active = true; }
    if (active) { serving++; bat.add(crowd.unitId(ui).split('#')[0]); }
  }
  const out = {}; for (const n of Object.keys(st)) out[n] = { pieces: st[n].pieces.size, figures: st[n].figures.size, first_t: st[n].first_t, last_t: st[n].last_t };
  return { states: out, pieces_serving: serving, pieces_total: total, batteries: [...bat].sort(), step_s: step, horizon_s: horizon };
}

// Smoke banks of a sustained cannonade (DEC-SMOKE-BANK-1; registered gap FX-G17, render gap G3). RECONSTRUCTED, NOT DOCUMENTED: the accounts say that the smoke of the guns gathered, hung and
// drifted (app/data/fx3d/smoke-evidence.json), but no held source gives a yield, a persistence time, a height or an extinction, so every parameter (params.smoke_bank, TIERS.json) is
// plausible-procedural and the product says so.
//
// What the model is. A gun discharge keeps its documented charge * yield of smoke (emit.mjs); a share of it (params.smoke_bank.bank_share) is not drawn as a quick puff but handed to this
// aggregator, which gathers the shares of all guns of one 32 m ground cell over a 10 s slice into ONE deposit: a low, wide, slowly spreading smoke event (type FOG, class fog) that lives
// for minutes and is carried by the same exact wind integral as every other smoke (wind.mjs). Deposits of a battery that keeps firing overlap and add up: the bank. Deterministic (a pure
// function of the shots: the same shots give bit-identical deposits, whatever the frame rate), mass-conserving (the puff and the deposits of a shot add up to charge * yield), and causal (a
// deposit is stamped at the LAST shot it holds, so nothing exists before its cause). Nothing is capped: every deposit is kept; the store merges the oldest, never drops (store.mjs).
import { T, rec } from './store.mjs';
import { lerp } from './core.mjs';

// life of one deposit: until the optical depth through its centre falls below `floorOd`, or maxLife
export function bankLife(B, kappa, mass0, sigma0, K, tauDis) {
  let lo = 0, hi = B.max_life_s;
  const od = tt => kappa * mass0 * Math.exp(-tt / tauDis) / (2 * Math.PI * (sigma0 * sigma0 + 2 * K * tt));
  if (od(hi) >= B.visible_floor_od) return hi; if (od(0) < B.visible_floor_od) return 1;
  for (let i = 0; i < 40; i++) { const m = 0.5 * (lo + hi); if (od(m) >= B.visible_floor_od) lo = m; else hi = m; } return Math.max(1, hi);
}
// e-folding time of bank smoke from the wind at the cause: the same 'calm' fraction the puffs use (emit.mjs airFor): a calm air keeps a bank, a breeze thins it
export const bankTau = (B, calm) => lerp(B.tau_breeze_s, B.tau_calm_s, calm);

export class BankAggregator {
  constructor(sink, P) { this.sink = sink; this.P = P; this.B = P.smoke_bank; this.b = new Map(); this.massIn = 0; this.events = 0; this.shots = 0; this.units = new Set(); }
  clear() { this.b.clear(); }
  // info: { tm, pos: [x, y, z] (muzzle), mass (kg given to the bank), sigma0 (m, the muzzle cloud), ground, seed, calm (0..1), damp (0..1), vr, unitId }
  add(info) {
    const B = this.B, [x, y, z] = info.pos, key = Math.floor(x / B.cell_m) + ',' + Math.floor(z / B.cell_m) + ',' + Math.floor(info.tm / B.tick_s);
    let c = this.b.get(key); if (!c) this.b.set(key, c = { tick: Math.floor(info.tm / B.tick_s), m: 0, x: 0, y: 0, z: 0, xx: 0, zz: 0, tmax: -Infinity, seed: 0, n: 0, calm: 0, vr: 0, g: 0, s2: 0 });
    const m = info.mass; c.m += m; c.x += m * x; c.y += m * y; c.z += m * z; c.xx += m * x * x; c.zz += m * z * z; c.tmax = Math.max(c.tmax, info.tm); c.seed = (c.seed ^ info.seed) >>> 0; c.n++;
    c.calm += m * info.calm; c.vr += m * info.vr; c.g += m * info.ground; c.s2 += m * info.sigma0 * info.sigma0; this.massIn += m; this.shots++; if (info.unitId != null && this.units.size < 4096) this.units.add(String(info.unitId));
  }
  // emit the deposits whose slice is over at time t (force: all); returns how many events were made
  flush(t, force = false) {
    const B = this.B, kappa = this.P.smoke.kappa_m2_per_kg; let made = 0;
    for (const [k, c] of this.b) {
      if (!force && (c.tick + 1) * B.tick_s > t) continue; this.b.delete(k); if (c.m <= 0) continue;
      const mx = c.x / c.m, my = c.y / c.m, mz = c.z / c.m, spread = Math.max(0, (c.xx / c.m - mx * mx) + (c.zz / c.m - mz * mz)) / 2, sg = Math.sqrt(Math.max(B.sigma0_m * B.sigma0_m, c.s2 / c.m) + spread);
      const calm = c.calm / c.m, tau = bankTau(B, calm), life = bankLife(B, kappa, c.m, sg, B.K_h_m2s, tau);
      this.sink(rec({ X: mx, Y: my, Z: mz, T0: c.tmax, TYPE: T.FOG, SEED: c.seed, MASS: c.m, SIG: sg, TAUD: 1, VB: B.rise_ms, TAUB: B.rise_tau_s, TAUDIS: tau, K: B.K_h_m2s, BETA: 0, VR: c.vr / c.m, G: c.g / c.m, LIFE: life, A1: c.n, A2: 1, CAUSE: c.seed }));   // A2 = 1 marks a bank deposit (A2 of a fog event is otherwise 0)
      made++;
    }
    this.events += made; return made;
  }
}

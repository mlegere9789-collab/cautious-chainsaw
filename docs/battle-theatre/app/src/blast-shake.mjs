// Muzzle-blast shake of the cinema camera (presentation only; plausible-procedural; EG-CIN-BLASTSHAKE, DEC-CIN-BLASTSHAKE-1).
// A gun report that reaches the camera also moves the air: the same retarded arrival the audio planner computes (tArrive = tFire + distance / c, c from the weather's
// temperature) starts a short damped jolt of the camera, so a battery 40 m away is felt on the beat it is heard and one on the far ridge is not felt at all.
// STATELESS: the offset is a pure function of (the plans in the ring, the clock), so a seek, a pause or a replay gives the same frame (Q12 spirit). No random source.
// The numbers (amplitude at 25 m, decay, frequency) are a director's choice, not a measurement; the record gives no camera and no overpressure at a viewpoint.
export const BLAST_FAMILIES = Object.freeze(['artillery_report', 'burst_impact']);
export const BLAST = Object.freeze({
  refDistM: 25,          // distance at which the jolt has its reference amplitude
  refAmpRad: 0.0032,     // about 0.18 degree of aim at refDistM
  maxAmpRad: 0.0055,     // cap: a camera inside a battery is never thrown about
  falloff: 1.0,          // amplitude goes as (refDistM / d) ^ falloff
  minAmpRad: 0.00012,    // below about 0.007 degree the jolt cannot be seen: no work, no plan kept
  freqHz: 9, tauS: 0.16, // jolt: sin(2 pi f a) exp(-a / tau) with a the wall-clock age; ends by 5 tau
  riseS: 0.012,          // the first rise is not instantaneous (no step in one frame)
  maxAgeS: 0.8,          // wall seconds a plan is kept (5 tau)
  maxPlans: 24,
  kindWeight: Object.freeze({ artillery_report: 1, burst_impact: 0.7 }),
});
export const MAX_RANGE_M = BLAST.refDistM * (BLAST.refAmpRad / BLAST.minAmpRad);      // 25 * 26.7 = about 667 m: no jolt farther than this

export const blastAmp = (family, d) => { const w = BLAST.kindWeight[family]; if (!w || !(d > 0)) return 0; return Math.min(BLAST.maxAmpRad, w * BLAST.refAmpRad * Math.pow(BLAST.refDistM / Math.max(d, 4), BLAST.falloff)); };
// a deterministic direction of the jolt per plan (integer hash of the plan id and its fire time;)
export function hash01(id, tFire, salt) { let h = (Math.imul((id | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(Math.round((tFire || 0) * 1000) | 0, 0xc2b2ae35) ^ Math.imul(salt | 0, 0x27d4eb2f)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d) >>> 0; h ^= h >>> 12; h = Math.imul(h, 0x297a2d39) >>> 0; h ^= h >>> 15; return (h >>> 0) / 4294967296; }
export const pulse = (ageS) => { if (!(ageS > 0) || ageS > BLAST.maxAgeS) return 0; const rise = ageS >= BLAST.riseS ? 1 : ageS / BLAST.riseS; return rise * Math.sin(2 * Math.PI * BLAST.freqHz * ageS) * Math.exp(-ageS / BLAST.tauS); };

/** A ring of the recent gun-report plans of the audio planner. */
export class BlastRing {
  constructor() { this.a = []; }
  clear() { this.a.length = 0; }
  /** voices: the planner's voice plans (culled ones have no tArrive worth a jolt); battleNow: battle seconds of the plan clock. Returns how many were kept. */
  add(voices, battleNow, warp = 1) {
    let n = 0; if (!voices) return 0;
    for (const v of voices) {
      if (!v || v.culled || !BLAST.kindWeight[v.family] || !(v.distance > 0) || v.distance > MAX_RANGE_M) continue;
      if (!Number.isFinite(v.tArrive) || (battleNow - v.tArrive) / Math.max(warp, 1e-6) > BLAST.maxAgeS) continue;
      if (this.a.some(p => p.id === v.id && p.tFire === v.tFire && p.family === v.family)) continue;
      this.a.push({ id: v.id, family: v.family, tFire: v.tFire, tArrive: v.tArrive, distance: v.distance }); n++;
    }
    if (this.a.length > BLAST.maxPlans) this.a.splice(0, this.a.length - BLAST.maxPlans);
    return n;
  }
  prune(battleNow, warp = 1) { this.a = this.a.filter(p => (battleNow - p.tArrive) / Math.max(warp, 1e-6) <= BLAST.maxAgeS); }
}
/** The offset at the battle second `battleNow` with the clock running at `warp` battle seconds per wall second. out = { yaw, pitch, y } in radians and metres; all zero when `on` is false. */
export function blastOffset(ring, battleNow, warp = 1, on = true, out = { yaw: 0, pitch: 0, y: 0, amp: 0 }) {
  out.yaw = out.pitch = out.y = out.amp = 0; if (!on || !ring) return out;
  const w = Math.max(warp, 1e-6);
  for (const p of ring.a) {
    const age = (battleNow - p.tArrive) / w; if (age <= 0 || age > BLAST.maxAgeS) continue;     // not arrived yet (the sound has not got here), or over
    const k = blastAmp(p.family, p.distance) * pulse(age); if (k === 0) continue;
    const th = hash01(p.id, p.tFire, 1) * 2 * Math.PI;
    out.yaw += k * Math.cos(th); out.pitch += k * Math.sin(th) * 0.8; out.y += k * 1.4 * (hash01(p.id, p.tFire, 2) - 0.5);
    out.amp = Math.max(out.amp, Math.abs(k));
  }
  const m = BLAST.maxAmpRad * 1.6; out.yaw = Math.max(-m, Math.min(m, out.yaw)); out.pitch = Math.max(-m, Math.min(m, out.pitch));
  return out;
}

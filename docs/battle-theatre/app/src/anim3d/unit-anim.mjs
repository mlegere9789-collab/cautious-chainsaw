// The unit state machine: a unit's ACTIVITY timeline (marching, standing, firing, advancing, retreating, charging, resting, night camp, serving the guns, wounded, ...) and the fire plan decide, for every figure and every time,
// which clip plays at what clip time and with what blend. clipAt(k, t, out) is a PURE function of (segments, fire plan, falls, figure variation, k, t): no state advances, so a seek to any t gives the same pose as playing there
// from the start (gate G16 / Q12), and nothing here uses Math.random or a clock. The per-figure variation (phase offset, gait rate, fall style, camp role) comes from the manifest's variation scalar through an integer hash.
//
// Activity vocabulary. The history contract (src/history/contract.mjs ACTIVITIES) has: march, double_quick, halt, stand, rest, fire, serve_guns, gallop, build_works, camp. This module accepts those and
// the extra names ADVANCE, RETREAT, CHARGE, SKIRMISH, NIGHT_CAMP, PICKET, WOUNDED_WALK, CARRY_WOUNDED, SALUTE ... (EXTRA_ACTIVITIES below); the shell's contract stays unchanged, the stage may pass the extra names when the history layer has them.
import { hash4 } from '../../../sim/rng.mjs';
import { cycleDurations, cycleDurationsArr, CYCLE_STEPS, NOMINAL_CYCLE_S } from './musketry.mjs';
import { GAITS } from './locomotion.mjs';
import { MARCH, stepM, stepsPerMin, REACTION_S } from './drill-tables.mjs';
import { GUN_CYCLE_NOMINAL_S, gunSegments } from './clips-artillery.mjs';
import { MELEE } from './gun-detach.mjs';
import { smooth, clamp } from './qmath.mjs';
import { gaitId } from './library.mjs';
import { VARIANTS } from './variants.mjs';
import { gaitBasis, mountedGait, mountedRate, GAIT_NAMES } from './gaits.mjs';
import { LED, mountRoles, horseDownWithRider, HORSE_LOSS } from '../history/cavalry.mjs';       // ws10: led horses, horse-holders, the horse that goes down with its rider

export const CONTRACT_ACTIVITIES = ['march', 'double_quick', 'halt', 'stand', 'rest', 'fire', 'serve_guns', 'gallop', 'build_works', 'camp'];
export const EXTRA_ACTIVITIES = ['advance', 'retreat', 'charge', 'skirmish', 'night_camp', 'picket', 'wounded_walk', 'carry_wounded', 'walk', 'trot', 'canter', 'halt_mounted', 'cheer', 'bury'];
export const ALL_ACTIVITIES = [...CONTRACT_ACTIVITIES, ...EXTRA_ACTIVITIES];
export const GAIT_SPEEDS = ['common_time', 'quick_time', 'route_step', 'double_quick', 'double_quick_urgent', 'run'].map(g => ({ gait: g, v: stepM(MARCH[g]) * stepsPerMin(MARCH[g]) / 60 }));
const U = 4294967296;
const MOUNT_T = { walk: 1.10, trot: 0.66, canter: 0.56, gallop: 0.46 };
const FALL_END = { back: 'back', front: 'front', side_left: 'side_left', side_right: 'side_right', knee_first: 'front', spin: 'back', clutch_wound: 'side_left', drop_rifle: 'back' };
const FALL_STYLES = ['back', 'front', 'side_left', 'side_right', 'knee_first', 'spin', 'clutch_wound', 'drop_rifle'];
const GUN_STATE_OF = { sponge: 2, load: 3, ram: 4, point: 5, ready: 6, fire: 7, run_up: 9 };
const ROLE_ORDER = ['gunner', 'n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8', 'chief'];
const BLEND_S = { march: 0.35, stand: 0.30, fire: 0.30, camp: 0.5, work: 0.4, default: 0.3 };
const RATE_CLAMP = [0.85, 1.15];

// per-figure variation from the manifest scalar v (and the figure index): all deterministic
export function figureVariation(v, k, seed, out = {}) {
  const vi = Math.floor((v ?? 0) * 1e6) >>> 0, h0 = hash4(seed >>> 0, k >>> 0, vi, 11) / U, h1 = hash4(seed >>> 0, k >>> 0, vi, 12) / U, h2 = hash4(seed >>> 0, k >>> 0, vi, 13) / U, h3 = hash4(seed >>> 0, k >>> 0, vi, 14) / U;
  out.phase = h0; out.rate = 0.92 + 0.16 * h1; out.scale = 0.95 + 0.11 * h2; out.style = Math.floor(h3 * 8) % 8; out.pick = h3; return out;           // plan G8: rate 0.92-1.08, scale 0.95-1.06
}

// the result of clipAt: a FIXED-shape record (a, b, h: clip indices; the times / weight / rate live in ONE Float64Array `d` [ta, tb, w, th, rate] so that no store of a double can allocate a heap number, whatever tier V8 has compiled
// the caller in: a double stored into an object field was measured to cost 16 bytes per store in optimised code, 11 stores = 177 B per clipAt, depending on the tier and on inlining (DEC-ANIM-03).
// a: clip index of the main clip, ta: its time; b, tb, w: the clip blended in and its weight (b = -1: none); h, th: the horse clip of a mounted figure; rate: playback rate. ta, tb, w, th, rate stay readable as properties. Callers must pass one of these.
export const SEL_TA = 0, SEL_TB = 1, SEL_W = 2, SEL_TH = 3, SEL_RATE = 4, SEL_HX = 0, SEL_HZ = 1, SEL_MZ = 2;
// ws10 (cavalry): ClipSel.m = 0 the figure rides (or is not cavalry); 1 afoot, his horse is led to the rear; 2 afoot holding horses. x[SEL_HX], x[SEL_HZ]: the horse's offset from the figure's slot, metres, in the unit's frame (x right, z ahead); x[SEL_MZ]: the man's own offset ahead (a holder stands with the horses).
export class ClipSel {
  constructor() { this.a = 0; this.b = -1; this.h = -1; this.m = 0; this.d = new Float64Array(5); this.x = new Float64Array(3); this.d[SEL_RATE] = 1; }
  get ta() { return this.d[SEL_TA]; } set ta(v) { this.d[SEL_TA] = v; } get tb() { return this.d[SEL_TB]; } set tb(v) { this.d[SEL_TB] = v; } get w() { return this.d[SEL_W]; } set w(v) { this.d[SEL_W] = v; }
  get th() { return this.d[SEL_TH]; } set th(v) { this.d[SEL_TH] = v; } get rate() { return this.d[SEL_RATE]; } set rate(v) { this.d[SEL_RATE] = v; }
}
// a clip slot of the evaluator: clip index c and clip time d[0]
class Slot { constructor() { this.c = 0; this.d = new Float64Array(1); } get t() { return this.d[0]; } set t(v) { this.d[0] = v; } }
// a segment of a unit's activity timeline with a FIXED shape (monomorphic property access in the hot path)
export class Seg {
  constructor(s) {
    this.t0 = s.t0; this.activity = s.activity; this.speed = s.speed ?? 0; this.route = !!s.route; this.posture = s.posture || 'stand'; this.plan = s.plan || null; this.night = !!s.night; this.carry = s.carry || ''; this.dismounted = !!s.dismounted; this.dm = s.dm || 0; this.roles = null;
    this.surface = s.surface || ''; this.lengthM = s.lengthM || 0; this.mode = s.mode || ''; this.drill = s.drill || null;       // drill: a gun detachment's state windows { unlimber: [t0, t1], prolonge: [t0, t1] } (plan B.6.14.3 states 1 and 11)
     this.i = 0; this.prev = null; this.kind = ''; this.g = null; this.phi0 = 0; this.blend = 0.3; this.cid = null; this.cidx = null; this.gi = 0; this.mr = 1;
  }
}
export class UnitAnimator {
  constructor(lib, o) {
    this.lib = lib; this.gb = gaitBasis(o.gaitBasis || 'modern_range'); this.unitId = o.unitId; this.n = o.n; this.seed = o.seed ?? 1863; this.arm = o.arm || 'infantry'; this.cpg = o.crewPerGun || 8;
    this.varOf = o.variation || (() => 0.5); this.segs = []; this.fallT = null; this.fate = null; this.var = []; this.ids = {};
    this.cav = this.arm === 'cavalry'; this.horseP = o.horseWithRider ?? HORSE_LOSS.perMan.point; this.horseDown = null;     // ws10: p = the share of fallen troopers whose horse goes down with them (history/cavalry.mjs, EG-CAV-02)
    this.vphase = new Float64Array(this.n); this.vrate = new Float64Array(this.n); this.vscale = new Float64Array(this.n); this.vstyle = new Uint8Array(this.n); this.vpick = new Float64Array(this.n);
    const tmp = {}; for (let k = 0; k < this.n; k++) { figureVariation(this.varOf(k), k, this.seed, tmp); this.vphase[k] = tmp.phase; this.vrate[k] = tmp.rate; this.vscale[k] = tmp.scale; this.vstyle[k] = tmp.style; this.vpick[k] = tmp.pick; }
    // variants (variants.mjs): vt[clipIndex * VARIANTS + v] = the clip index of variant v of that clip (-1: none); vk[k] = the variant this figure plays, drawn from the manifest scalar through an integer hash (stream 15)
    this.useVariants = o.variants !== false; this.vt = new Int32Array(lib.order.length * VARIANTS).fill(-1); this.vk = new Uint8Array(this.n);
    for (const [base, ids] of (lib.variantsOf || new Map())) { const bi = lib.order.indexOf(base); for (let v = 0; v < ids.length; v++) this.vt[bi * VARIANTS + v] = lib.order.indexOf(ids[v]); }
    { const tmp = {}; for (let k = 0; k < this.n; k++) { const vi = Math.floor((this.varOf(k) ?? 0) * 1e6) >>> 0; this.vk[k] = Math.floor(hash4(this.seed >>> 0, k >>> 0, vi, 15) / U * VARIANTS) % VARIANTS; void tmp; } }
    this.A = new Slot(); this.Bq = new Slot(); this.wv = new Float64Array(4); this.loc = new Float64Array(4); this._idx = new Map(); lib.order.forEach((id, i) => this._idx.set(id, i));
    this.cDur = lib.order.map(id => lib.def(id).dur);
    this.dMemo = {}; this.warp = { aim: 0, pause: 0, fire: 0 };
    this.nomD = cycleDurations(NOMINAL_CYCLE_S, 0.6);
    this.nomStart = {}; { let t = 0; for (const s of CYCLE_STEPS) { this.nomStart[s] = t; t += this.nomD[s]; } }
    this.actD = {}; this.actStart = {}; this.iFall = FALL_STYLES.map(st => this.idx('fall_' + st)); this.iLie = { dead: {}, wounded: {} }; for (const e of ['back', 'front', 'side_left', 'side_right']) { this.iLie.dead[e] = this.idx('lie_dead_' + e); this.iLie.wounded[e] = this.idx('lie_wounded_' + e); }
    this.iGun = ROLE_ORDER.map(r => this.idx('gun_crew_' + r)); this.iRider = {}; this.iRiderColor = {}; this.iHorse = {}; for (const g of ['walk', 'trot', 'canter', 'gallop']) { this.iRider[g] = this.idx('rider_' + g); this.iRiderColor[g] = this.idx('rider_color_' + g); this.iHorse[g] = this.idx('horse_' + g); } this.iRiderColorStand = this.idx('rider_color_stand');
    this.iGunDrill = { key: this.idx('limber_key_pintle'), raiseGunner: this.idx('unlimber_trail_raise_gunner'), raiseNo5: this.idx('unlimber_trail_raise_no5'), prolongeNo5: this.idx('prolonge_uncoil_no5'), prolongeGunner: this.idx('prolonge_toggle_gunner'), club: this.idx('clubbed_musket') };
    this.gunSteps = gunSegments(GUN_CYCLE_NOMINAL_S); this.gunFireT = this.gunSteps.find(x => x.id === 'fire').t0; this.recoil = lib.gunRecoilCurve('gun_recoil');                       // state 8: the carriage travel of the library clip gun_recoil
    this.iHolder = this.idx('horse_holder'); this.iHorseFall = this.idx('horse_fall'); this.iRiderCarry = this.idx('rider_sabre_carry'); this.iRiderCarbine = this.idx('rider_carbine_fire'); this.iHorseIdle = this.idx('horse_idle'); this.iLitterF = this.idx('carry_litter_front'); this.iLitterR = this.idx('carry_litter_rear');
    this.iStandShoulder = this.idx('stand_shoulder'); this.iStandOrder = this.idx('stand_order'); this.iStandRss = this.idx('stand_rss'); this.iStandRest = this.idx('stand_rest'); this.iReady = this.idx('ready_from_shoulder'); this.iShoulderReady = this.idx('shoulder_from_ready');
    this.iFire = { fire_cycle_stand: this.idx('fire_cycle_stand'), fire_cycle_kneel: this.idx('fire_cycle_kneel'), fire_cycle_lie: this.idx('fire_cycle_lie') }; this.iWork = ['dig_shovel', 'dig_shovel', 'chop_axe', 'lay_stone', 'march_carry_rail'].map(id => this.idx(id));
    // round 10 (DEC-CIN10-4): the colour-bearers of an infantry unit (o.isBearer(k): the instance flag of the man) carry the colours: the library's colour-bearer clips, never an ordinary clip that leaves the staff bone (prop_pole: the ramrod in the firing clips) wherever it falls
    this.bearer = null; if (typeof o.isBearer === 'function') { const b = new Uint8Array(this.n); let any = 0; for (let k = 0; k < this.n; k++) if (o.isBearer(k)) { b[k] = 1; any = 1; } if (any) { this.bearer = b; this.iColor = this.idx('color_stand'); this.iColorMarch = this.idx('march_color_quick'); } }
    this.dArr = new Float64Array(14); this.nomDA = Float64Array.from(CYCLE_STEPS.map(id => this.nomD[id])); this.nomStartA = Float64Array.from(CYCLE_STEPS.map(id => this.nomStart[id]));
  }
  idx(id) { const i = this._idx.get(id); if (i === undefined) throw new Error('animator: no clip ' + id); return i; }
  // segments: [{ t0, activity, speed, route, posture, plan, night, carry, mode }] sorted by t0. The animator computes the cumulative gait phase of the unit across march segments.
  setSegments(segs) {
    this.segs = segs.map(s => new Seg(s)).sort((a, b) => a.t0 - b.t0); let phi = 0, prevMarch = false;
    this.segs.forEach((s, i) => {
      s.i = i; s.prev = i > 0 ? this.segs[i - 1] : null; s.kind = this._kind(s); if (this.cav && s.dm > 0) s.roles = mountRoles(this.unitId, this.n, s.dm, this.seed);
      if (s.kind === 'march') { const g = this.pickGait(s.speed, s.route, s.activity); s.g = g; s.phi0 = prevMarch ? phi : 0; const nxt = this.segs[i + 1]; if (nxt) { phi = s.phi0 + (nxt.t0 - s.t0) * g.freq; } prevMarch = true; }
      else prevMarch = false;
      if (s.kind === 'mounted') { s.gi = mountedGait(this.gb, s.speed); s.mr = mountedRate(this.gb, s.gi, s.speed); }   // gaits.mjs: the gait clip and its cadence for this ground speed
      s.blend = BLEND_S[s.kind] ?? BLEND_S.default;
      if (s.kind === 'march' || s.kind === 'mounted') s.blend = 0.35;
      if (s.kind === 'camp') { s.cid = this._campIds(s); s.cidx = s.cid.map(id => this.idx(id)); }
    });
    return this;
  }
  setFalls(fallT, fate) {
    this.fallT = fallT; this.fate = fate; this.horseDown = null;
    if (this.cav && fallT) { const hd = this.horseDown = new Uint8Array(this.n); for (let k = 0; k < this.n; k++) if (fallT[k] < Infinity && horseDownWithRider(this.unitId, k, this.seed, this.horseP)) hd[k] = 1; }
    return this;
  }                // fallT[k] in sim seconds (Infinity = never), fate[k]: 0 killed, 1 wounded
  _kind(s) {
    const a = s.activity;
    if (this.cav && s.dm > 0 && (a === 'fire' || a === 'skirmish' || a === 'stand' || a === 'halt' || a === 'halt_mounted' || a === 'rest')) return 'dismount';       // ws10: part of the regiment fights afoot, the horses are led to the rear
    if (a === 'fire' || a === 'skirmish') return this.arm === 'cavalry' && s.dismounted !== true ? 'mounted_fire' : 'fire';
    if (a === 'serve_guns') return 'guns'; if (a === 'melee') return 'melee'; if (a === 'march' || a === 'double_quick' || a === 'advance' || a === 'retreat' || a === 'charge' || a === 'wounded_walk') return this.arm === 'cavalry' && !s.dismounted ? 'mounted' : 'march';
    if (a === 'gallop' || a === 'walk' || a === 'trot' || a === 'canter') return 'mounted'; if (a === 'build_works' || a === 'bury') return 'work'; if (a === 'camp' || a === 'night_camp' || a === 'picket') return 'camp';
    if (a === 'carry_wounded') return 'litter'; if (a === 'rest') return 'rest'; if (a === 'halt_mounted') return 'mounted_stand'; return 'stand';
  }
  // choose the gait clips for a ground speed: returns { a: gait name, carry, freq (cycles per second at rate 1 ... played at v/vclip), w (blend weight to b), b }
  pickGait(v, route, activity) {
    const sp = GAIT_SPEEDS; let lo = 0; for (let i = 0; i < sp.length; i++) if (sp[i].v <= v + 1e-9) lo = i;
    const carryFor = (g) => g === 'common_time' ? 'shoulder' : g === 'quick_time' ? (route ? 'rss' : 'shoulder') : g === 'route_step' ? 'atwill' : g === 'double_quick' ? (activity === 'charge' ? 'trail' : 'run') : 'run';
    const mk = (g) => { const id = this._gaitClip(g, carryFor(g), activity); return { name: g, id, v: sp.find(x => x.gait === g).v, T: 120 / stepsPerMin(MARCH[g]) }; };
    // quick time and route step have the same speed: route selects route_step
    const pick = (i) => { let g = sp[i].gait; if (g === 'quick_time' && route) g = 'route_step'; else if (g === 'route_step' && !route) g = 'quick_time'; return mk(g); };
    let A = pick(lo), B = null, w = 0;
    if (v < sp[0].v * RATE_CLAMP[0]) { A = pick(0); }                                                         // slower than 0.85 x common time: common time at a lower rate (down to the clamp in clipAt)
    else if (lo + 1 < sp.length) { const hi = pick(lo + 1), top = A.v * RATE_CLAMP[1], bot = hi.v * RATE_CLAMP[0]; if (v > top && v < bot) { B = hi; w = smooth(top, bot, v); } else if (v >= bot) A = hi; }
    const retreat = activity === 'retreat' && (A.name === 'double_quick' || A.name === 'run' || A.name === 'double_quick_urgent'); if (retreat) { A = { ...A, id: this._gaitClip('run', 'lookback', activity), name: 'run' }; }
    const rate = clamp(v / A.v, 0.35, RATE_CLAMP[1] * 1.0001); const rateA = (v / A.v >= RATE_CLAMP[0] && v / A.v <= RATE_CLAMP[1]) ? v / A.v : clamp(v / A.v, 0.35, RATE_CLAMP[1]);
    A.ci = this.idx(A.id); A.dur = this.cDur[A.ci]; if (B) { B.ci = this.idx(B.id); B.dur = this.cDur[B.ci]; }
    return { A, B, w, rateA, freq: rateA / A.T, T: A.T, drill: A.name === 'common_time' || A.name === 'quick_time' };
  }
  _gaitClip(g, carry, activity) {
    if (carry === 'lookback') return 'march_run_lookback';
    const id = gaitId(g, carry); if (this.lib.has(id)) return id;
    const alt = { shoulder: 'shoulder', rss: 'rss', atwill: 'atwill', run: 'run', trail: 'trail', order: 'order' }; void alt;
    for (const c of ['shoulder', 'rss', 'atwill', 'run', 'trail']) { const j = gaitId(g, c); if (this.lib.has(j)) return j; } throw new Error('no gait clip for ' + g);
  }
  _campIds(s) { return s.night ? ['sleep_side', 'sit_fire', 'sleep_side', 'stand_picket'] : ['sit_fire', 'cook_stir', 'eat_hardtack', 'stand_rest']; }
  segIndexAt(t) { const S = this.segs; let lo = 0, hi = S.length; while (lo < hi) { const m = (lo + hi) >> 1; if (S[m].t0 <= t) lo = m + 1; else hi = m; } return lo - 1; }

  // ---- the pure evaluation. out: ClipSel { a, b, h, d[ta, tb, w, th, rate] } (clip indices into lib.order, clip times in seconds; b = -1 when no blend; h = horse clip for mounted figures, -1 otherwise)
  // Allocation: every double is written into a Float64Array (out.d, A.d, wv, loc) and never passed as an argument to a non-inlined call or stored in an object field, so the update allocates (almost) nothing in any V8 tier.
  clipAt(k, t, out) { this._clip(k, t, out); if (this.cav) this._mountHorse(k, t, out); return out; }
  // ---- ws10 cavalry. The dismounted arrangement in force at t: the segment itself, or (for LED_S after it ends) the one before it, because the horses are led forward again before the men mount
  _dmSeg(t, seg) { if (!seg) return null; if (seg.dm > 0) return seg; const p = seg.prev; return p && p.dm > 0 && t - seg.t0 < LED.led_s ? p : null; }
  _dmMan(dseg, seg, k, t, A, out) {
    const role = dseg.roles[k], Ad = A.d, od = out.d;
    if (role === 0) { A.c = this.iRiderCarry; Ad[0] = t + this.vphase[k] * 3; }
    else if (role === 2) { A.c = this.iHolder; Ad[0] = (t - dseg.t0) * this.vrate[k] + this.vphase[k] * 6; }
    else if (seg === dseg && seg.activity === 'fire') this._fire(seg, k, t, A);
    else { A.c = this.iStandShoulder; Ad[0] = (t - dseg.t0) * this.vrate[k] + this.vphase[k] * 6; }
    out.a = A.c; od[SEL_TA] = Ad[0];
    if (seg === dseg && seg.prev && t - seg.t0 < seg.blend) { this._eval(seg.prev, k, t, this.Bq, null); out.b = this.Bq.c; od[SEL_TB] = this.Bq.d[0]; od[SEL_W] = 1 - smooth(0, seg.blend, t - seg.t0); }
  }
  // the horse of a cavalry figure: led to the rear (and back) for a man afoot; down with its rider when the rider falls (history/cavalry.mjs EG-CAV-02); standing when the rider fell and it did not
  _mountHorse(k, t, out) {
    const od = out.d, si = this.segIndexAt(t), seg = si >= 0 ? this.segs[si] : null, dseg = this._dmSeg(t, seg), ft = this.fallT ? this.fallT[k] : Infinity, role = dseg ? dseg.roles[k] : 0;
    if (role === 0) {
      if (ft <= t) { if (this.horseDown && this.horseDown[k]) { out.h = this.iHorseFall; od[SEL_TH] = t - ft; } else { out.h = this.iHorseIdle; od[SEL_TH] = t + this.vphase[k] * 6; } }
      return;
    }
    const u = dseg === seg ? (t - seg.t0) / LED.led_s : (t - seg.t0) / LED.led_s, sm = u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u), led = dseg === seg ? sm : 1 - sm, moving = u > 0 && u < 1;
    out.m = role; out.x[SEL_HX] = 0; out.x[SEL_HZ] = -LED.back_m * led; out.x[SEL_MZ] = role === 2 ? out.x[SEL_HZ] : 0;
    out.h = moving ? this.iHorse.walk : this.iHorseIdle; od[SEL_TH] = moving ? (u * LED.led_s) % MOUNT_T.walk : t + this.vphase[k] * 6;
  }
  _clip(k, t, out) {
    const od = out.d, Ad = this.A.d; out.b = -1; od[SEL_W] = 0; out.h = -1; out.m = 0; od[SEL_TH] = 0; od[SEL_TB] = 0; od[SEL_RATE] = 1; out.x[SEL_HX] = 0; out.x[SEL_HZ] = 0; out.x[SEL_MZ] = 0;
    const ft = this.fallT ? this.fallT[k] : Infinity;
    const si = this.segIndexAt(t), seg = si >= 0 ? this.segs[si] : null;
    if (ft <= t) { this._fall(k, t, ft, seg, out); this._variant(k, out); return out; }
    if (this.cav) { const dseg = this._dmSeg(t, seg); if (dseg) { this._dmMan(dseg, seg, k, t, this.A, out); this._variant(k, out); return out; } }
    if (!seg) { this.A.c = this.iStandShoulder; Ad[0] = t + this.vphase[k] * 6; out.a = this.A.c; od[SEL_TA] = Ad[0]; return out; }
    this._eval(seg, k, t, this.A, out); out.a = this.A.c; od[SEL_TA] = Ad[0];
    if (seg.prev && t - seg.t0 < seg.blend) { this._eval(seg.prev, k, t, this.Bq, null); out.b = this.Bq.c; od[SEL_TB] = this.Bq.d[0]; od[SEL_W] = 1 - smooth(0, seg.blend, t - seg.t0); }       // weight of the OLD clip B: 1 at the change, 0 when the blend ends
    this._variant(k, out); return out;
  }
  // the figure's variant of the clips it plays (same durations and times: only the index changes)
  _variant(k, out) { if (!this.useVariants) return; const v = this.vk[k]; if (v === 0) return; let m = this.vt[out.a * VARIANTS + v]; if (m >= 0) out.a = m; if (out.b >= 0) { m = this.vt[out.b * VARIANTS + v]; if (m >= 0) out.b = m; } }
  _fall(k, t, ft, seg, out) {
    const fc = this.iFall[this.vstyle[k]], fd = this.cDur[fc], od = out.d;
    if (t - ft < fd) { out.a = fc; od[SEL_TA] = t - ft; if (seg && t - ft < 0.12) { this._eval(seg, k, t, this.Bq, null); out.b = this.Bq.c; od[SEL_TB] = this.Bq.d[0]; od[SEL_W] = 1 - smooth(0, 0.12, t - ft); } return; }
    const wounded = this.fate && this.fate[k] === 1, end = FALL_END[FALL_STYLES[this.vstyle[k]]];
    out.a = (wounded ? this.iLie.wounded : this.iLie.dead)[end]; od[SEL_TA] = (t - ft - fd) + this.vphase[k] * 5;
    if (t - ft - fd < 0.2) { out.b = fc; od[SEL_TB] = fd; od[SEL_W] = 1 - smooth(0, 0.2, t - ft - fd); }                     // settle from the last frame of the fall into the lying loop
  }
  _eval(seg, k, t, A, out) {
    const Ad = A.d;
    if (this.bearer !== null && this.bearer[k] === 1 && this.cav) {                                                     // round 12 (DEC-CIN12-6): a guidon bearer sits his horse with the staff in his hand (the other clips stow it inside the horse)
      const kd = seg.kind, gait = kd === 'mounted' ? GAIT_NAMES[seg.gi] : null;
      if (kd === 'mounted') { const T = MOUNT_T[gait], f = (((t - seg.t0) / T) * seg.mr * (0.97 + 0.06 * this.vphase[k]) + this.vphase[k]) % 1; A.c = this.iRiderColor[gait]; A.d[0] = f * T; if (out) { out.h = this.iHorse[gait]; out.d[SEL_TH] = f * T; out.d[SEL_RATE] = 1; } return; }
      if (kd === 'mounted_stand' || kd === 'mounted_fire') { A.c = this.iRiderColorStand; A.d[0] = t + this.vphase[k] * 3; if (out) { out.h = this.iHorseIdle; out.d[SEL_TH] = t + this.vphase[k] * 6; } return; }
    }
    if (this.bearer !== null && this.bearer[k] === 1 && !this.cav) {
      const kd = seg.kind;
      if (kd === 'march') { this._march(seg, k, t, A, out); const f = Ad[0] / seg.g.A.dur; A.c = this.iColorMarch; Ad[0] = f * this.cDur[A.c]; if (out) { out.b = -1; out.d[SEL_W] = 0; } return; }       // the same cycle phase as the others of his gait: the colours keep step
      if (kd === 'fire' || kd === 'stand' || kd === 'rest') { A.c = this.iColor; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 4; return; }       // a colour-bearer holds the colours (the fire plan still counts him as one of the unit's figures, with his own shots)
    }
    switch (seg.kind) {
      case 'march': return this._march(seg, k, t, A, out);
      case 'fire': return this._fire(seg, k, t, A);
      case 'guns': return this._guns(seg, k, t, A);
      case 'melee': return this._melee(seg, k, t, A);
      case 'mounted': return this._mounted(seg, k, t, A, out);
      case 'mounted_stand': { A.c = this.iRiderCarry; Ad[0] = t + this.vphase[k] * 3; if (out) { out.h = this.iHorseIdle; out.d[SEL_TH] = t + this.vphase[k] * 6; } return; }
      case 'mounted_fire': { A.c = this.iRiderCarbine; Ad[0] = (t - seg.t0 + this.vphase[k] * 2) % 1.6; if (out) { out.h = this.iHorseIdle; out.d[SEL_TH] = t; } return; }
      case 'work': { const ids = this.iWork, ci = ids[Math.floor(this.vpick[k] * ids.length) % ids.length]; A.c = ci; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * this.cDur[ci]; return; }
      case 'camp': { const ids = seg.cidx, ci = ids[Math.floor(this.vpick[k] * ids.length) % ids.length]; A.c = ci; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * this.cDur[ci]; return; }
      case 'litter': { A.c = k % 2 === 0 ? this.iLitterF : this.iLitterR; Ad[0] = (t - seg.t0) * this.vrate[k]; return; }
      case 'rest': A.c = this.iStandRest; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 8; return;
      default: { const prevMarch = seg.prev && seg.prev.kind === 'march' && seg.prev.route; A.c = prevMarch ? this.iStandRss : seg.carry === 'order' ? this.iStandOrder : this.iStandShoulder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; }
    }
  }
  _march(seg, k, t, A, out) {
    const g = seg.g, ph0 = g.drill ? (this.vphase[k] - 0.5) * 0.12 : this.vphase[k], w = this.vrate[k];
    const phi = seg.phi0 + (t - seg.t0) * g.freq * (g.drill ? 1 : w) + ph0;                    // cycles; coherent in drill time, loose on the route step and double quick
    const f = phi - Math.floor(phi); A.c = g.A.ci; A.d[0] = f * g.A.dur;
    if (out && g.B) { this.Bq.c = g.B.ci; this.Bq.d[0] = f * g.B.dur; out.b = this.Bq.c; out.d[SEL_TB] = this.Bq.d[0]; out.d[SEL_W] = g.w; }
    if (out) out.d[SEL_RATE] = g.rateA;
  }
  _mounted(seg, k, t, A, out) {
    const gait = GAIT_NAMES[seg.gi], T = MOUNT_T[gait];
    const f = (((t - seg.t0) / T) * seg.mr * (0.97 + 0.06 * this.vphase[k]) + this.vphase[k]) % 1;
    A.c = this.iRider[gait]; A.d[0] = f * T; if (out) { out.h = this.iHorse[gait]; out.d[SEL_TH] = f * T; out.d[SEL_RATE] = 1; }
  }
  // the gun detachment's drill (plan B.6.14.3, the twelve states; module header of gun-drill-states.mjs). A figure of a crew group is in one of: 1 unlimber (the window after the piece comes into action: the gunner keys and, with No. 5,
  // raises the trail; the rest wait), 2-7 and 9 the cycle clip's steps (sponge, load, ram, point, prime, fire, run-up), 11 prolonge retire (the window before the piece retires by the prolonge: No. 5 uncoils, the gunner fixes the
  // toggle), 12 casualty (a fall, from the stage's loss events) and melee (segment kind 'melee'). State 8 (recoil) is the PIECE's: pieceRecoil(). State 10 is the round of the plan (plan.round).
  _guns(seg, k, t, A) {
    const plan = seg.plan, g = Math.floor(k / this.cpg), ri = Math.min(ROLE_ORDER.length - 1, k % this.cpg), Ad = A.d, dr = seg.drill;
    if (dr) {
      const D = this.iGunDrill;
      if (dr.unlimber && t >= dr.unlimber[0] && t < dr.unlimber[1]) {
        const tau = t - dr.unlimber[0];
        if (ri === 0) { if (tau < 2.5) { A.c = D.key; Ad[0] = tau; return; } if (tau < 6) { A.c = D.raiseGunner; Ad[0] = tau - 2.5; return; } }
        else if (ri === 5 && tau >= 2.5 && tau < 6) { A.c = D.raiseNo5; Ad[0] = tau - 2.5; return; }
        A.c = this.iStandOrder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; return;
      }
      if (dr.prolonge && t >= dr.prolonge[0]) {
        const tau = t - dr.prolonge[0];
        if (ri === 5 && tau < 3.5) { A.c = D.prolongeNo5; Ad[0] = tau; return; }
        if (ri === 0 && tau >= 3 && tau < 6) { A.c = D.prolongeGunner; Ad[0] = tau - 3; return; }
        A.c = this.iStandOrder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; return;
      }
    }
    if (!plan || g >= plan.n || t < plan.startS - 4) { A.c = this.iStandOrder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; return; }
    plan.locate(g, t, this.loc);
    if (this.loc[0] < 0 || (this.loc[0] === this.loc[3] && t >= this.loc[1] + this.loc[2])) { A.c = this.iStandOrder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; return; }   // before the first cycle, and after the last (the plan ended, or the stock of rounds is spent: the men stand easy)
    A.c = this.iGun[ri]; this._gunClipT(plan, g, t); Ad[0] = this.wv[2];
  }
  // cycle time -> time in the crew clip (baked at the nominal 40 s): the clip's Fire step starts at the plan's shot of that cycle (the plan puts the shot at a fraction of the cycle, the clip at the weight of its steps: unwarped the gunner pulled the lanyard seconds after the
  // piece fired), the cycle before it is stretched to meet it and the cycle after it likewise. Reads this.loc (the cycle of t).
  _gunClipT(plan, g, t) {                                  // writes this.wv[2] (no double crosses the call: nothing is boxed)
    const L = this.loc, wv = this.wv, f = (t - L[1]) / L[2], tf = this.gunFireT; let fs = plan.fa[g] / L[2]; if (fs > 0.95) fs = 0.95; else if (fs < 0.05) fs = 0.05;
    wv[2] = f < fs ? f / fs * tf : tf + (f - fs) / (1 - fs) * (GUN_CYCLE_NOMINAL_S - tf);
  }
  // melee (plan state 12): an enemy unit is on the piece; the men swing at it with what they hold (clubbed_musket: the one clubbing clip of the library; sponge staffs and handspikes are the plan's words and have no clip of their own).
  // Each man swings at his own pace with a pause between swings; nobody is added: the men are the detachment's.
  _melee(seg, k, t, A) {
    const T = MELEE.swingS + MELEE.pauseS[0] + (MELEE.pauseS[1] - MELEE.pauseS[0]) * this.vpick[k], r = this.vrate[k], x = ((t - seg.t0) * r + this.vphase[k] * T) % T;
    A.c = this.iGunDrill.club; A.d[0] = Math.min(x, this.cDur[this.iGunDrill.club]);
  }
  // the state number (1 to 12) a figure of a crew group is in at t, derived from the same segments and plan that clipAt reads. A fallen man is in 12. Pure.
  gunState(k, t) {
    const ft = this.fallT ? this.fallT[k] : Infinity; if (ft <= t) return 12;
    const si = this.segIndexAt(t), seg = si >= 0 ? this.segs[si] : null; if (!seg) return 0;
    if (seg.kind === 'melee') return 12; if (seg.kind !== 'guns') return 0;
    const dr = seg.drill; if (dr && dr.unlimber && t >= dr.unlimber[0] && t < dr.unlimber[1]) return 1; if (dr && dr.prolonge && t >= dr.prolonge[0]) return 11;
    const plan = seg.plan, g = Math.floor(k / this.cpg); if (!plan || g >= plan.n || t < plan.startS - 4) return 0;
    plan.locate(g, t, this.loc); if (this.loc[0] < 0 || t >= this.loc[1] + this.loc[2]) return 0;
    this._gunClipT(plan, g, t); const f = this.wv[2], S = this.gunSteps; for (let q = 0; q < S.length; q++) if (f < S[q].t1) return GUN_STATE_OF[S[q].id]; return GUN_STATE_OF.run_up;
  }
  // the PIECE's own state 8 at t: the carriage rolls back after each shot (the library clip gun_recoil, read from the baked clip: library.mjs gunRecoilCurve): { sinceS, backM } of the latest shot of piece g within the clip's length, or null
  pieceRecoil(g, t, out = { sinceS: 0, backM: 0 }) {
    const si = this.segIndexAt(t), seg = si >= 0 ? this.segs[si] : null, plan = seg && seg.kind === 'guns' ? seg.plan : null; if (!plan || g >= plan.n) return null;
    plan.locate(g, t, this.loc); const k = this.loc[0]; if (k < 0) return null;
    let ts = plan.shotTime(g, k); if (ts > t) { if (k === 0) return null; ts = plan.shotTime(g, k - 1); }
    const rc = this.recoil; if (!rc) return null; const dt = t - ts; if (dt < 0 || dt >= rc.dur) return null;
    const x = Math.min(rc.n - 1, dt * rc.fps), i = Math.floor(x), j = Math.min(rc.n - 1, i + 1); out.sinceS = dt; out.backM = rc.back[i] + (rc.back[j] - rc.back[i]) * (x - i); return out;
  }
  // fire: the Ready-Aim-Fire-Load cycle time-warped to the plan's cycle; before the first cycle the Ready motion, after the last the return to shoulder arms
  _fire(seg, k, t, A) {
    const plan = seg.plan, Ad = A.d; if (!plan) { A.c = this.iStandShoulder; Ad[0] = t * this.vrate[k]; return; }
    const post = seg.posture === 'kneel' ? this.iFire.fire_cycle_kneel : seg.posture === 'lie' ? this.iFire.fire_cycle_lie : this.iFire.fire_cycle_stand, loc = this.loc;
    plan.locate(k, t, loc); const READY_S = 2.0, SHOULDER_S = 2.0;
    if (loc[0] < 0) { if (t >= loc[1] - READY_S) { A.c = this.iReady; Ad[0] = t - (loc[1] - READY_S); } else { A.c = this.iStandShoulder; Ad[0] = (t - seg.t0) * this.vrate[k] + this.vphase[k] * 6; } return; }
    if (loc[0] === loc[3] && plan.endS !== Infinity && t >= loc[1] + loc[2]) { const te = t - (loc[1] + loc[2]); if (te < SHOULDER_S) { A.c = this.iShoulderReady; Ad[0] = te; } else { A.c = this.iStandShoulder; Ad[0] = te - SHOULDER_S + this.vphase[k] * 6; } return; }
    this.wv[1] = t - loc[1]; this._warp(); A.c = post; Ad[0] = this.wv[0];
  }
  // cycle time -> clip time (the clip is baked at the nominal cycle): regulated steps keep their length, the exempt steps stretch by the same factor. Reads tau = this.wv[1] and the cycle length this.loc[2]; writes this.wv[0]; warpCycle() is the public form.
  _warp() {
    const D = this.dArr, wv = this.wv, tau = wv[1], N = this.nomDA, NS = this.nomStartA, n = CYCLE_STEPS.length; cycleDurationsArr(this.loc, 2, 0.6, D); let ta = 0;
    for (let i = 0; i < n; i++) { const d = D[i]; if (tau < ta + d || i === n - 1) { let u = d > 0 ? (tau - ta) / d : 0; if (u < 0) u = 0; else if (u > 1) u = 1; wv[0] = NS[i] + u * N[i]; return; } ta += d; }
    wv[0] = NOMINAL_CYCLE_S;
  }
  warpCycle(tau, C) { this.wv[1] = tau; this.loc[2] = C; this._warp(); return this.wv[0]; }
}
export { FALL_END, FALL_STYLES, ROLE_ORDER };

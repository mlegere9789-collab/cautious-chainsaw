// CROWD ANIMATION DRIVER: the anim3d state machine (UnitAnimator.clipAt: unit activity + drill clocks + per-figure phase / rate / fall style from the manifest's variation scalar), one animator per world unit,
// built lazily the first time a unit is drawn and rebuilt when the scenario changes (the stage's admitted events are the source of every activity timeline and every fall).
// Everything evaluated here is a PURE function of (unit timeline, fire plan, falls, figure variation, k, t): a seek shows the pose that playing there would show (gate G16 / Q12). t is SIMULATION SECONDS since 1863-06-01 00:00.
// Choices that are ours, not the record's (every one plausible-procedural, listed in docs/CROWD-NOTES.md):
//   * a unit that fires uses mode 'at_will' with a per-man cycle of 20 to 30 s (ANIM3D-NOTES 2.3: battle rate of a rifle-musket 2-3 rounds a minute; the real tempo of any unit at any minute is not documented, G-ANIM-01);
//   * a battery's own gun detachments ('serve_guns') fire by piece, one round in 30 to 60 s (ANIM3D-NOTES 2.3: Gibbon, Light Artillery Board);
//   * a mounted unit that does not move stands at 'halt_mounted'; a unit that is not on the move and has no named activity stands at shoulder arms.
import { LED, dismountRecord, dismountShare, dismountWindows } from '../history/cavalry.mjs';
import { AnimSystem, FirePlan, ClipSel } from '../anim3d/index.mjs';
import { gunsOnField } from '../history/guns-schedule.mjs';
import { RANGE_TABLE_YD } from '../anim3d/ballistics.mjs';
import { GunScene } from './gun-scene.mjs';
import { gunParts } from './gun-slices.mjs';
import { DOUBLE_CANISTER_ID, doubleCanisterYd } from '../anim3d/gun-round.mjs';
import { typeCaps } from '../anim3d/gun-stock.mjs';
import { spreadRounds, perPiece } from './round-spread.mjs';
import { piecesOf } from '../history/fire-windows.mjs';
import { UNLIMBER_S, PROLONGE_S } from '../anim3d/gun-detach.mjs';

const FIRE_CYCLE = { min: 20, max: 30, basis: 'ANIM3D-NOTES 2.3: battle rate of a rifle-musket (kit/weapons.json rate_rounds_per_min; PDF 2-3 a minute), weak sources; the tempo of a real unit at a real minute is an open gap (G-ANIM-01)' };
const GUN_CYCLE = { min: 30, max: 60, basis: 'ANIM3D-NOTES 2.3: Gibbon 30-40 s (6-pdr), 60 s (12-pdr); Light Artillery Board 2 solid shot a minute (ART-GB-20, ART-GB-21)' };
export const CREW_PER_GUN = 9;
// Ammunition (gate Q14.6): a gun fires no more than its stock. The war establishment of a light-12 battery is 1,344 rounds for 6 guns, 224 a gun (Instruction for Field Artillery, Part I Art. II: drill/ordnance_tables.json ORD-BATT-WAR),
// and the campaign allowance is double that (ART-FA-116, "about 400 rounds per piece"). The figure 448 (2 x 224) is DERIVED, not printed (the source says "about 400"): tier INFERRED, as in the round_cap of app/data/ordnance-expenditure.json. Where the record states how many rounds a battery fired (app/data/ordnance-expenditure.json, through the layer's
// guns.rounds_documented) its pieces share that figure and no more: the plan of a piece stops at its cap. The clause that opens fire has no end of its own (3 July 04:30, XII Corps artillery), so the stock is the bound.
export const GUN_ROUNDS_WAR = 224, GUN_ROUNDS_ALLOWANCE = 2 * GUN_ROUNDS_WAR;
export const GUN_ROUNDS_ALLOWANCE_TIER = 'inferred';
export function pieceRoundsCap(g) {
  if (!g || !(g.count > 0)) return 0;
  const doc = g.rounds_documented; return doc && Number.isInteger(doc.rounds) ? Math.min(GUN_ROUNDS_ALLOWANCE, Math.floor(doc.rounds / g.count)) : GUN_ROUNDS_ALLOWANCE;
}

export class CrowdAnim {
  constructor({ skeleton, world, layer, stage, seed = 1863, inst = null }) {
    this.inst = inst; this.world = world; this.layer = layer; this.stage = stage; this.seed = seed; this.nL = layer.units.length;
    this.scene = new GunScene(stage, layer.gunRecord || null, layer.fireWindows ? ch => layer.fireWindows(ch) : null); stage.gunSince = (ui, tSec) => { const ua = this.ua[ui]; if (!ua) return NaN; const r = ua.pieceRecoil(0, tSec, this._rc || (this._rc = { sinceS: 0, backM: 0 })); return r ? r.sinceS : -1; }; this.anim = new AnimSystem({ skeleton, seed }); this.byId = new Map(); world.units.forEach((_, ui) => this.byId.set(this.unitId(ui), ui)); this.lib = this.anim.lib; this.ua = new Array(world.units.length).fill(null); this.version = -1; this.sel = new ClipSel(); this.built = 0;
  }
  // the scenario's view of the double canister conflict (CF-GUN-DOUBLE-CANISTER): the range in yards inside which a piece loads a double charge; an unset choice is the plan's value, pending the owner
  get doubleInsideYd() { return doubleCanisterYd(((this.stage && this.stage.choices) || {})[DOUBLE_CANISTER_ID]); }
  // the dated retirements by prolonge of the record (app/data/gun-fire-record.json `events`) of battery `bid`: [{ t (s), id }]
  _retreats(bid) { const rec = this.layer.gunRecord; return rec && rec.events ? rec.events.filter(e => e.unit === bid && e.kind === 'prolonge_retire').map(e => ({ t: e.at_min * 60, id: e.id })) : []; }
  unitId(ui) { const u = this.world.units[ui]; return ui < this.nL ? this.layer.units[ui].id : `${this.layer.units[u.parent].id}#gun${u.gun}`; }
  // forget every animator (a scenario change moves arrivals, activities and losses)
  reset() { for (const ua of this.ua) if (ua) this.anim.units.delete(ua.unitId); this.anim.unitList.length = 0; this.ua.fill(null); this.built = 0; this.version = this.stage.segsVersion; }
  _segsOf(ui) {
    const w = this.world.units[ui], st = this.stage, crew = ui >= this.nL, li = crew ? w.parent : ui, base = st.unitSegments(li), lu = this.layer.units[li], hasGuns = !!(this.world.units[li].guns);
    const cav = lu.arm === 'cavalry', segs = [];
    for (let s = 0; s < base.length; s++) {
      const b = base[s]; let a = b.activity;
      if (!crew && !hasGuns && lu.arm === 'artillery' && a === 'serve_guns') a = 'stand';      // a battery whose guns the layer does not draw serves no pieces: the gun count is not stated and none is invented (gate Q14.5)
      else if (!crew && hasGuns && (a === 'serve_guns' || a === 'fire')) a = 'stand';          // the battery's own men are not the detachments: the crews (world units after the layer's) serve the pieces
      else if (crew && a === 'fire') a = 'serve_guns';
      if (crew && a === 'serve_guns' && b.pieces && b.pieces.k && !b.pieces.k.includes(this.world.extra[ui - this.nL].k)) a = 'stand';      // a window that names its pieces (DEC-CIN16-VISUAL-14, history/fire-windows.mjs piecesOf): the others stand and fire nothing
      if (cav && (a === 'stand' || a === 'halt' || a === 'rest')) a = 'halt_mounted';
      const o = { t0: b.t0, activity: a, speed: b.speed, night: b.night };
      if (a === 'fire') o.mode = 'at_will'; segs.push(o);
    }
    const steps = crew ? this.world.units[li].gunSteps : null, gk = crew ? this.world.extra[ui - this.nL].k : 0;
    if (steps && gk >= Math.min(...steps.map(p => p[1]))) {          // guns by date (gate Q14.5): this piece is on the field only while the battery's schedule has more guns than its number; off the field it serves nothing (no shot of a gun that is not there)
      const cuts = steps.map(p => p[0] * 60), out = [];
      for (let s = 0; s < segs.length; s++) {
        const g = segs[s], end = s + 1 < segs.length ? segs[s + 1].t0 : Infinity, pts = [g.t0, ...cuts.filter(c => c > g.t0 && c < end)].sort((a, b) => a - b);
        pts.forEach((p0, q) => { const p1 = q + 1 < pts.length ? pts[q + 1] : end, mid = Number.isFinite(p1) ? (p0 + p1) / 2 : p0 + 1, on = gunsOnField(steps, mid / 60) > gk, o = { ...g, t0: p0 };
          if (!on && o.activity === 'serve_guns') { o.activity = 'stand'; delete o.mode; } const last = out[out.length - 1]; if (!(last && last.activity === o.activity && last.speed === o.speed && last.night === o.night && q > 0)) out.push(o); });
      }
      segs.length = 0; segs.push(...out);
    }
    if (crew) for (const ev of this._retreats(lu.id)) {          // a dated retirement by prolonge (state 11): the piece that is serving at that minute stops serving, the retreat runs to the end of its stretch
      for (let s = 0; s < segs.length; s++) { const g = segs[s], end = s + 1 < segs.length ? segs[s + 1].t0 : Infinity; if (g.activity === 'serve_guns' && ev.t > g.t0 + UNLIMBER_S + PROLONGE_S && ev.t < end) { segs.splice(s + 1, 0, { t0: ev.t, activity: 'retreat', speed: 0, night: g.night, event: ev.id }); break; } }
    }
    if (cav && !crew) { const dm = this._dismounts(lu, segs); if (dm) { segs.length = 0; segs.push(...dm); } }
    const out = [], fired = { fired: 0 }, winStart = new Map(), spr = crew ? this._windowShares(lu) : null, infFired = new Map(), infPlay = new Map();       // infFired: window id -> the most rounds one man has fired in it so far (the stock holds across the stretches a march of the layer cuts the fire into)
    if (!crew && lu.arm === 'infantry') for (let s = 0; s < segs.length; s++) { const g = segs[s]; if (g.activity !== 'fire' || g.dm) continue; const iw = this._infantryWindow(lu.id, g.t0); if (iw) infPlay.set(iw.id, (infPlay.get(iw.id) || 0) + Math.min(s + 1 < segs.length ? segs[s + 1].t0 : iw.to_min * 60, iw.to_min * 60) - g.t0); }     // the playable seconds of each window (a march of the layer cuts it into stretches)
    // the rounds a piece fires over all its slices stay inside its stock (gate Q14.6)
    for (let s = 0; s < segs.length; s++) {
      const g = segs[s], end = s + 1 < segs.length ? segs[s + 1].t0 : Infinity;
      if (g.activity === 'serve_guns' && crew) {                         // a piece: its serving stretch is cut by the round (state 10) and by an enemy on top of it (state 12), see gun-slices.mjs
        const pieceId = this._pieceId(lu), first = !(s > 0 && segs[s - 1].activity === 'serve_guns');
        let cap = pieceRoundsCap(lu.guns), caps = typeCaps({ pieceId, total: cap, guns: lu.guns.count, byType: lu.guns.rounds_documented && lu.guns.rounds_documented.by_type });
        // DEC-CIN16-VISUAL-15/16: the documented stock is spread over the battery's windows (round-spread.mjs); the piece fires no more than its window's share in the window, and still no more than its stock in all (the battery cap above stays the outer bound)
        const sh = spr && spr.at(g.t0);
        if (sh) { if (!winStart.has(sh.id)) winStart.set(sh.id, fired.fired); cap = Math.min(cap, winStart.get(sh.id) + sh.perPiece); caps = { ...caps, basis: (caps.basis ? caps.basis + ' ' : '') + sh.basis }; }
        out.push(...gunParts(g, end, { profile: this.scene.profile(ui, g.t0, end), pieceId, cap, typeCaps: caps, doubleInsideYd: this.doubleInsideYd, first, nextAct: segs[s + 1] ? segs[s + 1].activity : null, base: GUN_CYCLE, seed: this.seed, unitId: this.unitId(ui), state: fired })); continue;
      }
      if (g.activity === 'fire') {
        const iw = !g.dm && !crew && lu.arm === 'infantry' ? this._infantryWindow(lu.id, g.t0) : null, st = iw ? this._infantryStock(lu, iw) : null, play = iw && this.layer.infantryRecord && this.layer.infantryRecord.play, vol = !!(iw && iw.fire_mode === 'volley');
        // the pace spread: where the stock would be spent before the window ends, every cycle is multiplied by f so that the stock lasts the playable window (never below 1: never faster than the manuals' three a minute)
        const spread = iw && st && play && play.spread ? Math.max(1, (infPlay.get(iw.id) || 0) / (st.rounds * play.spread.min_cycle_s)) : 1;
        const cyc = iw && play && play.cycle_s ? { min: play.cycle_s.min * spread, max: play.cycle_s.max * spread, basis: play.cycle_s.basis + (spread > 1 ? ` Spread: the stock of ${st.rounds} rounds lasts the window, so each cycle is ${spread.toFixed(2)} times the manuals' pace (${play.spread.basis})` : '') + (vol ? ' A volley is printed for this window (fire_mode volley): the men fire together on the command, the cycle between volleys is the same.' : '') } : FIRE_CYCLE;
        const left = st ? st.rounds - (infFired.get(iw.id) || 0) : Infinity;
        if (st && left <= 0) { g.activity = 'stand'; delete g.mode; out.push(g); continue; }          // the stock of the window is spent: the men stand (no shot above the stock)
        g.plan = FirePlan.create({ unitId: this.unitId(ui), n: w.count, seed: this.seed, mode: vol ? 'volley' : 'at_will', startS: g.t0 + (g.dm ? LED.led_s : 0), endS: end, cycleS: cyc, files: Math.max(1, Math.ceil(w.count / 2)), ranks: 2, weapon: 'long_arm', tier: 'plausible-procedural',
          ...(st ? { maxShots: left, stockBasis: st.basis + (left < st.rounds ? ` ${left} of ${st.rounds} rounds are left after the earlier stretch of this window.` : '') } : {}) });
        if (st && Number.isFinite(end)) { let m = 0; for (let i = 0; i < g.plan.n; i++) m = Math.max(m, g.plan.lastCycle(i) + 1); infFired.set(iw.id, (infFired.get(iw.id) || 0) + m); }
      }
      else if (g.activity === 'serve_guns') g.plan = FirePlan.create({ unitId: this.unitId(ui), n: crew ? 1 : Math.max(1, Math.floor(w.count / CREW_PER_GUN)), seed: this.seed, mode: 'by_piece', startS: g.t0, endS: end, cycleS: GUN_CYCLE, weapon: 'cannon', fireAtFrac: 0.72, tier: 'inferred', maxShots: crew ? pieceRoundsCap(lu.guns) : Infinity });
      out.push(g);
    }
    return out;
  }
  // DEC-CIN16-VISUAL-15: the share of the battery's documented rounds that each of its played windows may spend (resolved under the scenario's choices). -> { at(t): { id, rounds, perPiece, basis, tier } | null } or null where no
  // documented total is printed (nothing is allocated, no number is invented: the battery cap stands). A printed share is 'documented'; every spread share is 'inferred' and says so in the plan's stockBasis.
  _windowShares(lu) {
    const doc = lu.guns && lu.guns.rounds_documented, total = doc && Number.isInteger(doc.rounds) ? doc.rounds : null; if (total == null || !this.layer.fireWindows) return null;
    const ws = this.layer.fireWindows((this.stage && this.stage.choices) || {}).filter(w => w.units.includes(lu.id) && (!w.partial || (w.play_pieces && piecesOf(w, lu.guns)))); if (!ws.length) return null;
    const r = spreadRounds({ total, windows: ws.map(w => ({ id: w.id, from_min: w.from_min, to_min: w.to_min, rounds_printed: Number.isInteger(w.rounds_printed) ? w.rounds_printed : undefined })) }); if (!r) return null;
    const by = new Map(ws.map((w, i) => { const a = r.allocations[i], pc = piecesOf(w, lu.guns), n = pc ? pc.n : lu.guns.count, pp = perPiece(a, n);
      return [w.id, { id: w.id, from: w.from_min * 60, to: w.to_min * 60, rounds: a.rounds, perPiece: pp, tier: a.tier, basis: `Window share ${w.id}: ${a.rounds} of the battery's documented ${total} rounds (${a.basis === 'printed' ? 'printed for this window, documented' : "spread in proportion to the window's minutes, inferred: the report prints no figure for it"}), ${pp} a piece over ${n} pieces${r.flags.length ? '; ' + r.flags.join(', ') : ''}.` }]; }));
    return { by, at: t => { for (const x of by.values()) if (t >= x.from - 1e-6 && t < x.to + 1e-6) return x; return null; } };
  }
  // the infantry window (app/data/infantry-fire-record.json, resolved under the scenario's choices) that holds the unit at second t, or null
  _infantryWindow(id, t) { const ws = this.layer.infantryFireWindows ? this.layer.infantryFireWindows((this.stage && this.stage.choices) || {}) : []; return ws.find(w => w.units.includes(id) && t >= w.from_min * 60 - 1e-6 && t < w.to_min * 60 + 1e-6) || null; }
  // rounds one man may fire in a window: what the unit's own report prints as fired per man (documented), else the cartridge box (the Union 40; the Confederate lower figure of 30 to 40: no man above any figure); no resupply is modelled (EG-INFFIRE-04)
  _infantryStock(lu, iw) {
    const rec = this.layer.infantryRecord, play = rec && rec.play; if (!play || !play.stock) return null;
    const doc = ((rec.ammunition) || []).find(a => a.unit === lu.id && a.kind === 'expended_per_man' && (a.day == null || a.day === iw.day));
    if (doc) return { rounds: doc.rounds_per_man, basis: `documented: "${doc.quote}" (${doc.report_id}, p. ${doc.printed_page}): the report prints the rounds a man fired in the day; the plan stops at it. ${play.stock.basis}` };
    const box = lu.side === 'union' ? play.stock.union_box_rounds : Math.min(...play.stock.confederate_box_rounds);
    return { rounds: box, basis: play.stock.basis };
  }
  // the piece's table key (anim3d/ballistics.mjs RANGE_TABLE_YD) when the layer names ONE type for the battery and the product holds a printed table for it; null otherwise (no table: no round beyond the canister bands, no impact)
  _pieceId(lu) { const t = lu.guns && lu.guns.types; return t && t.length === 1 && RANGE_TABLE_YD[t[0].type_id] ? t[0].type_id : null; }
  // ws10: where the record prints that part of a cavalry regiment fought afoot (history/cavalry.mjs DISMOUNTS), and the unit's engagement windows lie inside the record's range and the unit stands, the standing segment
  // becomes one dismounted segment (activity fire, dm = the printed share); the horses are led back over LED.led_s. No window = no hour printed = no dismounting (EG-CAV-04). Returns the new segment list or null.
  _dismounts(lu, segs) {
    const rec = dismountRecord(lu.id), share = rec && dismountShare(rec); if (!share) return null;
    const wins = dismountWindows(rec, lu.casualties && lu.casualties.windows).map(w => [w.from * 60, w.to * 60]); if (!wins.length) return null;
    const standing = a => a === 'stand' || a === 'halt' || a === 'rest' || a === 'halt_mounted' || a === 'fire' || a === 'skirmish', inWin = t => wins.some(([a, b]) => t >= a && t < b), out = []; let any = false;
    for (let s = 0; s < segs.length; s++) {
      const g = segs[s], end = s + 1 < segs.length ? segs[s + 1].t0 : Infinity;
      if (!standing(g.activity)) { out.push(g); continue; }
      const cuts = [g.t0]; for (const [a, b] of wins) for (const c of [a, b]) if (c > g.t0 && c < end) cuts.push(c); cuts.sort((x, y) => x - y); cuts.push(end);
      for (let q = 0; q + 1 < cuts.length; q++) {
        const p0 = cuts[q], p1 = cuts[q + 1], mid = Number.isFinite(p1) ? (p0 + p1) / 2 : p0 + 1, last = out[out.length - 1];
        if (inWin(mid)) { any = true; if (last && last.dm === share && last.activity === 'fire') continue; out.push({ ...g, t0: p0, activity: 'fire', mode: 'at_will', dm: share }); }
        else if (!(last && last.activity === g.activity && !last.dm && q > 0)) out.push({ ...g, t0: p0, dm: 0 });
      }
    }
    return any ? out : null;
  }
  get(ui) {
    if (this.version !== this.stage.segsVersion) this.reset();
    let ua = this.ua[ui]; if (ua) return ua; const w = this.world.units[ui], lu = this.layer.units[ui < this.nL ? ui : w.parent], s1 = this.world.sold1, first = w.first;
    ua = this.anim.addUnit({ unitId: this.unitId(ui), n: w.count, arm: lu.arm === 'cavalry' ? 'cavalry' : 'infantry', crewPerGun: this.world.crewPerGun || CREW_PER_GUN, gaitBasis: lu.arm === 'cavalry' ? 'wheeler_1863' : lu.arm === 'artillery' ? 'fa_1863' : undefined, variation: k => s1[(first + k) * 4 + 3], isBearer: this.inst ? (k => ((this.inst[(first + k) * 4 + 3] & 1) === 1)) : undefined });      // DD-10: Wheeler 1863 for cavalry, the 1863 field artillery manual for horse artillery; modern_range stays selectable
    ua.setSegments(this._segsOf(ui));
    if (ui < this.nL) { const fi = this.stage.fallInfo(ui); if (fi) { const fallT = new Float64Array(w.count).fill(Infinity), fate = new Uint8Array(w.count); for (let j = 0; j < fi.t.length; j++) if (fi.anim[j] && fi.agent[j] < w.count) { fallT[fi.agent[j]] = fi.t[j]; fate[fi.agent[j]] = fi.fate[j]; } ua.setFalls(fallT, fate); } }
    if (ui >= this.nL && this.stage.crewFallInfo) { const fi = this.stage.crewFallInfo(ui); if (fi) { const fallT = new Float64Array(w.count).fill(Infinity), fate = new Uint8Array(w.count); for (let j = 0; j < fi.t.length; j++) if (fi.anim[j] && fi.agent[j] < w.count) { fallT[fi.agent[j]] = fi.t[j]; fate[fi.agent[j]] = fi.fate[j]; } ua.setFalls(fallT, fate); } }      // a man of a detachment who falls (state 12): one of the nine, none is added
    this.ua[ui] = ua; this.built++; return ua;
  }
  // the clip selection of figure k of world unit ui at t (a ClipSel: a, b, h = clip INDICES, times and weight in .d)
  clipAt(ui, k, t) { return this.get(ui).clipAt(k, t, this.sel); }
  // the full 61-bone skin palette of one figure (LOD0) with the foot-planting pass on the ground; writes 12 floats per bone into out at o
  pose(ui, k, t, x, z, yaw, ground, out, o) {
    const A = this.anim, rig = A.lib.rig, ua = this.get(ui); A.sampleFigure(ua.unitId, k, t, this.frame || (this.frame = rig.newFrame()), ground, x, z, yaw);
    rig.expandFrame(this.frame, this.poseTmp || (this.poseTmp = rig.newPose())); rig.fk(this.poseTmp, this.fkTmp || (this.fkTmp = rig.newFK())); rig.skin(this.fkTmp, out, null, o); return A.out;
  }
}

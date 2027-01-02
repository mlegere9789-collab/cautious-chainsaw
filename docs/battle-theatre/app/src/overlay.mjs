// 2D layer over the battlefield: evidence marks (tier colour + outline pattern + glyph, so tier never depends on colour alone), the selected unit with its
// position uncertainty, labels, placeholder objects (works), and hit testing for clicks. Reads the stage's per-frame unit table; draws nothing else.
import { speedOfSound } from './audio3d/physics.mjs';
import { TIER_STYLE } from './config.mjs';
import { LabelPlacer, ellipsize, fitLabel } from './label-placer.mjs';
import { infantryWindowAt } from './history/fire-windows.mjs';
import { planCues, clusterText, CUE_PLAN } from './cue-plan.mjs';

export const CLUSTER_MAX_W = 420, CLUSTER_SPOTS = Object.freeze([[12, 14], [12, -8], [-120, 14], [12, 32], [12, -26]]);      // round 10: the words of a cluster of cues are longer than a name, and are tried at four more places before they are given up
export const LABEL_BACK = 'rgba(14,14,25,.78)';      // the backing of a structure label (the colour of the markers' labels in structures/overlay.mjs)
const SPOT0 = Object.freeze([Object.freeze([0, 0])]);
export const WORKS_LABEL = Object.freeze({ maxLines: 3, back: true, spots: Object.freeze([[0, 0], [0, -1.05]]), lead: Object.freeze([-6, 6]) });      // the name of a work or a wall: up to three lines, never cut inside a number, on a backing, at its place or (a box is taller than a line) one box above it with a line to the mark it names (never farther: a label far from its mark names nothing)
export const LABEL_MAX_W = 260;      // css px: a longer label is cut with an ellipsis (the whole name is on the card)

const GLYPH = {
  circle(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, 6.2832); },
  diamond(c, x, y, r) { c.beginPath(); c.moveTo(x, y - r); c.lineTo(x + r, y); c.lineTo(x, y + r); c.lineTo(x - r, y); c.closePath(); },
  triangle(c, x, y, r) { c.beginPath(); c.moveTo(x, y - r); c.lineTo(x + r * .95, y + r * .8); c.lineTo(x - r * .95, y + r * .8); c.closePath(); },
  square(c, x, y, r) { c.beginPath(); c.rect(x - r * .8, y - r * .8, r * 1.6, r * 1.6); },
};
// Individual soldiers (register EG-0001: "Tier overlay glyph 2 on every individual"): every man of a unit that is in close view carries the plausible-procedural mark. The record gives no enlisted man's
// face or action, so the individual level is procedural wherever the unit level is documented. Men outside the picture are culled, none is thinned: no cap on the number of marks.
export const INDIVIDUAL_MARK_DIST = 160;
// Round 14 (DEC-CIN14-5): in the FILM view the per-man mark is drawn only inside FILM_INDIVIDUAL_MARK_DIST metres (it fades out over FILM_MARK_FADE.far .. this): from 100 to 160 m the marks of two or three ranks made one continuous violet band over every
// line (the round 13 frames) and hid the army's colours. The tier of those men is marked at the level of the unit (its plate's outline pattern, its glyph and its label: unchanged), and every man inside 100 m carries his own mark, none thinned.
// The analysis view (the film view off, or key M: the full-strength mark) keeps INDIVIDUAL_MARK_DIST. Presentation only, reversible by this constant.
export const FILM_INDIVIDUAL_MARK_DIST = 100;
// The film view's reading of the per-man mark (round 7, DEC-CIN7-1; reversible, plausible-procedural presentation): the mark is on every man exactly as in the normal view (the glyph, the colour and the outline pattern of
// its tier, one per man, none thinned); only its weight changes: the whole mark is drawn at `alpha`, the underlay is narrower and fainter, the fill fainter. The key M in the film view puts the full-strength mark back.
// The values are the faintest of tests/cinema-mark-measure.mjs's candidates that keep the measured contrast floor on the day, dusk and night frames (the measurement is kept with the round 7 record of the governance folder).
export const REVEAL_MARK_W = 0.25;       // the disc of the canopy reveal gives its men the full mark where its strength is above this
export const FILM_MARK = Object.freeze({ alpha: 0.85, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0, lift: 2.1 });
// Round 12 (DEC-CIN12-2): THE ARMIES' COLOURS AT FILM DISTANCE. At 90 m a man is 15 pixels tall and his mark 6: a line of men reads as a violet lattice and the army's own colour (the Union blue, the Confederate grey and butternut) does not show; beyond 160 m the unit's plate
// (footprint fill, outline, halo) does the same to a line two men deep. In the film view the marks are the same marks (one per man, none thinned, the tier's glyph and outline pattern) but lighter and smaller with the distance of the unit: FILM_MARK_FAR is the style at
// FILM_MARK_FADE.far metres and beyond (the near style holds to FILM_MARK_FADE.near), and the plate of a unit in the film view is lighter (FILM_PLATE: fill share, outline and underlay widths). The tier stays marked at unit level (the plate's outline in the tier's pattern, its glyph, the label) and at
// the level of every man; the analysis view (the film view off, or key M: the full-strength mark) and the men inside the canopy reveal disc keep the full mark. Presentation only, reversible by these constants.
export const FILM_MARK_FADE = Object.freeze({ near: 25, far: 80 });
export const FILM_MARK_FAR = Object.freeze({ alpha: 0.5, r: 1.4, fill: 0, haloW: 0.1, haloA: 0, lineW: 0.8, lift: 3.4 });      // lift: the height over the ground (m) the mark floats at: a man's head at 2.1, the far mark above it so that his body reads in his army's colour under it
export const FILM_PLATE = Object.freeze({ fill: 0.3, haloW: 2.0, lineW: 1.0 });
// Round 13 (DEC-CIN13-2): at 300 m and beyond a division is a field of plates over the picture and the men under them cannot be seen (round 12, picture of the charge at 650 to 900 m). The plate of a unit in the film view is lighter again with the unit's distance:
// FILM_PLATE_FAR is its style at FILM_PLATE_FADE.far metres and beyond. The outline keeps the tier's pattern, the glyph and the label stay, so the tier is still marked on every unit; only the fill share and the widths fall. Presentation only, reversible by these constants.
export const FILM_PLATE_FADE = Object.freeze({ near: 300, far: 900 });
// Round 14 (DEC-CIN14-6): THE MASS READS IN ITS ARMY'S COLOUR. Past 300 m of the film view a line of men is 2 to 4 pixels and the tier-coloured (violet) fill of the plate was all the eye saw of a division. From FILM_PLATE_ARMY.from to .to metres the FILL of the plate goes over to the
// army's generic coat colour (the palette's Union dark-blue and Confederate grey, the same table the men are dressed from) at FILM_PLATE_ARMY.alpha; the outline keeps the tier's colour and pattern, the glyph and the label stay, so the tier is marked as before (never by colour alone).
// A unit with no side keeps the tier colour. No man is dropped, nothing is drawn per man: the plate is the unit's footprint. Presentation only, reversible by these constants.
// Round 15 (DEC-CIN15-1): the army fill was the heaviest thing in the picture at 400 to 650 m (dark blue-grey slabs over the ground between the ranks): alpha 0.15 (from 0.26), and it gives way with the share of the picture the plate takes (plateFillScale, as the tier fill does) and with the distance beyond FILM_PLATE_FADE.near.
export const FILM_PLATE_ARMY = Object.freeze({ from: 300, to: 600, alpha: 0.15, union: '#2f3d63', confederate: '#7d7f77' });
const hex3 = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
// the fill of a plate in the film view: its colour (a '#rrggbb' string) and alpha (0..1) at `dist`, given the tier colour, the alpha it would have had and the unit's side
export function filmPlateFill(dist, tierColor, tierAlpha, side, scale = 1) {
  const A = FILM_PLATE_ARMY, army = A[side]; if (!army || dist <= A.from) return { color: tierColor, alpha: tierAlpha };
  const t0 = Math.min(1, (dist - A.from) / (A.to - A.from)), k = t0 * t0 * (3 - 2 * t0), a = hex3(tierColor), b = hex3(army), m = a.map((v, i) => Math.round(v + (b[i] - v) * k));
  return { color: '#' + m.map(v => v.toString(16).padStart(2, '0')).join(''), alpha: tierAlpha + (A.alpha * scale - tierAlpha) * k };
}
export const FILM_PLATE_FAR = Object.freeze({ fill: 0.1, haloW: 1.0, lineW: 0.8 });
export function filmPlateAt(dist) {
  const t0 = Math.min(1, Math.max(0, (dist - FILM_PLATE_FADE.near) / (FILM_PLATE_FADE.far - FILM_PLATE_FADE.near))), t = t0 * t0 * (3 - 2 * t0);
  return { fill: mixN(FILM_PLATE.fill, FILM_PLATE_FAR.fill, t), haloW: mixN(FILM_PLATE.haloW, FILM_PLATE_FAR.haloW, t), lineW: mixN(FILM_PLATE.lineW, FILM_PLATE_FAR.lineW, t) };
}
const mixN = (a, b, t) => a + (b - a) * t;
export function filmMarkAt(dist) {
  const t0 = Math.min(1, Math.max(0, (dist - FILM_MARK_FADE.near) / (FILM_MARK_FADE.far - FILM_MARK_FADE.near))), t = t0 * t0 * (3 - 2 * t0), N = FILM_MARK, Fa = FILM_MARK_FAR;
  const out = FILM_MARK_FADE.far < FILM_INDIVIDUAL_MARK_DIST ? Math.min(1, Math.max(0, (dist - FILM_MARK_FADE.far) / (FILM_INDIVIDUAL_MARK_DIST - FILM_MARK_FADE.far))) : 0;      // the far mark fades out as the per-man cut-off nears (DEC-CIN14-5)
  return { alpha: mixN(N.alpha, Fa.alpha, t) * (1 - out * out * (3 - 2 * out)), r: mixN(N.r, Fa.r, t), fill: Math.round(mixN(N.fill, Fa.fill, t)), haloW: mixN(N.haloW, Fa.haloW, t), haloA: mixN(N.haloA, Fa.haloA, t), lineW: mixN(N.lineW, Fa.lineW, t), lift: mixN(N.lift, Fa.lift, t) };
}
// Round 8 (DEC-CIN8-2): the translucent plate of a unit (its footprint, in the colour and outline pattern of its tier) is a presentation aid. Seen from a low camera standing at the line it fills much of the picture and veils
// the men it stands under; its fill then gives way (to PLATE_FILL.floor of the old 20 percent) as it takes more of the picture. The outline (colour, pattern), the glyph and the per-man marks are never touched.
export const PLATE_FILL = Object.freeze({ clearShare: 0.10, fadedShare: 0.35, floor: 0.12 });
export function plateFillScale(share) { const t = Math.min(1, Math.max(0, (share - PLATE_FILL.clearShare) / (PLATE_FILL.fadedShare - PLATE_FILL.clearShare))); return 1 - (1 - PLATE_FILL.floor) * t * t * (3 - 2 * t); }
// Round 8 (DEC-CIN8-3): what the fire cue says. The window (start, end) has the tier the infantry record gives it; every man's own shot time is the plan's pace inside the manuals' rate, plausible-procedural, so the per-man mark stays that tier.
export function fireCueText(w) {
  const t = k => (TIER_STYLE[k] || TIER_STYLE['open gap']).label.toLowerCase();
  return `Firing: the window is ${t(w.tier)} (start ${t(w.start_tier)}, end ${t(w.end_tier)}); each man’s shot time is the plan’s pace, plausible-procedural, as his mark says.`;
}
// Round 9 (DEC-CIN9-6): the cue is drawn from the shots the plan makes. soundMs is the speed of sound the audio planner delays every report by (audio3d/physics.mjs speedOfSound at the minute's temperature, 20 degrees C without a reading); a shot's report is a front that leaves the line at the shot and reaches
// the eye distance / SOUND_MS later; the powder a round burns is the documented 60 grains (kit weapons: 3.888 g). Both are shown as what they are; no smoke or flash is added.
export const SOUND_DEFAULT_C = 20, CHARGE_G = 3.8879346, CUE_WINDOW_S = 10;       // the audio planner's own default temperature (atmosphere.mjs) when the weather record has none
export const soundMs = tC => speedOfSound(Number.isFinite(tC) ? tC : SOUND_DEFAULT_C);
export function cueFacts(info, tSec, distM, c = soundMs()) {
  if (!info) return null; const rounds = info.rounds | 0, powderG = rounds * CHARGE_G, last = Number.isFinite(info.last) ? info.last : null;
  const since = last == null ? null : tSec - last, front = since == null || since < 0 ? null : c * since, arrivesIn = since == null || front >= distM ? null : (distM - front) / c;     // the front of the latest report: how far it has gone, and when it reaches the eye
  return { rounds, powderG, since, frontM: front, arrivesInS: arrivesIn, text: `${rounds} round${rounds === 1 ? '' : 's'} in ${CUE_WINDOW_S} s, ${powderG < 100 ? powderG.toFixed(0) : (powderG / 1000).toFixed(2) + ' kg'}${powderG < 100 ? ' g' : ''} of powder` };
}
export function glyphSVG(tier, size = 14) {
  const s = TIER_STYLE[tier] || TIER_STYLE['open gap'], c = size / 2, r = size * .36;
  const shape = { circle: `<circle cx="${c}" cy="${c}" r="${r}"`, diamond: `<path d="M${c} ${c - r}L${c + r} ${c}L${c} ${c + r}L${c - r} ${c}Z"`, triangle: `<path d="M${c} ${c - r}L${c + r * .95} ${c + r * .8}L${c - r * .95} ${c + r * .8}Z"`, square: `<rect x="${c - r * .8}" y="${c - r * .8}" width="${r * 1.6}" height="${r * 1.6}"` }[s.glyph];
  return `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" aria-hidden="true">${shape} fill="${s.color}" fill-opacity=".28" stroke="${s.color}" stroke-width="1.5"${s.dash.length ? ` stroke-dasharray="${s.dash.map(d => d * .5).join(' ')}"` : ''}/></svg>`;
}

// the paint of the path of triangles (one per man) that drawIndividuals has just built: the normal mark, or the film view's lighter one (F). Exported so that tests/cinema-mark-measure.mjs paints exactly this.
export function paintMark(c, F, halo) {
  const S = TIER_STYLE['plausible-procedural'];
  if (F) {                                // film view: the same mark, lighter (one path, three strokes: the fill, the underlay, the tier's own outline pattern)
    c.globalAlpha = F.alpha; c.fillStyle = S.color + (F.fill < 16 ? '0' : '') + F.fill.toString(16); c.fill();
    c.setLineDash([]); c.strokeStyle = `rgba(8,10,18,${F.haloA})`; c.lineWidth = F.haloW; c.stroke();
    c.strokeStyle = S.color; c.lineWidth = F.lineW; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]); c.lineWidth = 1.4; c.globalAlpha = 1; return;
  }
  c.fillStyle = S.color + '66'; c.fill(); halo(c, 2.4); c.strokeStyle = S.color; c.lineWidth = 1; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]); c.lineWidth = 1.4;
}

// the film view's gap banner is opaque enough that a line of the map behind it never runs through its words (software-GL review 2026-12-24: the fill was .78 under a global alpha of .82, 64 percent, and a route line struck through the sentence)
export const FILM_GAP_FILL = 'rgba(14,14,25,.9)';
export class Overlay {
  constructor({ canvas, stage, layer, cam, T, scope }) {
    this.cv = canvas; this.c = canvas.getContext('2d'); this.stage = stage; this.layer = layer; this.cam = cam; this.T = T; this.show = false; this.selected = -1; this.hover = -1; this.dpr = 1; this.w = 0; this.h = 0;
    this.tmp = { x: 0, z: 0, c: 1, s: 0, b: null }; this.sx = new Float32Array(8); this.proj = [0, 0, 0]; this.screen = new Float32Array(stage.n * 3); this.objectsOn = true; this.tMin = 0; this.sigma = 0; this.individualsDrawn = 0; this.fireCues = 0; this.gapTray = null;
    this.ids = layer.units; this.font = '12px system-ui, sans-serif'; this.placer = new LabelPlacer(1, 1); this.labelsPlaced = 0; this.labelsSkipped = 0; this.insetTop = 0; this.dockExtra = 0; this.cinema = false;
    scope.add(() => { this.cv.width = 0; this.c = null; });
  }
  resize(w, h, dpr) { this.dpr = dpr; this.w = w; this.h = h; this.cv.width = Math.round(w * dpr); this.cv.height = Math.round(h * dpr); }
  // world -> css pixels. returns false when behind the camera
  project(x, y, z, out) {
    const m = this.cam.vp, cx = m[0] * x + m[4] * y + m[8] * z + m[12], cy = m[1] * x + m[5] * y + m[9] * z + m[13], cw = m[3] * x + m[7] * y + m[11] * z + m[15];
    if (cw <= 0.05) return false; out[0] = (cx / cw * .5 + .5) * this.w; out[1] = (1 - (cy / cw * .5 + .5)) * this.h; out[2] = cw; return true;
  }
  corners(i, pad = 0) {
    const f = this.stage.footprint(i, this.tmp), b = f.b, T = this.T, p = this.proj, s = this.sx; let n = 0;
    const pts = [[b[0] - pad, b[2] - pad], [b[1] + pad, b[2] - pad], [b[1] + pad, b[3] + pad], [b[0] - pad, b[3] + pad]];
    for (const [lx, lz] of pts) { const wx = f.x + lx * f.c + lz * f.s, wz = f.z - lx * f.s + lz * f.c; if (!this.project(wx, T.h(wx, wz) + 1.2, wz, p)) return 0; s[n * 2] = p[0]; s[n * 2 + 1] = p[1]; n++; }
    return n;
  }
  draw(tMin, opts) {
    const c = this.c; if (!c) return; const { w, h, dpr } = this; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); this.tMin = tMin; this.placer.reset(w, h); if (this._deferred) this._deferred.length = 0; if (this.cinema && this.claims) for (const b of this.claims) this.placer.boxes.push(b);       // the film's own words (caption, legend, notice) are claimed first: a label never prints over them
    const st = this.stage, p = this.proj, units = this.ids; let labels = 0; this.individualsDrawn = 0; this.individualsFull = 0; this.cueFacts = 0; this.reportFronts = 0; this.cueQueue = []; this.cueClusters = 0; this.gapTray = null; this.gapTrayCompact = false; this.labelsPlaced = 0; this.labelsSkipped = 0;
    if (this.show) {
      c.lineWidth = 1.4; c.font = this.font;
      for (let i = 0, nU = units.length; i < nU; i++) {                      // the layer's units (a drawn gun's detachment is appended after them and has no card)
        if (!st.present[i]) continue;
        if (!this.project(st.cx[i], this.T.h(st.cx[i], st.cz[i]) + 1.5, st.cz[i], p)) continue;
        if (p[0] < -60 || p[0] > w + 60 || p[1] < -60 || p[1] > h + 60) continue;
        const tier = units[i].tier, S = TIER_STYLE[tier], big = p[2] < 2200; let drawn = false;
        if (big && this.corners(i, 1.5) === 4) {
          const s = this.sx, area = Math.abs((s[0] * s[3] - s[1] * s[2]) + (s[2] * s[5] - s[3] * s[4]) + (s[4] * s[7] - s[5] * s[6]) + (s[6] * s[1] - s[7] * s[0])) / 2;
          if (area > 140) { c.beginPath(); c.moveTo(s[0], s[1]); c.lineTo(s[2], s[3]); c.lineTo(s[4], s[5]); c.lineTo(s[6], s[7]); c.closePath(); const FP = this.cinema && this.filmMark !== false ? filmPlateAt(p[2]) : null; const fa = 0x33 * plateFillScale(Math.min(1, area / (w * h))) * (FP ? FP.fill : 1), ff = FP ? filmPlateFill(p[2], S.color, fa / 255, units[i].side, plateFillScale(Math.min(1, area / (w * h)))) : null; c.fillStyle = ff ? ff.color + Math.round(255 * ff.alpha).toString(16).padStart(2, '0') : S.color + Math.round(fa).toString(16).padStart(2, '0'); c.fill(); this.halo(c, FP ? FP.haloW : 3.6); c.strokeStyle = S.color; c.setLineDash(S.dash); if (FP) c.lineWidth = FP.lineW; c.stroke(); c.lineWidth = 1.4; c.setLineDash([]); drawn = true; }
        }
        if (!drawn) { const r = 5; GLYPH[S.glyph](c, p[0], p[1], r); c.fillStyle = S.color + '55'; c.fill(); this.halo(c, 3.2); c.strokeStyle = S.color; c.setLineDash(S.dash.length ? [3, 2] : []); c.stroke(); c.setLineDash([]); }
        if (st.act && st.act[i] === 'fire') this.drawFireCue(c, i, p, units[i], tMin);                                                       // round 8: the cue of a regiment that is firing, in the tier of its window
        if (big && p[2] < (this.cinema && this.filmMark !== false ? FILM_INDIVIDUAL_MARK_DIST : INDIVIDUAL_MARK_DIST) && st.individualPlace) this.drawIndividuals(c, i, p[2]);                 // the plausible-procedural mark on every individual soldier (EG-0001)
        if (p[2] < 420 && labels < 14) { if (this.label(c, units[i].short, p[0] + 8, p[1] - 6, '#ecebe6', 12, .9)) labels++; }
      }
    }
    if (this.show && this.cueQueue.length) this.flushCues(c, tMin);          // round 10 (DEC-CIN10-5): the words of the cues, planned, nearest first
    if (opts.objects) this.drawObjects(c, opts);
    this._trayGaps = null; this.trayRect = null; if (this.show && opts.gaps && (opts.gaps.units > 0 || opts.gaps.works > 0)) { this.drawGapTray(c, opts.gaps); this._trayGaps = opts.gaps; }
    if (this.hover >= 0 && this.hover !== this.selected && st.present[this.hover]) this.ring(c, this.hover, '#ffffff', 1.4, false);
    if (this.selected >= 0 && st.present[this.selected]) this.ring(c, this.selected, '#e8d5a3', 2.2, true);
  }
  // one text label: cut to LABEL_MAX_W, claimed against the labels already placed this frame (priority = call order), drawn with a dark outline so it reads over grass, fields and the night picture.
  // (x, y) is the text baseline start, as for fillText. Returns whether it was drawn. The tier mark it belongs to is drawn by the caller and is never affected.
  // opt: { maxLines } wraps a name on up to that many lines and never cuts a number (label-placer.mjs fitLabel); { back: true } puts the dark backing of the structure labels behind the words.
  // While `deferLabels` is on (the theatre sets it when the structure marks follow), the words are claimed here, in priority order, but painted by flushLabels() AFTER the structure marks: an outline of a
  // wall, a lane or a building is never painted over a label (software-GL review 2026-12-24, D5: dashed outlines ran through "Low stone wall at the foot of Cemetery...").
  label(c, text, x, y, color, px, alpha, maxW = LABEL_MAX_W, opt = null) {
    c.font = px + 'px system-ui, sans-serif'; const mw = t => c.measureText(t).width, multi = opt && opt.maxLines > 1;
    const lines = multi ? fitLabel(text, maxW, mw, opt.maxLines).lines : [ellipsize(text, maxW, mw)], lh = px + 3, bw = lines.reduce((m, l) => Math.max(m, mw(l)), 0) + 4, bh = px + 4 + (lines.length - 1) * lh;
    let ok = false, lead = null;
    if (lines.length && lines[0]) {
      const spots = (opt && opt.spots) || SPOT0;      // the place it asks for, then the others it may take (a wrapped name is taller than a line and may not fit where one line did)
      for (const [fx, fy] of spots) { const xs = x + fx * bw, ys = y + fy * bh; if (this.placer.free(xs - 2, ys - px, bw, bh)) { ok = this.placer.claim(xs - 2, ys - px, bw, bh); if (ok && (fx || fy) && opt.lead) lead = [x + opt.lead[0], y + opt.lead[1], xs - 4, ys - px + (fy < 0 ? bh : 0)]; x = xs; y = ys; break; } }
      if (!ok && spots === SPOT0) ok = this.placer.claim(x - 2, y - px, bw, bh);      // the one place: a refusal is counted by the placer, as before
    }
    if (!ok) { this.labelsSkipped++; c.font = this.font; return false; }
    this.labelsPlaced++; const q = { lines, x, y, color, px, alpha, lh, bw, bh, back: !!(opt && opt.back), lead };
    if (this.deferLabels) { (this._deferred || (this._deferred = [])).push(q); c.font = this.font; return true; }
    this.paintLabel(c, q); return true;
  }
  paintLabel(c, q) {
    c.font = q.px + 'px system-ui, sans-serif'; c.globalAlpha = q.alpha; if (q.lead) { c.beginPath(); c.moveTo(q.lead[0], q.lead[1]); c.lineTo(q.lead[2], q.lead[3]); c.strokeStyle = q.color; c.lineWidth = 1; c.globalAlpha = q.alpha * 0.8; c.stroke(); c.globalAlpha = q.alpha; }      // a label moved off its place keeps a thin line to the mark it names
    if (q.back) { c.fillStyle = LABEL_BACK; c.fillRect(q.x - 4, q.y - q.px - 1, q.bw + 4, q.bh + 1); }
    c.lineJoin = 'round'; c.lineWidth = 3.2; c.strokeStyle = 'rgba(8,10,18,.72)'; c.fillStyle = q.color;
    for (let k = 0; k < q.lines.length; k++) { c.strokeText(q.lines[k], q.x, q.y + k * q.lh); c.fillText(q.lines[k], q.x, q.y + k * q.lh); }
    c.globalAlpha = 1; c.lineWidth = 1.4; c.font = this.font;
  }
  /** paints the labels that label() held back (the structure marks have been painted by now); the claims were made in call order, so the words keep their priority */
  flushLabels() {
    const c = this.c, q = this._deferred; if (!c || !q || !q.length) return 0; const n = q.length; c.save(); for (const l of q) this.paintLabel(c, l); c.restore(); q.length = 0; return n;
  }
  // a dark underlay beneath a mark, so that a mark in any tier colour stays legible over grass, fields and the night picture (the mark's glyph and outline pattern still carry the tier)
  halo(c, w) { c.setLineDash([]); c.strokeStyle = 'rgba(8,10,18,.6)'; c.lineWidth = w; c.stroke(); c.lineWidth = 1.4; }
  // one triangle (the glyph of plausible-procedural) per man of unit i, in one path; the placement is the renderer's own (stage.individualPlace)
  drawIndividuals(c, i, dist = 0) {
    const st = this.stage, w = st.w && st.w.units && st.w.units[i]; if (!w) return; const q = this.ip || (this.ip = [0, 0, 0]), p = this.proj, W = this.w, H = this.h; let n = 0;
    const F = this.cinema && this.filmMark !== false ? (this.filmMarkStyle || filmMarkAt(dist)) : null, r = F ? F.r : 3, dbg = this.markDebug;
    // round 9 (DEC-CIN9-4): where the crowns are thinned so that the men under them show (the reveal disc of the vegetation layer), the men carry the mark at full strength: the film view's light mark is for the crowd, and the men the viewer is looking for stand in the disc
    const D = F && this.revealDisc && this.revealDisc.w > REVEAL_MARK_W ? this.revealDisc : null, r2 = D ? D.r * D.r : 0, inP = [];
    c.beginPath();
    for (let a = 0; a < w.count; a++) {
      st.individualPlace(w.first + a, q); if (!this.project(q[0], this.T.h(q[0], q[1]) + (F && F.lift ? F.lift : 2.1), q[1], p)) continue; if (p[0] < -8 || p[0] > W + 8 || p[1] < -8 || p[1] > H + 8) continue;
      const x = p[0], y = p[1]; n++; if (dbg) dbg.push(x, y);
      if (D && (q[0] - D.x) * (q[0] - D.x) + (q[1] - D.z) * (q[1] - D.z) <= r2) { inP.push(x, y); continue; }
      c.moveTo(x, y - r); c.lineTo(x + r * .95, y + r * .8); c.lineTo(x - r * .95, y + r * .8); c.closePath();
    }
    this.individualsDrawn += n; if (!n) return;
    if (n > inP.length / 2) paintMark(c, F, (cc, wd) => this.halo(cc, wd));
    if (inP.length) { c.beginPath(); for (let k = 0; k < inP.length; k += 2) { const x = inP[k], y = inP[k + 1], rr = 3; c.moveTo(x, y - rr); c.lineTo(x + rr * .95, y + rr * .8); c.lineTo(x - rr * .95, y + rr * .8); c.closePath(); } this.individualsFull += inP.length / 2; paintMark(c, null, (cc, wd) => this.halo(cc, wd)); }
  }
  // the fire cue (round 8): rays round a ring in the outline pattern and colour of the tier of the unit's fire window, with the words; only for a unit whose activity is `fire` inside a window of the record (outside one there is no tier to show)
  drawFireCue(c, i, p, u, tMin) {
    const L = this.layer, ws = L && L.infantryFireWindows ? L.infantryFireWindows((this.stage && this.stage.choices) || {}) : null, w = infantryWindowAt(ws, u.id, tMin); if (!w) return;
    const S = TIER_STYLE[w.tier] || TIER_STYLE['open gap'], x = p[0], y = p[1], r0 = 8, r1 = 15; this.fireCues++;
    c.save(); c.lineCap = 'round';
    c.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + 0.39; c.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); c.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); }
    c.setLineDash([]); c.strokeStyle = 'rgba(8,10,18,.7)'; c.lineWidth = 4.4; c.stroke(); c.strokeStyle = S.color; c.lineWidth = 2; c.stroke();
    c.beginPath(); c.arc(x, y, r0 - 1, 0, 6.2832); c.setLineDash([]); c.strokeStyle = 'rgba(8,10,18,.7)'; c.lineWidth = 3.6; c.stroke(); c.setLineDash(S.dash); c.strokeStyle = S.color; c.lineWidth = 1.4; c.stroke(); c.setLineDash([]);
    c.restore(); c.lineWidth = 1.4;
    // round 9: the same fire events, in the scene: the rounds the plan has made in the last 10 s and the powder they burned (documented 60 grains each), and the front of the latest report as a ring on the ground, going out at the speed of sound
    const info = this.shotInfo ? this.shotInfo(i, tMin * 60) : null, f = cueFacts(info, tMin * 60, p[2], soundMs(this.tempC)); if (f) this.cueFacts++;
    if (f && f.frontM != null && f.frontM > 2 && f.frontM < Math.max(60, p[2] + 40)) this.drawReportFront(c, i, f.frontM, S);
    this.cueQueue.push({ i, x, y, dist: p[2], tier: w.tier, f });      // the words wait for the plan (flushCues): with a hundred regiments firing in view the lines of text collided and some were skipped; the rays and the ring above are drawn for every one
  }
  // round 10 (DEC-CIN10-5): the words of the fire cues, from the plan (cue-plan.mjs): the nearest few in three lines, the next ones in one, the rest as counts by place on the screen with the tiers of their windows; the words fade with distance.
  // Every regiment is in exactly one of the three; the label placer still keeps the words off each other and off the film's own words, and says (labelsSkipped) when it cannot.
  flushCues(c, tMin) {
    const plan = planCues(this.cueQueue), byI = new Map(this.cueQueue.map(q => [q.i, q])), lab = t => ((TIER_STYLE[t] || TIER_STYLE['open gap']).label || t).toLowerCase();
    for (const e of plan.full) { const q = byI.get(e.i), S = TIER_STYLE[q.tier] || TIER_STYLE['open gap'], f = q.f; let dy = 16; this.label(c, 'firing · ' + q.tier, q.x + 18, q.y + dy, S.color, 11.5, e.alpha); dy += 17; if (f) { this.label(c, f.text, q.x + 18, q.y + dy, S.color, 10.5, 0.9 * e.alpha); dy += 19; } if (f && f.arrivesInS != null && f.arrivesInS >= 0.05) this.label(c, 'the report reaches the eye in ' + f.arrivesInS.toFixed(1) + ' s', q.x + 18, q.y + dy, S.color, 10.5, 0.85 * e.alpha); }
    for (const e of plan.short) { const q = byI.get(e.i), S = TIER_STYLE[q.tier] || TIER_STYLE['open gap']; this.label(c, 'firing · ' + q.tier, q.x + 18, q.y + 16, S.color, 11, e.alpha); }
    if (plan.total >= CUE_PLAN.summaryFrom) { const parts = Object.keys(plan.tiers).sort().map(t => `${plan.tiers[t]} ${lab(t)}`); this.label(c, `${plan.total} regiments firing in view · ${parts.join(', ')}`, Math.max(16, this.w / 2 - 230), (this.insetTop || 0) + 26, '#ecebe6', 12, 0.95, 560); }       // the totals first: whatever else is skipped, how many fire and in which tier is said
    for (const g of plan.clusters) { const first = g.members[0], S = TIER_STYLE[g.n === 1 ? first.tier : Object.keys(g.tiers)[0]] || TIER_STYLE['open gap']; for (const [ox, oy] of CLUSTER_SPOTS) if (this.label(c, clusterText(g, lab), g.x + ox, g.y + oy, S.color, 11, g.alpha, CLUSTER_MAX_W)) { this.cueClusters++; break; } }
    this.cuePlan = { full: plan.full.length, short: plan.short.length, clusters: plan.clusters.length, total: plan.total, tiers: plan.tiers };
  }
  // the ring of a report on the ground round the unit, radius r metres, 32 points projected (a polyline: the ground is not flat on the screen)
  drawReportFront(c, i, r, S) {
    const st = this.stage, cx = st.cx[i], cz = st.cz[i], pp = this.tmpP || (this.tmpP = [0, 0, 0]); let first = true, n = 0; c.save(); c.beginPath();
    for (let k = 0; k <= 32; k++) { const a = k * Math.PI / 16, X = cx + Math.cos(a) * r, Z = cz + Math.sin(a) * r; if (!this.project(X, this.T.h(X, Z) + 0.3, Z, pp)) { first = true; continue; } if (first) { c.moveTo(pp[0], pp[1]); first = false; } else c.lineTo(pp[0], pp[1]); n++; }
    c.setLineDash([2, 5]); c.strokeStyle = 'rgba(8,10,18,.6)'; c.lineWidth = 3; c.stroke(); c.strokeStyle = S.color; c.lineWidth = 1.2; c.globalAlpha = 0.8; c.stroke(); c.restore(); c.lineWidth = 1.4; this.reportFronts++; return n;
  }
  // The structure marks (outlines, hospital badges, labels) are drawn on this canvas after draw(), so they would run through the gap tray's words (software-GL review 2026-12-24: dashed outlines and "H" badges across the sentence in the normal view).
  // The tray is therefore painted once in draw() (it claims its box, so every label keeps off it) and once more, last, by the caller after the structure marks. The claim is not made twice.
  repaintGapTray() {
    const c = this.c, g = this._trayGaps; if (!c || !g || !this.show) return false;
    const keep = this.placer && this.placer.boxes ? this.placer.boxes.length : 0; c.save(); this.drawGapTray(c, g); c.restore(); if (this.placer && this.placer.boxes) this.placer.boxes.length = keep; return true;
  }
  // what has no place cannot be drawn on the map without inventing one: the open gap is shown as a tray (square glyph, gap outline pattern) with the counts, and the Units list names each one
  drawGapTray(c, g) {
    const S = TIER_STYLE['open gap'], parts = [], x = 16, W = this.w, H = this.h; if (g.units > 0) parts.push(`${g.units} ${g.units === 1 ? 'unit' : 'units'}`); if (g.works > 0) parts.push(`${g.works} ${g.works === 1 ? 'work' : 'works'}`);
    const t1 = parts.length === 1 && (g.units + g.works) === 1 ? `Open gap: ${parts[0]} on the record has no place, so it is not drawn.` : `Open gap: ${parts.join(' and ')} on the record have no place, so they are not drawn.`, t2 = this.dockExtra > 0 ? 'Each is a mark in the strip above the time controls, “Position not documented” (not the field), and is listed in Views, Units, with its register entry.' : 'Views, Units lists each one as “position not documented”, with its register entry.';
    c.font = '12px system-ui, sans-serif'; const tw = Math.max(c.measureText(t1).width, c.measureText(t2).width), bw = Math.min(W - 2 * x, tw + 40), by = this.cinema ? Math.max(this.insetTop + 14, this.cineBelow || 0) : Math.max(8, H - 190 - this.dockExtra), bx = Math.max(x, W - bw - x);       // at the right, clear of the evidence legend at the bottom; the text wraps to the width in a narrow window (never cut off)
    const wrap2 = (t, mw) => { const out = []; let cur = ''; for (const w of t.split(' ')) { const tr = cur ? cur + ' ' + w : w; if (cur && c.measureText(tr).width > mw) { out.push(cur); cur = w; } else cur = tr; } if (cur) out.push(cur); return out; }, wrap = t => wrap2(t, bw - 40);
    if (this.cinema) {                  // film view: the same statement in one quiet line (the first sentence in full, then where each one is listed); the mark, its outline pattern and the counts are the same
      const t3 = t1 + ' ' + (this.dockExtra > 0 ? 'Marked in the strip above the time controls and listed in Views, Units.' : 'Listed in Views, Units.'); c.font = '11.5px system-ui, sans-serif'; const w3 = Math.min(W - 2 * x, c.measureText(t3).width + 44), L = wrap2(t3, w3 - 44), h3 = 10 + 15 * L.length, bx3 = Math.max(x, W - w3 - x), by3 = by;
      c.globalAlpha = 1; c.fillStyle = FILM_GAP_FILL; c.fillRect(bx3, by3, w3, h3); c.globalAlpha = .82; c.strokeStyle = S.color; c.lineWidth = 1; c.setLineDash(S.dash); c.strokeRect(bx3, by3, w3, h3); c.setLineDash([]); c.globalAlpha = 1;
      GLYPH.square(c, bx3 + 15, by3 + h3 / 2, 6); c.fillStyle = S.color + '55'; c.fill(); c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]);
      c.fillStyle = '#ecebe6'; L.forEach((l, q) => c.fillText(l, bx3 + 30, by3 + 15 + 15 * q)); c.lineWidth = 1.4; this.gapTray = { units: g.units, works: g.works }; this.trayRect = [bx3, by3, w3, h3]; this.gapTrayCompact = true; if (this.placer) this.placer.boxes.push([bx3, by3, w3, h3]); return;
    }
    const L1 = wrap(t1), L2 = wrap(t2), nl = L1.length + L2.length, bh = Math.max(44, 12 + 16 * nl); let by2 = this.cinema ? by : Math.max(8, Math.min(by, H - 190 - this.dockExtra - (bh - 44)));
    const av = this.avoid; if (!this.cinema && av && bx < av.right + 8 && by2 + bh > av.top - 8) by2 = Math.max(8, av.top - 8 - bh);        // a window too narrow to keep the tray right of the evidence legend (a tablet): the tray stands on top of the legend, never over its text
    c.fillStyle = 'rgba(14,14,25,.82)'; c.fillRect(bx, by2, bw, bh); c.strokeStyle = S.color; c.lineWidth = 1.2; c.setLineDash(S.dash); c.strokeRect(bx, by2, bw, bh); c.setLineDash([]);
    GLYPH.square(c, bx + 16, by2 + bh / 2, 7); c.fillStyle = S.color + '55'; c.fill(); c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#ecebe6'; L1.forEach((l, q) => c.fillText(l, bx + 32, by2 + 18 + 16 * q)); c.fillStyle = '#c9c7bd'; L2.forEach((l, q) => c.fillText(l, bx + 32, by2 + 18 + 16 * (L1.length + q))); c.lineWidth = 1.4; this.gapTray = { units: g.units, works: g.works }; this.trayRect = [bx, by2, bw, bh];       // the box, for the epilogue note to stand clear of it
  }
  ring(c, i, color, lw, label) {
    const p = this.proj, st = this.stage;
    if (this.corners(i, 2) === 4) { const s = this.sx; c.beginPath(); c.moveTo(s[0], s[1]); c.lineTo(s[2], s[3]); c.lineTo(s[4], s[5]); c.lineTo(s[6], s[7]); c.closePath(); c.fillStyle = color + '22'; c.fill(); c.lineWidth = lw; c.strokeStyle = color; c.stroke(); c.lineWidth = 1.4; }
    if (!this.project(st.cx[i], this.T.h(st.cx[i], st.cz[i]) + 1.5, st.cz[i], p)) return;
    if (label) {
      // position uncertainty: a ring on the ground of radius sigma_m
      const r = st.sig[i]; if (r > 0) { c.beginPath(); let ok = true; const q = [0, 0, 0]; for (let k = 0; k <= 40; k++) { const a = k / 40 * 6.2832, wx = st.cx[i] + Math.cos(a) * r, wz = st.cz[i] + Math.sin(a) * r; if (!this.project(wx, this.T.h(wx, wz) + 1, wz, q)) { ok = false; break; } k ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); } if (ok) { c.setLineDash([2, 5]); c.strokeStyle = '#e8d5a3'; c.lineWidth = 1.2; c.stroke(); c.setLineDash([]); c.lineWidth = 1.4; } }
      const t = this.ids[i].short; c.font = '600 12.5px system-ui, sans-serif'; const tw = c.measureText(t).width;
      c.fillStyle = 'rgba(14,14,25,.82)'; c.fillRect(p[0] + 10, p[1] - 24, tw + 14, 20); c.fillStyle = '#e8d5a3'; c.fillText(t, p[0] + 17, p[1] - 10); c.font = this.font;
    }
  }
  drawObjects(c, opts) {
    const { objects, progress, geo } = opts, p = [0, 0, 0], T = this.T; this.objPts = this.objPts || new Map();
    for (const o of objects) {
      const prog = progress(o, this.tMin); if (prog <= 0) continue; const S = TIER_STYLE[o.tier] || TIER_STYLE['plausible-procedural'];
      if (!o.line) {                      // known only to a named place (no mapped line): a ring of the place's sigma, labelled with the place
        let g = this.objPts.get(o.id); if (!g) { g = geo.xz(o.at.lng, o.at.lat); this.objPts.set(o.id, g); }
        const r = o.at.sigma_m; c.beginPath(); let ok = true, f0 = null;
        for (let k = 0; k <= 36; k++) { const a = k / 36 * 6.2832, wx = g[0] + Math.cos(a) * r, wz = g[1] + Math.sin(a) * r; if (!this.project(wx, T.h(wx, wz) + 1.5, wz, p)) { ok = false; break; } if (!f0) f0 = [p[0], p[1], p[2]]; k ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); }
        if (ok) { c.lineWidth = 1.6; c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]); c.lineWidth = 1.4; if (f0 && f0[2] < 1800) this.label(c, `${o.name} · at ${o.at.place} (no mapped line)${o.pre_existing ? '' : ` · ${Math.round(prog * 100)}% built`}`, f0[0] + 6, f0[1] - 6, S.color, 11.5, 1, LABEL_MAX_W, WORKS_LABEL); }
        continue;
      }
      let pts = this.objPts.get(o.id); if (!pts) { pts = o.line.map(q => geo.xz(q.lng, q.lat)); this.objPts.set(o.id, pts); }
      let len = 0; for (let k = 1; k < pts.length; k++) len += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]);
      let left = len * prog, started = false, first = null; c.beginPath();
      for (let k = 0; k < pts.length && left >= 0; k++) {
        let x = pts[k][0], z = pts[k][1];
        if (k > 0) { const seg = Math.hypot(x - pts[k - 1][0], z - pts[k - 1][1]); if (left < seg) { const f = left / seg; x = pts[k - 1][0] + (x - pts[k - 1][0]) * f; z = pts[k - 1][1] + (z - pts[k - 1][1]) * f; } left -= seg; }
        if (!this.project(x, T.h(x, z) + 1.5, z, p)) continue; started ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); if (!started) first = [p[0], p[1], p[2]]; started = true;
      }
      this.halo(c, (o.pre_existing ? 2 : 3) + 2); c.lineWidth = o.pre_existing ? 2 : 3; c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]); c.lineWidth = 1.4;
      if (first) { GLYPH[S.glyph](c, first[0], first[1], 5); c.fillStyle = S.color + '55'; c.fill(); c.strokeStyle = S.color; c.setLineDash(S.dash.length ? [3, 2] : []); c.stroke(); c.setLineDash([]); }       // the glyph of the tier at the start of the line
      if (first && first[2] < 900) this.label(c, o.name + (o.pre_existing ? '' : ` (${Math.round(prog * 100)}% built)`), first[0] + 6, first[1] - 6, S.color, 11.5, 1, LABEL_MAX_W, WORKS_LABEL);
    }
  }
  // click -> unit index (or -1): footprint containing the point, else the nearest mark within 22 px
  pick(px, py) {
    const st = this.stage, p = this.proj, s = this.sx; let best = -1, bd = 1e9;
    for (let i = 0, nU = this.ids.length; i < nU; i++) {
      if (!st.present[i]) continue; if (!this.project(st.cx[i], this.T.h(st.cx[i], st.cz[i]) + 1.5, st.cz[i], p)) continue;
      const d = Math.hypot(p[0] - px, p[1] - py);
      if (p[2] < 2200 && this.corners(i, 2) === 4) { let inside = false; for (let a = 0, b = 3; a < 4; b = a++) { const xi = s[a * 2], yi = s[a * 2 + 1], xj = s[b * 2], yj = s[b * 2 + 1]; if ((yi > py) !== (yj > py) && px < (xj - xi) * (py - yi) / (yj - yi) + xi) inside = !inside; } if (inside && d - 1000 < bd) { bd = d - 1000; best = i; continue; } }
      if (d < 22 && d < bd) { bd = d; best = i; }
    }
    return best;
  }
}

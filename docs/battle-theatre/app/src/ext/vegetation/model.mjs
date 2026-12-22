// The vegetation of July 1863 as data and as a pure function of time (requirement R20, gate Q21). No DOM, no GPU, no wall clock, no unseeded random numbers: every value below is a function
// of the data file (data/vegetation.json), the minute of the theatre clock and the viewer's choices. Tested in node (tests/vegetation.test.mjs).
//
//   stateAt(model, unit, tMin, choices)    the state of one unit (a field cell, a woodlot, an orchard, a tree cluster ...) at a minute: crop and stage, colour and height as
//                                          RANGES with the unit's own seeded position inside them, cut share, trampled share, flattened share, leaf cover, tree damage, fruit,
//                                          and the tier of every part with the claims that bear on it
//   checkVegetation(model, opts)           the check of gate Q21: every unit at every sampled date lies inside the documented-or-ranged schedule, damage never comes before
//                                          its event, the state is the same in any order of asking, every claim a state names exists and carries its quote and its place
//   placeTrees(unit, project, opts)        the seeded scatter of the trees of one unit (rows for orchards)
//
// Tiers (data-contract): documented, inferred, plausible-procedural, open gap. A state carries the WEAKEST tier of what it is made of.

export const SCHEMA = 'bt-vegetation/1';
export const TIERS = ['documented', 'inferred', 'plausible-procedural', 'open gap'];
/** the plan's rule: a source is quoted by a short phrase, under 15 words (E.6, p. 134); gate T-Q02-1 and T-Q21-1 read at most 14 */
export const QUOTE_MAX_WORDS = 14;
const RANK = Object.fromEntries(TIERS.map((t, i) => [t, i]));
/** Words by which a passage speaks of damage; a documented event must cite at least one documented passage that uses them (a lexical guard: whether the passage supports the claim is a reading, set down in the event's basis). */
export const DAMAGE_RE = /trampl|trodden|trod\b|scarred|stripped|splinter|damag|destroy|batter|bullet|shell|shot\b|lopped|cut off|ruin|burn/i;
export const weakest = (...ts) => ts.filter(Boolean).reduce((a, b) => (RANK[b] > RANK[a] ? b : a), 'documented');

// ---------------------------------------------------------------------------------------------------------------------------------- time
const MONTH0 = { 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 };
/** '1863-07-02' or '1863-07-02T16:30' -> minutes since 1863-06-01 00:00 (the clock of the theatre) */
export function isoMin(s) {
  const [d, t = ''] = String(s).split('T'), [y, m, dd] = d.split('-').map(Number);
  if (y !== 1863 || !(m in MONTH0) || !(dd >= 1 && dd <= 31)) throw new RangeError('not a date of this model: ' + s);
  const [hh = 0, mm = 0] = t ? t.split(':').map(Number) : [];
  return ((MONTH0[m] + dd - 1) * 24 + hh) * 60 + mm;
}
export const DAY = 1440;
export const WINDOW_FROM = isoMin('1863-06-26'), WINDOW_TO = isoMin('1863-07-15');
export const SEASON_SPLIT = isoMin('1863-08-15');       // before: the window (late June to mid July); after: the epilogue (19 November)
export const EPILOGUE_T = isoMin('1863-11-19');
export const minToIso = m => { const d = Math.floor(m / DAY), r = m - d * DAY; let mo = 6; for (const k of [11, 10, 9, 8, 7, 6]) if (d >= MONTH0[k]) { mo = k; break; } const dd = d - MONTH0[mo] + 1, hh = Math.floor(r / 60), mm = Math.round(r % 60); return `1863-${String(mo).padStart(2, '0')}-${String(dd).padStart(2, '0')}T${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`; };

// ---------------------------------------------------------------------------------------------------------------------------------- numbers
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, f) => a + (b - a) * f;
export const smooth = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
export const lerpArr = (a, b, f) => a.map((v, i) => lerp(v, b[i], f));
/** a 32-bit integer hash (Murmur3 finaliser) of up to three integers */
export function hash32(a, b = 0, c = 0) {
  let h = (a | 0) ^ Math.imul(b | 0, 0x9e3779b1) ^ Math.imul(c | 0, 0x85ebca6b);
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return h >>> 0;
}
export const strHash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
/** a number in [0,1) that depends only on the unit's seed and a tag */
export const u01 = (seed, tag, k = 0) => hash32(seed, strHash(tag), k) / 4294967296;
export function mulberry32(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---------------------------------------------------------------------------------------------------------------------------------- the model
export class VegModel {
  constructor(data) {
    const bad = validateData(data); if (bad.length) throw new Error('the vegetation data is not fit to use: ' + bad[0] + (bad.length > 1 ? ` (and ${bad.length - 1} more)` : ''));
    this.data = data; this.cal = data.calendar; this.units = data.units; this.byId = new Map(data.units.map((u, i) => (u.i = i, [u.id, u])));
    this.claims = new Map(data.claims.map(c => [c.id, c])); this.events = new Map(data.events.map(e => [e.id, e])); this.farms = new Map(data.farms.map(f => [f.id, f]));
    this.scenarios = data.scenarios; this.species = data.species; this.speciesList = Object.keys(data.species); this.gaps = data.gaps;
    for (const k of Object.keys(this.cal.crops)) { this.cal.crops[k].keys.sort((a, b) => a.t - b.t); }
    this.lrtUnits = new Set(data.scenarios['CF-VEG-LRT'].lrt_units); this.houckUnits = new Set((data.scenarios['CF-VEG-HOUCK'] || {}).units || []);
  }
  unit(u) { return typeof u === 'string' ? this.byId.get(u) : u; }
  stateAt(u, tMin, choices) { return stateAt(this, u, tMin, choices); }
}

export function validateData(d) {
  const bad = [];
  if (!d || d.schema !== SCHEMA) return ['schema is not ' + SCHEMA];
  for (const k of ['calendar', 'species', 'woods_classes', 'orchard_classes', 'scenarios', 'farms', 'events', 'gaps', 'claims', 'units']) if (!(k in d)) bad.push('missing ' + k);
  if (bad.length) return bad;
  const ids = new Set();
  for (const u of d.units) { if (ids.has(u.id)) bad.push('repeated unit id ' + u.id); ids.add(u.id); if (!Array.isArray(u.rings) || !u.rings[0] || u.rings[0].length < 6) bad.push('unit ' + u.id + ' has no outline'); if (!TIERS.includes(u.geom_tier)) bad.push('unit ' + u.id + ' has no geometry tier'); }
  return bad;
}

// ---------------------------------------------------------------------------------------------------------------------------------- scenarios
/** the option key in force for a scenario id: the viewer's choice (a map of id -> option, read from `choices` as the shell's live choices object or a plain object) or the default */
export function scenarioOption(model, choices, id) {
  const s = model.scenarios[id]; if (!s) throw new Error('no scenario ' + id);
  let c; try { c = choices && (typeof choices === 'function' ? choices() : choices)[id]; } catch { c = undefined; }
  return c && s.options[c] ? c : s.default;
}

/**
 * The understory of a wood under the reading in force: a wood that an account describes keeps what the account says; every other wood takes the reading of the conflict CF-VEG-UNDER
 * (as classed: its own class, open-grown: open, dense: thick). Returns { understory, tier, key, byScenario }.
 */
export function understoryOf(model, u, choices) {
  const W = u.woods; if (!W) return null;
  const sc = model.scenarios['CF-VEG-UNDER']; let key = null, opt = null;
  if (sc) { key = scenarioOption(model, choices, 'CF-VEG-UNDER'); opt = sc.options[key]; }
  if (W.understory_by_scenario && opt && opt.understory) return { understory: opt.understory, tier: opt.tier, key, byScenario: true };
  return { understory: W.understory, tier: W.understory_tier || 'plausible-procedural', key, byScenario: false };
}

// ---------------------------------------------------------------------------------------------------------------------------------- crops
function bracket(keys, te) {
  if (te <= keys[0].t) return [keys[0], keys[0], 0];
  const L = keys[keys.length - 1]; if (te >= L.t) return [L, L, 0];
  let i = 0; while (keys[i + 1].t <= te) i++;
  return [keys[i], keys[i + 1], (te - keys[i].t) / (keys[i + 1].t - keys[i].t)];
}
const midOf = (range, f) => lerp(range[0], range[1], f);
/**
 * The crop of a unit under the readings in force. A cell whose crop is a draw from the district's mix carries the crop it would have under the other reading of the McPherson acres
 * (`crop_alt`, conflict CF-VEG-MCPHERSON); every other unit has one crop.
 */
export function cropOf(model, u, choices) {
  if (!u.crop_alt) return u.crop;
  const sc = model.scenarios['CF-VEG-MCPHERSON']; if (!sc) return u.crop;
  return scenarioOption(model, choices, 'CF-VEG-MCPHERSON') !== sc.default ? u.crop_alt : u.crop;
}
/** the instant a unit's crop is cut: the harvest range of the calendar with the unit's own draw (or the end the viewer pinned) */
export function cutMinute(model, u, choices) {
  const c = model.cal.crops[cropOf(model, u, choices)]; if (!c || !c.harvest) return Infinity;
  const h = c.harvest, opt = model.scenarios['CF-VEG-HARVEST'].options[scenarioOption(model, choices, 'CF-VEG-HARVEST')];
  const draw = opt.u == null ? Math.pow(u.p.cut_u, h.bias) : opt.u;
  return Math.round(lerp(h.earliest_min, h.latest_min, draw));
}

/** ground cover state of a crop at a minute: before the cut, during it, after it */
export function cropState(model, u, tMin, choices) {
  const cal = model.cal, crop = cropOf(model, u, choices), c = cal.crops[crop]; if (!c) return null;
  const p = u.p;
  if (tMin >= SEASON_SPLIT) {                                   // the epilogue: 19 November
    const rows = cal.epilogue.stages[crop] || cal.epilogue.stages.pasture; let x = p.epi_u * rows.reduce((a, r) => a + r.w, 0), r = rows[rows.length - 1];
    for (const q of rows) { if ((x -= q.w) <= 0) { r = q; break; } }
    return { season: 'epilogue', stage: r.stage, color: lerpArr(r.color[0], r.color[1], p.color_u), colorRange: r.color, h: r.h.map(v => v * p.h_scale), cut: 1, tier: cal.epilogue.tier, why: cal.epilogue.why };
  }
  const te = tMin - p.ripe_off_d * DAY;
  const [a, b, f] = bracket(c.keys, te);
  const colorRange = [lerpArr(a.color[0], b.color[0], f), lerpArr(a.color[1], b.color[1], f)], hRange = lerpArr(a.h, b.h, f);
  const docNow = [a, b].find(k => k.doc_min && tMin >= k.doc_min[0] && tMin <= k.doc_min[1]);        // a keyframe a source speaks to holds its own tier inside the dates the source covers
  const stand = { stage: a.stage, color: lerpArr(colorRange[0], colorRange[1], p.color_u), colorRange, h: hRange.map(v => v * p.h_scale), hRange, tier: docNow ? docNow.tier : weakest(a.tier, b.tier), why: a.why };
  const cutT = cutMinute(model, u, choices);
  if (!(tMin > cutT) || !c.cut) return { season: 'window', ...stand, cut: 0, cutAt: cutT };
  const cut = c.cut, f2 = smooth((tMin - cutT) / DAY);
  const after = tMin - cutT >= cut.days * DAY ? cut.stubble : cut;
  const cc = lerpArr(after.color[0], after.color[1], p.color_u), hh = after.h.map(v => v * p.h_scale);
  const color = lerpArr(stand.color, cc, f2), h = lerpArr(stand.h.length === 2 ? stand.h : [stand.h[0], stand.h[1]], hh, f2);
  const stage = f2 < 1 ? 'being_cut' : (tMin - cutT >= cut.days * DAY ? cut.stubble.stage : cut.stage);
  return { season: 'window', stage, color, colorRange: [lerpArr(colorRange[0], after.color[0], f2), lerpArr(colorRange[1], after.color[1], f2)], h, hRange: lerpArr(hRange, after.h, f2).map(v => v * 1), cut: f2, cutAt: cutT, shockH: cut.shock_h || null,
    tier: weakest(stand.tier, c.harvest.tier), why: c.harvest.why };
}

// ---------------------------------------------------------------------------------------------------------------------------------- damage
const ramp = (t, a, b) => smooth((t - a) / Math.max(1, b - a));
function eventAmount(model, u, e, tMin) {
  const hit = (u.ev || []).find(x => x[0] === e.id); if (!hit) return 0;
  const ev = model.events.get(e.id), fin = lerp(ev.final[0], ev.final[1], u01(u.seed, ev.id));
  return hit[1] * fin * ramp(tMin, ev.from_min, ev.to_min);
}
export function damageAt(model, u, tMin) {
  let tr = 1, st = 1, bu = 1; const hits = [];
  for (const [id] of (u.ev || [])) {
    const ev = model.events.get(id); if (!ev) continue;
    const a = eventAmount(model, u, ev, tMin);
    if (a > 0) hits.push(id);
    if (ev.kind === 'trample') tr *= 1 - a; else if (ev.kind === 'strip') st *= 1 - a; else if (ev.kind === 'burn') bu *= 1 - a;
  }
  return { trample: 1 - tr, strip: 1 - st, burn: 1 - bu, events: hits };
}
export function lodgingAt(model, u, tMin, choices) {
  const L = model.cal.lodging, opt = model.scenarios['CF-VEG-RAIN'].options[scenarioOption(model, choices, 'CF-VEG-RAIN')];
  if (!L.crops.includes(cropOf(model, u, choices))) return 0;
  return opt.lodging * ramp(tMin, L.from_min, L.to_min) * (0.6 + 0.8 * u01(u.seed, 'lodge'));
}

// ---------------------------------------------------------------------------------------------------------------------------------- leaf, fruit
export function leafAt(model, u, tMin) {
  const L = model.cal.leaf, win = tMin < SEASON_SPLIT, r = (win ? L.window : L.epilogue).range;
  return { leaf: lerp(r[0], r[1], u01(u.seed, 'leaf')), range: r, tier: (win ? L.window : L.epilogue).tier };
}
export function fruitAt(model, u, tMin) {
  if (!u.orchard) return null; const out = {};
  for (const [sp, w] of Object.entries(u.orchard.species)) {
    const f = model.cal.orchard_fruit[sp]; if (!f || tMin >= SEASON_SPLIT) { out[sp] = { stage: tMin >= SEASON_SPLIT ? 'none_leaf_off' : 'no_account', share: w, tier: 'plausible-procedural' }; continue; }
    const ks = f.keys; let k = ks[0]; for (const q of ks) if (tMin >= q.t) k = q;
    out[sp] = { stage: k.stage, share: w, tier: k.tier };
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------------------------------------- the state of one unit
/**
 * The state of a unit at a minute. Pure: the same (model, unit, tMin, choices) always gives the same record.
 *   ground:  { crop, stage, color [r,g,b], colorRange, h [min,max] (m), cut, trample, lodging }   -- for cover that is a crop, meadow, pasture or bare/rocky ground
 *   trees:   { leaf, leafRange, strip, trees: perHa, understory }                                  -- for woodlots, thickets, tree clusters and orchards
 *   tiers:   the tier of each part; `tier` is the weakest of all of them
 *   claims:  ids of the claims that bear on the unit with their role (exact: the claim names this polygon; nearest: placed by a rule; area: evidence for the neighbourhood)
 */
export function stateAt(model, unit, tMin, choices) {
  const u = model.unit(unit); if (!u) throw new Error('no unit ' + unit);
  const season = tMin >= SEASON_SPLIT ? 'epilogue' : 'window';
  const dm = damageAt(model, u, tMin); if (season === 'epilogue') { dm.trample = 0; dm.burn = 0; }                 // the crop of 1863 is gone by November: a trampled field is stubble, plough or sprouts like the rest, and the grass has grown over a burnt patch (inferred)
  const out = { id: u.id, cls: u.cls, name: u.name, t: tMin, season, tiers: {}, claims: u.claims, events: dm.events };
  let lrtNote = null;
  const crop = cropOf(model, u, choices);
  if (crop && !model.cal.crops[crop]) out.problems = [`crop ${crop} is not in the calendar`];
  else if (crop) {
    const cs = cropState(model, u, tMin, choices);
    const lodge = season === 'window' && cs.cut < 0.5 ? lodgingAt(model, u, tMin, choices) : 0;     // only a standing crop can be laid flat by the rain
    const wear = u.yard ? lerp(u.yard.wear[0], u.yard.wear[1], u01(u.seed, 'wear')) : 0;            // a farmyard is worn by the farm's own use before any army reaches it (an unsourced range: G25)
    const flat = clamp(1 - (1 - dm.trample) * (1 - wear), 0, 1);
    out.ground = { crop, label: u.yard ? 'Farmyard grass, worn' : model.cal.crops[crop].label, wear, stage: cs.stage, color: cs.color, colorRange: cs.colorRange, h: cs.h.map(v => v * (1 - 0.82 * flat) * (1 - 0.45 * lodge)), hStanding: cs.h, cut: cs.cut, cutAt: Number.isFinite(cs.cutAt) ? cs.cutAt : null, shockH: cs.shockH || null, trample: flat, burn: clamp(dm.burn, 0, 1), lodging: lodge };
    out.tiers.crop = u.crop_tier; out.tiers.stage = u.crop_tier === 'documented' ? cs.tier : weakest(cs.tier, u.crop_tier); out.tiers.height = out.tiers.stage; out.tiers.colour = 'plausible-procedural';
    if (u.yard) out.tiers.wear = u.yard.wear_tier;
    out.why = cs.why;
  }
  if (u.woods || u.cls === 'woods' || u.cls === 'scatter') {
    const lf = leafAt(model, u, tMin);
    let density = u.woods ? u.woods.per_ha : 0, keep = 1, lrt = scenarioOption(model, choices, 'CF-VEG-LRT');
    if (model.lrtUnits.has(u.id)) { if (lrt === 'wiki_unwooded') { density = 0; keep = 0; lrtNote = 'Little Round Top read as unwooded'; } else if (lrt === 'wiki_light_summit') { density *= 0.5; keep = 0.5; lrtNote = 'Little Round Top read as lightly wooded'; } }
    let houck = null; if (model.houckUnits.has(u.id) && model.scenarios['CF-VEG-HOUCK'] && scenarioOption(model, choices, 'CF-VEG-HOUCK') === 'clear_cut') { density = 0; keep = 0; houck = 'Houck\'s 47 acres read as clear-cut at the time of the battle and pastured'; }
    const ue = u.woods ? understoryOf(model, u, choices) : null;
    out.trees = { leaf: lf.leaf * (1 - 0.9 * dm.strip), leafFull: lf.leaf, leafRange: lf.range, strip: dm.strip, perHa: density, keep, class: u.woods && u.woods.class, understory: ue && ue.understory, understoryTier: ue && ue.tier, understoryBy: ue ? (ue.byScenario ? 'CF-VEG-UNDER:' + ue.key : (u.woods.understory_claim || 'class')) : null, species: u.woods && u.woods.species, height: (u.woods && u.woods.h_m) || null };
    out.tiers.leaf = lf.tier; out.tiers.density = 'plausible-procedural'; out.tiers.species = (u.woods && u.woods.species_tier) || ((u.woods && u.woods.class === 'big_round_top') ? 'inferred' : 'plausible-procedural');
    if (u.woods && u.woods.h_m) out.tiers.treeHeight = u.woods.h_tier || 'inferred';
    if (lrtNote) { out.tiers.cover = model.scenarios['CF-VEG-LRT'].options[lrt].tier; out.scenario = { 'CF-VEG-LRT': lrt, note: lrtNote }; }
    if (houck) { out.tiers.cover = model.scenarios['CF-VEG-HOUCK'].options.clear_cut.tier; out.scenario = { 'CF-VEG-HOUCK': 'clear_cut', note: houck }; }
  }
  if (u.orchard) {
    const lf = leafAt(model, u, tMin);
    out.trees = { leaf: lf.leaf * (1 - 0.9 * dm.strip), leafFull: lf.leaf, leafRange: lf.range, strip: dm.strip, keep: 1, class: u.orchard.class, spacing: u.orchard.spacing_m, species: u.orchard.species };
    out.fruit = fruitAt(model, u, tMin); out.tiers.leaf = lf.tier; out.tiers.fruit = weakest(...Object.values(out.fruit).map(f => f.tier)); out.tiers.age = u.orchard.age_tier; out.tiers.spacing = u.orchard.spacing_tier || 'plausible-procedural'; out.tiers.species = u.orchard.species_tier || 'plausible-procedural';
    if (!out.ground) { out.ground = { crop: 'pasture', ...(() => { const cs = cropState(model, { crop: 'pasture', p: u.p, seed: u.seed }, tMin, choices); return { label: 'Grass under the trees', stage: cs.stage, color: cs.color, colorRange: cs.colorRange, h: cs.h, hStanding: cs.h, cut: 0, shockH: null, trample: clamp(dm.trample, 0, 1), lodging: 0, wear: 0, burn: 0 }; })() }; out.tiers.crop = 'plausible-procedural'; out.tiers.stage = 'plausible-procedural'; out.tiers.height = 'plausible-procedural'; out.tiers.colour = 'plausible-procedural'; }
  }
  // Round 14 (DEC-CIN14-3): the rock of a boulder cell is darker (weathered stone with lichen, not a pale grey): at 0.46 it read as a snow patch or a puddle on a mostly cloudy day (round 13, ten worst, no. 2); a look colour, plausible-procedural as before
  if (u.cls === 'boulder') { out.ground = { crop: 'open_rock', label: 'Boulder ground', stage: 'rock', color: [0.33, 0.31, 0.27], colorRange: [[0.29, 0.28, 0.24], [0.37, 0.34, 0.30]], h: [0, 0.1], hStanding: [0, 0.1], cut: 0, shockH: null, trample: 0, lodging: 0, wear: 0, burn: 0 }; out.tiers.crop = 'inferred'; out.tiers.stage = 'inferred'; out.tiers.height = 'inferred'; out.tiers.colour = 'plausible-procedural'; }
  if ((u.cls === 'woods' || u.cls === 'scatter') && out.trees && out.trees.keep === 0) {       // a wood of Little Round Top read as unwooded: open, rocky ground (the same cover as the cleared west slope); a wood of Houck's ground read as clear-cut: pasture
    const pasture = !!(out.scenario && out.scenario['CF-VEG-HOUCK']), cs = cropState(model, { crop: pasture ? 'pasture' : 'open_rock', p: u.p, seed: u.seed }, tMin, choices);
    out.ground = { crop: pasture ? 'pasture' : 'open_rock', label: pasture ? 'Pasture (the ground read as clear-cut)' : 'Open rocky ground (read as unwooded)', stage: cs.stage, color: cs.color, colorRange: cs.colorRange, h: cs.h, hStanding: cs.h, cut: 0, shockH: null, trample: 0, lodging: 0, wear: 0, burn: 0 };
    out.tiers.crop = 'plausible-procedural'; out.tiers.stage = 'plausible-procedural'; out.tiers.height = 'plausible-procedural'; out.tiers.colour = 'plausible-procedural';
  } else if (u.cls === 'woods' || u.cls === 'scatter') {          // the ground under a woodlot: leaf litter and shade, not a crop
    out.ground = { crop: 'forest_floor', label: 'Woodlot floor', stage: season === 'window' ? 'shaded_litter' : 'leaf_litter', color: season === 'window' ? [0.31, 0.29, 0.18] : [0.34, 0.27, 0.17], colorRange: [[0.25, 0.24, 0.15], [0.38, 0.35, 0.22]], h: [0, 0.2], hStanding: [0, 0.2], cut: 0, shockH: null, trample: 0, lodging: 0, wear: 0, burn: 0 };
    out.tiers.crop = 'plausible-procedural'; out.tiers.stage = 'plausible-procedural'; out.tiers.height = 'plausible-procedural'; out.tiers.colour = 'plausible-procedural';
  }
  out.tiers.geometry = u.geom_tier;
  if (dm.events.length) out.tiers.damage = weakest(...dm.events.map(id => model.events.get(id).tier), 'plausible-procedural');
  out.tier = weakest(...Object.values(out.tiers));
  return out;
}

// ---------------------------------------------------------------------------------------------------------------------------------- trees
export const SHAPES = ['broad', 'oval', 'column', 'cone', 'round'];
/**
 * The trees of one unit as a flat list [x, z, height_m, crown_radius_m, species_index, seed01, strip01, shape_index] * n (x east, z south, metres of the theatre's frame).
 * `project(lng, lat) -> [x, z]` is the theatre's own projection. Deterministic: the unit's seed and the position are the only inputs.
 * Woodlots and clusters: a jittered grid at the unit's density; orchards: rows along the unit's row direction at its spacing; the Warren outlines are the only limit.
 */
export function placeTrees(model, u, project, opts = {}) {
  const cls = u.cls; if (!(u.woods || u.orchard)) return new Float32Array(0);
  const ring = []; const r0 = u.rings[0]; for (let i = 0; i < r0.length; i += 2) ring.push(project(r0[i], r0[i + 1]));
  let minx = 1e9, minz = 1e9, maxx = -1e9, maxz = -1e9; for (const [x, z] of ring) { if (x < minx) minx = x; if (x > maxx) maxx = x; if (z < minz) minz = z; if (z > maxz) maxz = z; }
  const inside = (x, z) => { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const a = ring[i], b = ring[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const spec = u.orchard ? u.orchard.species : u.woods.species, names = Object.keys(spec).filter(n => model.species[n]), cum = []; let acc = 0; for (const n of names) { acc += spec[n]; cum.push(acc); }
  const pickSpecies = r => { const x = r * acc; for (let i = 0; i < names.length; i++) if (x <= cum[i]) return names[i]; return names[names.length - 1]; };
  const out = []; const rnd = mulberry32(u.seed ^ 0x5bd1e995);
  const hr = u.woods && Array.isArray(u.woods.h_m) && u.woods.h_m.length === 2 ? u.woods.h_m : null;          // the heights an account gives for the trees of this unit (the Copse of Trees): they replace the species' own range
  const push = (x, z, young) => {
    const sp = pickSpecies(rnd()), S = model.species[sp], g = rnd(), age = young ? 0.5 : 1, hu = rnd(), ru = rnd();
    let h = lerp(S.h[0], S.h[1], Math.pow(hu, 1.4)) * age * (0.9 + 0.2 * g), r = lerp(S.r[0], S.r[1], ru) * age;
    if (hr) { h = lerp(hr[0], hr[1], Math.pow(hu, 1.4)) * (0.9 + 0.2 * g); r = Math.max(0.8, lerp(S.r[0], S.r[1], ru) * Math.pow(h / ((S.h[0] + S.h[1]) / 2), 0.7)); }
    out.push(x, z, h, r, model.speciesList.indexOf(sp), rnd(), rnd(), SHAPES.indexOf(S.shape));
  };
  const thin = opts.thin == null ? 1 : opts.thin, DENS = model.cal.understory_per_ha || { open: 0, moderate: 30, thick: 140 };
  const shrubPerHa = u.woods && thin > 0 ? (DENS[understoryOf(model, u, opts.choices).understory] || 0) : 0, shrubIdx = model.speciesList.indexOf('shrub');
  if (u.orchard) {
    const s = u.orchard.spacing_m, ang = (u.p.rows_deg || 0) * Math.PI / 180, ca = Math.cos(ang), sa = Math.sin(ang), young = u.orchard.class === 'young';
    const cx = (minx + maxx) / 2, cz = (minz + maxz) / 2, R = Math.hypot(maxx - minx, maxz - minz) / 2 + s;
    for (let a = -R; a <= R; a += s) for (let b = -R; b <= R; b += s) {
      const x = cx + a * sa + b * ca + (rnd() - 0.5) * 0.7, z = cz - a * ca + b * sa + (rnd() - 0.5) * 0.7;
      if (x < minx || x > maxx || z < minz || z > maxz || !inside(x, z)) { rnd(); rnd(); rnd(); rnd(); rnd(); rnd(); continue; }
      push(x, z, young);
    }
  } else {
    const per = u.woods.per_ha * thin; if (!(per > 0)) return new Float32Array(0);
    const cell = Math.sqrt(1e4 / per);
    for (let a = minx; a < maxx; a += cell) for (let b = minz; b < maxz; b += cell) {
      const x = a + rnd() * cell, z = b + rnd() * cell;
      if (!inside(x, z)) { rnd(); rnd(); rnd(); rnd(); rnd(); rnd(); continue; }
      push(x, z, false);
    }
    if (shrubPerHa > 0 && shrubIdx >= 0) {                      // the understory the record describes: shrubs and saplings among the trees (moderate: a range between open and heavy; thick: where an account says so)
      const sc = Math.sqrt(1e4 / (shrubPerHa * thin)), S = model.species.shrub;
      for (let a = minx; a < maxx; a += sc) for (let b = minz; b < maxz; b += sc) {
        const x = a + rnd() * sc, z = b + rnd() * sc, g1 = rnd(), g2 = rnd(), g3 = rnd(), g4 = rnd();
        if (!inside(x, z)) continue;
        out.push(x, z, lerp(S.h[0], S.h[1], g1 * g1) * (0.8 + 0.4 * g2), lerp(S.r[0], S.r[1], g3), shrubIdx, g4, rnd(), 4);
      }
    }
  }
  return Float32Array.from(out);
}

// ---------------------------------------------------------------------------------------------------------------------------------- the check of gate Q21
/** default sample minutes: every day of the window at 06:00, 12:00 and 18:00, every event boundary, the two ends of the window and 19 November at noon */
export function sampleTimes(model) {
  const s = new Set();
  for (let d = WINDOW_FROM; d <= WINDOW_TO; d += DAY) for (const h of [6, 12, 18]) s.add(d + h * 60);
  s.add(WINDOW_FROM); s.add(WINDOW_TO);
  for (const e of model.data.events) { s.add(e.from_min - 1); s.add(e.from_min); s.add((e.from_min + e.to_min) >> 1); s.add(e.to_min); s.add(e.to_min + 1); }
  s.add(model.cal.lodging.from_min); s.add(model.cal.lodging.to_min);
  s.add(EPILOGUE_T + 12 * 60);
  return [...s].sort((a, b) => a - b);
}

/** the minute the scene is drawn at: the clock rounded to half a minute (the state of every unit is written to the GPU at this minute; the same minute always gives the same picture) */
export const sceneMinute = t => Math.round(t * 2) / 2;

const finite = (...xs) => xs.every(x => Number.isFinite(x));
const inRange = (v, lo, hi, eps = 1e-6) => v >= lo - eps && v <= hi + eps;

/**
 * The check of gate Q21 ("crop, canopy and ground-cover state per field per date within the documented-or-ranged schedule"). Returns { gate, ok, checked, failures, notRun, summary }.
 * Nothing here lowers a bar: a failing unit is reported with the minute and the reason; `notRun` lists what the check does not look at (pictures, real-GPU timing).
 */
export function checkVegetation(model, opts = {}) {
  const times = opts.times || sampleTimes(model), choicesList = opts.choicesList || [{}, { 'CF-VEG-HARVEST': 'early' }, { 'CF-VEG-HARVEST': 'late' }, { 'CF-VEG-RAIN': 'pdf_flattened' }, { 'CF-VEG-LRT': 'wiki_unwooded' }, { 'CF-VEG-LRT': 'wiki_light_summit' }, { 'CF-VEG-UNDER': 'open_grown' }, { 'CF-VEG-UNDER': 'dense' }, { 'CF-VEG-MCPHERSON': 'study-1977' }, { 'CF-VEG-HOUCK': 'clear_cut' }];
  const failures = [], failByClass = {}, statesByClass = {}; let checked = 0;
  const fail = (u, t, why) => { const c = (model.byId.get(u.id) || {}).cls || 'other'; failByClass[c] = (failByClass[c] || 0) + 1; if (failures.length < 200) failures.push({ unit: u.id, t, iso: minToIso(t), why }); };
  const cal = model.cal;
  // claims: each has a quote, a tier of the two allowed, and a locator
  for (const c of model.data.claims) {
    if (!c.quote || c.quote.length < 12) fail({ id: c.id }, 0, 'claim without a quote of at least 12 characters');
    else if (c.quote.trim().split(/\s+/).length > QUOTE_MAX_WORDS) fail({ id: c.id }, 0, `claim quote of more than ${QUOTE_MAX_WORDS} words (the plan quotes a short phrase, under 15 words: T-Q21-1)`);
    if (!c.src || !c.fam) fail({ id: c.id }, 0, 'claim without the id of its source and its family');
    if (c.loc && c.loc.span && !(c.loc.span[0] <= c.loc.char_start && (c.loc.char_end == null || c.loc.char_end <= c.loc.span[1] + 64))) fail({ id: c.id }, 0, 'the quote lies outside the passage the claim rests on');
    if (c.tier !== 'documented' && c.tier !== 'inferred') fail({ id: c.id }, 0, 'claim tier is ' + c.tier);
    if (!c.loc || !(c.loc.pdf_page || c.loc.page || c.loc.char_start != null)) fail({ id: c.id }, 0, 'claim without a place in its source');
  }
  for (const e of model.data.events) {                           // an event carries a tier for the fact, the hours and the share; a documented fact needs a documented claim behind it
    for (const k of ['tier', 'when_tier', 'magnitude_tier']) if (RANK[e[k]] === undefined) fail({ id: e.id }, e.from_min, `event ${k} is ${e[k]}`);
    for (const cid of e.claims || []) if (!model.claims.has(cid)) fail({ id: e.id }, e.from_min, 'event cites unknown claim ' + cid);
    if (e.tier === 'documented' && !(e.claims || []).some(cid => model.claims.get(cid) && model.claims.get(cid).tier === 'documented' && DAMAGE_RE.test(model.claims.get(cid).says))) fail({ id: e.id }, e.from_min, 'documented event without a documented passage that speaks of damage');
  }
  for (const u of model.units) {
    for (const [cid] of u.claims || []) if (!model.claims.has(cid)) fail(u, 0, 'cites unknown claim ' + cid);
    for (const [eid] of u.ev || []) if (!model.events.has(eid)) fail(u, 0, 'names unknown event ' + eid);
    if (u.crop_tier === 'documented') {                          // a documented crop needs a documented claim that names this polygon
      const ok = (u.claims || []).some(([cid, role]) => role === 'exact' && model.claims.get(cid) && model.claims.get(cid).tier === 'documented' && model.claims.get(cid).about && model.claims.get(cid).about.crop === u.crop);
      if (!ok) fail(u, 0, 'documented crop without an exact documented claim that names it');
    }
    for (const cr of [u.crop, u.crop_alt]) if (cr && !(cr in cal.crops)) fail(u, 0, 'crop ' + cr + ' not in the calendar');
    if (u.crop_alt && (u.crop_alt === u.crop || u.crop_basis !== 'district_mix')) fail(u, 0, 'a cell with an alternative crop that is the same crop, or not a draw from the mix');
    if (u.cls === 'field' && !u.crop_basis) fail(u, 0, 'field cell without the basis of its crop');
    for (const kind of ['woods', 'orchard']) {                   // the species of a stand: all in the table, the shares add up, and what a claim set names the claim
      const W = u[kind]; if (!W) continue; let z = 0;
      for (const [n, w] of Object.entries(W.species || {})) { if (!model.species[n]) fail(u, 0, `species ${n} is not in the table`); if (!(w >= 0)) fail(u, 0, `share of ${n} is not a number`); z += w; }
      if (Math.abs(z - 1) > 0.02) fail(u, 0, `the species shares of the ${kind} add up to ${z.toFixed(3)}, not 1`);
      for (const k of ['species_claim', 'h_claim', 'understory_claim', 'spacing_claim']) if (W[k] && !model.claims.has(W[k])) fail(u, 0, `${k} ${W[k]} is not a claim`);
      for (const k of ['species_tier', 'h_tier', 'understory_tier', 'spacing_tier', 'age_tier']) if (W[k] !== undefined && !TIERS.includes(W[k])) fail(u, 0, `${k} is ${W[k]}`);
    }
    if (u.woods && u.woods.h_m && !(u.woods.h_m[0] > 0 && u.woods.h_m[0] <= u.woods.h_m[1] && u.woods.h_claim)) fail(u, 0, 'tree heights of the unit are not a range or name no claim');
    if (u.woods && u.woods.understory_by_scenario && u.woods.understory_claim) fail(u, 0, 'a wood with an account of its own undergrowth is also read by the choice');
  }
  // species: none introduced after 1863 and none from a modern list; each has its tier and its stated basis (the chestnut is drawn as a living tree of 1863 at a ranged share: no blight and no modern species list is used)
  const LATER = /\b(callery|bradford|norway (maple|spruce)|autumn olive|multiflora|barberry|emerald ash|crape myrtle|leyland|kudzu|princess tree)\b/i;
  for (const [n, sp] of Object.entries(model.species)) {
    if (LATER.test(n + ' ' + sp.label)) fail({ id: 'species:' + n }, 0, 'a species introduced after 1863 or a modern exotic');
    if (!TIERS.includes(sp.tier) || !sp.why) fail({ id: 'species:' + n }, 0, 'species without a tier or a stated basis');
  }
  const prevTr = new Map();
  for (const t of times) {
    for (const choices of choicesList) {
      for (const u of model.units) {
        const s = stateAt(model, u, t, choices); checked++; statesByClass[u.cls] = (statesByClass[u.cls] || 0) + 1;
        if (s.problems) { for (const p of s.problems) fail(u, t, p); continue; }
        if (!s.tier) { fail(u, t, 'no tier'); continue; }
        for (const k of Object.keys(s.tiers)) if (!TIERS.includes(s.tiers[k])) fail(u, t, `tier of ${k} is ${s.tiers[k]}`);
        if (s.ground) {
          const g = s.ground, c = (u.crop ? cal.crops[g.crop] : null) || null;               // the schedule of the unit's crop (a boulder ground or a wood's floor has no crop of the calendar)
          if (!finite(...g.color, ...g.h, g.cut, g.trample, g.lodging, g.burn)) fail(u, t, 'non-finite ground state');
          if (g.color.some(v => v < 0 || v > 1)) fail(u, t, 'colour outside 0..1');
          if (g.h[0] < -1e-9 || g.h[0] > g.h[1] + 1e-9) fail(u, t, 'height range inverted');
          if (g.trample < -1e-9 || g.trample > 1 + 1e-9 || g.cut < -1e-9 || g.cut > 1 + 1e-9 || g.burn < -1e-9 || g.burn > 1 + 1e-9) fail(u, t, 'share outside 0..1');
          if (c && s.season === 'window' && g.cut === 0) {              // standing crop: colour and height lie inside the keyframe ranges that bracket the unit's own time
            const te = t - u.p.ripe_off_d * DAY, ks = c.keys, lo = ks.filter(k => k.t <= te).pop() || ks[0], hi = ks.find(k => k.t >= te) || ks[ks.length - 1];
            for (let i = 0; i < 3; i++) {
              const mn = Math.min(lo.color[0][i], hi.color[0][i]), mx = Math.max(lo.color[1][i], hi.color[1][i]);
              if (!inRange(g.color[i], mn, mx)) fail(u, t, `colour ${i} ${g.color[i].toFixed(3)} outside the schedule range ${mn.toFixed(3)}..${mx.toFixed(3)}`);
            }
            const hmax = Math.max(lo.h[1], hi.h[1]) * 1.08 + 1e-6;
            if (g.hStanding[0] < Math.min(lo.h[0], hi.h[0]) * 0.92 - 1e-6 || g.hStanding[1] > hmax) fail(u, t, 'standing height outside the schedule range');
            if (g.h[1] > hmax) fail(u, t, 'height outside the schedule range');
          }
          if (c && c.harvest && g.cut > 0 && t < c.harvest.earliest_min - 1) fail(u, t, 'cut before the earliest date of its range');
          if (g.cutAt != null && c && c.harvest && (g.cutAt < c.harvest.earliest_min || g.cutAt > c.harvest.latest_min)) fail(u, t, 'cut date outside the harvest range');
        }
        if (s.trees) {
          if (!finite(s.trees.leaf, s.trees.strip)) fail(u, t, 'non-finite tree state');
          if (!(s.trees.keep >= 0 && s.trees.keep <= 1)) fail(u, t, 'share of trees kept outside 0..1');
          if (u.woods && !(['open', 'moderate', 'thick', 'none'].includes(s.trees.understory) && TIERS.includes(s.trees.understoryTier) && s.trees.understoryBy)) fail(u, t, 'undergrowth missing, unknown, without a tier or without its basis');
          if (u.woods && u.woods.understory_by_scenario && !choices['CF-VEG-UNDER'] && s.trees.understory !== u.woods.understory) fail(u, t, 'the default reading of the understory is not the class of the wood');
          if (u.woods && u.woods.h_m && !(s.trees.height && s.trees.height[0] === u.woods.h_m[0] && s.tiers.treeHeight)) fail(u, t, 'the heights of the unit\'s claim are not in its state');
          if (u.orchard) for (const sp of Object.keys(u.orchard.species)) { const f = s.fruit && s.fruit[sp]; if (!f || !f.stage || !TIERS.includes(f.tier)) fail(u, t, 'no fruit state, or no tier of it, for ' + sp); }
          const win = s.season === 'window', L = win ? cal.leaf.window.range : cal.leaf.epilogue.range;
          if (!inRange(s.trees.leafFull, L[0], L[1])) fail(u, t, 'leaf cover outside its range');
          if (win && s.trees.leaf < 0.05) fail(u, t, 'leaf-off in the window');
          if (!win && s.trees.leafFull > 0.3 + 1e-9) fail(u, t, 'leaf-on in the epilogue');
        }
        // nothing before its time: no damage before its event starts
        for (const [eid] of u.ev || []) { const e = model.events.get(eid); if (t < e.from_min && ((e.kind === 'trample' && s.ground && s.ground.trample > 1e-9 && s.events.includes(eid)) || (e.kind === 'strip' && s.trees && s.trees.strip > 1e-9 && s.events.includes(eid)) || (e.kind === 'burn' && s.ground && s.ground.burn > 1e-9 && s.events.includes(eid)))) fail(u, t, `damage of ${eid} before ${e.from}`); }
        // trampling never decreases with time (the order of asking is the sampled order, ascending)
        if (choices === choicesList[0] && s.ground && s.season === 'window') { const k = u.id, last = prevTr.get(k); if (last != null && s.ground.trample < last - 1e-9) fail(u, t, 'trampling went down with time'); prevTr.set(k, s.ground.trample); }
      }
    }
  }
  // purity: the same questions in a shuffled order give the same answers
  const sub = model.units.filter((_, i) => i % 7 === 0), idx = times.map((_, i) => i); const rng = mulberry32(7); for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  // backward scrub: the states asked for in descending time equal those asked for in ascending time
  let backward = true; { const ts = times.filter((_, i) => i % 5 === 0), asc = new Map(); for (const t of ts) for (const u of sub) asc.set(u.id + '@' + t, JSON.stringify(stateAt(model, u, t, {}))); for (const t of [...ts].reverse()) for (const u of sub) if (JSON.stringify(stateAt(model, u, t, {})) !== asc.get(u.id + '@' + t)) { backward = false; fail(u, t, 'state differs when time is walked backward'); } }
  let pure = true; for (const i of idx.slice(0, 24)) for (const u of sub) { const a = JSON.stringify(stateAt(model, u, times[i], {})), b = JSON.stringify(stateAt(model, u, times[i], {})); if (a !== b) { pure = false; fail(u, times[i], 'state differs between two asks'); } }
  const summary = {
    units: model.units.length, claims: model.data.claims.length, times: times.length, scenarios: choicesList.length, states: checked,
    byTier: Object.fromEntries(TIERS.map(t => [t, model.units.filter(u => (u.crop_tier || u.geom_tier) === t).length])), pure, backward, species: Object.keys(model.species).length,
    byClass: Object.fromEntries([...new Set(model.units.map(u => u.cls))].sort().map(c => [c, { units: model.units.filter(u => u.cls === c).length, states: statesByClass[c] || 0, failures: failByClass[c] || 0 }])),
  };
  return { gate: 'Q21', ok: failures.length === 0 && pure && backward, checked, failures, notRun: ['pictures of the fields and trees (software renderer only; no real-GPU timing)', 'comparison with 1863 photographs (none analysed)'], summary };
}

export const GATE_HOOKS = [{ gate: 'Q21', module: 'src/ext/vegetation/model.mjs', fn: 'checkVegetation(model, opts)', inputs: 'model = new VegModel(JSON of data/vegetation.json); opts.times (minutes), opts.choicesList', output: '{ gate, ok, checked, failures[], notRun[], summary }' }];

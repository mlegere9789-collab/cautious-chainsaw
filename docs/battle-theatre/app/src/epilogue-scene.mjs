// The epilogue scene (PDF B.12, requirement R22, gate Q28): pure functions of data/epilogue-scene.json. No DOM, no GL, no fetch, no Math.random, no wall clock: the same scene, choices and minute
// always give the same numbers (contract: docs/EXT-CONTRACT.md section 9). The drawing is ext/epilogue/*.
//   - Nothing is the chosen default (Law cl. 6). `effectiveChoices` gives the option the picture uses until the viewer chooses (the scene's display_start) and says, for every set, whether it is that or a choice.
//   - The crowd is instanced one to one up to the chosen figure: layoutCrowd(scene, N) returns exactly N figures, never fewer (no capping without an owner decision).
//   - Everything the record does not give is a procedural parameter of the scene file, marked 'RECONSTRUCTED, not documented'; this file holds no historical number of its own.
import { minOf } from './clock.mjs';
import { speedOfSound } from './audio3d/physics.mjs';

export const TIER_SET = ['documented', 'inferred', 'plausible-procedural', 'open gap'];
export const DAY = minOf(11, 19);                                       // 19 November 1863, 00:00, on the theatre clock
export const KINDS = ['civ-man', 'civ-woman', 'widow', 'boy', 'soldier', 'wounded', 'marshal', 'musician', 'actor'];
export const SWIRL_LABEL = 'time jump (a presentation device, not history)';
export const JUMP_TEXT = 'time jump';
const KIND_CODE = Object.fromEntries(KINDS.map((k, i) => [k, i]));
export const kindCode = k => KIND_CODE[k] ?? 0;
// the code of a figure (one float of its instance record, exact below 2^24): kind in bits 0-3, the dress row (epilogue-dress.json, R22 phase C) in bits 4-8 and 11-22, sitting 512, standing on the deck 1024
export const SIT = 512, ON_DECK = 1024;
export const packCode = (kind, row = 0, flags = 0) => kindCode(kind) + 16 * (row & 31) + (flags & (SIT | ON_DECK)) + 2048 * (row >> 5);
export const rowOfCode = c => ((c >> 4) & 31) | ((c >> 11) << 5);

// ---- a small seeded generator and hash (mulberry32, as render/prototype/src/math.mjs); the seed is a constant of the scene, so a picture is a function of the data
export function rng(seed) { let a = seed | 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const SEED = 18631119;

// ---- validation: what gate Q28 and the tests read. A problem is a sentence; an empty list is a scene that keeps its own rules.
export function validateScene(S) {
  const P = [], push = m => P.push(m), tierOk = t => TIER_SET.includes(t);
  if (!S || typeof S !== 'object') return ['the scene is not an object'];
  const evIds = new Set((S.evidence || []).map(e => e.id)), srcKeys = new Set(Object.keys(S.sources || {}));
  if (evIds.size !== (S.evidence || []).length) push('evidence ids are not unique');
  for (const e of S.evidence || []) {
    if (!srcKeys.has(e.source)) push(`${e.id}: source ${e.source} is not in sources`);
    if (!Array.isArray(e.quotes) || !e.quotes.length || e.quotes.some(q => typeof q !== 'string' || !q.trim())) push(`${e.id}: a quote is missing or empty`);
    if (!('printed_page' in e)) push(`${e.id}: printed_page is missing (null when no page was read)`);
    if (e.image_checked !== false && e.image_checked !== true) push(`${e.id}: image_checked is not a boolean`);
  }
  // every EV-nn named anywhere resolves to a ledger item
  const seen = new Set(); (function walk(o, path) { if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) if (path !== 'evidence' && path !== 'failed_lookups') walk(v, path || k); } else if (typeof o === 'string') for (const m of o.match(/\bEV-\d\d\b/g) || []) seen.add(m); })(S, '');
  for (const id of seen) if (!evIds.has(id) && !(S.evidence || []).some(e => e.id === id)) push(`${id} is named but is not in the evidence ledger`);
  // scenarios: no default, a display start, a basis, a tier; lead-only never documented
  const sets = S.scenarios || {};
  for (const k of ['arrival', 'lodging', 'start', 'dirge-order', 'platform', 'weather', 'reaction', 'crowd', 'hymn', 'stockton', 'address', 'reburied']) if (!sets[k]) push(`scenario set ${k} is missing`);
  for (const [k, s] of Object.entries(sets)) {
    if (!s.options || s.options.length < 2) push(`${k}: fewer than two options`);
    const ids = (s.options || []).map(o => o.id); if (new Set(ids).size !== ids.length) push(`${k}: option ids repeat`);
    if (!ids.includes(s.display_start)) push(`${k}: display_start ${s.display_start} is not an option`);
    for (const o of s.options || []) {
      if (o.default !== false) push(`${k}/${o.id}: default is not false (no default is chosen, Law cl. 6)`);
      if (!tierOk(o.tier)) push(`${k}/${o.id}: tier ${o.tier} is not a tier`);
      if (!o.basis || !o.basis.length) push(`${k}/${o.id}: no basis`);
      if (o.strength === 'lead only' && o.tier === 'documented') push(`${k}/${o.id}: a lead-only option is marked documented (Law cl. 4)`);
      if (o.tier === 'documented' && !(o.basis || []).some(b => evIds.has(b))) push(`${k}/${o.id}: documented, and no basis is a ledger item`);
      if (o.strength !== 'lead only' && o.strength !== 'non-lead source read') push(`${k}/${o.id}: strength is not stated`);
    }
    const ds = (s.options || []).find(o => o.id === s.display_start); if (ds && ds.drawable === false) push(`${k}: the display start cannot be drawn`);
  }
  const cs = sets.crowd; if (cs) { const v = cs.options.map(o => o.value); if (Math.min(...v) !== S.crowd?.range?.min || Math.max(...v) !== S.crowd?.range?.max) push('the crowd options do not span the declared range'); }
  // crowd: a range with a basis, groups with a count from a source or a gap, a remainder whose shares sum to 1
  const C = S.crowd || {};
  if (!C.range || !(C.range.min < C.range.max) || !C.range.basis?.length || !C.range.basis_text) push('the crowd figure is not a range with a declared basis');
  for (const g of C.named || []) {
    if (!tierOk(g.tier)) push(`${g.id}: tier`);
    if (g.count != null && (!g.basis?.length || !g.basis.every(b => evIds.has(b)))) push(`${g.id}: a count without a ledger basis`);
    if (g.count == null && !g.gap) push(`${g.id}: no count and no gap entry`);
    if (!g.marker || !g.marker.length) push(`${g.id}: no marker`);
    if (/\b\d+(st|nd|rd|th)\s+(Corps|Division|Brigade)\b|Army of Northern Virginia|\b(I|II|III|V|VI|XI|XII)\s+Corps\b/i.test(g.label)) push(`${g.id}: a unit of the battle is among the people of 19 November (no July army unit is drawn: nothing in the record puts one at Gettysburg then)`);
    if (g.tier === 'documented' && !g.basis?.length) push(`${g.id}: documented without a basis`);
    if (!/one-to-one/.test(g.instancing || '') || !/never capped/.test(g.instancing || '')) push(`${g.id}: instancing rule is not one-to-one, never capped`);
  }
  const sum = (C.remainder?.shares || []).reduce((a, s) => a + s.share, 0); if (Math.abs(sum - 1) > 1e-9) push(`the shares of the remainder sum to ${sum}, not 1`);
  if (!C.remainder || C.remainder.tier !== 'plausible-procedural' || !/RECONSTRUCTED, not documented/.test(C.remainder.marker || '')) push('the unnamed remainder is not marked plausible-procedural and RECONSTRUCTED');
  const dcIds = new Set((S.dress_classes || []).map(d => d.id));
  for (const d of S.dress_classes || []) { if (d.tier !== 'documented' && !/RECONSTRUCTED, not documented/.test(d.marker || '')) push(`${d.id}: a class that is not documented lacks the marker`); if (d.tier !== 'documented' && !d.gap) push(`${d.id}: no register entry`); }
  for (const d of S.dress_classes || []) if (typeof d.kit_unit !== 'string' || !/^EPI\./.test(d.kit_unit)) push(`${d.id}: no kit unit (kit/epilogue_kit.json): a class without a kit unit has no manifests and no validated dress`);      // R22 phase B
  for (const g of C.named || []) if (!dcIds.has(g.dress_class)) push(`${g.id}: dress class ${g.dress_class} does not exist`);
  for (const s of C.remainder?.shares || []) if (!dcIds.has(s.dress_class)) push(`remainder ${s.kind}: dress class ${s.dress_class} does not exist`);
  // Lincoln and the other actors: no appearance from memory, clothing not established, fallback class, no voice
  const L = (S.actors || []).find(a => a.id === 'A-LINCOLN');
  if (!L) push('Lincoln is not among the actors'); else {
    if (L.appearance !== null) push('Lincoln has an appearance: none is established');
    if (L.dress_class !== 'dc-generic-civilian') push("Lincoln's dress is not the generic civilian fallback");
    if (!/NOT ESTABLISHED/.test(L.note || '')) push("Lincoln's card does not say that clothing, likeness and voice are NOT ESTABLISHED");
  }
  if (S.lincoln?.clothing !== 'not established') push("lincoln.clothing is not 'not established'");
  if (S.lincoln?.voice !== 'none') push('a voice is present without an owner decision');
  for (const a of S.actors || []) { if (a.appearance !== null) push(`${a.id}: appearance is not null`); if (!a.evidence?.length) push(`${a.id}: no evidence`); }
  // the programme: E-006 to E-013 in the printed order, each with its printed source
  const order = (S.program || []).map(p => p.row).join(',');
  if (order !== 'E-006,E-007,E-008,E-009,E-010,E-011,E-012,E-013') push('the programme is not E-006 to E-013 in the printed order: ' + order);
  for (const p of S.program || []) { if (!p.evidence?.includes('EV-07')) push(`${p.row}: the printed order (EV-07) is not among its sources`); if (p.duration_min != null && !/RECONSTRUCTED|upper bound/.test(p.duration_basis || '')) push(`${p.row}: a duration without its basis`); }
  // the wording: three printings with their source and page, two identical, no default, the fourth registered
  const A = S.address_versions || [];
  if (A.length !== 4) push('the address versions are not four (three printings and the 1863 Sentinel)');
  for (const v of A) { if (v.default !== false) push(`${v.id}: default`); if (v.selectable && (!v.text || !v.source || v.page == null)) push(`${v.id}: selectable without text, source and page`); if (!v.selectable && !v.marker) push(`${v.id}: not selectable and not explained`); }
  const a0 = A.find(v => v.id === 'ADDR-EV64'), a1 = A.find(v => v.id === 'ADDR-BART74'), a2 = A.find(v => v.id === 'ADDR-HB9');
  if (a0 && a1 && !(a0.identical_to || []).includes('ADDR-BART74')) push('Everett 1864 and Bartlett 1874 are not recorded as identical');
  if (a2 && (a2.differs_from?.places || 0) < 10) push('the NPS 1962 printing is not recorded as differing');
  // the jump: the label, the tier, the documented states
  if (S.jump?.label !== SWIRL_LABEL) push('the swirl is not labelled as a device');
  if (S.jump?.tier !== 'plausible-procedural') push('the swirl is not marked plausible-procedural');
  for (const st of S.jump?.states || []) if (!tierOk(st.tier)) push(`jump state ${st.id}: tier`);
  // every ground state S-080 to S-088 has a tier, and a state that is not documented says what it is
  const gid = (S.ground_state || []).map(g => g.id).join(',');
  if (gid !== 'S-080,S-081,S-082,S-083,S-084,S-085,S-086,S-087,S-088') push('the ground states are not S-080 to S-088: ' + gid);
  for (const g of S.ground_state || []) { if (!tierOk(g.tier)) push(`${g.id}: tier`); if (g.tier !== 'documented' && !g.how) push(`${g.id}: no statement of how it is drawn`); }
  if (!(S.sound?.air_temperature_c?.min < S.sound?.air_temperature_c?.max)) push('the sound delay is not given over a range of air temperature');
  if (!/RECONSTRUCTED/.test(S.marker || '')) push('the marker text is missing');
  return P;
}

// ---- the choices
// choices: { setKey: optionId }, a map the viewer fills. An id that is not an option of the set, or an option that cannot be drawn, is ignored (the set keeps the display start).
export function effectiveChoices(S, choices = {}) {
  const eff = {}, start = {}, chosen = {};
  for (const [k, s] of Object.entries(S.scenarios)) {
    const c = choices && choices[k], o = (s.options || []).find(x => x.id === c && x.drawable !== false);
    chosen[k] = !!o; const use = o || s.options.find(x => x.id === s.display_start);
    eff[k] = use; start[k] = !o;
  }
  return { eff, displayStart: start, chosen };
}
export const optionValue = (S, eff, k) => eff[k].value;

// ---- the crowd: the figure, the composition, the layout
export function crowdFigure(S, eff) { return eff.crowd.value; }
// Largest-remainder rounding, so that the parts sum to the whole exactly.
function apportion(total, weights) {
  const w = weights.reduce((a, b) => a + b, 0), raw = weights.map(x => total * x / w), base = raw.map(Math.floor); let rest = total - base.reduce((a, b) => a + b, 0);
  const order = raw.map((r, i) => [r - base[i], i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]);
  for (let k = 0; rest > 0; k++, rest--) base[order[k % order.length][1]]++; return base;
}
// The named groups (a documented count each) and the unnamed remainder apportioned by the procedural shares. The sum is the figure, to the person.
export function composition(S, N) {
  const C = S.crowd, rows = [];
  const named = C.named.filter(g => g.count != null);
  for (const g of C.named) rows.push({ id: g.id, label: g.label, kind: g.kind, dress_class: g.dress_class, count: g.count == null ? 0 : g.count.min, tier: g.tier, marker: g.marker, gap: g.gap, basis: g.basis, rule: g.rule, strength: g.strength, image_check_owed: g.image_check_owed, drawn: g.count != null });
  const nNamed = named.reduce((a, g) => a + g.count.min, 0);
  if (N < nNamed) throw new RangeError(`the crowd figure ${N} is smaller than the named groups (${nNamed})`);
  const R = N - nNamed, parts = apportion(R, C.remainder.shares.map(s => s.share));
  C.remainder.shares.forEach((s, i) => rows.push({ id: 'G-REMAINDER/' + s.kind, label: s.label, kind: s.kind, dress_class: s.dress_class, count: parts[i], tier: C.remainder.shares_tier, marker: C.remainder.marker, gap: C.remainder.gap, basis: s.basis || C.remainder.basis, rule: C.remainder.rule, strength: 'procedural', drawn: true }));
  return rows;
}

// Platform-local frame: a to the speaker's right, b forward toward the audience; yaw is the world heading of b (atan2(dx, dz); 0 looks south). world x = ox + b sin(yaw) - a cos(yaw), z = oz + b cos(yaw) + a sin(yaw).
export const toWorld = (f, a, b) => ({ x: f.x + b * Math.sin(f.yaw) - a * Math.cos(f.yaw), z: f.z + b * Math.cos(f.yaw) + a * Math.sin(f.yaw) });
export const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
export const HALF_SPAN = 80 * Math.PI / 180;                              // the crowd fills 80 degrees to each side of the axis of the stand (procedural)

// density in persons per square metre at radius r for a crowd that ends at R
const dens = (C, r, r0, R) => { const d = C.density, t = R > r0 ? Math.min(1, Math.max(0, (r - r0) / (R - r0))) : 0; return d.persons_per_m2_front + (d.persons_per_m2_back - d.persons_per_m2_front) * t; };
// the radius at which a crowd of n persons ends: solve the integral of density x span x r dr = n by bisection
export function crowdRadius(S, n, r0 = S.crowd.front_row_m) {
  const C = S.crowd, th = 2 * HALF_SPAN, cnt = R => { const steps = 400, dr = (R - r0) / steps; let a = 0; for (let i = 0; i < steps; i++) { const r = r0 + (i + .5) * dr; a += dens(C, r, r0, R) * th * r * dr; } return a; };
  let lo = r0 + 1, hi = r0 + 2000; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (cnt(m) < n) lo = m; else hi = m; } return (lo + hi) / 2;
}

// layoutCrowd: N figures in rows on arcs round the front of the stand (ladies on the right of the stand, EV-06; the military on the left, EV-06; the civic bodies in front, EV-06; a cordon ring, EV-11).
// frame: { x, z, yaw } of the stand's front centre. The arrival window [from, start - walk] gives each figure its own time to set out: nobody is on the grounds before crowd_window.from_min.
// Returns the figures as a Float32Array of 8 per figure, [x, z, yaw, code, entryX, entryZ, t0, dur] (t0 and dur in minutes of 19 November), and the counts per group.
export function layoutCrowd(S, N, frame, startMin, opts = {}) {
  const C = S.crowd, rows = composition(S, N), rnd = rng(opts.seed ?? SEED), r0 = C.front_row_m, ring = C.cordon_ring_m, th = 2 * HALF_SPAN;
  const byId = Object.fromEntries(rows.map(r => [r.id, r]));
  const sold = byId['G-REMAINDER/soldier'];
  // the cordon ring: soldiers of the remainder on a closed circle outside the crowd at the stand, one to each 1.2 m of it, at most the share
  const R0 = crowdRadius(S, N), ringRadius = R0 + ring, ringSlots = Math.floor(2 * Math.PI * ringRadius / 1.2), nRing = Math.min(sold.count, ringSlots);
  const n = N - nRing, R = crowdRadius(S, n, r0);
  // rows on arcs: the arc at radius r holds arc-length / spacing figures, spacing 1/sqrt(density); the surplus of the last arc is cut so that the count is exact (never fewer, never more)
  let r = r0, total = 0; const arcs = [];
  while (total < n) { const s = 1 / Math.sqrt(dens(C, r, r0, R)), m = Math.max(1, Math.floor(th * r / s)); arcs.push({ r, m, s }); total += m; r += s; }
  arcs[arcs.length - 1].m -= total - n;
  const all = [];
  for (const a of arcs) { const off = rnd() * 0.5; for (let i = 0; i < a.m; i++) all.push({ rad: a.r, th: -HALF_SPAN + th * ((i + off) / a.m), s: a.s }); }
  for (const p of all) { const j = (rnd() - .5) * .3 * p.s; p.a = (p.rad + j) * Math.sin(p.th); p.b = (p.rad + j) * Math.cos(p.th) + (rnd() - .5) * .3 * p.s; p.side = p.th > 0 ? 1 : -1; p.front = Math.abs(p.th) < 0.6; p.q = (p.rad - r0) / Math.max(1, R - r0); p.kind = null; p.grp = null; }
  // the military on the left, the ladies on the right, the civic bodies in front, the boys at the edge: the rules of the printed programme and of the plan; the rest is the remainder
  const free = () => all.filter(p => p.kind == null), take = (k, gid, cnt, pred, key) => { const c = free().filter(pred).sort(key); for (let i = 0; i < cnt && i < c.length; i++) { c[i].kind = k; c[i].grp = gid; } return Math.min(cnt, c.length); };
  const shuffleKey = () => { const m = new Map(); return p => { if (!m.has(p)) m.set(p, rnd()); return m.get(p); }; };
  const rk = shuffleKey(), byQ = (a, b) => a.q - b.q || a.th - b.th;
  const left = p => p.side < 0, right = p => p.side > 0, any = () => true, front = p => p.front;
  const done = {};
  const order = [['G-WOUNDED-YORK', left], ['G-CAV-20PA', left], ['G-ODD-GBG', front], ['G-ODD-HANOVER', front]];
  for (const [gid, pred] of order) { const g = byId[gid]; if (!g || !g.count) continue; let got = take(g.kind, gid, g.count, pred, byQ); if (got < g.count) got += take(g.kind, gid, g.count - got, any, byQ); done[gid] = got; }
  const women = byId['G-REMAINDER/civ-woman'], widows = byId['G-REMAINDER/widow'], boys = byId['G-REMAINDER/boy'];
  // widows and women: the right side first (ladies on the right of the stand), the rest wherever there is room; boys: the outer fifth of the crowd
  for (const g of [widows, women]) { let got = take(g.kind, g.id, g.count, right, (a, b) => rk(a) - rk(b)); if (got < g.count) take(g.kind, g.id, g.count - got, any, (a, b) => rk(a) - rk(b)); }
  { let got = take('boy', boys.id, boys.count, p => p.q > 0.8, (a, b) => rk(a) - rk(b)); if (got < boys.count) take('boy', boys.id, boys.count - got, any, (a, b) => b.q - a.q); }
  const sRest = sold.count - nRing; if (sRest > 0) take('soldier', sold.id, sRest, any, (a, b) => rk(a) - rk(b));
  for (const p of free()) { p.kind = 'civ-man'; p.grp = 'G-REMAINDER/civ-man'; }
  // the cordon ring
  for (let i = 0; i < nRing; i++) { const t = i / nRing * 2 * Math.PI, rr = ringRadius + (rnd() - .5) * .4; all.push({ a: rr * Math.sin(t), b: rr * Math.cos(t), kind: 'soldier', grp: 'G-REMAINDER/soldier', ringed: true, rad: rr, q: 1.0 }); }
  // to world, arrival times and entry points
  const out = new Float32Array(all.length * 8), grpIndex = new Uint8Array(all.length), gids = rows.map(x => x.id), counts = Object.fromEntries(gids.map(g => [g, 0]));
  const t0min = S.crowd_window.from_min;                               // a figure walks in at 1.25 m/s: 75 m a minute (procedural)
  // person k of a kit unit is the kit manifest of that index (opts.dress: epilogue-dress.mjs EpilogueDress): the dress of every person is its own, in the order of the layout, the first indices first
  const kitOf = Object.fromEntries(S.dress_classes.map(d => [d.id, d.kit_unit])), dressOfGrp = Object.fromEntries(rows.map(r => [r.id, kitOf[r.dress_class]])), seq = {};
  all.forEach((p, i) => {
    const w = toWorld(frame, p.a, p.b), face = faceYaw(w, toWorld(frame, 0, 0)) + (rnd() - .5) * .25, dir = { x: w.x - frame.x, z: w.z - frame.z }, L = Math.hypot(dir.x, dir.z) || 1, away = 60 + rnd() * 70;
    const ex = w.x + dir.x / L * away, ez = w.z + dir.z / L * away, dur = Math.hypot(ex - w.x, ez - w.z) / 75, latest = Math.max(t0min, startMin - DAY - dur - 1);
    const t0 = t0min + rnd() * (latest - t0min), variant = Math.floor(rnd() * 8), ku = dressOfGrp[p.grp], k = seq[ku] = (seq[ku] ?? -1) + 1, code = packCode(p.kind, opts.dress ? opts.dress.rowOf(ku, k) : variant);
    out.set([w.x, w.z, face, code, ex, ez, t0, dur], i * 8); const gi = gids.indexOf(p.grp); grpIndex[i] = gi; counts[p.grp]++;
  });
  return { n: all.length, data: out, groups: gids, groupOf: grpIndex, counts, dressCount: Object.fromEntries(Object.entries(seq).map(([u, k]) => [u, k + 1])), radius: R, ringRadius: nRing ? ringRadius : null, ringFigures: nRing, area_m2: Math.round(0.5 * th * (R * R - r0 * r0)), rows };
}

// ---- the programme on the clock
// start: a minute of 19 November (or null when the chosen start has no hour). The order follows the dirge scenario; durations are the scene's (upper bound for Everett, schematic for the rest); Lincoln's is words / wpm.
export function programWindows(S, eff, wordsOfChosen) {
  const st = eff.start.value; if (st == null) return { drawable: false, reason: eff.start.note, windows: [], start: null };
  const P = Object.fromEntries(S.program.map(p => [p.row, p])), ord = { programme: ['E-006', 'E-007', 'E-008', 'E-009', 'E-010', 'E-011', 'E-012', 'E-013'], 'dirge-prayer': ['E-012', 'E-006', 'E-007', 'E-008', 'E-009', 'E-010', 'E-011', 'E-013'], 'prayer-dirge': ['E-006', 'E-007', 'E-012', 'E-008', 'E-009', 'E-010', 'E-011', 'E-013'] }[eff['dirge-order'].value];
  let t = DAY + st; const windows = [];
  for (const row of ord) {
    const p = P[row], dur = row === 'E-011' ? wordsOfChosen / S.lincoln.words_per_minute : p.duration_min, w = { row, label: p.label, tier: p.tier, evidence: p.evidence, who: p.who, shown_as: p.shown_as, duration_basis: p.duration_basis, from: t, to: t + dur, duration_min: dur };
    if (p.shown_as === 'compressed-with-skip') w.skip = { shown_min: 1.5, skipped_min: dur - 1.5, label: `${p.label}: nearly two hours (documented, NPS Handbook 9); the film shows the opening and skips to the end (a time-skip, not the whole oration)` };
    windows.push(w); t += dur;
  }
  return { drawable: true, windows, start: DAY + st, end: t };
}
export const programAt = (pw, t) => pw.drawable ? pw.windows.find(w => t >= w.from && t < w.to) || null : null;
// where the clock goes when the oration's opening has been shown (the visible time-skip), or null
export function skipTarget(pw, t) { const w = programAt(pw, t); return w && w.skip && t >= w.from + w.skip.shown_min ? w.to : null; }

// ---- the words: a printing shown in step with the speaker, at the procedural speaking rate; a word is shown when its time has come, and never earlier
export const addressWords = text => (text || '').split(/\s+/).filter(Boolean);
export function subtitleAt(S, pw, text, t) {
  if (!pw.drawable) return null; const w = pw.windows.find(x => x.row === 'E-011'); if (!w || t < w.from) return null;
  const words = addressWords(text), per = w.duration_min / words.length, k = Math.min(words.length, Math.floor((t - w.from) / per) + 1);
  return { shown: words.slice(0, k).join(' '), done: k >= words.length, of: words.length, k };
}
export function addressOf(S, id) { return S.address_versions.find(v => v.id === id) || null; }
// the wording the scene uses (its id and its text): the chosen printing, else the display start; a printing with no text falls back to the display start and says so
export function addressFor(S, eff) {
  const v = addressOf(S, eff.address.value); if (v && v.selectable && v.text) return { version: v, fallback: false };
  const ds = S.scenarios.address.options.find(o => o.id === S.scenarios.address.display_start); return { version: addressOf(S, ds.value), fallback: true };
}

// ---- the stand, the actors, the platform frame
// The frame of the stand from the anchor (a point of the gazetteer, world x z), the point the audience looks toward (the ridge), and the platform scenario. The front centre of the deck is (x, z); yaw is its forward heading.
export function standFrame(S, eff, anchor, toward) {
  const off = S.platform.options_offset_m[eff.platform.value === 'evergreen' ? 'evergreen' : 'centre'], yaw = faceYaw(anchor, toward);
  const a = toWorld({ x: anchor.x, z: anchor.z, yaw }, off.across, off.along); return { x: a.x, z: a.z, yaw };
}
// where each actor is at t (platform-local metres, b forward): entering from the back of the deck before the start, seated, and at the lectern for the item they speak. Procedural: the seats are unknown (EPG-05).
const SEATS = { 'A-LAMON': [-3.4, -2.8], 'A-EVERETT': [-1.2, -2.8], 'A-LINCOLN': [1.0, -2.8], 'A-STOCKTON': [2.8, -2.8], 'A-BAUGHER': [4.0, -2.8] }, LECTERN = [0, -0.9], BACK = [0.5, -4.6];      // local metres on the deck (front edge b = 0); the seats are unknown (EPG-05): procedural
export function actorsAt(S, pw, t) {
  if (!pw.drawable) return [];
  const enter = pw.start - 8, out = [];
  for (const a of S.actors) {
    const seat = SEATS[a.id], item = pw.windows.find(w => w.who === a.id); let pos = seat, pose = 'sit', vis = true;
    if (t < enter) vis = false;
    else if (t < enter + 1.5) { const u = (t - enter) / 1.5; pos = [BACK[0] + (seat[0] - BACK[0]) * u, BACK[1] + (seat[1] - BACK[1]) * u]; pose = 'stand'; }
    if (vis && item && t >= item.from - 0.6 && t < item.to + 0.4) {
      const u = Math.min(1, Math.max(0, (t - (item.from - 0.6)) / 0.6)), v = Math.min(1, Math.max(0, (t - item.to) / 0.4)), k = Math.min(u, 1 - v);
      pos = [seat[0] + (LECTERN[0] - seat[0]) * k, seat[1] + (LECTERN[1] - seat[1]) * k]; pose = k >= 1 ? 'stand' : (k > 0 ? 'walk' : pose);
    }
    out.push({ id: a.id, name: a.name, a: pos[0], b: pos[1], pose, visible: vis });
  }
  return out;
}
// the deck of the platform, as an oriented box in the local frame (its front edge on b = 0, centred on a = 0)
export const deckOf = S => { const d = S.platform.size_m; return { a0: -d.width / 2, a1: d.width / 2, b0: -d.depth, b1: 0, height: d.height }; };

// ---- sound: delay is distance over the speed of sound (R06; audio3d/physics.mjs speedOfSound); the air temperature of the day is not established, so the delay is a range
export const soundDelayMs = (d, tC) => d / speedOfSound(tC) * 1000;
export function soundRange(S, d) { const T = S.sound.air_temperature_c, lo = soundDelayMs(d, T.max), hi = soundDelayMs(d, T.min); return { d, ms: [lo, hi], c: [speedOfSound(T.min), speedOfSound(T.max)] }; }
// the front-row seat: a generic audience member, eye height above the ground, facing the lectern
export function frontRowView(S, frame, groundY) {
  const F = S.front_row, p = toWorld(frame, LECTERN[0], F.distance_from_stand_m), y = groundY + F.eye_height_m, target = toWorld(frame, LECTERN[0], LECTERN[1]);
  return { x: p.x, z: p.z, y, yaw: faceYaw(p, target), pitch: 0.06, fov: 55 };
}
export const lecternWorld = (frame) => toWorld(frame, LECTERN[0], LECTERN[1]);
export const seatWorld = (frame, id) => { const s = SEATS[id]; return toWorld(frame, s[0], s[1]); };

// ---- cards: what a row or a state shows, in data (the panel renders it with the tier pill)
export function ledgerOf(S, ids) { const m = new Map(S.evidence.map(e => [e.id, e])); return (ids || []).map(i => m.get(i)).filter(Boolean); }
export const isMarked = o => !!(o && (o.tier === 'documented' || (o.marker && o.marker.length) || o.how || o.gap));

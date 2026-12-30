// Builds app/data/battery-guns.json: which battery of the order of battle (history/units.json) has a STATED gun count in the kit data (kit/artillery_batteries.json: 29 of 125 batteries, the PDF B.6.14 gap
// for the rest). The match is by the battery's printed name (normalised: ordinals, state abbreviations, spaces); a kit entry that joins two or more batteries ("3rd US F&K") or attaches another unit
// ("1st NY K with 11th NY attached") is NOT split between them (that would invent a count): it is listed under `combined` and no battery takes it. Nothing here chooses a default count.
//   node docs/battle-theatre/app/tools/build-guns.mjs        (BATTERY_GUNS_OUT=path writes elsewhere, used by the reproducibility test)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), BT = path.resolve(here, '../..');
const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const STATE = [[/new york/g, 'ny'], [/massachusetts/g, 'ma'], [/connecticut/g, 'ct'], [/new hampshire/g, 'nh'], [/pennsylvania/g, 'pa'], [/rhode island/g, 'ri'], [/maryland/g, 'md'], [/new jersey/g, 'nj'], [/\bw\.?\s?va\.?/g, 'wv'], [/\bmaine\b/g, 'me'], [/\bohio\b/g, 'oh'], [/\bmichigan\b/g, 'mi']];
export const normBattery = s => { let t = String(s).toLowerCase().replace(/[’']/g, '').replace(/independent/g, ''); for (const [re, to] of STATE) t = t.replace(re, to); return t.replace(/(\d+)(st|nd|rd|th)\b/g, '$1').replace(/[^a-z0-9]/g, ''); };

// The verified battery table (kit/verified_batteries.json, built from the Official Records and state volumes by tools/bt/kit_verified.py) as the layer adopts it (gate Q14.5): a battery (or a battalion leaf of the roster, whose row is in the `formations` block) whose table row is
// `verified` takes a gun count when ONE count lies inside the documented range of every date the table has in the states present or engaged (the same dates the gate compares). A count that differs by date
// (6, then 5, then 4) is not one number and the layer has no per-date gun count: such a battery is not adopted and keeps what it had. A conflict set (`alt` lines, status conflict) is never adopted, no default is chosen.
// The count drawn is the top of the common range (a point where the lines agree); the type is named only where the figures name or narrow it to one, else it stays open and `type_candidates` lists the allowed ones.
const GUN_STATES = ['present', 'engaged'];

// GUNS BY DATE (gate Q14.5, decision DEC-DELEG-K K7): kit/guns_by_date.json lists the batteries whose documented count is not one number for the whole battle. The layer holds, for such a battery, a SCHEDULE: the count
// the documented figures allow on each day (the top of the common range of every figure that covers the day: the same point rule as above), held unchanged between two documented days (marked `held`, inferred), and the
// dated transitions of the lines (lost, disabled, captured, detached, recovered) each with its evidence line id. A row whose documented figures disagree on a day (no count lies inside all of them), whose figures carry a time of
// day (the day-level schedule cannot place it), whose status is not verified, or that is not a unit of the roster is listed under `guns_by_date.unscheduled` with the reason and draws no guns: nothing is averaged or chosen.
// A battery whose sources conflict (status `conflict`) carries every alternative (the lines with an `alt` letter), selectable, and NO default; where every firing alternative states the same count the count is not in doubt and is drawn.
const D0 = Date.UTC(1863, 5, 1);
export const dayNum = (y, m, d) => Math.round((Date.UTC(y, m - 1, d) - D0) / 864e5);
export function spanOf(key) {                      // '1863-07-01', '1863-07-01/1863-07-03', '1863-07-01T11:00' -> { from, to, timed } in day numbers since 1863-06-01; 'undated' -> null
  const ds = [...String(key).matchAll(/(\d{4})-(\d\d)-(\d\d)/g)].map(m => dayNum(+m[1], +m[2], +m[3])); if (!ds.length) return null;
  return { from: ds[0], to: ds[ds.length - 1], timed: /T\d\d:\d\d/.test(String(key)) };
}
const TIER_RANK = { documented: 0, inferred: 1 };
// PRESENT decides the count, ENGAGED is a floor (gate Q14.5, triage Q14C): the guns engaged are a part of the guns present, never a rival estimate of the same number (a battalion with 13 guns present and 3 engaged
// has 13 guns on the field). A battery with at least one present figure is counted by its present figures only; its engaged figures bound the count from below (the drawn count is never fewer than the guns
// engaged). A battery with no present figure at all keeps the engaged figures as its counts, as before.
export const hasPresentFigure = b => Object.values((b && b.range_by_date) || {}).some(st => st && st.present);
export function scheduleOf(b) {
  const firing = [], floors = [], hasP = hasPresentFigure(b);
  for (const [k, st] of Object.entries(b.range_by_date || {})) {
    const rs = Object.entries(st).filter(([s]) => GUN_STATES.includes(s) && (!hasP || s === 'present')).map(([, v]) => v), eng = hasP && st.engaged ? [st.engaged] : [];
    if (eng.length) floors.push({ key: k, sp: spanOf(k), lo: Math.max(...eng.map(r => r.low)) });
    if (!rs.length) continue;
    const sp = spanOf(k); if (sp && sp.timed) return { gap: `a documented figure is stamped with a time of day (${k}); the day-level schedule cannot place it` };
    firing.push({ key: k, sp, lo: Math.min(...rs.map(r => r.low)), hi: Math.max(...rs.map(r => r.high)) });
  }
  const dated = firing.filter(f => f.sp); if (!dated.length) return { gap: `no dated figure in the states ${hasP ? 'present' : 'present or engaged'}` };
  const days = [...new Set(dated.flatMap(f => { const o = []; for (let d = f.sp.from; d <= f.sp.to; d++) o.push(d); return o; }))].sort((a, z) => a - z), perDay = [];
  for (const d of days) {
    const cover = firing.filter(f => !f.sp || (d >= f.sp.from && d <= f.sp.to)), lo = Math.max(...cover.map(f => f.lo)), hi = Math.min(...cover.map(f => f.hi));
    if (lo > hi) return { gap: `no count lies inside every documented figure of day ${d} (1863-06-01 + ${d} days): ${cover.map(f => `${f.key} ${f.lo === f.hi ? f.lo : f.lo + ' to ' + f.hi}`).join('; ')}` };
    const fl = floors.filter(f => !f.sp || (d >= f.sp.from && d <= f.sp.to)); if (fl.some(f => f.lo > hi)) return { gap: `an engaged figure of day ${d} (${fl.filter(f => f.lo > hi).map(f => `${f.key} ${f.lo}`).join('; ')}) exceeds the guns present (${hi} at most)` };
    perDay.push({ day: d, count: hi, range: [lo, hi], keys: cover.map(f => f.key) });
  }
  const lines = (b.guns || []).filter(g => GUN_STATES.includes(g.state) && g.total != null && !g.outside_scene && !g.part_of_total), steps = [];
  for (const p of perDay) {
    const last = steps[steps.length - 1]; if (last && last.count === p.count) { last.to_day = p.day; p.keys.forEach(k => { if (!last.keys.includes(k)) last.keys.push(k); }); continue; }
    steps.push({ from_day: p.day, to_day: p.day, count: p.count, keys: [...p.keys] });
  }
  for (const s of steps) {
    const own = lines.filter(g => s.keys.includes(g.as_of || 'undated') && !g.alt); s.evidence_ids = [...new Set(own.flatMap(g => g.evidence_ids || []))];
    s.tier = own.length && own.every(g => g.tier === 'documented') ? 'documented' : 'inferred'; s.from_min = s.from_day * 1440;
    s.basis = `the documented figures of ${s.from_day === s.to_day ? 'day' : 'days'} ${s.from_day}${s.to_day > s.from_day ? ' to ' + s.to_day : ''} (days since 1863-06-01) allow ${s.count} (the top of their common range); held unchanged until the next documented day (inferred)`;
  }
  const transitions = (b.guns || []).filter(g => !GUN_STATES.includes(g.state)).map(g => { const sp = spanOf(g.as_of || 'undated'); return { as_of: g.as_of || null, from_min: sp ? sp.from * 1440 : null, state: g.state, guns: g.total, scope: g.scope, tier: g.tier, alt: g.alt || null, evidence_ids: g.evidence_ids || [] }; })
    .sort((a, z) => (a.from_min ?? -1) - (z.from_min ?? -1) || String(a.state).localeCompare(z.state) || (a.guns ?? 0) - (z.guns ?? 0));
  const counts = steps.map(s => s.count);
  return { steps, transitions, peak: Math.max(...counts), least: Math.min(...counts), documented_days: days, tier: steps.every(s => s.tier === 'documented') ? 'documented' : 'inferred' };
}
// the alternatives of a conflict battery: one per lettered line, never merged, no default
export function alternativesOf(b) {
  const alts = (b.guns || []).filter(g => g.alt).map(g => ({ id: g.alt, as_of: g.as_of || null, state: g.state, total: g.total, scope: g.scope, tier: g.tier, printed: (g.pieces || []).map(p => p.printed).join(' + '), evidence_ids: g.evidence_ids || [] })).sort((a, z) => a.id.localeCompare(z.id));
  const common = (b.guns || []).filter(g => !g.alt).map(g => ({ as_of: g.as_of || null, state: g.state, total: g.total, scope: g.scope, tier: g.tier, evidence_ids: g.evidence_ids || [] }));
  // DEC-RECON-Q14-2: where NO alternative states a count of the guns present or engaged (the conflict is about guns lost or disabled: 1st OH K, one, one light 12-pounder, two pieces in the hands of the enemy), the count is not in doubt: it is the one the
  // common (unlettered) figures of the guns present or engaged state, and the alternatives stay carried, selectable, with no default, as the conflict of the losses.
  const firing = alts.filter(a => GUN_STATES.includes(a.state) && a.total != null), commonFiring = (b.guns || []).filter(g => !g.alt && !g.outside_scene && !g.part_of_total && GUN_STATES.includes(g.state) && g.total != null);
  const basisFiring = firing.length ? firing : commonFiring, totals = [...new Set(basisFiring.map(a => a.total))].sort((a, z) => a - z);
  return { default: null, selectable: true, alternatives: alts, common, firing_totals: totals, agree_on_count: basisFiring.length > 0 && totals.length === 1, ...(firing.length ? {} : { count_basis: 'common figures (no alternative states a count of the guns on the field; the alternatives are of guns lost or disabled)' }) };
}
export { scheduleCountAt } from '../src/history/guns-schedule.mjs';
// A printed entry that stands for ONE consolidated battery (Hunt: "Ricketts' (F and G, First Pennsylvania, six 3-inch)"; the roster has a unit for F and one for G) is held by the verified table once per member, every line and
// range bucket carrying `shared_with` (tools/bt/kit_verified.py, kit_shared_entries.py). The figure is the ENTRY's: the members together draw it once. The sources give no division between the members (Ricketts' report
// says only that Lieutenant Brockway of F and Lieutenant Fence of G "fought their sections"): the share of a member is the even split, the remainder to the first member (the rule the structure plan already uses for a
// combined kit entry), plausible-procedural and marked as such on the record; the entry's own figure stays documented.
// the record of one member of a shared entry: its share of the count, of the range and of every step of the schedule; the entry's figure, members and tiers are named on the record
function shareRecord(rec, members, id, hi, lo) {
  const k = members.length, at = members.indexOf(id), sh = n => entryShare(n, k, at), schedule = rec.schedule ? { ...rec.schedule, steps: rec.schedule.steps.map(st => ({ ...st, count: sh(st.count), entry_count: st.count })),
    transitions: rec.schedule.transitions.map(t => ({ ...t, entry_guns: t.guns, shared_with: members.filter(m => m !== id) })), peak: sh(rec.schedule.peak), least: sh(rec.schedule.least), entry_peak: rec.schedule.peak, entry_least: rec.schedule.least } : null;
  const one = rec.guns.length === 1 ? [{ ...rec.guns[0], count: sh(rec.guns[0].count) }] : [];                 // a single named type keeps its type at the member's count; several types cannot be divided without a choice: the type stays open
  const what = `${rec.guns_printed} (${hi === lo ? hi : `${lo} to ${hi}`} for the entry)`;
  return { ...rec, composition: null, total: sh(hi), range: [sh(lo), sh(hi)], guns: one, type_open: !one.length, tier: 'plausible-procedural', ...(schedule ? { schedule } : {}),
    shared_entry: { members, entry_total: hi, entry_range: [lo, hi], entry_tier: rec.count_tier, share: sh(hi), split: 'even, the remainder to the first member (order of the unit ids)', split_tier: 'plausible-procedural',
      basis: `the report prints ${what} ONCE for the consolidated battery of ${members.join(' and ')} (the evidence holds the line once for each); the members together draw the entry's figure, never a copy each. How the guns divide between the members is not stated in the record: this member's share of it is a plausible-procedural split, marked as such` },
    basis: `${rec.basis}. One figure for ${members.length} roster units (${members.join(', ')}): ${sh(hi)} of the entry's ${hi} are drawn for this unit (an even split, plausible-procedural; the entry's figure is documented)` };
}
// The composition of the count drawn BY CLASS, where the documented line lists every piece with its count (Pendleton: 4 ten-pounder Parrotts + 6 three-inch rifles + 6 Napoleons = 16): the pieces whose type is not
// settled keep their candidates (the three-inch rifle is the ordnance rifle or the Navy rifle). `guns` keeps only the resolved types (the world draws from it); the composition lets a printed count by class (the plan's
// "ten rifled guns") be compared without choosing a type. Null where the pieces do not add up to the count drawn.
export const compositionOf = (pieces, total) => { const ps = (pieces || []).map(p => ({ count: p.count, type_id: p.type_id || null, type_candidates: p.type_candidates || [], printed: p.printed })); return ps.length && ps.every(p => Number.isInteger(p.count) && p.count > 0 && (p.type_id || p.type_candidates.length)) && ps.reduce((n, p) => n + p.count, 0) === total ? ps : null; };
// A figure the record states WITHOUT a date for guns PRESENT (Pendleton's "Artillery in the Army of Northern Virginia, after Gettysburg": what a battalion HAS after the campaign, its losses subtracted) is not a count of the
// guns on the field on the battle days. Where a dated battalion figure of the battle days (1-3 July) says another count the two are a source conflict: carried as selectable alternatives with NO default and no guns
// drawn (Law cl. 6). A section is a part of its battalion and a date outside the battle is another day: neither is a rival count. Review of f573c7bc (Garnett: has 11 after 2 guns captured near Falling Waters and 2 turned
// over; his own report: nine rifled pieces and "the remaining six guns ... upon the field", 15).
const BATTLE_DAYS = [dayNum(1863, 7, 1), dayNum(1863, 7, 3)];
export function presentDisagreement(b) {
  const ls = ((b && b.guns) || []).filter(g => g.state === 'present' && Number.isInteger(g.total) && g.scope !== 'section' && !g.alt);
  const und = ls.filter(g => !g.as_of), dat = ls.filter(g => { const sp = g.as_of && spanOf(g.as_of); return sp && sp.from <= BATTLE_DAYS[1] && sp.to >= BATTLE_DAYS[0]; });
  if (!und.some(u => dat.some(d => d.total !== u.total))) return null;
  const used = [...und, ...dat], alternatives = used.map((g, i) => ({ id: (g.evidence_ids || [])[0] || `P${i + 1}`, as_of: g.as_of || null, state: g.state, total: g.total, scope: g.scope, tier: g.tier, printed: (g.pieces || []).map(p => p.printed).join(' + '), evidence_ids: g.evidence_ids || [] })).sort((a, z) => a.total - z.total || String(a.id).localeCompare(z.id));
  return { totals: [...new Set(used.map(g => g.total))].sort((a, z) => a - z), alternatives };
}
// DEC-RECON-Q14-2 (RQ-GUN-FORMATION): a formation that is a leaf of the roster (no batteries under it) and whose row carries the marked formation reconstruction draws its printed total at the formation
export const isFormationDrawn = f => !!f && (f.reconstructions || []).some(r => r.rule === 'RQ-GUN-FORMATION');
export const entryShare = (total, k, at) => Math.floor(total / k) + (at < total % k ? 1 : 0);
const sharedMembers = (b, id) => [...new Set([id, ...(b.guns || []).flatMap(g => g.shared_with || [])])].sort();
export function verifiedGuns(vb, hist, kitMatched = [], gbd = null, report = null) {
  const kitBy = new Map(kitMatched.map(m => [m.history, m])), rows = (gbd && gbd.batteries) || {}, ids = new Set(hist.map(u => u.id));
  const out = [], rep = report || { scheduled: [], alternatives: [], unscheduled: [], single_count: [] }, skip = (id, reason) => { if (rows[id]) rep.unscheduled.push({ id, reason }); };
  for (const u of hist) {
    const fr = (vb.formations || {})[u.id], b = (vb.batteries || {})[u.id] || (u.level === 'artillery_battalion' || isFormationDrawn(fr) ? fr : null);       // a battalion of the roster that has no batteries of its own is a leaf: its row is in the table's `formations` block
    const alt = b && b.status === 'conflict' && rows[u.id] ? alternativesOf(b) : null;
    const isShared = !!b && (b.guns || []).some(g => g.shared_with && g.shared_with.length), members = isShared ? sharedMembers(b, u.id).filter(m => ids.has(m)) : [u.id];
    if (!b || (b.status !== 'verified' && b.status !== 'inferred' && !alt) || b.unverified || !Object.keys(b.range_by_date || {}).length) { if (b && rows[u.id]) skip(u.id, `the verified table gives status ${b.status}${b.unverified ? ' (unverified)' : ''} with no verified count`); continue; }
    const pd = !alt && rows[u.id] ? presentDisagreement(b) : null;
    if (pd) {                                           // the undated present figure and a dated battalion figure of the battle days disagree: both stay, selectable, no default; the layer draws no guns until one is selected
      rep.alternatives.push({ id: u.id, name: u.name, default: null, selectable: true, alternatives: pd.alternatives, common: [], firing_totals: pd.totals, agree_on_count: false, basis: 'an undated figure of the guns present (a count after the campaign) disagrees with a dated battalion figure of the battle days' });
      skip(u.id, `the figures of the guns present disagree (${pd.alternatives.map(a => `${a.total}: ${a.as_of ? 'dated ' + a.as_of : 'undated'}, ${a.tier}`).join('; ')}): every position is carried, selectable, with no default (the layer draws no guns until one is selected)`); continue;
    }
    let lo = -Infinity, hi = Infinity, used = 0, floor = 0; const dates = {}, hasP = hasPresentFigure(b);
    for (const [d, st] of Object.entries(b.range_by_date)) {
      if (hasP && st.engaged) floor = Math.max(floor, st.engaged.low);                           // engaged is a part of present: a floor under the count, never a rival figure (see scheduleOf)
      const rs = Object.entries(st).filter(([k]) => GUN_STATES.includes(k) && (!hasP || k === 'present')).map(([, v]) => v);
      if (!rs.length) continue;
      used++; const a = Math.min(...rs.map(r => r.low)), z = Math.max(...rs.map(r => r.high));
      dates[d] = [a, z]; lo = Math.max(lo, a); hi = Math.min(hi, z);
    }
    if (used && floor > hi && lo <= hi) { skip(u.id, `an engaged figure (${floor}) exceeds the guns present (${hi} at most): no count is drawn`); continue; }
    if (alt) {                                          // a conflict set: every alternative stays selectable, no default; adopted only where every firing alternative states one count
      rep.alternatives.push({ id: u.id, name: u.name, ...alt });
      if (!alt.agree_on_count) { skip(u.id, `the sources conflict on the count (${alt.firing_totals.length ? 'alternatives state ' + alt.firing_totals.join(' or ') : 'no alternative states a firing count'}): every alternative is carried, selectable, with no default (the layer draws no guns until one is selected)`); continue; }
      if (!used || lo > hi || lo !== hi || lo !== alt.firing_totals[0]) { skip(u.id, 'the alternatives agree on a count but the figures of the other dates do not lie inside it'); continue; }
    }
    const sched = rows[u.id] ? scheduleOf(b) : null;
    let scheduled = false;
    if (!used || lo > hi) {                             // no single count lies inside every date: the per-date schedule, where the documented figures allow one count on every day
      if (!sched || sched.gap) { skip(u.id, sched ? sched.gap : 'no figure in the states present or engaged'); continue; }
      hi = sched.peak; lo = sched.least; scheduled = true;
    }
    // THE TIER OF THE COUNT (DEC-GUNS-INFERRED-1): the count drawn is the top of the common range of the figures of the states present (or engaged), so it is as strong as the WEAKEST of those lines. All of them documented, and the row
    // `verified` (or a conflict set): the count is documented, as before. Any of them inferred (the unit, the day or the figure is read from the page's context, not printed in the quoted words) or the row's own status `inferred`: the
    // count is still drawn (Law cl. 3: the strongest evidence-based reconstruction, marked), but it is tier inferred end to end and never documented. The figure is the one the report prints; no number is added or chosen.
    const fireAll = (b.guns || []).filter(f => GUN_STATES.includes(f.state) && (alt || !f.alt) && !f.outside_scene && !f.part_of_total), contrib = fireAll.filter(f => !hasP || f.state === 'present');
    // documented where the DOCUMENTED figures alone give the count drawn (an inferred line that agrees adds nothing and takes nothing away); inferred where the count depends on an inferred figure (the documented figures alone state another count, or none)
    const docBy = {}; for (const f of contrib) if (f.tier === 'documented' && Number.isInteger(f.total)) { const k = f.as_of || 'undated', r = docBy[k] || (docBy[k] = [f.total, f.total]); r[0] = Math.min(r[0], f.total); r[1] = Math.max(r[1], f.total); }
    const dRanges = Object.values(docBy), docHi = dRanges.length ? Math.min(...dRanges.map(r => r[1])) : null, docLo = dRanges.length ? Math.max(...dRanges.map(r => r[0])) : null;
    const countTier = (b.status === 'verified' || alt) && (scheduled ? sched.tier === 'documented' : dRanges.length && docLo <= docHi && docHi === hi) ? 'documented' : 'inferred';
    const lines = countTier === 'documented' ? fireAll.filter(f => f.tier === 'documented') : fireAll.filter(f => Number.isInteger(f.total));
    if (!lines.length || (!alt && (b.guns || []).some(f => f.alt && GUN_STATES.includes(f.state)))) { skip(u.id, 'no line in the states present or engaged states the count'); continue; }
    if (scheduled && !lines.some(f => f.total === hi)) { skip(u.id, `the peak count ${hi} of the schedule is stated by no documented line`); continue; }
    const last = [...lines].reverse().find(f => f.total === hi) || lines[lines.length - 1];          // the latest documented line that states the count drawn: its pieces name the types
    const cand = [...new Set((b.guns || []).flatMap(f => (f.pieces || []).flatMap(p => p.type_candidates || [])))].sort();
    let guns = last.pieces.map(p => ({ count: p.count, type_id: p.type_id || ((p.type_candidates || []).length === 1 ? p.type_candidates[0] : null), printed_type: p.printed }));
    if (guns.some(g => !g.type_id || !Number.isInteger(g.count)) || guns.reduce((n, g) => n + g.count, 0) !== hi) {
      const k = kitBy.get(u.id);                       // the kit's stated types stand where the verified figures allow them and agree with the count; otherwise the type stays open
      guns = k && k.total === hi && k.guns.length && k.guns.every(g => g.type_id && cand.includes(g.type_id) && Number.isInteger(g.count)) ? k.guns.map(g => ({ ...g })) : [];
    }
    const inferredIds = countTier === 'inferred' ? [...new Set(contrib.filter(f => f.tier !== 'documented').flatMap(f => f.evidence_ids || []))] : [];
    if (countTier === 'inferred' && !contrib.some(f => { const sp = f.as_of && spanOf(f.as_of); return !f.as_of || (sp && sp.from <= BATTLE_DAYS[1] && sp.to >= BATTLE_DAYS[0]); })) { skip(u.id, `the inferred figures are all dated outside 1 to 3 July (${contrib.map(f => f.as_of).join(', ')}): no count of the battle days, nothing is drawn`); continue; }
    const pieces = last.pieces, schedule = sched && !sched.gap && sched.steps.length ? { steps: sched.steps, transitions: sched.transitions, peak: sched.peak, least: sched.least, documented_days: sched.documented_days, tier: sched.tier,
      held_basis: 'between two documented days the count is held unchanged (inferred); before the first documented day the first count holds' } : null;
    if (sched && !sched.gap) rep.scheduled.push({ id: u.id, name: u.name, steps: sched.steps.map(s => [s.from_day, s.count]), transitions: sched.transitions.length, per_date: scheduled });
    else if (rows[u.id] && !alt) (rep.single_count = rep.single_count || []).push({ id: u.id, name: u.name, count: hi, reason: `kit/guns_by_date.json lists the battery, but its present figures agree on one count (${hi}) once the guns engaged are read as a part of the guns present${sched && sched.gap ? ' (the day-level schedule has no dated present figure: ' + sched.gap + ')' : ''}: it is drawn with that count for the whole battle, no schedule is needed` });
    const basisOf = what => scheduled ? `${what} by date: the count changes on the dates of the figures (${sched.steps.map(s => `${s.count} from day ${s.from_day}`).join(', ')}; days since 1863-06-01); the most drawn at once is ${hi}`
      : `${what}: one count (${lo === hi ? hi : `${lo} to ${hi}, the top is drawn`}) lies inside the figures of all ${used} date(s) in the states ${hasP ? 'present (the guns engaged, at least ' + floor + ', are a part of them)' : 'present or engaged'}${alt ? '; the sources conflict on the wording of the figure (' + alt.alternatives.map(a => a.id).join(', ') + ') but every alternative states this count' : ''}`;
    const rec = { history: u.id, history_name: u.name, total: hi, range: [lo, hi], guns, type_open: !guns.length, type_candidates: cand,
      guns_printed: pieces.map(p => p.printed).join(' + '), tier: countTier, count_tier: countTier, ...(inferredIds.length ? { inferred_lines: inferredIds } : {}), weak_source: false, dates,
      source_keys: [...new Set(lines.map(f => (f.cite || {}).source_id).filter(Boolean))].sort(), evidence_ids: lines.map(f => f.evidence_ids[0]).filter(Boolean),
      ...(schedule ? { schedule } : {}), ...(alt ? { conflict_alternatives: { default: null, selectable: true, agree_on_count: true, alternatives: alt.alternatives } } : {}),
      ...(floor ? { engaged_floor: floor } : {}),
      composition: compositionOf(pieces, hi),
      basis: countTier === 'inferred' ? `INFERRED, not documented: ${basisOf('in the verified battery table')}. The figure is the one the report prints; the evidence line(s) ${inferredIds.join(', ') || '(the row status is inferred)'} are tier inferred (the unit, the day or the count is read from the page's context, not printed in the quoted words), so the count is drawn and marked inferred end to end; no number is added or chosen`
        : basisOf('documented in the verified battery table') };
    // DEC-RECON-Q14-2: a row whose date, scope or place of figure was read again (tools/bt/recon_q14_guns.py) says so on the record: the statement begins "RECONSTRUCTED, not documented", the rule and the register entry are named
    if ((b.reconstructions || []).length) {
      rec.reconstructions = b.reconstructions.map(r => ({ id: r.id, rule: r.rule, tier: r.tier, statement: r.statement, ...(r.split_by_battery ? { total: r.total, split_by_battery: r.split_by_battery, split_rule: r.split_rule } : {}) }));
      rec.basis = `${rec.reconstructions.map(r => r.statement).join(' ')} ${rec.basis}`;
      if (rec.reconstructions.some(r => r.tier === 'plausible-procedural')) rec.tier = 'plausible-procedural';
    }
    out.push(members.length > 1 ? shareRecord(rec, members, u.id, hi, lo) : rec);
  }
  return out;
}

// the report of the per-date layer: which batteries carry a schedule, which carry alternatives, which are left out and why (every row of kit/guns_by_date.json is accounted for)
function gbdReport(gbd, rep, units) {
  const ids = new Set(units.map(u => u.id)), seen = new Set([...rep.scheduled.map(r => r.id), ...rep.unscheduled.map(r => r.id), ...(rep.single_count || []).map(r => r.id)]), un = [...rep.unscheduled];
  for (const id of Object.keys(gbd.batteries || {}).sort()) if (!seen.has(id)) un.push({ id, reason: ids.has(id) ? 'a formation or battery of the roster that the layer does not draw guns for (not a leaf battery)' : 'not a unit of the roster (history/units.json): the verified table holds the row but the order of battle has no such battery' });
  const by = (a, z) => a.id.localeCompare(z.id);
  return { rows: Object.keys(gbd.batteries || {}).length, basis: 'kit/guns_by_date.json (DEC-DELEG-K K7)', scheduled: rep.scheduled.sort(by), single_count: (rep.single_count || []).sort(by), alternatives: rep.alternatives.sort(by).map(a => ({ id: a.id, name: a.name, default: null, selectable: true, agree_on_count: a.agree_on_count, firing_totals: a.firing_totals, alternatives: a.alternatives })), unscheduled: un.sort(by) };
}

// The rounds a battery of the roster is documented to have fired (app/data/ordnance-expenditure.json, built by tools/bt/build_expenditure.py from the accepted ammunition lines of the kit evidence; gate Q14.6):
// a fire plan of the product stops at the figure. A battery whose lines overlap has no total and is left out (the Instruction's allowance applies to it).
// the printed expenditure BY KIND of round (gun-stock.mjs: a piece fires no more of a kind than its share of what the report prints): only when every line of the battery prints its kinds, summed over the lines (a line with no kinds would make the sum a lower bound)
function byTypeOf(lines) {
  if (!lines.length || !lines.every(l => l.by_type && Object.keys(l.by_type).length)) return {};
  const t = {}; for (const l of lines) for (const [k, n] of Object.entries(l.by_type)) t[k] = (t[k] || 0) + n;
  return { by_type: Object.fromEntries(Object.entries(t).sort(([a], [z]) => a.localeCompare(z))) };
}
function expenditureOf() {
  const f = path.join(BT, 'app/data/ordnance-expenditure.json'); if (!fs.existsSync(f)) return {};
  const out = {}; for (const [u, b] of Object.entries(J('app/data/ordnance-expenditure.json').batteries || {}).sort(([a], [z]) => a.localeCompare(z))) if (Number.isInteger(b.rounds_expended)) out[u] = { rounds: b.rounds_expended, basis: b.basis, evidence_ids: b.lines.map(l => l.evidence_id), ...byTypeOf(b.lines) };
  return out;
}

export function build() {
  const ab = J('kit/artillery_batteries.json'), units = J('history/units.json').units;
  const hist = units.filter(u => u.arm === 'artillery' && u.level === 'battery'), byNorm = new Map();
  const parents = new Set(units.map(u => u.parent)), vbF = (fs.existsSync(path.join(BT, 'kit/verified_batteries.json')) ? J('kit/verified_batteries.json') : { formations: {} }).formations || {},
    leafBattalions = units.filter(u => u.arm === 'artillery' && !parents.has(u.id) && (u.level === 'artillery_battalion' || isFormationDrawn(vbF[u.id])));
  for (const u of hist) { const k = normBattery(u.name); if (!byNorm.has(k)) byNorm.set(k, []); byNorm.get(k).push(u); }
  const vbDoc = fs.existsSync(path.join(BT, 'kit/verified_batteries.json')) ? J('kit/verified_batteries.json') : { batteries: {} };
  const gbd = fs.existsSync(path.join(BT, 'kit/guns_by_date.json')) ? J('kit/guns_by_date.json') : { batteries: {} }, gbdRep = { scheduled: [], alternatives: [], unscheduled: [], single_count: [] };
  const stated = Object.values(ab.batteries).filter(b => String(b.guns_status).startsWith('stated')), matched = [], combined = [], unmatched = [];
  for (const b of stated) {
    const total = b.guns.reduce((s, g) => s + (Number.isInteger(g.count) ? g.count : 0), 0), counted = b.guns.length && b.guns.every(g => Number.isInteger(g.count) && g.count > 0);
    const rec = { kit: b.id, kit_name: b.name, guns: b.guns.map(g => ({ count: g.count ?? null, type_id: g.type_id ?? null, printed_type: g.printed_type })), guns_printed: b.guns_printed, total: counted ? total : null, tier: b.tier, weak_source: !!b.weak_source, source_keys: b.source_keys, conflicts: b.conflicts || [], notes: b.notes || null };
    if (/&| with |attached/i.test(b.name)) {          // a combined entry: find the history batteries it joins, to say which ones are left without a count
      const parts = b.name.replace(/ with .*$/i, '').split(/\s*&\s*/), lead = parts[0].trim().split(/\s+/), prefix = lead.slice(0, -1).join(' ');
      const members = hist.filter(u => parts.some((p, i) => normBattery(i === 0 ? p : `${prefix} ${p}`) === normBattery(u.name)));
      combined.push({ ...rec, history: members.map(u => u.id), reason: `the kit entry “${b.name}” joins or attaches more than one battery; the printed count belongs to the entry and is not split between batteries` }); continue;
    }
    const hit = byNorm.get(normBattery(b.name));
    if (hit && hit.length === 1) matched.push({ history: hit[0].id, history_name: hit[0].name, status: counted ? 'stated' : 'type_only', ...rec });
    else unmatched.push({ ...rec, reason: hit ? `${hit.length} batteries of the roster carry that name` : 'no battery of that name in history/units.json (the order of battle has no such unit or the name differs)' });
  }
  const counts = verifiedGuns(vbDoc, [...hist, ...leafBattalions], matched, gbd, gbdRep).sort((a, b) => a.history.localeCompare(b.history));
  return {
    version: 1,
    _doc: 'Gun counts as STATED in the kit data (PDF B.6.14), keyed to the batteries of the order of battle. A battery not listed here has no stated gun count and is drawn without guns (its card says so); no default count (the 4-gun Confederate default of the PDF is a total check only) is ever applied.',
    kit_counts: { batteries_in_kit: Object.keys(ab.batteries).length, with_stated_guns: stated.length },
    matched: matched.sort((a, b) => a.history.localeCompare(b.history)), combined, unmatched,
    verified: counts.filter(r => r.count_tier === 'documented'),
    inferred: counts.filter(r => r.count_tier === 'inferred'),
    guns_by_date: gbdReport(gbd, gbdRep, units),
    expenditure: expenditureOf(),
    detachment: { crew_per_piece: 9, basis: 'the printed manuals’ detachment: gunner and Nos. 1-7, chief of caisson ninth (kit/KIT-NOTES.md section 4 item 11; drill/drill_artillery.json); the PDF’s “eight at the piece” leaves the chief of caisson with the caisson', tier: 'documented', source_keys: ['FIELDART-1863'], limbers_behind_m: [10, 15], limbers_note: 'PDF B.6.14.9 inferred 10-15 yd behind; the manual puts the limber end-of-pole 6 yd from the trail handspike when unlimbered (inferred, weak)', teams: { teams_per_gun: 2, horses_per_team: 6, drivers_per_team: 3 } },
  };
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const out = process.env.BATTERY_GUNS_OUT || path.join(BT, 'app/data/battery-guns.json'), doc = build();
  if (process.argv.includes('--check')) {            // exit 1 when the checked-in data is not what the builder gives from the kit tables
    const same = fs.existsSync(out) && fs.readFileSync(out, 'utf8') === JSON.stringify(doc, null, 1) + '\n';
    console.log(same ? `battery-guns.json is current (${doc.verified.length} batteries adopt a documented count, ${doc.inferred.length} an inferred one)` : 'battery-guns.json is stale: run node docs/battle-theatre/app/tools/build-guns.mjs');
    process.exit(same ? 0 : 1);
  }
  fs.writeFileSync(out, JSON.stringify(doc, null, 1) + '\n');
  console.log(`${doc.verified.length} batteries adopt a documented count and ${doc.inferred.length} an inferred one; stated ${doc.kit_counts.with_stated_guns} of ${doc.kit_counts.batteries_in_kit} kit batteries: ${doc.matched.length} matched to one battery of the roster, ${doc.combined.length} combined entries, ${doc.unmatched.length} unmatched -> ${out}`);
  for (const u of doc.unmatched) console.log('  unmatched:', u.kit, '|', u.reason);
  for (const c of doc.combined) console.log('  combined:', c.kit, '->', c.history.join(', ') || '(none found)');
}

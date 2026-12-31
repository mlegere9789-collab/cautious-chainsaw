// Node tests (no browser) of guns by date (gate Q14.5, DEC-DELEG-K K7) and of the crew size as a selectable value (gate Q14.7): the schedule maker, the layer record, the world, the stage, the crowd driver.
//   node --test docs/battle-theatre/app/tests/guns-by-date.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits, CREW_POSTS, CREW_SIZES, CREW_DEFAULT, crewPostsOf } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { scheduleOf, alternativesOf, spanOf, build as buildGuns } from '../tools/build-guns.mjs';
import { gunsOnField } from '../src/history/guns-schedule.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const row = (rb, guns = []) => ({ range_by_date: rb, guns });
const r = (low, high = low) => ({ low, high, lines: 1 });

test('scheduleOf: the count of a day is the top of the common range of every figure that covers it; it changes only on a documented day and is held between (inferred)', () => {
  const s = scheduleOf(row({ '1863-07-01': { present: r(4) }, '1863-07-03': { present: r(3) } }));
  assert.deepEqual(s.steps.map(x => [x.from_day, x.count]), [[30, 4], [32, 3]]); assert.equal(s.peak, 4); assert.equal(s.least, 3); assert.deepEqual(s.documented_days, [30, 32]);
  const t = scheduleOf(row({ '1863-07-01': { present: r(5, 6) }, '1863-07-01/1863-07-03': { engaged: r(4, 6) } }));
  assert.deepEqual(t.steps.map(x => [x.from_day, x.count]), [[30, 6]], 'a range is not averaged: the top of the common range');
  assert.equal(scheduleOf(row({ '1863-07-01': { present: r(5, 6) }, '1863-07-02': { present: r(4) } })).steps.length, 2);
});
test('scheduleOf: figures that disagree on a day give no schedule (nothing is chosen); a time-of-day figure and a row with no dated figure give none either', () => {
  const g = scheduleOf(row({ undated: { present: r(16) }, '1863-06-05': { present: r(13) } })); assert.ok(g.gap && /no count lies inside every documented figure/.test(g.gap), g.gap);
  assert.ok(scheduleOf(row({ '1863-07-01T11:00': { present: r(4) } })).gap.includes('time of day'));
  assert.ok(scheduleOf(row({ undated: { present: r(6) } })).gap);
  const u = scheduleOf(row({ undated: { present: r(6) }, '1863-07-01': { present: r(5, 6) }, '1863-07-02': { present: r(6) } })); assert.deepEqual(u.steps.map(x => x.count), [6], 'an undated figure holds on every day');
});
test('scheduleOf: lost, disabled, captured, detached, recovered lines are dated transitions with their evidence line ids; they are not subtracted from the figures', () => {
  const guns = [{ as_of: '1863-07-01', state: 'lost', scope: 'battery', total: 1, tier: 'documented', evidence_ids: ['e:1'] }, { as_of: '1863-07-01', state: 'present', total: 6, tier: 'documented', evidence_ids: ['e:2'] }, { as_of: '1863-07-03', state: 'present', total: 4, tier: 'documented', evidence_ids: ['e:3'] }];
  const s = scheduleOf(row({ '1863-07-01': { lost: r(1), present: r(6) }, '1863-07-03': { present: r(4) } }, guns));
  assert.deepEqual(s.transitions.map(t => [t.state, t.guns, t.evidence_ids, t.from_min]), [['lost', 1, ['e:1'], 30 * 1440]]); assert.deepEqual(s.steps.map(x => [x.count, x.evidence_ids, x.tier]), [[6, ['e:2'], 'documented'], [4, ['e:3'], 'documented']]);
});
test('alternativesOf: every lettered line is an alternative, no default; the count is not in doubt only where every firing alternative states it', () => {
  const a = alternativesOf({ guns: [{ alt: 'A', state: 'present', total: 6, as_of: '1863-07-01', evidence_ids: ['x:1'], pieces: [{ printed: 'six' }] }, { alt: 'B', state: 'present', total: 6, as_of: '1863-07-01', evidence_ids: ['x:2'], pieces: [] }] });
  assert.equal(a.default, null); assert.equal(a.selectable, true); assert.equal(a.agree_on_count, true); assert.deepEqual(a.alternatives.map(x => x.id), ['A', 'B']);
  assert.equal(alternativesOf({ guns: [{ alt: 'A', state: 'present', total: 4 }, { alt: 'B', state: 'present', total: 6 }] }).agree_on_count, false);
  assert.deepEqual(spanOf('1863-07-01/1863-07-03'), { from: 30, to: 32, timed: false }); assert.equal(spanOf('undated'), null);
});

const gbd = J('kit/guns_by_date.json'), bgFile = J('app/data/battery-guns.json');
test('the data: battery-guns.json is what the builder gives; every row of kit/guns_by_date.json is accounted for as scheduled, carried as alternatives or left out with a reason', () => {
  assert.deepEqual(buildGuns(), bgFile, 'run node docs/battle-theatre/app/tools/build-guns.mjs');
  const G = bgFile.guns_by_date, ids = new Set([...G.scheduled.map(x => x.id), ...G.single_count.map(x => x.id), ...G.alternatives.map(x => x.id), ...G.unscheduled.map(x => x.id)]);
  assert.equal(G.rows, Object.keys(gbd.batteries).length); for (const id of Object.keys(gbd.batteries)) assert.ok(ids.has(id), id);
  for (const x of G.unscheduled) assert.ok(x.reason && x.reason.length > 20, x.id);
  for (const a of G.alternatives) { assert.equal(a.default, null, a.id); assert.equal(a.selectable, true); assert.ok(a.alternatives.length >= 2 && a.alternatives.every(z => z.evidence_ids.length), a.id); }
});
test('the data: the batteries whose count changes by date carry the schedule and its evidence; a conflict battery whose alternatives differ draws nothing', () => {
  // DEC-GUNS-INFERRED-1: a count whose lines are tier inferred is drawn from `inferred`, never `verified` (documented); both arrays are the adopted counts
  const v = new Map([...bgFile.verified, ...bgFile.inferred].map(x => [x.history, x])), d13 = v.get('us-11c-art-13ny'), nyl = v.get('us-1c-art-1nyl');
  assert.deepEqual(d13.schedule.steps.map(s => [s.from_min / 1440, s.count]), [[30, 4], [31, 3]]); assert.equal(d13.total, 4); assert.ok(d13.schedule.steps.every(s => s.evidence_ids.length && s.tier === 'inferred')); assert.equal(d13.tier, 'inferred'); assert.ok(bgFile.inferred.some(x => x.history === 'us-11c-art-13ny'), '13th NY: Osborn and Hunt lines of tier inferred (the day is read from the sequence of the report), so the steps are inferred (they were documented before the post-FP10 demotions)');
  assert.deepEqual(nyl.schedule.steps.map(s => [s.from_min / 1440, s.count]), [[30, 6], [32, 4]]); const lost = nyl.schedule.transitions.find(t => t.state === 'lost'); assert.ok(lost && lost.guns === 1 && lost.evidence_ids.length, 'the lost gun of 1 July with its evidence line');
  for (const id of ['us-11c-art-4usg', 'us-1c-art-2me', 'us-2c-art-1nyb', 'us-art-reserve-mcgilvery-9ma']) assert.ok(!v.has(id), id + ' has conflicting counts: not adopted, no default');
  // DEC-RECON-Q14-2: the conflict of the 1st Ohio K is of GUNS LOST (one, one light 12-pounder, two pieces); no alternative states a count of the guns present, the common figure (four light 12-pounders) does: four is drawn, marked inferred, and the three alternatives of the loss stay listed, selectable, with no default
  assert.equal(v.get('us-11c-art-1ohk').total, 4); assert.equal(v.get('us-11c-art-1ohk').tier, 'inferred'); assert.equal(v.get('us-11c-art-1ohk').conflict_alternatives.default, null); assert.deepEqual(v.get('us-11c-art-1ohk').conflict_alternatives.alternatives.map(z => z.total), [1, 1, 2]);
  assert.ok(v.has('us-11c-art-1ohi') && v.get('us-11c-art-1ohi').conflict_alternatives.default === null, 'both alternatives of 1st Ohio I state six: six is drawn and the alternatives stay listed');
});

const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'x', choices: {}, optionText: {} });
const ix = id => L.units.findIndex(u => u.id === id);
test('the layer: a scheduled battery states its peak count, its steps and transitions; a conflict battery carries alternatives and no default; gunsFor(id, alt) is what the layer would hold if that alternative were chosen', () => {
  const u = L.units[ix('us-11c-art-13ny')]; assert.equal(u.guns.count, 4); assert.deepEqual(u.guns.schedule.steps.map(s => [s.from_min / 1440, s.count]), [[30, 4], [31, 3]]);
  const c = L.units[ix('us-11c-art-1ohk')]; assert.equal(c.guns.status, 'drawn');      // round 17 (DEC-RECON-ARRIVALS-2): the battery is drawn now (a road, CF-ROAD-11C-ARTY); every alternative states the one count (4, inferred), so its guns are drawn, marked inferred; before: 'not_drawn' because the battery was not drawn
   assert.equal(c.guns.alternatives.default, null); assert.equal(c.guns.alternatives.selectable, true);
  const alts = c.guns.alternatives.alternatives.map(a => a.id); assert.ok(alts.length >= 2);
  const p = L.gunsFor('us-11c-art-4usg', 'A'), q = L.gunsFor('us-11c-art-4usg', 'B'); assert.equal(p.count, 6); assert.equal(q.count, 4); assert.equal(L.units[ix('us-11c-art-4usg')].guns.count ?? null, null, 'choosing is the viewer\'s: the layer itself holds none');
  assert.equal(L.gunsFor('us-11c-art-4usg', 'Z'), null);
});
test('the world and the stage: the guns of a battery with a schedule are on the field while the count is above their number (1st New York Light: six guns on 1 July, four on 3 July)', () => {
  const id = 'us-1c-art-1nyl', i = ix(id), w = world.units[i]; assert.deepEqual(w.gunSteps, [[30 * 1440, 6], [32 * 1440, 4]]); assert.equal(w.guns, 6);
  const crews = world.extra.map((e, k) => [e, world.units.length - world.extra.length + k]).filter(([e]) => e.parent === i); assert.deepEqual(crews.map(([e]) => e.k), [0, 1, 2, 3, 4, 5]);
  assert.equal(gunsOnField(w.gunSteps, 30 * 1440 + 600), 6); assert.equal(gunsOnField(w.gunSteps, 32 * 1440 + 1), 4); assert.equal(gunsOnField(w.gunSteps, 5), 6, 'before the first documented day the first count holds');
  const on = t => { stage.apply(t); return stage.present[i] === 1 ? crews.map(([, ui]) => stage.present[ui] === 1 && stage.gunLive[ui] === 1 ? 1 : 0) : null; };      // a piece is on the field when its detachment is drawn and the schedule has it; the men of a piece that leaves stay drawn (strength one-to-one, Q01.6)
  const men = t => { stage.apply(t); return stage.present[i] === 1 ? crews.map(([, ui]) => stage.present[ui]) : null; };
  const seen = []; for (const t of [30 * 1440 + 14 * 60, 31 * 1440 + 12 * 60, 32 * 1440 + 8 * 60, 32 * 1440 + 14 * 60]) seen.push(on(t));
  assert.ok(seen.some(x => x), 'the battery is on the field at one of the probes'); for (const [k, x] of seen.entries()) if (x) assert.deepEqual(x, k < 2 ? [1, 1, 1, 1, 1, 1] : [1, 1, 1, 1, 0, 0], 'probe ' + k);
  for (const t of [32 * 1440 + 8 * 60, 32 * 1440 + 14 * 60]) { const m = men(t); if (m) assert.deepEqual(m, [1, 1, 1, 1, 1, 1], 'the nine men of a piece that has left the field stay drawn'); }
});
test('the crowd driver: the piece that is off the field serves nothing (no shot of a gun that is not there); the pieces that stay keep their fire plan', () => {
  const i = ix('us-1c-art-1nyl'), skeleton = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/figures3d/skeleton.json'), 'utf8')),
    fires = Object.create(stage); fires.unitSegments = () => [{ t0: 30 * 86400 + 8 * 3600, activity: 'fire', speed: 0, night: false }];      // the battery opens fire on 1 July 08:00 and has no end (the default scenario has no engagement of this battery)
  const D = new CrowdAnim({ skeleton, world, layer: L, stage: fires });
  const base = world.units.length - world.extra.length, segsOf = k => D._segsOf(base + world.extra.findIndex(e => e.parent === i && e.k === k)), day3 = 32 * 1440 * 60;
  for (const k of [4, 5]) { const segs = segsOf(k); assert.ok(!segs.some(s => s.activity === 'serve_guns' && s.t0 >= day3), `gun ${k + 1} serves nothing from 3 July`); assert.ok(!segs.some(s => s.plan && Number.isFinite(s.plan.endS) === false && s.t0 >= day3)); }
  for (const s of segsOf(5)) if (s.plan) assert.ok(s.plan.endS <= day3, 'the plan of a piece that leaves ends at the change of count');
  for (const k of [0, 3]) assert.ok(segsOf(k).some(s => s.activity === 'serve_guns' && s.plan), `gun ${k + 1} stays and fires`);
});
test('crew size (Q14.7): eight and nine are the registered values, nine (the manual, documented) the default; the world builds that many figures a detachment; any other value is refused', () => {
  assert.deepEqual([...CREW_SIZES].sort(), [8, 9]); assert.equal(CREW_DEFAULT, 9); assert.equal(CREW_POSTS.length, 9); assert.deepEqual(crewPostsOf(8).map(p => p[0]), CREW_POSTS.slice(0, 8).map(p => p[0])); assert.ok(!crewPostsOf(8).some(p => p[0] === 'chief of caisson'));
  assert.throws(() => crewPostsOf(7)); assert.throws(() => worldFromUnits(T, geo, L, { crewPerGun: 10 }));
  const w8 = worldFromUnits(T, geo, L, { crewPerGun: 8 }), c9 = world.units.filter(u => u.crew), c8 = w8.units.filter(u => u.crew);
  assert.equal(c9.length, c8.length); assert.ok(c9.every(u => u.count === 9) && c8.every(u => u.count === 8)); assert.equal(w8.count, world.count, 'the battery\'s men are the same men: the one that is not at the piece stays with the battery'); assert.equal(w8.units.filter(u => !u.crew).reduce((a, u) => a + u.count, 0), world.units.filter(u => !u.crew).reduce((a, u) => a + u.count, 0) + c9.length); assert.equal(w8.crewPerGun, 8); assert.equal(world.crewPerGun, 9);
  const conf = J('kit/weapons.json').artillery.conflicts.find(c => c.id === 'CONF-CREW-SIZE'); assert.ok(conf && conf.positions.map(p => p.value).sort().join() === '8,9' && conf.positions.find(p => p.value === 9).tier === 'documented' && conf.positions.find(p => p.value === 8).tier === 'inferred');
});

// Triage Q14C: the guns ENGAGED are a part of the guns PRESENT. A battalion with 13 guns present and 3 engaged has 13 on the field; the two are never intersected as rival estimates of one number.
import { verifiedGuns } from '../tools/build-guns.mjs';
const gline = (as_of, state, total, tier = 'documented', scope = 'battalion') => ({ as_of, state, scope, total, tier, pieces: [{ printed: total + ' guns', count: total, type_id: 'napoleon_12pdr_m1857' }], evidence_ids: ['e-' + state + total + (as_of || 'u')], cite: { source_id: 'OR27-2' } });
const bunit = id => ({ id, name: id, arm: 'artillery', level: 'battery', children: [] });
const vbOf = (id, lines, rb) => ({ batteries: { [id]: { status: 'verified', unverified: false, guns: lines, range_by_date: rb } } });
test('a battery with present figures is counted by them: the guns engaged are a floor, not a rival figure (13 present, 3 engaged on the same days: 13 are drawn)', () => {
  const vb = vbOf('n', [gline(null, 'present', 13), gline('1863-07-02/1863-07-03', 'present', 13), gline('1863-07-01/1863-07-03', 'engaged', 3, 'inferred')],
    { undated: { present: r(13) }, '1863-07-02/1863-07-03': { present: r(13) }, '1863-07-01/1863-07-03': { engaged: r(3) } });
  const out = verifiedGuns(vb, [bunit('n')], []); assert.equal(out.length, 1); assert.equal(out[0].total, 13); assert.deepEqual(out[0].range, [13, 13]);
});
test('an engaged figure above the present figures is a disagreement of the record: nothing is drawn and the reason says so', () => {
  const vb = vbOf('m', [gline('1863-07-02', 'present', 6), gline('1863-07-02', 'engaged', 9, 'inferred')], { '1863-07-02': { present: r(6), engaged: r(9) } }), rep = { scheduled: [], alternatives: [], unscheduled: [] };
  const out = verifiedGuns(vb, [bunit('m')], [], { batteries: { m: {} } }, rep); assert.equal(out.length, 0); assert.match(rep.unscheduled[0].reason, /engaged figure \(9\) exceeds the guns present/);
});
test('a battery with engaged figures only keeps them as its counts (no present figure to defer to)', () => {
  const vb = vbOf('e', [gline('1863-07-01/1863-07-03', 'engaged', 12)], { '1863-07-01/1863-07-03': { engaged: r(12) } }); assert.equal(verifiedGuns(vb, [bunit('e')], [])[0].total, 12);
});
test('a section engaged below the battalion total (16 present, 10 engaged on 3 July) does not reduce the count', () => {
  const vb = vbOf('c', [gline(null, 'present', 16), gline('1863-07-01/1863-07-03', 'engaged', 16, 'inferred'), gline('1863-07-03', 'engaged', 10, 'documented', 'section')],
    { undated: { present: r(16) }, '1863-07-01/1863-07-03': { engaged: r(16) }, '1863-07-03': { engaged: r(10) } });
  assert.equal(verifiedGuns(vb, [bunit('c')], [])[0].total, 16);
});
test('the per-day schedule uses present figures and checks engaged as a floor', () => {
  const s = scheduleOf(row({ '1863-07-01': { present: r(6) }, '1863-07-02': { present: r(4) }, '1863-07-01/1863-07-02': { engaged: r(3) } })); assert.ok(!s.gap); assert.deepEqual(s.steps.map(x => x.count), [6, 4]);
  assert.match(scheduleOf(row({ '1863-07-01': { present: r(6) }, '1863-07-02': { present: r(4) }, '1863-07-02/1863-07-03': { engaged: r(5) } })).gap, /engaged figure of day/);
});
import { compositionOf } from '../tools/build-guns.mjs';
test('composition by class: kept only where the pieces of the documented line add up to the count drawn; a type that is not settled keeps its candidates; a shared entry carries none', () => {
  const ps = [{ printed: '10-pounder Parrotts', count: 4, type_id: '10pdr_parrott' }, { printed: '3-inch rifles', count: 6, type_id: null, type_candidates: ['3inch_ordnance_rifle', '3inch_navy_rifle'] }, { printed: 'Napoleons', count: 6, type_id: 'napoleon_12pdr_m1857' }];
  const c = compositionOf(ps, 16); assert.equal(c.length, 3); assert.deepEqual(c[1].type_candidates, ['3inch_ordnance_rifle', '3inch_navy_rifle']); assert.equal(c[1].type_id, null);
  assert.equal(compositionOf(ps, 15), null, 'the pieces do not add up to the count drawn'); assert.equal(compositionOf([{ printed: 'guns of Page', count: 4 }], 4), null, 'a piece with no type and no candidates');
  const vb = vbOf('c', [{ ...gline(null, 'present', 16), pieces: ps }], { undated: { present: r(16) } }); const rec = verifiedGuns(vb, [bunit('c')], [])[0]; assert.equal(rec.composition.length, 3); assert.equal(rec.guns.length, 0, 'the world still draws from the resolved types only (the three-inch type is open)');
});
// DEC-RECON-ROSTER-2: a battalion that the roster merge made a formation draws its guns through its batteries. The total of the battalion is the SUM of its batteries' counts: each battery keeps the figure the table prints for it (engaged or present on the
// battle days, tier inferred) and the guns that the battalion's printed total leaves over are shared evenly among the batteries with no figure (tools/bt/recon_q14_guns.py RQ-GUN-BATTALION, plausible-procedural, marked RECONSTRUCTED, not documented).
const KIDS_OF = id => J('history/units.json').units.find(u => u.id === id).children, drawnOf = id => KIDS_OF(id).map(k => bgFile.inferred.find(x => x.history === k) || bgFile.verified.find(x => x.history === k)), sumOf = id => drawnOf(id).reduce((n, x) => n + (x ? x.total : 0), 0);
test('the data: Carter\'s four batteries draw 16 guns (4 each, the table\'s engaged figure of 1 to 3 July) and the battalion\'s composition (ten rifled) is not split among them: no battery states its types', () => {
  const d = drawnOf('cs-2c-rodes-carter'); assert.equal(d.length, 4); assert.ok(d.every(x => x && x.total === 4 && x.tier === 'inferred' && x.count_tier === 'inferred'), 'four inferred batteries of four'); assert.equal(sumOf('cs-2c-rodes-carter'), 16);
  assert.ok(d.every(x => x.type_open), 'no battery prints the types of its guns, so none is given one (the battalion\'s "ten rifled guns" is a statement about the battalion)');
  assert.ok(!bgFile.inferred.some(x => x.history === 'cs-2c-rodes-carter'), 'the battalion is a formation now and draws nothing of its own');
});

// Review of the second Q14 triage (f573c7bc): a figure the record states WITHOUT a date (Pendleton's "Artillery ... after Gettysburg": the guns a battalion HAS after the campaign, its losses subtracted) is not a count
// of the guns on the field on the battle days. Where a dated battalion figure of the battle days says another count (Garnett's own report: nine rifled pieces and "the remaining six guns ... upon the field" = 15; Pendleton: has 11, 2 captured near
// Falling Waters and 2 turned over after) the two positions are a source conflict: carried, selectable, NO default, no guns drawn (Law cl. 6). Merging the dated 15 with a dated section's 6 into the range 6 to 15 and drawing 11 chose one silently.
import { presentDisagreement } from '../tools/build-guns.mjs';
const pline = (as_of, total, scope = 'battalion', tier = 'documented') => ({ ...gline(as_of, 'present', total, tier, scope), total });
test('presentDisagreement: an undated battalion figure against a dated battalion figure of the battle days that states another count is a conflict; equal counts, a section, a date outside the battle and a lone figure are not', () => {
  const und = pline(null, 11), dat = pline('1863-07-02/1863-07-03', 15, 'battalion', 'inferred');
  const d = presentDisagreement({ guns: [und, dat] }); assert.ok(d); assert.deepEqual(d.totals, [11, 15]); assert.deepEqual(d.alternatives.map(a => a.total), [11, 15]); assert.ok(d.alternatives.every(a => a.evidence_ids.length && a.id));
  assert.equal(presentDisagreement({ guns: [pline(null, 13), pline('1863-07-02/1863-07-03', 13)] }), null, 'the same count on both: not in doubt');
  assert.equal(presentDisagreement({ guns: [und, pline('1863-07-02/1863-07-03', 6, 'section', 'inferred')] }), null, 'a section is a part of the battalion, not a rival count');
  assert.equal(presentDisagreement({ guns: [pline(null, 16), pline('1863-06-05', 13)] }), null, 'a figure of 5 June is not a count of the battle days');
  assert.equal(presentDisagreement({ guns: [und] }), null); assert.equal(presentDisagreement({ guns: [dat] }), null);
  assert.equal(presentDisagreement({ guns: [{ ...und, state: 'engaged' }, dat] }), null, 'only guns present are compared');
});
test('verifiedGuns: a battalion whose undated present figure (11) disagrees with its dated battalion figure (15) draws no guns and carries both as selectable alternatives with no default (Garnett)', () => {
  const lines = [pline(null, 11), { ...gline('1863-07-02', 'engaged', 9, 'inferred'), total: 9 }, pline('1863-07-02/1863-07-03', 6, 'section', 'inferred'), pline('1863-07-02/1863-07-03', 15, 'battalion', 'inferred')];
  const vb = { formations: { g: { status: 'verified', unverified: false, guns: lines, range_by_date: { undated: { present: r(11) }, '1863-07-02': { engaged: r(9) }, '1863-07-02/1863-07-03': { present: r(6, 15) } } } }, batteries: {} };
  const rep = { scheduled: [], alternatives: [], unscheduled: [], single_count: [] };
  const out = verifiedGuns(vb, [{ ...bunit('g'), level: 'artillery_battalion' }], [], { batteries: { g: {} } }, rep);
  assert.equal(out.length, 0, 'no count is drawn'); assert.equal(rep.alternatives.length, 1); const a = rep.alternatives[0];
  assert.equal(a.default, null); assert.equal(a.selectable, true); assert.equal(a.agree_on_count, false); assert.deepEqual(a.firing_totals, [11, 15]); assert.match(rep.unscheduled[0].reason, /disagree|conflict/);
});
test('the data: Garnett\'s four batteries draw 15 (Donaldsonville 6 engaged on 1 July; Huger, Lewis and the Norfolk Blues 3 each: the 15 of 2-3 July less the printed figure, shared evenly, marked reconstructed); Nelson\'s three draw 13 (Milledge 3 engaged, 5 each for the two with no figure)', () => {
  assert.ok(!bgFile.verified.some(x => KIDS_OF('cs-3c-heth-garnett').includes(x.history)), 'inferred, never documented');
  const g = drawnOf('cs-3c-heth-garnett'); assert.equal(g.length, 4); assert.equal(sumOf('cs-3c-heth-garnett'), 15); assert.deepEqual(g.map(x => x.total).sort((a, b) => a - b), [3, 3, 3, 6]);
  const alloc = g.filter(x => (x.reconstructions || []).some(r => r.rule === 'RQ-GUN-BATTALION')); assert.equal(alloc.length, 3, 'three batteries carry the marked even share (Huger, Lewis and the Norfolk Blues: no figure of the battle days; Lewis\'s two guns lost on 13-14 July and Huger\'s detached on 4 July are transitions, marked RQ-GUN-STATE)'); assert.ok(alloc.every(x => x.tier === 'plausible-procedural' && x.reconstructions.some(r => r.rule === 'RQ-GUN-BATTALION')));
  assert.ok(!bgFile.guns_by_date.alternatives.find(x => KIDS_OF('cs-3c-heth-garnett').includes(x.id)), 'no conflict is left');
  // the 11 of the table "after Gettysburg" (DEC-RECON-Q14-2) is a figure of the battalion after the battle: it stays in the table's formation row and gives no per-battery schedule
  assert.ok(!g.some(x => x.schedule && x.schedule.steps.some(s => s.from_day >= 33)), 'no battery is given a share of the 11');
  assert.equal(sumOf('cs-2c-res-art-nelson'), 13); assert.deepEqual(drawnOf('cs-2c-res-art-nelson').map(x => x.total).sort((a, b) => a - b), [3, 5, 5]);
  assert.ok(!bgFile.verified.some(x => KIDS_OF('cs-2c-rodes-carter').concat(['cs-2c-res-art-nelson-amherst', 'cs-2c-res-art-nelson-fluvanna']).includes(x.history)), 'inferred and reconstructed counts are never listed as verified (documented); Milledge\'s own engaged 3 is documented');
});

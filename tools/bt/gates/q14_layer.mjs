// Gate Q14, node side: what the real product holds of ordnance (GATE-SPEC Q14.1 to Q14.7).
//   node tools/bt/gates/q14_layer.mjs --out dump.json [--scenarios default|sample|ofat] [--mutate file.mjs]
// It reports, and does not judge:
//   * batteries: the layer's gun record of every artillery leaf unit, the guns the world draws for it (world units with `guns`, crew detachments of nine)
//   * ballistics: the printed range table the product's `ballistics.mjs` holds, its elevation for each documented range (the inverse), what it does beyond the table and the derived flight time
//   * plans: every FirePlan the crowd driver (`src/crowd/anim.mjs`, the code the page runs) builds for every world unit in every scenario, with its parameters and, over the plan's whole window, the
//     largest number of shots one figure fires in any 60-second window (exact: every shot time of every figure is enumerated) and the total number of shots
//   * crew: the posts of a detachment and the crew constants of the world builder and of the crowd driver
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { build, loadMutation, parseArgs, scenarioList, writeOut, APP, r6 } from './oob_layer_lib.mjs';

const imp = rel => import(pathToFileURL(path.join(APP, rel)).href);
const args = parseArgs(process.argv.slice(2));
const mutate = await loadMutation(args.mutate);
const kind = args.scenarios === true || !args.scenarios ? 'sample' : args.scenarios;
const B = await build({ mutate, stage: true });
const { raw, T, geo, layer, world, Stage, BATTLE } = B;
const U = layer.units;
const { RANGE_TABLE_YD, elevationForRange, flightTimeS, gunImpact } = await imp('src/anim3d/ballistics.mjs');
const { CREW_POSTS, GUN_INTERVAL_M, GUN_PERIOD_S, CREW_SIZES, CREW_DEFAULT, worldFromUnits } = await imp('src/world-from-units.mjs');
const { CrowdAnim, CREW_PER_GUN } = await imp('src/crowd/anim.mjs');
const { piecesOf } = await imp('src/history/fire-windows.mjs');
const { ClipLibrary } = await imp('src/anim3d/library.mjs');
const { CORE } = await imp('src/crowd/clips.mjs');
const { drillMachine, PLAN_DRILL_STATES, CYCLE_ORDER, MIN_STEP_MOTION } = await imp('src/anim3d/gun-drill-states.mjs');
const { GUN_STEPS } = await imp('src/anim3d/drill-tables.mjs');
const { gunRoundVariants } = await imp('src/crowd/gun-slices.mjs');
const { measureGunPlay } = await imp('src/crowd/gun-play.mjs');          // the states the REAL scenario's pieces play, counted over the real layer (Q14.7)          // the crew-cycle variants the slice builder of the crowd driver produces, found by running it (state 10)
const { Spec } = await imp('src/anim3d/figure-pose.mjs');
const YD = 0.9144;

// ---- the crew size as a selectable value: the world builder is run with every registered size and the crew figures per detachment are counted (what the viewer's choice reaches)
const crewBy = {};
for (const n of CREW_SIZES) { const w = worldFromUnits(B.T, B.geo, layer, { crewPerGun: n }), c = w.units.filter(x => x.crew); crewBy[n] = { posts: w.crewPosts, groups: c.length, figures_per_group: c.length ? c[0].count : null }; }
// ---- batteries
const crewOf = new Map();
world.units.forEach((w, j) => { if (w.crew) { if (!crewOf.has(w.parent)) crewOf.set(w.parent, []); crewOf.get(w.parent).push(j); } });
const batteries = [];
const enterOf = new Map(layer.arrivals({}).map(a => [a.unit, a.default]));
let unionGuns = 0, csGuns = 0;
U.forEach((u, i) => {
  if (u.children.length || u.arm !== 'artillery') return;
  const g = u.guns, G = world.units[i].guns || 0, crew = crewOf.get(i) || [];
  batteries.push({ id: u.id, name: u.name, army: u.side === 'union' ? 'US' : 'CS', level: u.level, parent: u.parent, status: u.status, drawn: !!u.drawn, render: u.render.status, strength_drawn: u.strength.drawn, enter_min: enterOf.has(u.id) ? enterOf.get(u.id) : null,
    guns: { status: g.status, count: g.count ?? null, types: (g.types || []).map(t => ({ type_id: t.type_id, count: t.count ?? null, printed_type: t.printed_type })), composition: g.composition ?? null, printed: g.printed ?? null, kit_battery: g.kit_battery ?? null, tier: g.tier, weak_source: g.weak_source ?? null, sources: g.sources, reason: g.reason ?? null,
      schedule: g.schedule ? { steps: g.schedule.steps.map(st => ({ from_min: st.from_min, count: st.count, tier: st.tier, evidence_ids: st.evidence_ids })), transitions: g.schedule.transitions.map(t => ({ as_of: t.as_of, state: t.state, guns: t.guns, tier: t.tier, evidence_ids: t.evidence_ids })), tier: g.schedule.tier } : null,
      alternatives: g.alternatives ? { default: g.alternatives.default, selectable: g.alternatives.selectable, agree_on_count: g.alternatives.agree_on_count, ids: g.alternatives.alternatives.map(a => a.id), total_by_id: Object.fromEntries(g.alternatives.alternatives.map(a => [a.id, a.total])) } : null },
    world: { guns: G, crew_groups: crew.length, crew_total: crew.reduce((s, j) => s + world.units[j].count, 0) },
    // the pieces a documented fire window of gun-fire-record.json names for the battery (DEC-CIN16-VISUAL-14: the others stand): the crowd driver serves exactly these in the window (Q14.5 DEC-Q20Q14-1)
    window_pieces: [...new Set(layer.fireWindows({}).filter(w => w.units.includes(u.id) && w.play_pieces).map(w => piecesOf(w, g)).filter(Boolean).map(pc => pc.n))].sort((a, b) => a - b) });
  if (G) { if (u.side === 'union') unionGuns += G; else csGuns += G; }
});

// ---- the drill state machine of a gun detachment (plan B.6.14.3): what the product's clip library and the crowd driver hold, read from the real structures
//   the crowd set = the clips the crowd bank bakes up front (crowd/clips.mjs CORE) plus every clip id that the code of the crowd driver or the unit animator names as a string literal (what they can select)
const lib = new ClipLibrary(JSON.parse(fs.readFileSync(path.join(APP, 'data', 'figures3d', 'skeleton.json'), 'utf8')));
// code only: a clip id inside a comment is no selection (block comments and whole-line or trailing // comments are removed before the literals are looked for)
const stripComments = t => t.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`\\])\/\/.*$/gm, '$1');
const driverText = ['src/crowd/anim.mjs', 'src/crowd/crowd.mjs', 'src/crowd/clips.mjs', 'src/anim3d/unit-anim.mjs'].map(f => stripComments(fs.readFileSync(path.join(APP, f), 'utf8'))).join('\n');
const named = lib.order.filter(id => new RegExp("['\"`]" + id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + "['\"`]").test(driverText));
const crowdClipIds = [...new Set([...CORE, ...named])].filter(id => lib.has(id));
const crewSegments = Object.fromEntries(lib.order.filter(id => id.startsWith('gun_crew_')).map(id => [id, (lib.def(id).meta.segments || []).map(x => x.id)]));
// the pose motion of every crew clip in every step: the clip itself is evaluated at nine times inside the step (2% to 98%) and the largest spread of any pose channel is taken (a step that the segment list names and in which no figure moves has 0)
const crewMotion = {};
for (const id of Object.keys(crewSegments)) {
  const d = lib.def(id), sp = new Spec(); crewMotion[id] = {};
  for (const sg of d.meta.segments || []) {
    let lo = null, hi = null;
    for (let i = 0; i <= 8; i++) { sp.reset(); d.eval(sg.t0 + (sg.t1 - sg.t0) * (0.02 + 0.96 * i / 8), sp); if (!lo) { lo = Float64Array.from(sp.v); hi = Float64Array.from(sp.v); } else for (let k = 0; k < sp.v.length; k++) { if (sp.v[k] < lo[k]) lo[k] = sp.v[k]; if (sp.v[k] > hi[k]) hi[k] = sp.v[k]; } }
    let m = 0; for (let k = 0; k < lo.length; k++) m = Math.max(m, hi[k] - lo[k]);
    crewMotion[id][sg.id] = Math.round(m * 1000) / 1000;
  }
}
const drillCtx = { crowdClipIds, libraryClipIds: lib.order, crewSegments, crewMotion, variants: gunRoundVariants() };          // what the product CAN play; what the real scenario DOES play is measured below (crowd/gun-play.mjs) and joined in `drill`
const drillRest = { crew_motion: crewMotion, min_step_motion: MIN_STEP_MOTION, plan_states: PLAN_DRILL_STATES.map(x => ({ n: x.n, name: x.name })), cycle_order: CYCLE_ORDER, crew_segments: crewSegments, steps: GUN_STEPS.map(x => ({ id: x.id, w: x.w, tier: x.tier, src: x.src })),
  crowd_clip_basis: 'crowd/clips.mjs CORE (' + CORE.length + ' clips) plus the library clip ids named as string literals in the code (comments removed) of src/crowd/anim.mjs, src/crowd/crowd.mjs, src/crowd/clips.mjs, src/anim3d/unit-anim.mjs', crowd_named_beyond_core: named.filter(id => !CORE.includes(id)).sort() };

// ---- ballistics (the product's own table and functions)
const rows = [], inverse = [], beyond = [];
for (const [piece, T_] of Object.entries(RANGE_TABLE_YD)) {
  for (const round of ['shot', 'shell', 'case']) {
    const tab = T_[round]; if (!tab) continue;
    for (const [e, yd] of tab) {
      rows.push({ piece, round, elev_deg: e, range_yd: yd, src: T_.src });
      const back = elevationForRange(yd * YD, piece, round);
      inverse.push({ piece, round, elev_deg: e, range_yd: yd, elev_back: r6(back), ok: Number.isFinite(back) && Math.abs(back - e) < 1e-6, flight_s: r6(flightTimeS(yd * YD, e)) });
    }
    const top = Math.max(...tab.map(r => r[1]));
    const e2 = elevationForRange(top * 1.02 * YD, piece, round), imp2 = gunImpact(piece, round, top * 1.02 * YD, 0, {});
    beyond.push({ piece, round, top_yd: top, probe_yd: r6(top * 1.02), elevation_beyond: Number.isNaN(e2) ? 'NaN' : r6(e2), impact_beyond: imp2 === null ? null : 'object' });
  }
}

// ---- fire plans of the crowd driver, per scenario
const skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'figures3d', 'skeleton.json'), 'utf8'));
const st = new Stage({ layer, world, T, geo });
const D = new CrowdAnim({ skeleton, world, layer, stage: st });
const tEnd = BATTLE.to * 60;
function analyse(p) {
  const t1 = Math.min(p.endS, tEnd);
  let max = 0, fig = -1, at = 0, total = 0;
  if (!(t1 > p.startS)) return { window_s: 0, shots: 0, max_in_60s: { count: 0, figure: -1, t_s: 0 } };
  for (let i = 0; i < p.n; i++) {
    const ts = []; const last = p.lastCycle(i);
    for (let k = 0; k <= last; k++) { const t = p.shotTime(i, k); if (t >= t1) break; ts.push(t); }
    total += ts.length;
    let j = 0; for (let a = 0; a < ts.length; a++) { while (ts[a] - ts[j] >= 60) j++; const c = a - j + 1; if (c > max) { max = c; fig = i; at = ts[j]; } }
  }
  return { window_s: r6(t1 - p.startS), shots: total, max_in_60s: { count: max, figure: fig, t_s: r6(at) } };
}
const plans = {}, events = [];
const scenarios = scenarioList(kind, raw, layer);
for (const sc of scenarios) {
  st.loadScenario({ id: sc.id, choices: sc.choices, optionText: sc.optionText }); D.reset();
  const list = [];
  for (let ui = 0; ui < world.units.length; ui++) {
    const segs = D._segsOf(ui);
    segs.forEach((s, si) => {
      const p = s.plan; if (!p) return;
      const crew = ui >= U.length, parent = crew ? world.units[ui].parent : ui;
      list.push({ unit: U[parent].id, animator: D.unitId(ui), crew, activity: s.activity, seg: si, mode: p.mode, weapon: p.weapon, weapon_id: p.weaponId ?? null, round: p.round ?? null, target: p.target ?? null, n: p.n, start_s: r6(p.startS), end_s: Number.isFinite(p.endS) ? r6(p.endS) : null,
        cycle_min: p.cycleMin, cycle_max: p.cycleMax, floor_s: p.floor, pace_spread: p.paceSpread, tier: p.tier, basis: p.basis, dismounted_share: s.dm || 0, ...analyse(p) });
      if (p.target && p.origin) {                        // a plan with a target is a projectile event with a range: what the product does with that range (the table, the round)
        const range_m = Math.hypot(p.target.x - p.origin.x, p.target.z - p.origin.z), piece = p.weaponId || 'napoleon_12pdr_m1857', round = p.round || 'shot', imp = gunImpact(piece, round, range_m, 0, {});
        events.push({ scenario: sc.id, unit: U[parent].id, piece, round, range_m: r6(range_m), range_yd: r6(range_m / YD), elevation_deg: imp ? r6(imp.elevDeg) : null, in_table: !!imp, flight_s: imp ? r6(imp.flightS) : null });
      }
    });
  }
  plans[sc.id] = list;
}

// ---- what the real (default) scenario's pieces play: the crowd driver run over every piece of the real layer, the states counted (a capability on a constructed piece does not count: gun-drill-states.mjs)
st.loadScenario({ id: scenarios[0].id, choices: scenarios[0].choices, optionText: scenarios[0].optionText }); D.reset();
const play = measureGunPlay(D);
const drill = { states: drillMachine({ ...drillCtx, realPlay: play.states }), real_play: { scenario: scenarios[0].id, ...play }, ...drillRest };

writeOut(args.out, { schema: 'q14-layer-dump/1', layer: { id: layer.meta.id, units: U.length }, scenarios: scenarios.map(s => s.id),
  scenario_set: { id: kind, kind, count: scenarios.length, complete: false, note: kind === 'default' ? 'the default scenario only' : kind === 'ofat' ? 'default and every value of every linked conflict taken alone, not the Cartesian product inside the interaction groups' : 'default and the six sample scenarios of history.test.mjs: a sample, never S*' },
  batteries, events, drawn_guns: { union: unionGuns, confederate: csGuns }, world: { guns: world.guns ? world.guns.length : null, comp: world.comp },
  ballistics: { table: RANGE_TABLE_YD, rows, inverse, beyond }, plans, crew: { posts: CREW_POSTS.map(p => p[0]), per_gun: CREW_POSTS.length, crowd_per_gun: CREW_PER_GUN, gun_interval_m: GUN_INTERVAL_M, gun_period_s: GUN_PERIOD_S, selectable: CREW_SIZES.length > 1 && CREW_SIZES.every(n => crewBy[n].figures_per_group === n), sizes: CREW_SIZES, default: CREW_DEFAULT, by_size: crewBy,
    selectable_basis: 'worldFromUnits(T, geo, layer, { crewPerGun }) takes every registered size (' + CREW_SIZES.join(', ') + ') and builds that many figures per detachment; the crowd driver reads the size from the world (?crew= in the page); the default is the manual\'s nine (documented), eight is the plan\'s engine rule (inferred)' },
  window: { from_s: BATTLE.from * 60, to_s: BATTLE.to * 60 }, drill });

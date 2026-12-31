// Node side of the runners of gates Q04, Q05 and Q06 (workstream bt-gates): builds the REAL history layer, the world built from it and the stage exactly as the page does
// (app/tests/history.test.mjs, crowd.test.mjs), and the scenario set S* of GATE-SPEC.md 1.5, so that a runner judges the code the page runs and not a copy of it.
// No network, no clock, no random number: two runs on the same tree give the same dump. Nothing is written except the JSON file named by --out.
//
// A test injects a defect into the REAL code path with `--mutate <file.mjs>`; the module may export
//   mutateRaw(raw)                 the raw inputs of the layer (history/units.json, arrivals.json, ...) before the layer is built
//   mutateLayer(layer)             the layer, before the world is built (it may wrap layer.both / layer.arrivals / layer.events to alter what the layer says)
//   mutateWorld(world, layer)      the world built from the layer, before the stage reads it
//   mutateStage(stage, layer)      the stage, once built
//   afterLoad(stage, scenario, layer)   after every stage.loadScenario (before the scan reads the stage)
// Without --mutate nothing is changed.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { syncBuiltinESMExports } from 'node:module';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = process.env.BT_GATES_ROOT ? path.resolve(process.env.BT_GATES_ROOT) : path.resolve(HERE, '..', '..', '..');
// every file of the repository that the run reads through fs.readFileSync (the data the layer, the world and the loaders of the application read): the python runner hashes each of them into the record (GATE-SPEC 1.6 `inputs`).
// The hook is installed before any application module is imported, and the named exports of `node:fs` are brought in line with it.
const READ_FILES = new Set(), realRead = fs.readFileSync;
fs.readFileSync = function (p, ...rest) {
  try { const f = typeof p === 'string' ? p : p instanceof URL ? fileURLToPath(p) : null; if (f && f.startsWith(ROOT + path.sep) && !f.includes(path.sep + 'node_modules' + path.sep)) READ_FILES.add(f); } catch { /* a path that is not a file */ }
  return realRead.call(this, p, ...rest);
};
syncBuiltinESMExports();
export const inputsRead = () => [...READ_FILES].filter(f => { try { return fs.statSync(f).isFile(); } catch { return false; } }).map(f => path.relative(ROOT, f).split(path.sep).join('/')).sort();
export const BT = path.join(ROOT, 'docs', 'battle-theatre');
export const APP = path.join(BT, 'app');
export const imp = rel => import(pathToFileURL(path.join(APP, rel)).href);

export function chunkOf(args) {                       // --chunk i/n -> {i, n} (null when the scan is not chunked)
  if (!args.chunk || args.chunk === true) return null;
  const m = /^(\d+)\/(\d+)$/.exec(String(args.chunk)); if (!m || +m[2] < 1 || +m[1] >= +m[2]) throw new Error('bad --chunk ' + args.chunk);
  return { i: +m[1], n: +m[2] };
}
export function parseArgs(argv) {
  const a = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const t = argv[i];
    if (t.startsWith('--')) { const k = t.slice(2); const v = (i + 1 < argv.length && !argv[i + 1].startsWith('--')) ? argv[++i] : true; a[k] = v; } else a._.push(t);
  }
  return a;
}
export async function loadMutation(file) { return file ? await import(pathToFileURL(path.resolve(file)).href) : {}; }
export function writeOut(file, obj) {
  const body = JSON.stringify(obj);
  if (file && file !== true) fs.writeFileSync(file, body); else process.stdout.write(body);
}
export const r6 = x => (x == null || !Number.isFinite(x) ? x : Math.round(x * 1e6) / 1e6);
export const sha = s => crypto.createHash('sha256').update(s).digest('hex');
export const short = s => sha(s).slice(0, 12);
export const readJSON = rel => JSON.parse(fs.readFileSync(path.join(BT, rel), 'utf8'));

// ------------------------------------------------------------------------------------------------------------------------------------------------------------
// the product: raw inputs -> layer -> world -> stage (the application's own pipeline)
export async function buildProduct({ mutate = {}, stage = true } = {}) {
  const { nodeWorld } = await imp('tests/node-world.mjs');                 // installs the fetch shim (file: URLs) that the application's own loaders use
  const { makeGeo } = await imp('src/geo.mjs');
  const { loadRawFromDisk, terrainMeta } = await imp('tools/history-report.mjs');
  const { createRealHistory } = await imp('src/history/real.mjs');
  const { worldFromUnits } = await imp('src/world-from-units.mjs');
  const { loadConflicts } = await imp('src/data.mjs');
  const clock = await imp('src/clock.mjs');
  const raw = loadRawFromDisk();
  if (mutate.mutateRaw) await mutate.mutateRaw(raw);
  const { T } = await nodeWorld();
  const geo = makeGeo(T);
  const helpers = { civilDawn: m => m + 4 * 60 + 3 };
  const layer = createRealHistory({ raw, T: terrainMeta(), helpers });
  if (mutate.mutateLayer) await mutate.mutateLayer(layer);
  const world = worldFromUnits(T, geo, layer);
  if (mutate.mutateWorld) await mutate.mutateWorld(world, layer);
  const conflicts = await loadConflicts();
  const P = { raw, T, geo, layer, world, clock, BATTLE: clock.BATTLE, conflicts, helpers, mutate, ground: { W: T.W / 2, H: T.H / 2 }, box: terrainMeta().meta };
  if (stage) {
    const { Stage } = await imp('src/stage.mjs');
    P.Stage = Stage; P.HIDDEN = (await imp('src/stage.mjs')).HIDDEN;
    P.stage = new Stage({ layer, world, T, geo });
    if (mutate.mutateStage) await mutate.mutateStage(P.stage, layer);
  }
  return P;
}
export function loadScenario(P, sc) {
  const info = P.stage.loadScenario({ id: sc.id, choices: sc.choices, optionText: sc.optionText });
  if (P.mutate.afterLoad) P.mutate.afterLoad(P.stage, sc, P.layer);
  return info;
}
export const outsideGround = (P, x, z) => Math.abs(x) > P.ground.W || Math.abs(z) > P.ground.H;

// ------------------------------------------------------------------------------------------------------------------------------------------------------------
// the scenario set S* (GATE-SPEC 1.5)
//   * the conflicts that reach an arrival or a leg are `layer.meta.linkedConflicts`; the options of each are the ones the page offers (data.mjs loadConflicts + scenario-defaults.mjs: the delegated default, the plan's
//     recommended value, every printed value, every value added from the record, "show every value")
//   * a scenario is what theatre.applyScenario builds: choices[id] = option key, optionText[id] = the option's text, for every linked conflict
//   * interaction groups: conflicts that bear on a common unit (a unit's arrival depends on the conflicts of its own gate and, for a unit with no gate of its own or with a floor gate, on its parent's: the
//     same rule as ArrivalModel.effective; its legs on `stop.conflict`). Units of different groups cannot see each other's conflicts, so the property "presence of unit u" factors over groups: every group is enumerated
//     in full (Cartesian product of its options) with every other conflict on its delegated default
//   * extremal scenarios and both named defaults are always in the set
//   * the factorisation is not taken on trust: the per-unit behaviour (arrival record and events) of EVERY scenario is compared with the default, and a unit that changes without depending on a conflict the scenario varies is reported
const FLOOR_KINDS = new Set(['date_floor', 'event_floor', 'named_period_convention']);        // as arrivals.mjs: a gate of these kinds is lifted to its parent's time

export function conflictOptions(P) {
  const byId = new Map(P.conflicts.map(c => [c.id, c])), out = {};
  for (const id of P.layer.meta.linkedConflicts) {
    const c = byId.get(id);
    out[id] = c ? c.options.map(o => ({ key: o.key, text: String(o.text ?? '') })) : [{ key: 'recommended', text: '' }];
  }
  return out;
}
export function unitDeps(P) {
  const am = P.layer.model, memo = new Map();
  const stopConf = new Map();
  for (const [id, plan] of P.layer.plans) for (const s of plan.stops || []) if (s.conflict) { if (!stopConf.has(id)) stopConf.set(id, new Set()); stopConf.get(id).add(s.conflict); }
  const deps = id => {
    if (memo.has(id)) return memo.get(id);
    const u = am.by.get(id), parent = u && u.parent ? deps(u.parent) : new Set(), own = am.ownGate(id), s = new Set();
    if (!own) for (const c of parent) s.add(c);
    else { for (const c of am.linked.get(id) || []) s.add(c); if (FLOOR_KINDS.has(own.kind)) for (const c of parent) s.add(c); }
    memo.set(id, s); return s;
  };
  // Round 14 (DEC-CIN14-1): the fire windows of the gun record and of the infantry record are per unit and per conflict (a window with a `conflict` is one alternative of that source conflict: fire-windows.mjs resolveFireWindows),
  // so a unit's behaviour (its events) depends on the conflict of every window that names it. Until round 13 these were left out of the list and the factorisation check reported 14 artillery units as changing
  // "without depending on a conflict the scenario varies": the list was incomplete, not the check too strict.
  const fireConf = new Map();
  for (const rec of [P.layer.gunRecord, P.layer.infantryRecord]) for (const w of (rec && rec.windows) || []) if (w.conflict) for (const id of w.units || []) { if (!fireConf.has(id)) fireConf.set(id, new Set()); fireConf.get(id).add(w.conflict); }
  // Round 16 (DEC-CIN16-ENGINE-1): a ROAD conflict (CF-ROAD-*) varies the road, and so the entry, the column and the first leg, of its own units; the columns of a conflict queue behind every other column of their road
  // and behind the conflicts that sort before them on a road both can take (placement.mjs planTracks), so a unit of a conflict depends on that conflict and on every conflict ahead of it on a shared road, and no other unit depends on any.
  const rcConf = new Map();
  { const rcs = (P.layer.roadConflicts || []).slice().sort((a, b) => (a.id < b.id ? -1 : 1)), gz = P.layer.gazetteer, roadsOf = rc => new Set(rc.readings.map(r => gz.resolve(r.road).id));
    rcs.forEach((rc, i) => { const mine = roadsOf(rc), ahead = rcs.slice(0, i).filter(o => [...roadsOf(o)].some(r => mine.has(r))).map(o => o.id);
      for (const u of rc.units || []) rcConf.set(u, [rc.id, ...ahead]); }); }
  const out = new Map();
  for (const u of P.layer.units) { const s = new Set(deps(u.id)); for (const c of stopConf.get(u.id) || []) s.add(c); for (const c of fireConf.get(u.id) || []) s.add(c); for (const c of rcConf.get(u.id) || []) s.add(c); out.set(u.id, [...s].sort()); }
  return out;
}
export function interactionGroups(P, deps) {
  const ids = P.layer.meta.linkedConflicts.slice().sort(), parent = new Map(ids.map(c => [c, c])), find = x => (parent.get(x) === x ? x : (parent.set(x, find(parent.get(x))), parent.get(x)));
  for (const ds of deps.values()) for (let i = 1; i < ds.length; i++) if (parent.has(ds[i]) && parent.has(ds[0])) parent.set(find(ds[i]), find(ds[0]));
  const g = new Map(); for (const c of ids) { const r = find(c); if (!g.has(r)) g.set(r, []); g.get(r).push(c); }
  return [...g.values()].map(cs => cs.sort()).sort((a, b) => (a[0] < b[0] ? -1 : 1));
}
const scenarioOf = (id, opts, pick, meta = {}) => {
  const choices = {}, optionText = {};
  for (const [c, os] of Object.entries(opts)) { const key = pick[c] ?? 'delegated', o = os.find(x => x.key === key) || os[0]; choices[c] = o.key; optionText[c] = o.text; }
  return { id, choices, optionText, ...meta };
};
// every scenario of S*: [{ id, choices, optionText, kind, group, varied }]
export function buildScenarioSet(P, { mode = 'S*' } = {}) {
  const opts = conflictOptions(P), deps = unitDeps(P), groups = interactionGroups(P, deps), seen = new Set(), list = [];
  const add = (sc) => { const k = JSON.stringify([sc.choices, sc.optionText]); if (seen.has(k)) return null; seen.add(k); list.push(sc); return sc; };
  add(scenarioOf('delegated', opts, {}, { kind: 'named', group: null, varied: [], note: 'every conflict on its delegated default (the view the page opens on; reversible by the owner)' }));
  add(scenarioOf('pdf', opts, Object.fromEntries(Object.keys(opts).map(c => [c, 'recommended'])), { kind: 'named', group: null, varied: [], note: "every conflict on the plan's recommended value (PENDING OWNER)" }));
  if (mode === 'default') return { opts, deps, groups, list };
  // extremal scenarios: for each conflict the option that gives the earliest (latest) summed default arrival of the units that depend on it (the layer's own model decides, not a parse of mine)
  const am = P.layer.model, dependents = c => P.layer.units.filter(u => (deps.get(u.id) || []).includes(c)).map(u => u.id);
  const extreme = (sign) => {
    const pick = {};
    for (const c of Object.keys(opts)) {
      const us = dependents(c); let best = null;
      for (const o of opts[c]) {
        const sc = scenarioOf('x', opts, { [c]: o.key }); let sum = 0;
        for (const id of us) { const e = am.effective(id, sc, P.helpers); sum += e ? e.default : 0; }
        if (best == null || sign * sum < sign * best.sum) best = { key: o.key, sum };
      }
      pick[c] = best ? best.key : 'delegated';
    }
    return pick;
  };
  add(scenarioOf('earliest', opts, extreme(1), { kind: 'named', group: null, varied: Object.keys(opts), note: 'every conflict at the option that gives the earliest arrival of the units that depend on it' }));
  add(scenarioOf('latest', opts, extreme(-1), { kind: 'named', group: null, varied: Object.keys(opts), note: 'every conflict at the option that gives the latest arrival of the units that depend on it' }));
  add(scenarioOf('range', opts, Object.fromEntries(Object.keys(opts).map(c => [c, 'range'])), { kind: 'named', group: null, varied: Object.keys(opts), note: 'every conflict on "show every value" (drawn from the earliest printed value)' }));
  groups.forEach((g, gi) => {
    const prod = [{}];
    for (const c of g) { const next = []; for (const p of prod) for (const o of opts[c]) next.push({ ...p, [c]: o.key }); prod.length = 0; prod.push(...next); }
    for (const p of prod) {
      const id = 'G' + (gi + 1) + ':' + g.map(c => c + '=' + p[c]).join(',');
      add(scenarioOf(id, opts, p, { kind: 'group', group: gi + 1, varied: g.slice() }));
    }
  });
  return { opts, deps, groups, list };
}

// the behaviour of one unit in one scenario: its arrival record and its events (a sufficient statistic of everything the page draws for the unit: the stage, the guns, the crews, the train,
// the manifests and the animation read nothing else of the scenario)
// One scenario's arrivals and events weigh about 25 MB (726 units); S* holds 1,635 scenarios, so keeping them all needed about 40 GB and every full scan ran out of memory. The hashes (what the
// factorisation and the "scanned already" bookkeeping need) are kept for every scenario; the records themselves are rebuilt on demand from the layer's own `both` (captured here, before a scan
// restricts it with withUnits) and held for one scenario at a time. Nothing is dropped or sampled: the same records are read, only not all at once.
const _slot = { sc: null, layer: null, val: null };
function behaviourRecords(layer, both, sc) {
  if (_slot.sc === sc && _slot.layer === layer) return _slot.val;
  const { arrivals, events } = both.call(layer, { choices: sc.choices, optionText: sc.optionText });
  const by = new Map(), ev = new Map();
  for (const a of arrivals) by.set(a.unit, [a]);
  for (const e of events) { if (!ev.has(e.unit)) ev.set(e.unit, []); ev.get(e.unit).push(e); }
  const out = new Map();
  for (const u of layer.units) out.set(u.id, short(JSON.stringify([by.get(u.id) || null, ev.get(u.id) || []])));
  const val = { hashes: out, arrivals, events, arrivalOf: new Map(arrivals.map(a => [a.unit, a])), eventsOf: ev };
  _slot.sc = sc; _slot.layer = layer; _slot.val = val;
  return val;
}
// Round 13: the hashes of every scenario but the first were kept as a full unit -> hash map (726 strings, about 300 KB), so S* (15,515 scenarios) held 4.7 GB of them and the container's limit killed the gates.
// A scenario now keeps only the units whose hash differs from the delegated scenario's (a few tens, because a unit depends on few conflicts): `DeltaHashes` answers get(id) exactly as the full map did
// (the delegated map is the base; the same value for every unit, so every comparison and every dump line is unchanged). The delegated scenario is the first of every set and keeps its full map.
let _base = null;                                        // the delegated scenario's full hash map (set when that scenario is read)
export class DeltaHashes {
  constructor(base, delta) { this.base = base; this.delta = delta; }
  get(id) { const d = this.delta.get(id); return d !== undefined ? d : this.base.get(id); }
  has(id) { return this.base.has(id); }
  get size() { return this.base.size; }
  *[Symbol.iterator]() { for (const [id] of this.base) yield [id, this.get(id)]; }
}
export function deltaOf(hashes) { const d = {}; if (hashes instanceof DeltaHashes) { for (const [id, h] of hashes.delta) d[id] = h; } return d; }
// unitBehaviours(layer, sc, { delta }): `delta` ({unit: hash} against the delegated scenario, from the cache) skips the layer call; the records are rebuilt on demand by the getters, as before
export function unitBehaviours(layer, sc, { delta = null } = {}) {
  const both = layer.both; let hashes;
  if (sc.id === 'delegated') { hashes = behaviourRecords(layer, both, sc).hashes; _base = hashes; }
  else {
    if (!_base) throw new Error('unitBehaviours: the delegated scenario must be read first');
    if (delta) hashes = new DeltaHashes(_base, new Map(Object.entries(delta)));
    else { const full = behaviourRecords(layer, both, sc).hashes, d = new Map(); for (const [id, h] of full) if (h !== _base.get(id)) d.set(id, h); hashes = new DeltaHashes(_base, d); }
  }
  return { hashes, get arrivals() { return behaviourRecords(layer, both, sc).arrivals; }, get events() { return behaviourRecords(layer, both, sc).events; },
    get arrivalOf() { return behaviourRecords(layer, both, sc).arrivalOf; }, get eventsOf() { return behaviourRecords(layer, both, sc).eventsOf; } };
}

// ------------------------------------------------------------------------------------------------------------------------------------------------------------
// the content-hash cache of the behaviour deltas (Round 13): computing every scenario's behaviour takes about 0.19 s a scenario (49 minutes for S*), and Q04, Q05 and Q06 each did it again. The deltas are
// stored in blocks of BLOCK scenarios of S.list under tmp/q456-cache/<key>/, where the key is the sha-256 of the content of every file the run read (data) and of every source file of the application and of
// this library, so a changed input or changed code is a different key (a stale block cannot be read). A block holds the scenario ids it covers and is used only when they equal the ids of the set in hand.
export const BLOCK = 256;
export function cacheKey(extraFiles = []) {      // reads files through realRead, the unhooked reader: the key's own reads are not inputs of the run
  const files = new Set(inputsRead().map(f => path.join(ROOT, f)));
  const walk = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const f = path.join(d, e.name); if (e.isDirectory()) { if (e.name !== 'node_modules') walk(f); } else if (/\.(mjs|js|json)$/.test(e.name)) files.add(f); } };
  walk(path.join(APP, 'src'));
  files.add(path.join(HERE, 'q456_lib.mjs')); for (const f of extraFiles) files.add(f);
  const h = crypto.createHash('sha256');
  for (const f of [...files].sort()) { try { h.update(path.relative(ROOT, f).split(path.sep).join('/') + '\0'); h.update(crypto.createHash('sha256').update(realRead.call(fs, f)).digest()); } catch { /* a file that went away is a different key */ } }
  return h.digest('hex').slice(0, 20);
}
export class BehaviourCache {
  constructor(P, S, { dir = null } = {}) {
    this.list = S.list; this.dir = dir || path.join(ROOT, 'tmp', 'q456-cache', cacheKey()); fs.mkdirSync(this.dir, { recursive: true });
    this.loaded = new Map(); this.pending = new Map(); this.hits = 0; this.misses = 0;
    this.index = new Map(S.list.map((s, i) => [s.id, i]));
  }
  blockOf(sc) { return Math.floor(this.index.get(sc.id) / BLOCK); }
  ids(b) { return this.list.slice(b * BLOCK, (b + 1) * BLOCK).map(s => s.id); }
  load(b) {
    if (this.loaded.has(b)) return this.loaded.get(b);
    let blk = null; const f = path.join(this.dir, 'b' + String(b).padStart(4, '0') + '.json');
    try { const o = JSON.parse(fs.readFileSync(f, 'utf8')); const ids = this.ids(b); if (o.ids.length === ids.length && o.ids.every((x, i) => x === ids[i])) blk = new Map(o.ids.map((id, i) => [id, o.deltas[i]])); } catch { /* absent or unreadable: computed again */ }
    this.loaded.set(b, blk); return blk;
  }
  get(sc) { if (sc.id === 'delegated') return null; const blk = this.load(this.blockOf(sc)); const d = blk ? blk.get(sc.id) : undefined; if (d) this.hits++; else this.misses++; return d || null; }
  put(sc, delta) {
    if (sc.id === 'delegated') return;
    const b = this.blockOf(sc); let m = this.pending.get(b); if (!m) this.pending.set(b, m = new Map()); m.set(sc.id, delta);
    const ids = this.ids(b); if (ids.every(id => id === 'delegated' || m.has(id))) this.flush(b, ids, m);
  }
  flush(b, ids, m) {
    const f = path.join(this.dir, 'b' + String(b).padStart(4, '0') + '.json'), t = f + '.' + process.pid + '.tmp';
    fs.writeFileSync(t, JSON.stringify({ ids, deltas: ids.map(id => m.get(id) || {}) })); fs.renameSync(t, f); this.pending.delete(b); this.loaded.delete(b);
  }
}

// ------------------------------------------------------------------------------------------------------------------------------------------------------------
// the time grid (GATE-SPEC 1.5): every integer minute of the window, plus one second either side of every boundary
export function buildGrid(P, { mode = 'dense', boundaries = [], coarseStep = 60 } = {}) {
  const { from, to } = P.BATTLE, set = new Set(), sec = 1 / 60, step = mode === 'dense' ? 1 : coarseStep;
  for (let t = Math.ceil(from); t <= to; t += step) set.add(t);
  set.add(from); set.add(to);
  for (const b of boundaries) if (b != null && Number.isFinite(b)) for (const d of [-sec, 0, sec]) { const t = b + d; if (t >= from && t <= to) set.add(t); }       // exact doubles: a sample AT a boundary must be the boundary (an event at t is in force at t)
  return [...set].sort((a, b) => a - b);
}

export class Runs {                                // presence as maximal runs of consecutive grid samples
  constructor(n) { this.n = n; this.on = new Uint8Array(n); this.a = new Float64Array(n); this.b = new Float64Array(n); this.k = new Int32Array(n); this.runs = Array.from({ length: n }, () => []); }
  put(i, present, t) {
    if (present) { this.k[i]++; if (!this.on[i]) { this.on[i] = 1; this.a[i] = t; } this.b[i] = t; }
    else if (this.on[i]) { this.runs[i].push([this.a[i], this.b[i]]); this.on[i] = 0; }
  }
  done() { for (let i = 0; i < this.n; i++) if (this.on[i]) { this.runs[i].push([this.a[i], this.b[i]]); this.on[i] = 0; } return this; }
  of(i) { return { runs: this.runs[i].map(([a, b]) => [r6(a), r6(b)]), samples: this.k[i] }; }
}

// ------------------------------------------------------------------------------------------------------------------------------------------------------------
// the scenarios of one run, their per-unit behaviours and the check of the factorisation (shared by the runners of Q05 and Q06; the child of Q04 carries its own copy of the same steps)
export function prepareScenarios(P, S, { only = null } = {}) {
  const { layer } = P, U = layer.units;
  let scenarios = S.list;
  if (only) { const w = new Set(String(only).split(String(only).includes(';') ? ';' : ',')); scenarios = scenarios.filter(s => w.has(s.id) || s.id === 'delegated'); }      // round 12: a scenario id of an interacting group holds commas (G5:C-005=v1,C-007=v0,...): a list that holds a ';' is split on ';'
  const behaviours = new Map(), hashDefault = new Map();
  const first = scenarios.find(s => s.id === 'delegated'); { const b = unitBehaviours(layer, first); behaviours.set(first.id, b); for (const [id, h] of b.hashes) hashDefault.set(id, h); }
  const cache = (!P.mutate || !Object.keys(P.mutate).length) && !process.env.BT_GATES_NO_CACHE ? new BehaviourCache(P, S) : null;      // a run with a defect injected is never cached
  for (const sc of scenarios) {
    if (sc.id === 'delegated') continue;
    const hit = cache ? cache.get(sc) : null, b = unitBehaviours(layer, sc, { delta: hit }); behaviours.set(sc.id, b);
    if (cache && !hit) cache.put(sc, deltaOf(b.hashes));
  }
  if (cache && process.env.BT_GATES_HEAPLOG) process.stderr.write('behaviour cache ' + cache.dir + ': ' + cache.hits + ' hits, ' + cache.misses + ' computed\n');
  const base = scenarios.find(s => s.id === 'delegated');
  const factor = { scenarios: scenarios.length, violations: [], joint: [], checked_units: U.length, rule: 'a unit depends on the conflicts of its own gate, on its parent\'s when its gate is a floor or absent (ArrivalModel.effective), and on stop.conflict for its legs' };
  for (const sc of scenarios) {
    const varied = Object.keys(sc.choices).filter(c => sc.choices[c] !== base.choices[c] || sc.optionText[c] !== base.optionText[c]);
    sc.varied_vs_default = varied;
    const b = behaviours.get(sc.id), changed = [];
    for (const u of U) if (b.hashes.get(u.id) !== hashDefault.get(u.id)) changed.push(u.id);
    sc.changed = changed;
    const bad = changed.filter(id => !(S.deps.get(id) || []).some(c => varied.includes(c)));
    if (bad.length) factor.violations.push({ scenario: sc.id, units: bad.slice(0, 20), n: bad.length });
  }
  const groupOfConflict = new Map(); S.groups.forEach((g, gi) => g.forEach(c => groupOfConflict.set(c, gi)));
  const groupScenarioHash = new Map();
  for (const sc of scenarios) if (sc.kind === 'group') groupScenarioHash.set(sc.group - 1 + '|' + S.groups[sc.group - 1].map(c => sc.choices[c]).join(','), behaviours.get(sc.id).hashes);
  const unitGroup = new Map();
  for (const u of U) { const ds = S.deps.get(u.id) || []; unitGroup.set(u.id, ds.length ? groupOfConflict.get(ds[0]) : null); }
  for (const sc of scenarios) if (sc.kind === 'named' && sc.id !== 'delegated') {
    const b = behaviours.get(sc.id); let compared = 0; const bad = [];
    for (const u of U) {
      const gi = unitGroup.get(u.id); if (gi == null) { if (b.hashes.get(u.id) !== hashDefault.get(u.id)) bad.push(u.id); compared++; continue; }
      const ref = groupScenarioHash.get(gi + '|' + S.groups[gi].map(c => sc.choices[c]).join(','));
      if (!ref) continue; compared++; if (ref.get(u.id) !== b.hashes.get(u.id)) bad.push(u.id);
    }
    factor.joint.push({ scenario: sc.id, compared, mismatches: bad.slice(0, 20), n_mismatch: bad.length });
  }
  return { scenarios, behaviours, hashDefault, factor, unitGroup };
}
// the scenario part of a dump: the set, the groups, the options, the factorisation, the hashes of every unit under every scenario (only the units that differ from the default are listed)
export function scenarioDump(P, S, R, extra = {}) {
  const U = P.layer.units;
  const unitsMeta = U.map((u, i) => ({ id: u.id, name: u.name, side: u.side, arm: u.arm, level: u.level, parent: u.parent, status: u.status, drawn: !!u.drawn, render: u.render.status, count: P.world.units[i].count, klass: P.world.units[i].klass, slot_kind: P.world.units[i].kind, formation_kind: u.formation && u.formation.kind, register: u.register, tier: u.tier, deps: S.deps.get(u.id) || [], group: R.unitGroup.get(u.id) == null ? null : R.unitGroup.get(u.id) + 1 }));
  const hashes = { default: Object.fromEntries(R.hashDefault), scenarios: {} };
  for (const sc of R.scenarios) { const b = R.behaviours.get(sc.id), o = {}; for (const id of sc.changed) o[id] = b.hashes.get(id); hashes.scenarios[sc.id] = o; }
  return {
    units: unitsMeta, hashes,
    scenarios: Object.fromEntries(R.scenarios.map(s => [s.id, { id: s.id, kind: s.kind, group: s.group, varied: s.varied_vs_default, choices: s.choices, optionText: s.optionText, changed: s.changed.length, note: s.note || null }])),
    scenario_set: { id: extra.id || 'S*', complete: !!extra.complete && !chunkOf(parseArgs(process.argv.slice(2))), chunk: chunkOf(parseArgs(process.argv.slice(2))) && { ...chunkOf(parseArgs(process.argv.slice(2))), complete_if_all: !!extra.complete }, count: R.scenarios.length, groups: S.groups.map((g, gi) => ({ id: gi + 1, conflicts: g, options: Object.fromEntries(g.map(c => [c, S.opts[c].map(o => o.key)])), product: g.reduce((p, c) => p * S.opts[c].length, 1), units: unitsMeta.filter(u => u.group === gi + 1).length })),
      options: Object.fromEntries(Object.entries(S.opts).map(([c, os]) => [c, os.map(o => ({ key: o.key, text: o.text }))])), factorisation: R.factor, restriction_check: extra.restriction || { checked: false } },
  };
}
export function withUnits(P, keep, fn) {                       // the layer says only what the unit set needs (the stage reads layer.both)
  if (!keep) return fn();
  const layer = P.layer, orig = layer.both;
  layer.both = sc => { const r = orig(sc); return { ...r, arrivals: r.arrivals.filter(a => keep.has(a.unit)), events: r.events.filter(e => keep.has(e.unit)) }; };
  try { return fn(); } finally { layer.both = orig; }
}
// ---- OPT-IN checkpoint of the scan's own intermediate state (DEC-GATE-RESUME-2). OFF unless BT_GATES_CKPT_DIR is set; with it unset nothing below is reached and the scan is exactly what it was.
// What is saved: the `scanned` set, `records`, `scans` and the index of the last scenario fully handled, nothing else. No judgement, threshold or gate logic reads or changes it. The file is written
// atomically (tmp, fsync, rename, fsync of the folder) and is named and keyed by a hash of: the content of every input and source file the run reads (cacheKey), this runner's own source, the
// mutation module, the arguments (minus --out), the scenario ids and the chunk i/n. A checkpoint whose stored key differs from the key of the run in hand is never loaded (it is ignored with a note on stderr).
// BT_GATES_CKPT_SECS (default 30; 0 = after every scenario) is the least time between two writes.
export function openCkpt(tag, scenarios, { extraFiles = [], extra = '' } = {}) {
  const dir = process.env.BT_GATES_CKPT_DIR; if (!dir) return null;
  const args = parseArgs(process.argv.slice(2)); delete args.out;
  const entry = process.argv[1] ? path.resolve(process.argv[1]) : null, ck = chunkOf(args);
  const fileSha = f => { try { return crypto.createHash('sha256').update(realRead.call(fs, f)).digest('hex'); } catch { return 'unreadable'; } };
  const mut = args.mutate && args.mutate !== true ? fileSha(path.resolve(args.mutate)) : null;
  const key = sha(JSON.stringify({ v: 1, tag, args, entry: entry && fileSha(entry), mut, inputs: cacheKey([...(entry ? [entry] : []), ...extraFiles]), scenarios: sha(scenarios.map(s => s.id).join('\n')), n: scenarios.length, extra }));
  fs.mkdirSync(dir, { recursive: true });
  const file = path.join(dir, `ckpt-${tag}-${ck ? ck.i + 'of' + ck.n : 'all'}-${key.slice(0, 16)}.json`), every = Math.max(0, +(process.env.BT_GATES_CKPT_SECS ?? 30)) * 1000;
  let last = Date.now(), writes = 0;
  const killAfter = +(process.env.BT_GATES_CKPT_TEST_KILL_AFTER || 0);      // test hook only (tests/governance/gates/test_scan_ckpt.py): SIGKILL this process right after the k-th checkpoint write, as a VM restart would
  const write = (si, scanned, records, scans, elapsed) => {
    const part = file + '.part', fd = fs.openSync(part, 'w');
    try { fs.writeSync(fd, JSON.stringify({ schema: 'bt-scan-ckpt/1', key, tag, si, elapsed_ms: elapsed, scanned: [...scanned], records, scans })); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
    fs.renameSync(part, file);
    try { const d = fs.openSync(dir, 'r'); try { fs.fsyncSync(d); } finally { fs.closeSync(d); } } catch { /* a folder that cannot be fsynced: the rename is still atomic */ }
    last = Date.now(); writes++;
    if (killAfter && writes >= killAfter) process.kill(process.pid, 'SIGKILL');
  };
  return {
    file, key,
    load() {
      let d; try { d = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return null; }
      if (!d || d.schema !== 'bt-scan-ckpt/1' || d.key !== key || d.tag !== tag || !Array.isArray(d.scanned) || !Array.isArray(d.scans)) { process.stderr.write('checkpoint ' + file + ' is not for this run: ignored\n'); return null; }
      process.stderr.write('checkpoint ' + file + ': resuming after scenario index ' + d.si + ' (' + d.scans.length + ' scans)\n');
      return { si: d.si, scanned: new Set(d.scanned), records: d.records, scans: d.scans, elapsed: d.elapsed_ms || 0 };
    },
    tick(si, scanned, records, scans, elapsed, force = false) { if (force || Date.now() - last >= every) write(si, scanned, records, scans, elapsed); },
  };
}
// visit the scenarios in order; for each, the units whose (unit, behaviour) has not been scanned yet are `need`; scanFn(sc, keepOrNull, need) returns {units:{id:record}, ...scan info}
export function driveScans(P, R, scanFn, { selectedUnits = null } = {}) {
  const U = P.layer.units, ck = chunkOf(parseArgs(process.argv.slice(2))), cp = openCkpt('drive', R.scenarios), prev = cp && cp.load();
  let scanned = new Set(), records = {}, scans = [], t0 = Date.now(), done = -1;
  if (prev) { scanned = prev.scanned; records = prev.records; scans = prev.scans; done = prev.si; t0 = Date.now() - prev.elapsed; }
  let si = -1;
  for (const sc of R.scenarios) {
    si++; if (si <= done) continue;                                // already handled before the restart (only when a checkpoint was loaded)
    if (ck && si % ck.n !== ck.i) continue;                 // a chunk scans every n-th scenario (one node process per chunk: the heap of a whole S* scan exceeds 8 GB); q456_chunks.py merges the dumps
    const B = R.behaviours.get(sc.id), need = new Set();
    for (const u of U) { if (selectedUnits && !selectedUnits.has(u.id)) continue; const key = u.id + '|' + B.hashes.get(u.id); if (!scanned.has(key)) need.add(u.id); }
    if (!need.size) { scans.push({ scenario: sc.id, scanned_units: 0, skipped: 'every unit behaves as in a scan already made' }); if (cp) cp.tick(si, scanned, records, scans, Date.now() - t0); continue; }
    const full = !selectedUnits && (need.size >= U.length * 0.9 || sc.id === 'delegated');
    const res = scanFn(sc, full ? null : need, need);
    for (const [id, rec] of Object.entries(res.units)) { if (!need.has(id)) continue; scanned.add(id + '|' + rec.hash); (records[id] = records[id] || {})[rec.hash] = { ...rec, scanned_in: sc.id }; }
    scans.push({ scenario: sc.id, scanned_units: need.size, full, ...res.info, ms: Date.now() - t0 });
    if (cp) cp.tick(si, scanned, records, scans, Date.now() - t0, need.size > 0 && full);   // a full scan is the expensive step: always saved right after it
    if (process.env.BT_GATES_HEAPLOG) process.stderr.write('heap ' + sc.id + ' ' + Math.round(process.memoryUsage().heapUsed / 1e6) + ' MB, scanned ' + need.size + '\n');
  }
  if (cp) cp.tick(R.scenarios.length - 1, scanned, records, scans, Date.now() - t0, true);
  return { records, scans };
}

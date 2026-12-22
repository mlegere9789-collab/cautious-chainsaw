// The query library of the realization harness (gate Q17). It loads the SAME data and modules the Battle Theatre shell loads (app/src: the history layer, the world, the stage, the environment,
// the weather timeline, the structures model and the artillery/works lists) and answers, for any minute of the window, what the picture shows:
//   units:       is the unit on the field, where (lng, lat, metres from a named place), what is it doing (march, fire, build_works ...), its figures, its losses so far;
//   structures:  the state of a building, fence, work or hospital (the shell's own state engine) and whether anything is drawn for it;
//   weather/sky: the weather record, the drawn weather state (precipitation, cloud, wetness, fog, wind, temperature) and the sun and moon;
//   casualties:  the men who leave the line (killed, wounded, missing) in a window;
//   cards:       the event cards and the epilogue content the product shows (module adapters, absent until the owning workstream adds them);
//   places:      the gazetteer (gazetteer.mjs).
// Nothing here writes a file, draws, or decides what a row means; checks.mjs compares what is shown with what a record says.
//
//   const P = await openProduct();                         // the shell's opening scenario (the delegated defaults)
//   P.scene('pdf').unitAt('cs-2c-early', minOf(7, 1, 8));  // another scenario: 'default', 'pdf', or { choices: { 'C-021': 'v1' } }
//
// A time is a number of minutes since 1863-06-01 00:00 local mean time (app/src/clock.mjs) or 'YYYY-MM-DDTHH:MM'.
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL, fileURLToPath } from 'node:url';
import { ROOT, BT, APP, GOV, REAL, readJSON, readJSONL, readText, exists, rel, sha256, sha256File, noteRead, trackedReads, walkFiles, toMin, isoOf, round, tokens, designators, designatorHits, fold, unpossess, wordInfo, wordKey } from './lib.mjs';
import { Places, distM, measure } from './gazetteer.mjs';

const T_ = x => (typeof x === 'number' ? x : toMin(x));
const NEVER = { from: Infinity, to: null };          // the stage's presence of a unit with no arrival record (app/src/stage.mjs)
const PLACE_WORDS = new Set(['hill', 'hills', 'ridge', 'run', 'creek', 'road', 'pike', 'woods', 'wood', 'farm', 'field', 'house', 'church', 'knoll', 'top', 'den', 'orchard', 'lane', 'spring', 'mill', 'bridge', 'station', 'hall', 'barn', 'town', 'street', 'grove', 'gap', 'cut', 'cuts', 'mountain', 'river']);

// a person given as initials and a surname ("F. Lee", "W. H. F. Lee/Chambliss", "J. M. Jones"): the initials are taken out of the text and kept (the last one) for the surname, which then names the unit only with that
// initial before it ("Fitz Lee", "F. Lee"), never as a bare "Lee". A full given name ("Robert E. Lee", "George G. Meade") is not a run of initials: the bare surname names.
const TITLE_PREFIX = /^(\s*(?:(?:MG|BG|LTG|Gen|General|Maj|Major|Col|Colonel|Lt|Lieutenant|Capt|Captain|Brig|Dr|Rev|Prof)\.?\s+)*)/i;
export function splitInitials(text) {
  const inits = {}, parts = String(text || '').split(/([\/,;])/), out = parts.map(part => {
    if (/^[\/,;]$/.test(part)) return part; const t = TITLE_PREFIX.exec(part)[1], rest = part.slice(t.length), m = /^((?:\p{Lu}\.\s*)+)(\p{Lu}[\p{L}’']+)(.*)$/su.exec(rest);
    if (!m) return part; inits[wordKey(m[2])] = m[1].replace(/[^A-Za-z]/g, '').slice(-1).toLowerCase(); return t + m[2] + m[3];
  });
  return { text: out.join(''), inits };
}
// the surnames of the commanders a layer unit lists: "MG George G. Meade" -> meade, "Chambliss (for W. H. F. Lee)" -> chambliss (the parenthesis is a remark), "F. Lee/Chambliss" -> lee (needs the initial f), chambliss, "von Steinwehr" -> steinwehr
const NOT_NAME = new Set(['mg', 'bg', 'ltg', 'gen', 'general', 'maj', 'major', 'col', 'colonel', 'lt', 'lieutenant', 'capt', 'captain', 'brig', 'dr', 'rev', 'prof', 'sgt', 'cpl', 'pvt', 'acting', 'for', 'of', 'the', 'and', 'von', 'van', 'de', 'du']);
export function surnamesOf(c) {
  return String(c || '').replace(/\([^)]*\)/g, ' ').split(/[\/,;]| and /).map(part => {
    const { text, inits } = splitInitials(part), w = (text.match(/\p{L}[\p{L}’']*/gu) || []).filter(x => x.replace(/[’']/g, '').length > 1 && !NOT_NAME.has(wordKey(x)));
    if (!w.length) return null; const key = wordKey(w[w.length - 1]); return { key, init: inits[key] || null, given: w.length > 1 ? wordKey(w[w.length - 2])[0] || null : null };
  }).filter(Boolean);
}
const uniqBy = (a, f) => { const seen = new Set(); return a.filter(x => { const k = f(x); if (seen.has(k)) return false; seen.add(k); return true; }); };

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
// loading: one shared load per process (the layer, world, terrain and environment are scenario independent); a scene is the stage under one scenario
// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
function installFetchShim() {                           // every file the shell's loaders fetch is noted (lib.mjs noteRead): the digest of the inputs of a run hashes them
  if (globalThis.__btFetchShim) return; globalThis.__btFetchShim = true; const real = globalThis.fetch;
  globalThis.fetch = async (url) => {
    const u = String(url);
    if (u.startsWith('file:')) { const p = fileURLToPath(u); if (!fs.existsSync(p)) return new Response('nf', { status: 404 }); const b = fs.readFileSync(p); noteRead(p); return new Response(b, { status: 200 }); }
    return real(url);
  };
}
const imp = rp => import(pathToFileURL(path.join(APP, rp)).href);
// the modules the product lists in src/ext/index.mjs (the product loads nothing else)
async function readExtList() {
  const p = path.join(APP, 'src/ext/index.mjs'); if (!exists(p)) return { listed: [], file: null };
  const m = await import(pathToFileURL(p).href + '?t=' + fs.statSync(p).mtimeMs); return { listed: Array.isArray(m.default) ? m.default.slice() : [], file: rel(p) };
}

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
// the vegetation layer of the product: crops, woods and orchards by date (app/src/ext/vegetation: VegModel, stateAt, cropOf, pure and loadable in node, over app/data/vegetation.json), as the product loads it
// (the module is listed in src/ext/index.mjs). The layer holds its own conflicts (CF-VEG-LRT, CF-VEG-UNDER, CF-VEG-HOUCK, CF-VEG-RAIN, CF-VEG-HARVEST, CF-VEG-MCPHERSON: model.scenarios; the shell's conflict
// list does not carry them): a scenario of the harness chooses them as it chooses any conflict ("CF-VEG-RAIN:pdf_flattened", or a `choices` object), and a value equal to the layer's own default is no choice.
// A plot is a unit of the layer: V-nnnn (assigned in a fixed order from the land-cover layer) or its stable name `lc` (LC-FIELD-0001); both name it.
// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
const NO_VEG = reason => ({ available: false, reason, scenarios: {}, ids: [] });
class Vegetation {
  constructor(mod, data) {
    this.available = true; this.mod = mod; this.model = new mod.VegModel(structuredClone(data)); this.meta = data.meta || {};
    this.scenarios = this.model.scenarios; this.ids = Object.keys(this.scenarios).sort(); this.units = this.model.units;
    this.byName = new Map(); for (const u of this.units) { this.byName.set(u.id, u); if (u.lc) this.byName.set(u.lc, u); }
  }
  defaultOf(id) { return this.scenarios[id].default; }
  resolve(name) { return this.byName.get(name) || null; }
  // the plots a selector { cls, crop } (a name or a list of names each) finds under the choices, AS THE PICTURE DRAWS THEM: the crop is the crop drawn under them (cropOf: CF-VEG-MCPHERSON changes the crop of some cells),
  // and a wood or a stand of trees that the choices read as treeless (CF-VEG-LRT unwooded, CF-VEG-HOUCK clear-cut: trees.keep 0) is a bare plot there, not a woodlot: a class of woodlots is the woodlots drawn. A plot NAMED
  // by a check is never dropped: it fails the tree checks in such a reading, and the record says so or excludes the reading.
  select(where, choices = {}) {
    const w = where && typeof where === 'object' ? where : {}, cls = [].concat(w.cls || []), crop = [].concat(w.crop || []), t0 = T_('1863-06-27T00:00');                         // a minute inside the battle chapter: the share of trees kept does not depend on the minute
    return this.units.filter(u => (!cls.length || cls.includes(u.cls)) && (!crop.length || crop.includes(this.mod.cropOf(this.model, u, choices))) && !((u.cls === 'woods' || u.cls === 'scatter') && cls.length && this.stateAt(u, t0, choices).trees?.keep === 0));
  }
  stateAt(u, tMin, choices = {}) { return this.mod.stateAt(this.model, u, T_(tMin), choices); }
  sampleTimes() { return this.mod.sampleTimes(this.model); }
  crops() { return Object.keys(this.model.cal.crops); }          // the crops of the layer's calendar: what a selector may name
}
async function loadVegetation() {
  const modFile = path.join(APP, 'src/ext/vegetation/model.mjs'), dataFile = path.join(APP, 'data/vegetation.json');
  if (!exists(modFile)) return NO_VEG('app/src/ext/vegetation/model.mjs does not exist: the product has no vegetation layer to ask');
  if (!exists(dataFile)) return NO_VEG('app/data/vegetation.json does not exist: the vegetation layer has no data');
  const ext = await readExtList(); if (!ext.listed.includes('vegetation/index.mjs')) return NO_VEG('the vegetation layer exists but is not listed in src/ext/index.mjs, so the product does not load it');
  try { return new Vegetation(await imp('src/ext/vegetation/model.mjs'), readJSON(dataFile)); }
  catch (e) { return NO_VEG(`the vegetation layer failed to load: ${String(e && e.message || e).slice(0, 200)}`); }
}
let SHARED = null;
async function loadShared() {
  if (SHARED) return SHARED;
  installFetchShim();
  const [{ nodeTerrain }, data, { createRealHistory }, { worldFromUnits }, { Stage }, { makeGeo }, { Environment }, clock, contract, defaults] = await Promise.all([imp('tools/node-terrain.mjs'), imp('src/data.mjs'), imp('src/history/real.mjs'), imp('src/world-from-units.mjs'), imp('src/stage.mjs'), imp('src/geo.mjs'), imp('src/environment.mjs'), imp('src/clock.mjs'), imp('src/history/contract.mjs'), imp('src/scenario-defaults.mjs')]);
  const T = await nodeTerrain(), geo = makeGeo(T);
  const [conflicts, [eph, wxf]] = await Promise.all([data.loadConflicts(), data.loadEnvironmentFiles()]);
  const env = new Environment(eph, wxf), civilDawn = m => { const e = env.sunEvents(m); return e && e.civil_dawn != null ? e.civil_dawn : null; };
  const raw = await data.loadHistoryData();
  const layer = createRealHistory({ raw, T, helpers: { civilDawn } }), world = worldFromUnits(T, geo, layer);
  const tolerances = readJSON(path.join(path.dirname(fileURLToPath(import.meta.url)), 'tolerances.json'));
  const places = new Places({ tolerances }), veg = await loadVegetation();
  SHARED = { T, geo, conflicts, eph, wxf, env, raw, layer, world, Stage, clock, contract, defaults, data, places, tolerances, veg, createRealHistory };
  return SHARED;
}

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
export class Product {
  constructor(S) {
    Object.assign(this, S); this._scenes = new Map(); this._struct = null; this._wx = new Map(); this.byId = new Map(S.layer.units.map(u => [u.id, u])); this.index = new Map(S.layer.units.map((u, i) => [u.id, i]));
    this.children = new Map(); for (const u of S.layer.units) if (u.parent) (this.children.get(u.parent) || this.children.set(u.parent, []).get(u.parent)).push(u.id);
    this._uidx = null; this.adapters = null;
  }
  // ---- scenarios. A scenario spec is 'default' (the shell's opening scenario: every conflict on its delegated default, every structure on the schedule's own reading), 'pdf' (the plan's recommended values) or
  // an object { id?, label?, from?, choices?, structure? }: `choices` are conflict choices (C-nnn: option key; as the shell stores them, an absent choice is the plan's value, so a choices-only object starts
  // from the plan's values; `from: 'default'` starts it from the opening scenario instead), `structure` are the readings of single structures the viewer picks on a card ({ 'bld-rock-creek-rr-bridge': 'jun26' },
  // the names the state schedule gives: state engine scenariosFor). An object with `structure` only is the opening scenario plus those readings. Every scenario has an id (scenarioId) that a record, a check
  // and RESULTS.json use.
  scenarioSpec(spec = 'default') {
    const { conflicts, defaults } = this, def = this.data.DEFAULT_SCENARIO(conflicts);
    if (spec === 'default' || spec == null) return { ...def, key: 'default', choices: { ...def.choices }, structure: {} };
    if (spec === 'pdf') return { id: 'pdf-recommended', key: 'pdf', label: 'PDF recommended, pending owner', choices: defaults.pdfChoices(conflicts), structure: {} };
    if (typeof spec === 'string') {                  // "C-004:v1": the opening scenario with that one conflict on that value (the scenarios of a row's group, scenarioGroup)
      const m = /^(C-\d{3}|CF-[A-Z0-9-]+):(\S+)$/.exec(spec), vc = m && this.veg.scenarios[m[1]];
      if (vc) {                                     // a conflict of the vegetation layer ("CF-VEG-RAIN:pdf_flattened"); the layer's own default is no choice, so that the scenario is the opening scenario itself
        const vo = vc.options[m[2]]; if (!vo) throw new Error(`conflict ${m[1]} (the vegetation layer) has no value "${m[2]}" (${Object.keys(vc.options).join(', ')})`);
        return { id: spec, key: spec, label: `${m[1]} = ${vo.label}`, choices: { ...def.choices, ...(m[2] === vc.default ? {} : { [m[1]]: m[2] }) }, structure: {} };
      }
      const c = m && conflicts.find(x => x.id === m[1]), o = c && c.options.find(x => x.key === m[2]);
      if (m && !c) throw new Error(`unknown conflict "${m[1]}" in scenario "${spec}"`); if (c && !o) throw new Error(`conflict ${m[1]} has no value "${m[2]}" (${c.options.map(x => x.key).join(', ')})`);
      if (o) return { id: spec, key: spec, label: `${m[1]} = ${o.label}`, choices: { ...def.choices, [m[1]]: m[2] }, structure: {} };
    }
    if (typeof spec === 'object' && !Array.isArray(spec)) {
      const from = spec.from || (spec.choices ? 'none' : 'default'), base = from === 'default' ? def.choices : from === 'pdf' ? defaults.pdfChoices(conflicts) : {};
      if (!['default', 'pdf', 'none'].includes(from)) throw new Error(`scenario "from" is default, pdf or none (found ${JSON.stringify(spec.from)})`);
      const choices = { ...base, ...(spec.choices || {}) }, structure = { ...(spec.structure || {}) };
      for (const [k, vc] of Object.entries(this.veg.scenarios)) if (choices[k] != null) { if (!vc.options[choices[k]]) throw new Error(`conflict ${k} (the vegetation layer) has no value "${choices[k]}" (${Object.keys(vc.options).join(', ')})`); if (choices[k] === vc.default) delete choices[k]; }
      for (const [k, v] of Object.entries(structure)) if (typeof k !== 'string' || typeof v !== 'string' || !k || !v) throw new Error(`scenario structure readings are { "<structure id>": "<reading name>" } (found ${JSON.stringify(spec.structure)})`);
      return { id: 'custom', key: spec.id || this._computedId(spec, from, base), label: spec.label || spec.id || 'custom', choices, structure };
    }
    throw new Error(`unknown scenario "${spec}" (use 'default', 'pdf' or { choices, structure })`);
  }
  _computedId(spec, from, base) {
    const parts = Object.entries({ ...(spec.choices || {}) }).filter(([k, v]) => base[k] !== v).sort(([a], [b]) => (a < b ? -1 : 1)).map(([k, v]) => `${k}=${v}`), st = Object.entries(spec.structure || {}).sort(([a], [b]) => (a < b ? -1 : 1)).map(([k, v]) => `structure:${k}=${v}`);
    const all = [...parts, ...st]; return all.length ? (from === 'pdf' ? 'pdf+' : '') + all.join('+') : from === 'pdf' ? 'pdf' : from === 'default' ? 'default' : 'none-chosen';
  }
  // the activities a unit can show: the stage's (the contract's ACTIVITIES table: a workstream that adds one, as the camp-life module will, is followed without a change here) and the two the picture adds (crowd/anim.mjs)
  activities() { const stage = Object.keys(this.contract.ACTIVITIES); return { stage, names: [...new Set([...stage, 'halt_mounted', 'skirmish'])] }; }
  scenarioId(spec = 'default') { return this.scenarioSpec(spec).key; }
  // the choices the shell reads (the conflicts C-nnn and CF-WIND ...): the vegetation layer's CF-VEG-* choices change nothing in the stage, the weather or the structures, so a scene is built once for all of them
  shellChoices(choices) { return Object.fromEntries(Object.entries(choices || {}).filter(([k]) => !(k in this.veg.scenarios))); }
  vegChoices(choices) { return Object.fromEntries(Object.entries(choices || {}).filter(([k]) => k in this.veg.scenarios)); }
  // the scenarios of a row's conflict group (GATE-SPEC-A TL-8): the shell's default, and for every conflict a row names (C-nnn in its text) one scenario per selectable value, everything else on its default
  conflictScenarios(text) {
    const ids = [...new Set(String(text || '').match(/\bC-\d{3}\b/g) || [])], base = this.scenarioSpec('default'), out = ['default'];
    for (const id of ids) { const c = this.conflicts.find(x => x.id === id); if (!c) continue; for (const o of c.options) { if (o.key === 'range') continue; out.push({ id: `${id}:${o.key}`, label: `${id} = ${o.label}`, choices: { ...base.choices, [id]: o.key } }); } }
    return out;
  }
  // ---- the scenario group of a row (GATE-SPEC TL-8, 6.4 V6): "every value of every conflict the row names and every conflict of the group reaching the row's units is a selectable scenario and the
  // realization is valid under each". A conflict REACHES a unit when it is on the ledger gate chain of the unit or of one of its leaves (arrivals.mjs ArrivalModel.effective: its own gate or the one it inherits)
  // or a path stop of its plan names it (history/real.mjs plans, stop.conflict: C-043); it reaches the weather and sky of a minute when the environment's record for that minute lists it (environment.mjs weatherAt
  // .conflicts); it reaches a structure or a work as the readings the state engine offers for it (scenariosFor: jun26, jun27 ...). One scenario per value, every other conflict on its delegated default.
  unitConflicts(ids) {
    const out = {}, add = (cid, id, how) => { const m = out[cid] || (out[cid] = {}); (m[id] || (m[id] = new Set())).add(how); };
    for (const id of ids) for (const x of new Set([id, ...this.leaves(id, { onField: false })])) {
      const e = this.layer.model.effective(x, {}, {}); for (const c of (e && e.conflicts) || []) add(c, id, 'gate');
      const plan = this.layer.plans.get(x); for (const st of (plan && plan.stops) || []) if (st && st.conflict) add(st.conflict, id, 'path');
    }
    return Object.fromEntries(Object.entries(out).sort(([a], [b]) => (a < b ? -1 : 1)).map(([c, m]) => [c, Object.entries(m).map(([unit, how]) => ({ unit, via: [...how].sort() }))]));
  }
  async weatherConflicts(fromMin, toMin) {      // the conflicts the environment lists at any whole minute of a span
    const ids = new Set(); for (let t = Math.ceil(T_(fromMin) - 1e-9); t <= Math.floor(T_(toMin) + 1e-9); t++) for (const c of (this.env.weatherAt(t, this.scenarioSpec('default').choices) || {}).conflicts || []) ids.add(c);
    return [...ids].sort();
  }
  async structureReadings(ids) {                // { id: ['jun26', 'jun27'] }: the readings other than the default that the state engine offers for a structure or a work (E-nn)
    const S = await this.structures('default'), out = {};
    for (const id of ids) {
      const names = new Set(); for (const o of S.byState.get(id) || []) if (o.state_id && S.engine.knows(o.state_id)) for (const r of S.engine.scenariosFor(o.state_id)) names.add(r);
      if (!names.size && S.engine.knows(id)) for (const r of S.engine.scenariosFor(id)) names.add(r);
      const list = [...names].filter(r => r !== 'default').sort(); if (list.length) out[id] = list;
    }
    return out;
  }
  // a conflict of the vegetation layer REACHES a check when it changes the state of a plot the check looks at at some minute of the span: the plots it names (a V-nnnn or an lc), and the plots its selectors find under the opening scenario
  // or under any one value of any conflict of the layer (CF-VEG-MCPHERSON gives some cells another crop). The probe compares the state under each value with the opening scenario's at the first minute, the last and every
  // tolerances.json vegetation.reach_stride_min minutes between: a difference between two readings of one of the layer's conflicts lasts as long as an event of the layer (90 minutes or more) or a day of its calendar, never
  // minutes; the check itself evaluates every whole minute. -> [{ id, how: { options: [values that change a plot], example: 'V-nnnn at <time>' } }]
  vegetationReach({ plots = [], where = [], span = null } = {}) {
    const V = this.veg; if (!V.available || !span) return [];
    const sel = new Map(); for (const n of plots) { const u = V.resolve(n); if (u) sel.set(u.id, u); }
    const sets = [{}]; for (const id of V.ids) for (const k of Object.keys(V.scenarios[id].options)) if (k !== V.defaultOf(id)) sets.push({ [id]: k });
    for (const w of where) for (const ch of sets) for (const u of V.select(w, ch)) sel.set(u.id, u);
    const a = Math.ceil(T_(span.from) - 1e-9), b = Math.floor(T_(span.to) + 1e-9), step = Math.max(1, (this.tolerances.vegetation || {}).reach_stride_min || 10), minutes = new Set([a <= b ? a : T_(span.from)]); if (a <= b) { for (let t = a; t <= b; t += step) minutes.add(t); minutes.add(b); }
    const out = [];
    for (const id of V.ids) {
      const changed = []; let example = null;
      for (const key of Object.keys(V.scenarios[id].options)) {
        if (key === V.defaultOf(id)) continue;
        let hit = null; for (const u of sel.values()) { for (const t of minutes) if (JSON.stringify(V.stateAt(u, t, { [id]: key })) !== JSON.stringify(V.stateAt(u, t, {}))) { hit = `${u.id} at ${isoOf(t)}`; break; } if (hit) break; }
        if (hit) { changed.push(key); example = example || hit; }
      }
      if (changed.length) out.push({ id, how: { options: changed, example } });
    }
    return out;
  }
  // -> { conflicts: [{ id, named, units: [{ unit, via }], weather, vegetation? }], readings: { id: [name] }, specs: [spec], ids: [scenario id] }; specs[0] is the opening scenario. `vegetation` ({ plots, where, span }): the plots
  // and selectors of a vegetation_state check and the minutes it looks at
  async scenarioGroup({ text = '', units = [], structures = [], span = null, vegetation = null } = {}) {
    const named = [...new Set(String(text || '').match(/\bC-\d{3}\b/g) || [])].filter(id => this.conflicts.some(c => c.id === id)), reach = this.unitConflicts(units), wx = span ? await this.weatherConflicts(span.from, span.to) : [];
    const ids = [...new Set([...named, ...Object.keys(reach), ...wx])].sort(), conflicts = ids.map(id => ({ id, named: named.includes(id), units: reach[id] || [], weather: wx.includes(id) }));
    const vreach = vegetation ? this.vegetationReach(vegetation) : [];
    for (const r of vreach) conflicts.push({ id: r.id, named: false, units: [], weather: false, vegetation: r.how });
    const readings = await this.structureReadings(structures), specs = ['default'];
    for (const id of ids) { const c = this.conflicts.find(x => x.id === id); if (!c) continue; for (const o of c.options) if (o.key !== 'range') specs.push(`${id}:${o.key}`); }
    for (const r of vreach) for (const key of Object.keys(this.veg.scenarios[r.id].options)) specs.push(`${r.id}:${key}`);
    for (const [id, rs] of Object.entries(readings)) for (const r of rs) specs.push({ structure: { [id]: r } });
    const seen = new Set(), uniq = specs.filter(x => { const k = this.scenarioKey(x); if (seen.has(k)) return false; seen.add(k); return true; });       // "C-004:delegated" is the opening scenario itself
    return { conflicts, readings, specs: uniq, ids: uniq.map(x => this.scenarioId(x)) };
  }
  // the identity of a scenario for comparison: the conflict choices and the structure readings, whatever the scenario is called
  scenarioKey(spec) { const sc = this.scenarioSpec(spec); return JSON.stringify([sc.choices, Object.entries(sc.structure || {}).sort(([a], [b]) => (a < b ? -1 : 1))]); }
  // a Scene is the stage under one set of conflict choices (the structure readings change nothing in the stage); scenes with the same choices are one. A scene costs about 0.4 s and 30 MB (50 to 75 MB with its
  // structures bundle), and a record that runs its whole scenario group builds one per value of every conflict that reaches it: the least recently used are dropped beyond tolerances.json sampling.scenes_cached, so that a run
  // of the whole timeline never holds more than that. A scene asked for again after it was dropped is built again and answers the same: it is a function of its choices.
  scene(spec = 'default') {
    const sc = this.scenarioSpec(spec), shell = this.shellChoices(sc.choices), key = JSON.stringify(shell); let s = this._scenes.get(key);
    if (s) { this._scenes.delete(key); this._scenes.set(key, s); return s; }                      // the most recently used is last
    s = new Scene(this, { id: sc.id, label: sc.label, choices: shell }, key, spec); this._scenes.set(key, s);
    const cap = Math.max(2, (this.tolerances.sampling && this.tolerances.sampling.scenes_cached) || 8); while (this._scenes.size > cap) this._scenes.delete(this._scenes.keys().next().value);
    return s;
  }
  // ---- units: static facts
  unit(id) { const u = this.byId.get(id); return u || null; }
  ancestors(id) { const out = []; let u = this.byId.get(id); while (u && u.parent) { out.push(u.parent); u = this.byId.get(u.parent); } return out; }
  descendants(id) { const out = []; const walk = x => { for (const c of this.children.get(x) || []) { out.push(c); walk(c); } }; walk(id); return out; }
  // the leaf units of a formation (a unit with no children is its own leaf). onField: only the leaves the layer lists on the field (status on_field or partly_on_field)
  leaves(id, { onField = true } = {}) {
    const u = this.byId.get(id); if (!u) return [];
    const kids = this.children.get(id) || []; const ls = kids.length ? kids.flatMap(c => this.leaves(c, { onField: false })) : [id];
    return onField ? ls.filter(x => { const s = this.byId.get(x).status; return s === 'on_field' || s === 'partly_on_field'; }) : ls;
  }
  // the words of the printed timeline that occur in LOWER case somewhere: ordinary words (day, stone, early, hill, iron ...). A surname or a name that is also an ordinary word names a unit only in a naming
  // context (a possessive, a unit noun after it, a title before it); lib.mjs wordInfo.
  lowerVocab() {
    if (this._lv) return this._lv; const out = new Set();
    for (const f of ['timeline_seed.jsonl', 'epilogue_seed.jsonl']) { const p = path.join(GOV, f); if (!exists(p)) continue; for (const r of readJSONL(p)) for (const m of String(r.text_raw || '').matchAll(/(?<![\p{L}’'-])[a-z][a-z’']*(?![\p{L}-])/gu)) out.add(wordKey(m[0])); }
    return (this._lv = out);
  }
  _unitIndex() {
    if (this._uidx) return this._uidx;
    const out = new Map();
    for (const u of this.layer.units) {
      // a person given as initials and a surname ("F. Lee", "W. H. F. Lee/Chambliss", "J. M. Jones"): the surname names the unit only with the last initial before it ("Fitz Lee", "F. Lee"), never as a bare "Lee"
      const own0 = String(u.name).replace(/\(.*$/, '').trim(), { text: own, inits } = splitInitials(own0);
      // an army is named by its whole name ("Army of the Potomac"), never by the river or the region alone
      const tk = (u.level === 'army' ? fold(unpossess(own)).replace(/[^a-z0-9]+/g, ' ').split(' ').filter(w => w && !['the', 'of', 'and'].includes(w)) : tokens(own)).filter(w => !PLACE_WORDS.has(w));
      out.set(u.id, { own: own0, tokens: tk, inits, needsArm: u.arm === 'artillery' && tk.length === 1, numbered: /^\d/.test(own), designators: designators(u.name + ' ' + (u.short || '')), commanders: uniqBy((u.commanders || []).flatMap(surnamesOf), c => c.key + '/' + (c.init || '')), level: u.level });
    }
    // a surname borne by commanders of different given names (Lee: Robert E. at the army, Fitzhugh at a brigade) names bare only the most senior of them; the others need their given initial ("Fitz Lee", "F. Lee"). A commander given by his full first name carries that initial
    const RANK = ['army', 'corps', 'division', 'brigade', 'group', 'artillery_brigade', 'artillery_battalion', 'artillery_group', 'command'], rk = l => { const i = RANK.indexOf(l); return i < 0 ? RANK.length : i; };
    const bearers = new Map(); for (const [id, x] of out) for (const c of x.commanders) { const e = bearers.get(c.key) || { givens: new Set(), best: RANK.length }; if (c.given || c.init) e.givens.add(c.init || c.given); e.best = Math.min(e.best, rk(x.level)); bearers.set(c.key, e); }
    for (const [id, x] of out) x.commanders = x.commanders.map(c => { const e = bearers.get(c.key); return !c.init && c.given && e.givens.size > 1 && rk(x.level) > e.best ? { ...c, init: c.given } : c; });
    return (this._uidx = out);
  }
  // the units a text names, with the reason: a regiment or battery by its designator ("6th Wisconsin" = 6 WI), a formation by the words of its own name (Early, Meredith's Iron Brigade), a brigade, division or
  // corps by its commander's surname. A name is a PROPER NOUN: capitalised in the text, and where it is also an ordinary word of the timeline (lowerVocab) only in a naming context (lib.mjs wordInfo): "Day's
  // brigade" names Day's brigade, "all day" does not; "Stone's brigade" does, "a stone wall" does not. Place names are blanked first, so that "Cemetery Hill" never names a general Hill. -> [{ id, why, score }]
  unitsNamedIn(text) {
    const blank = this._blank(text), info = wordInfo(blank), amb = this.lowerVocab(), hits = designatorHits(blank), idx = this._unitIndex(), out = [];
    // a name is capitalised (with its initial before it where the layer gives initials); a name of several words needs one of them that is no ordinary word, or in a naming context ("Army of the Potomac": Potomac)
    const cap = (w, init = null) => { const i = info.get(w); return !!i && i.cap && (!init || i.prev.has(init)); }, strong = w => !amb.has(w) || (info.get(w) || {}).ctx;
    const named = (w, init = null) => cap(w, init) && strong(w), allNamed = (toks, inits) => toks.length > 0 && toks.every(w => cap(w, inits[w])) && toks.some(strong);
    // a designator names a unit only if the words after it agree with the unit: "26th Pennsylvania Emergency Militia" is not the 26th PA Volunteers, "35th Va Cav Bn" is a cavalry unit, "1st Va Artillery" an artillery unit
    const agrees = (h, u) => { const a = h.after; if (/^(emergency|militia|state militia)\b/.test(a)) return /militia/i.test(u.name); if (/^(cav|cavalry|cav bn)\b/.test(a)) return u.arm === 'cavalry'; if (/^(art|artillery|battery|btty|light artillery)\b/.test(a)) return u.arm === 'artillery'; return true; };
    const des = { has: (k, u) => hits.some(h => h.key === k && agrees(h, u)) };
    for (const [id, x] of idx) {
      const u = this.byId.get(id); let why = null, score = 0;
      if (x.designators.size && [...x.designators].some(d => des.has(d, u))) { why = 'designator ' + [...x.designators].filter(d => des.has(d, u)).join(','); score = 3; }
      else if (!x.numbered && allNamed(x.tokens, x.inits) && (!x.needsArm || /\b(artillery|batter(?:y|ies)|battalion|guns?|howitzers?)\b/i.test(blank))) { why = 'name ' + x.tokens.join(' '); score = 2 + Math.min(2, x.tokens.length) / 10; }
      else if (!x.numbered && x.tokens.length >= 2 && ['brigade', 'division', 'corps', 'group'].includes(x.level) && allNamed(x.tokens.slice(1), x.inits)) { why = 'nickname ' + x.tokens.slice(1).join(' ') + ' (' + x.own + ')'; score = 1.8; }       // "Iron Brigade" for "Meredith’s Iron Brigade": the commander's name first, then the nickname
      else if (['brigade', 'division', 'corps', 'army', 'artillery_brigade', 'artillery_battalion', 'artillery_group', 'group', 'command'].includes(x.level) && x.commanders.some(c => named(c.key, c.init))) { why = 'commander ' + x.commanders.filter(c => named(c.key, c.init)).map(c => c.key).join(','); score = 1; }
      if (why) out.push({ id, name: u.name, level: u.level, side: u.side, why, score });
    }
    return out.sort((a, b) => b.score - a.score || (a.id < b.id ? -1 : 1));
  }
  _blank(text) { return this.places.blank(text, ' '); }
  // is the unit (or one of its ancestors) named in the text? -> { bound, how, via } (how: 'name' matched the words of the row; 'declared' only through a quote the record gives)
  bindUnit(id, text) {
    const named = this.unitsNamedIn(text), set = new Map(named.map(n => [n.id, n])); const chain = [id, ...this.ancestors(id)];
    for (const c of chain) if (set.has(c)) return { bound: true, how: 'matched', unit: c, why: set.get(c).why };
    return { bound: false };
  }
  // ---- structures (lazy, one bundle per scene): the shell's own Structures object (state engine, drawn objects, artillery train and works lists) on the real layer and that scene's stage
  async structures(spec = 'default') {
    const sc = this.scene(spec); if (sc._struct) return sc._struct;
    const m = await imp('src/structures/index.mjs'), inputs = this._sin || (this._sin = await m.loadStructureInputs(this.raw));
    const th = { layer: this.layer, stage: sc.stage, state: { scenario: sc.sc, layers: m.DEFAULT_LAYERS(), settings: {}, structPD: {}, structChoice: {}, trainChoice: null }, bus: { emit() {} } };
    const S = new m.Structures(th, inputs, this.T), byState = new Map();
    for (const o of S.model.objects) { for (const k of new Set([o.id, o.state_id, o.rec])) if (k) (byState.get(k) || byState.set(k, []).get(k)).push(o); }
    return (sc._struct = { S, inputs, model: S.model, engine: S.engine, byState, th });
  }
  // ---- weather: the drawn state (app/src/weather3d/timeline.mjs WeatherTimeline.at) and the record (app/src/environment.mjs weatherAt), for a scenario's choices
  async weather(choices = {}) {
    if (!this._WT) this._WT = (await imp('src/weather3d/timeline.mjs')).WeatherTimeline;
    const key = JSON.stringify(choices); let w = this._wx.get(key);
    if (!w) { w = new this._WT(this.env, { fxParams: readJSON(path.join(APP, 'data/fx3d/params.json')), choices }); this._wx.set(key, w); }
    return w;
  }
  async weatherAt(tMin, spec = 'default') {
    const sc = this.scenarioSpec(spec), t = T_(tMin), shell = this.shellChoices(sc.choices), W = await this.weather(shell), drawn = W.at(t * 60, {}), record = this.env.weatherAt(t, shell), sun = this.env.sample(t, {});
    return { t, iso: isoOf(t), drawn, record, sun };
  }
  // ---- extension modules the product lists (src/ext/index.mjs) and the adapters for event cards and the epilogue chapter
  async extList() { return readExtList(); }
  async adapters_() {
    if (this.adapters) return this.adapters;
    const A = readJSON(path.join(path.dirname(fileURLToPath(import.meta.url)), 'adapters.json')), ext = await this.extList(), out = { ext, found: {} };
    const hooksFile = path.join(APP, 'docs/GATE-HOOKS.md'), hooks = exists(hooksFile) ? readText(hooksFile).split(/\r?\n/) : [];
    for (const [name, spec] of Object.entries(A.adapters)) {
      const r = { name, spec, module: null, fn: null, listed: false, error: null }, mods = [...spec.modules];
      for (const line of hooks) { if (spec.functions.some(f => line.includes(f))) { const m = /(src\/[A-Za-z0-9_\/.-]+\.mjs)/.exec(line); if (m && !mods.includes(m[1])) mods.unshift(m[1]); } }   // a hook listed in docs/GATE-HOOKS.md is tried first
      for (const mp of mods) {
        const file = mp.startsWith('src/') ? path.join(APP, mp) : path.join(APP, 'src/ext', mp); if (!exists(file)) continue;
        const extRel = mp.startsWith('src/ext/') ? mp.slice('src/ext/'.length) : mp.startsWith('src/') ? null : mp;
        r.module = rel(file); r.listed = extRel != null && ext.listed.includes(extRel);
        try { const m = await import(pathToFileURL(file).href + '?t=' + fs.statSync(file).mtimeMs); const fn = spec.functions.find(f => typeof m[f] === 'function'); if (fn) { r.fn = fn; r.call = m[fn]; r.mod = m; } else r.error = `module ${mp} exports none of ${spec.functions.join(', ')}`; }
        catch (e) { r.error = `module ${mp} failed to load: ${String(e.message || e).slice(0, 200)}`; }
        break;
      }
      out.found[name] = r;
    }
    return (this.adapters = out);
  }
  // event cards shown at a minute: [{ id, rows: [timeline ids], title, tier, ... }]; available:false says why nothing can be asked (no module, not listed in the product, load error)
  async cardsAt(tMin, opts = {}) { return this._adapt('event_cards', tMin, opts); }
  async epilogueAt(tMin, opts = {}) { return this._adapt('epilogue', tMin, opts); }
  async _adapt(name, tMin, opts) {
    const a = (await this.adapters_()).found[name];
    if (!a || !a.module) return { available: false, reason: `no module for ${name} in app/src/ext (looked for ${a ? a.spec.modules.join(', ') : '?'}); see docs/GATE-HOOKS.md`, items: [] };
    if (a.error) return { available: false, reason: a.error, module: a.module, items: [] };
    if (!a.listed) return { available: false, reason: `${a.module} exists but is not in src/ext/index.mjs, so the product does not load it`, module: a.module, items: [] };
    try { const r = await a.call(T_(tMin), opts); return { available: true, module: a.module, fn: a.fn, items: Array.isArray(r) ? r : (r && r.items) || [] }; }
    catch (e) { return { available: false, reason: `${a.module} ${a.fn} threw: ${String(e.message || e).slice(0, 200)}`, module: a.module, items: [] }; }
  }
  // load everything the checks may load lazily, so that the digest of the inputs is the same whichever records asked for what
  async warm() { await this.structures('default'); await this.weather(this.scenarioSpec('default').choices); await this.adapters_(); this.lowerVocab(); this._unitIndex(); return this; }
  // The inputs of a run, in parts: every file the harness read or the shell's loaders fetched in this process (lib.mjs trackedReads), the files that are always inputs whichever record asked for them, and the
  // whole source tree of the shell (the modules the checks call). Each part is the sha256 of its files' sha256 (16 hex); `files` counts them. The record files are a part of their own (check.mjs recordsDigest:
  // the records without their written-back "result"), so that --update does not change the digest it has just written.
  inputsParts(detail = false) {
    const h16 = p => { try { return sha256File(p).slice(0, 16); } catch { return null; } }, sub = rp => rp.startsWith('..') || rp.startsWith(rel(REAL) + '/') || rp.startsWith('tools/bt/realize/');
    const always = ['timeline_seed.jsonl', 'timeline_verified.jsonl', 'timeline_windows.jsonl', 'epilogue_seed.jsonl', 'register_index.json', 'requirements.json'].map(f => path.join(GOV, f))
      .concat(walkFiles(path.join(GOV, 'timeline_corrections'), /^tl-\d\d\.jsonl$/), [path.join(BT, 'render/prototype/data/terrain.json'), path.join(APP, 'data/fx3d/params.json'), path.join(APP, 'data/figures3d/skeleton.json'), path.join(APP, 'docs/GATE-HOOKS.md'), path.join(APP, 'tools/node-terrain.mjs')]);
    const files = new Set([...trackedReads(), ...always.map(rel), ...walkFiles(path.join(APP, 'src')).map(rel)].filter(rp => !sub(rp)));
    const parts = { governance: {}, app_src: {}, data: {} };
    for (const rp of [...files].sort()) { const h = h16(path.join(ROOT, rp)), part = rp.startsWith(rel(GOV) + '/') ? 'governance' : rp.startsWith(rel(APP) + '/src/') || rp === rel(path.join(APP, 'tools/node-terrain.mjs')) ? 'app_src' : 'data'; parts[part][rp] = h; }
    const out = { digests: {}, files: {} }; for (const [k, v] of Object.entries(parts)) { out.digests[k] = sha256(Buffer.from(JSON.stringify(v))).slice(0, 16); out.files[k] = Object.keys(v).length; }
    if (detail) out.detail = parts;
    return out;
  }
}

// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
// one scenario: the stage's events, presence and activity timelines, and the per-minute frame
// ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
export class Scene {
  constructor(P, sc, key, spec = 'default') {
    this.P = P; this.sc = sc; this.key = key; this.spec = spec; const { layer, world, T, geo, Stage } = P;
    this.stage = new Stage({ layer, world, T, geo }); this.info = this.stage.loadScenario(sc); this.both = layer.both(sc);
    this.stage.cache.build(P.clock.BATTLE.to * 60); this._frames = new Map(); this._segs = new Map(); this._ev = null;
  }
  frame(tMin) { const k = Math.round(T_(tMin) * 60); let f = this._frames.get(k); if (!f) { if (this._frames.size > 4000) this._frames.clear(); f = this.stage.cache.at(k); this._frames.set(k, f); } return f; }
  // the state of a unit at a minute, exactly as the stage's apply() decides it
  unitAt(id, tMin) {
    const P = this.P, st = this.stage, i = st.index.get(id), t = T_(tMin), tSec = t * 60;
    if (i == null) return { id, known: false, present: false, why: 'not_in_layer' };
    const u = P.layer.units[i], base = { id, known: true, name: u.name, level: u.level, side: u.side, arm: u.arm, drawn: !!u.drawn, status: u.status, render: u.render && u.render.status, figures: u.drawn ? u.strength.drawn : 0, t };
    if (!u.drawn) return { ...base, present: false, why: u.render && u.render.status === 'aggregate' ? 'aggregate_has_no_figures' : u.render && u.render.status === 'not_on_field' ? 'not_on_field' : 'not_drawn', reason: u.render && u.render.reason || null };
    const rec = this.frame(t).u[i], p = st.presence[id] || NEVER, arrival = Number.isFinite(p.from) ? p.from / 60 : null;
    const on = !!rec && tSec >= p.from && (p.to == null || tSec <= p.to);
    if (!on) return { ...base, present: false, why: !Number.isFinite(p.from) ? 'no_arrival_record' : tSec < p.from ? 'before_arrival' : (p.to != null && tSec > p.to) ? 'after_leave' : 'no_enter_event_yet', arrival_min: arrival, arrival: arrival == null ? null : isoOf(arrival) };
    const o = [0, 0, 0]; st._pos(rec, tSec, o); const [lng, lat] = P.geo.lnglat(o[0], o[1]), h = st._heading(rec, tSec);
    const seg = this.activityAt(i, tSec);
    return { ...base, present: true, x: round(o[0], 2), z: round(o[1], 2), lng: round(lng, 6), lat: round(lat, 6), sigma_m: round(o[2], 1), heading_deg: round(((180 - h * 180 / Math.PI) % 360 + 360) % 360, 1), activity: seg.activity, speed_ms: round(seg.speed, 2), event_activity: rec.act, since_min: seg.t0 == null ? null : round(seg.t0 / 60, 2), night: seg.night, arrival_min: arrival, arrival: arrival == null ? null : isoOf(arrival), loss: rec.loss || null };
  }
  // the activity the picture shows at a time: the stage's activity timeline (what the animation is driven by); before the first segment a present unit stands
  activityAt(i, tSec) {
    const s = this.segments(i); let k = -1; for (let j = 0; j < s.length; j++) { if (s[j].t0 <= tSec + 1e-6) k = j; else break; }
    return k < 0 ? { activity: 'stand', speed: 0, t0: null, night: false } : s[k];
  }
  segments(i) { return this.stage.unitSegments(i); }
  // the activity of the PICTURE (the crowd animation's timeline: what the figures are drawn doing, which adds the standing mounted pose and the dismounted fire of cavalry to the stage's activities). Built lazily: the animation
  // system takes about four seconds to start. Used by unit_activity with "picture": true.
  async pictureSegments(i) {
    if (!this._crowd) {
      const { CrowdAnim } = await import(pathToFileURL(path.join(APP, 'src/crowd/anim.mjs')).href), skeleton = readJSON(path.join(APP, 'data/figures3d/skeleton.json'));
      this._crowd = new CrowdAnim({ skeleton, world: this.P.world, layer: this.P.layer, stage: this.stage }); this._pseg = new Map();
    }
    let s = this._pseg.get(i); if (!s) { s = this._crowd._segsOf(i); this._pseg.set(i, s); } return s;
  }
  pictureActivityAt(i, tSec) { const s = (this._pseg && this._pseg.get(i)) || []; let k = -1; for (let j = 0; j < s.length; j++) { if (s[j].t0 <= tSec + 1e-6) k = j; else break; } return k < 0 ? { activity: 'stand', t0: null } : s[k]; }
  // the whole story of a unit for an author: arrival, presence, the legs of its path and its activity segments with positions
  timeline(id, { max = 60 } = {}) {
    const i = this.stage.index.get(id); if (i == null) return null; const P = this.P, p = this.stage.presence[id] || NEVER, segs = this.segments(i);
    const at = tSec => { const rec = this.stage._replay(i, tSec); if (!rec) return null; const o = [0, 0, 0]; this.stage._pos(rec, tSec, o); const [lng, lat] = P.geo.lnglat(o[0], o[1]); return { lng: round(lng, 5), lat: round(lat, 5) }; };
    const rows = segs.slice(0, max).map((s, k) => { const next = segs[k + 1]; return { from: isoOf(s.t0 / 60), to: next ? isoOf(next.t0 / 60) : null, activity: s.activity, speed_ms: round(s.speed, 2), at_start: at(s.t0 + 1e-3), at_end: next ? at(next.t0 - 1e-3) : null }; });
    return { id, arrival: Number.isFinite(p.from) ? isoOf(p.from / 60) : null, leave: p.to == null ? null : isoOf(p.to / 60), segments: rows, n_segments: segs.length };
  }
  // the units on the field at a minute, optionally within radiusM of a lng/lat or a place
  present(tMin, { near = null, radiusM = null, side = null } = {}) {
    const out = []; for (const u of this.P.layer.units) { if (!u.drawn) continue; if (side && u.side !== side) continue; const s = this.unitAt(u.id, tMin); if (!s.present) continue; if (near) { const d = distM(near, s); if (d > radiusM) continue; out.push({ ...s, d_m: round(d, 0) }); } else out.push(s); }
    return near ? out.sort((a, b) => a.d_m - b.d_m) : out;
  }
  // events admitted for a unit (enter, path, activity, formation, state, leave) in a window, in minutes
  events(id, from, to) { const i = this.stage.index.get(id); const tr = (i != null && this.stage.track[i]) || []; const a = T_(from) * 60, b = T_(to) * 60; return tr.filter(e => e.t >= a && e.t <= b); }
  // casualty events (men who leave the line) in a window; id null = every unit
  casualties(from, to, id = null) {
    const a = T_(from), b = T_(to), out = { killed: 0, wounded: 0, missing: 0, events: 0, units: new Set(), first: null, last: null };
    for (const e of this.both.events) { if (e.type !== 'state') continue; if (id && e.unit !== id) continue; if (e.t < a || e.t > b) continue; out[e.fate]++; out.events++; out.units.add(e.unit); out.first = out.first == null ? e.t : Math.min(out.first, e.t); out.last = out.last == null ? e.t : Math.max(out.last, e.t); }
    return { ...out, units: [...out.units].sort(), first: out.first == null ? null : isoOf(out.first), last: out.last == null ? null : isoOf(out.last) };
  }
  // casualty events of a unit or of a FORMATION (the sum over its leaf units on the field, as the casualty check counts them); ids null = every unit. A formation id with no leaf on the field gives zeros and says so.
  casualtiesOf(ids, from, to) {
    const list = [].concat(ids || []).filter(Boolean); if (!list.length) return { ...this.casualties(from, to, null), leaves: null };
    const leaves = [...new Set(list.flatMap(id => this.P.leaves(id)))], tot = { killed: 0, wounded: 0, missing: 0, events: 0, units: new Set(), first: null, last: null };
    for (const l of leaves) { const r = this.casualties(from, to, l); tot.killed += r.killed; tot.wounded += r.wounded; tot.missing += r.missing; tot.events += r.events; for (const u of r.units) tot.units.add(u); if (r.first && (!tot.first || r.first < tot.first)) tot.first = r.first; if (r.last && (!tot.last || r.last > tot.last)) tot.last = r.last; }
    return { ...tot, units: [...tot.units].sort(), leaves: leaves.length };
  }
  // the artillery train and the works (draw lists of the shell's Structures) at a minute
  async drawLists(tMin) { const S = (await this.P.structures()); return S.S.drawLists(T_(tMin), { pose: S.S.stagePose() }); }
}

export async function openProduct() { return new Product(await loadShared()); }
export { T_ as toTime, distM, measure, isoOf, toMin };

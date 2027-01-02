// The delegated defaults of the 47 source conflicts, the control that switches to the plan's values, the renderer default. Node only, no browser.
//   node --test docs/battle-theatre/app/tests/scenario-defaults.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { loadConflicts, DEFAULT_SCENARIO, scenarioIsDefault, scenarioLabel } from '../src/data.mjs';
import { DELEGATED_KEY, PDF_KEY, DELEGATED_NOTE, defaultChoices, pdfChoices, setChoice, resetToDelegated, switchToPdf, scenarioKind, optionLabel, currentKey, classChip, selectedLabel } from '../src/scenario-defaults.mjs';
import { chooseApi } from '../src/config.mjs';
import { build } from '../../../../tools/bt/build_conflict_defaults.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const SRC = J('GOVERNANCE/decisions/conflict_defaults.json'), conf = await loadConflicts(), reg = conf.filter(c => c.kind === 'register');
const norm = s => String(s).toLowerCase().replace(/[^a-z0-9:]+/g, ' ').trim();
// round 16 (DEC-CIN16-ENGINE-1): the two road conflicts (CF-ROAD-*) are conflicts of the product with a delegated starting view and no value in the plan: the 47 register conflicts are counted as before, the road conflicts beside them
const roads = conf.filter(c => c.kind === 'road'), ROADS = roads.length;

test('the shipped defaults file is the delegated decision file, built (no hand edit)', () => {
  assert.deepEqual(J('app/data/conflict-defaults.json'), build(SRC));
  assert.equal(Object.keys(J('app/data/conflict-defaults.json').conflicts).length, 47);
});
test('all 47 register conflicts carry a delegated default with its tier and the label text', () => {
  assert.equal(reg.length, 47);
  for (const c of reg) {
    const d = SRC.conflicts[c.id]; assert.ok(c.delegated, c.id); assert.equal(c.delegated.label, d.default_label); assert.equal(c.delegated.tier, d.tier); assert.match(c.delegated.note, /Default chosen under delegated authority/); assert.match(c.delegated.note, /reversible by the owner/);
    assert.ok(['documented', 'inferred', 'plausible-procedural', 'open gap'].includes(c.delegated.tier));
    assert.equal(c.options[0].key, DELEGATED_KEY); assert.equal(c.options[0].label, d.default_label); assert.match(optionLabel(c, c.options[0]), new RegExp(`default, ${d.tier}`));
  }
  assert.match(DELEGATED_NOTE, /delegated authority, reversible by the owner/);
});
test('every other value stays selectable: the plan\'s value, each printed value, each value added from the record, and "show every value"', () => {
  for (const c of reg) {
    const d = SRC.conflicts[c.id], keys = c.options.map(o => o.key), labels = new Set(c.options.flatMap(o => [norm(o.label), norm(o.text)]));
    assert.ok(keys.includes(PDF_KEY) && keys.includes('range'), c.id); assert.equal(c.options.find(o => o.key === PDF_KEY).label, 'PDF recommended, pending owner');
    for (const s of d.scenarios) { if (s.id === d.default_scenario_id) continue; if (/^PDF recommended default/i.test(s.label)) { assert.ok(c.options.find(o => o.key === PDF_KEY).text.length > 0, c.id + ' plan value text'); continue; } assert.ok(labels.has(norm(s.label)), `${c.id}: scenario "${s.label}" is selectable`); }
    assert.equal(new Set(keys).size, keys.length, c.id + ' unique keys');
  }
});
test('the theatre opens on the delegated defaults, not on the PDF values', () => {
  const sc = DEFAULT_SCENARIO(conf); assert.deepEqual(sc.choices, defaultChoices(conf)); assert.equal(Object.keys(sc.choices).length, 47 + ROADS); assert.equal(ROADS, 7, 'road conflicts: 2 of round 16 (Jones, Second Corps reserve) + 5 from reconstructions.json (CF-ROAD-11C-ARTY, CF-ROAD-CAV-ART, CF-ROAD-CUSTER, CF-ROAD-STUART-FLEE, CF-ROAD-STUART-WLEE: DEC-RECON-ARRIVALS-2, DEC-GROUND-EXTEND-1, 2026-12-30)'); assert.ok(Object.values(sc.choices).every(v => v === DELEGATED_KEY));
  assert.ok(scenarioIsDefault(sc, conf)); assert.match(scenarioLabel(sc, conf), /Delegated defaults \(reversible by the owner\)/); assert.equal(scenarioKind(sc, conf).kind, 'delegated');
  for (const c of conf.filter(c => c.kind === 'weather')) assert.equal(currentKey(sc, c), PDF_KEY, 'weather conflicts have no delegated default and stay as printed');
});
test('the control "switch to the PDF\'s recommended value" sets all 47 and the switch back restores the defaults; one choice is a custom view', () => {
  const sc = DEFAULT_SCENARIO(conf); switchToPdf(sc, conf);
  assert.deepEqual(sc.choices, pdfChoices(conf)); assert.equal(Object.keys(sc.choices).length, 47 + ROADS); assert.ok(reg.every(c => sc.choices[c.id] === PDF_KEY)); assert.ok(roads.every(c => sc.choices[c.id] === DELEGATED_KEY), 'the plan prints no road: a road conflict stays on its starting view when the plan\'s values are asked for'); assert.equal(scenarioKind(sc, conf).kind, 'pdf'); assert.match(scenarioLabel(sc, conf), /PDF recommended values/); assert.equal(sc.id, 'pdf-recommended');
  resetToDelegated(sc, conf); assert.ok(scenarioIsDefault(sc, conf)); assert.equal(sc.id, 'delegated-defaults');
  const c4 = conf.find(c => c.id === 'C-004'); setChoice(sc, conf, c4, 'v0'); assert.equal(sc.choices['C-004'], 'v0'); assert.deepEqual(scenarioKind(sc, conf), { kind: 'custom', dDiff: 1, pDiff: 47 }); assert.match(scenarioLabel(sc, conf), /Custom: 1 choice differs/);
  setChoice(sc, conf, c4, PDF_KEY); assert.equal(sc.choices['C-004'], PDF_KEY, 'the plan\'s value is stored explicitly');
  const wx = conf.find(c => c.id === 'CF-WIND-SPEED'); setChoice(sc, conf, wx, 'opt0'); assert.equal(sc.choices['CF-WIND-SPEED'], 'opt0'); setChoice(sc, conf, wx, PDF_KEY); assert.ok(!('CF-WIND-SPEED' in sc.choices));
});
test('without the defaults file the view falls back to the plan\'s values and says so', async () => {
  const keep = globalThis.fetch; globalThis.fetch = async (u, ...a) => /conflict-defaults\.json/.test(String(u)) ? { ok: false, status: 404, json: async () => ({}) } : keep(u, ...a);
  const w = console.warn; console.warn = () => {};
  try { const c2 = await loadConflicts(); assert.ok(c2.filter(c => c.kind !== 'road').every(c => !c.delegated)); assert.ok(c2.filter(c => c.kind === 'road').every(c => c.delegated), 'a road conflict has its own starting view whether or not the defaults file is there'); const sc = DEFAULT_SCENARIO(c2); assert.deepEqual(sc.choices, {}); assert.equal(scenarioLabel(sc, c2), 'PDF recommended, pending owner'); } finally { globalThis.fetch = keep; console.warn = w; }
});
test('the delegated option text carries the time the default names (it drives the arrival of the linked units)', () => {
  const t = id => conf.find(c => c.id === id).options[0].text;
  // version 2 (2026-11-16): the drawn instant of each resolution; a window or a gap with no instant carries no clock at all
  assert.match(t('C-004'), /^06:00 Jul 2/); assert.match(t('C-003'), /^07:00 Jul 2/); assert.match(t('C-021'), /^04:36 Jul 3 \(drawn at the arrival gate floor/); assert.match(t('C-005'), /^05:30 Jul 2 \(drawn at the arrival gate floor/); assert.match(t('C-007'), /^08:00 Jul 2 \(drawn at the arrival gate floor/);
  for (const c of reg) { const d = SRC.conflicts[c.id], tx = c.options[0].text; if (d.drawn_text) assert.equal(tx, d.drawn_text, c.id); else assert.ok(!/\d{1,2}:\d{2}/.test(tx), c.id + ' text with no drawn instant must carry no clock: ' + tx); }
});
test('renderer default: WebGL2 (it draws weather and effects) unless the address says ?api=webgpu', () => {
  assert.equal(chooseApi(''), 'webgl2'); assert.equal(chooseApi('?history=stub'), 'webgl2'); assert.equal(chooseApi('?api=webgl2'), 'webgl2'); assert.equal(chooseApi('?api=webgpu'), 'webgpu'); assert.equal(chooseApi('?x=1&api=webgpu'), 'webgpu'); assert.equal(chooseApi('?api=auto'), 'auto'); assert.equal(chooseApi('?api=bogus'), 'webgl2'); assert.equal(chooseApi(undefined), 'webgl2');
});

// ---- the 47 resolutions (2026-11-16): no value lost, a resolution file for every default, the source panel text present
const RES = id => J(`GOVERNANCE/conflicts/resolutions/${id}.json`);
test('every conflict has a resolution file and the default is its resolution (class, tier, label, window or gap, previous default kept)', () => {
  const ids = Object.keys(SRC.conflicts).sort(); assert.equal(ids.length, 47); assert.equal(SRC.version, 2);
  for (const id of ids) {
    const r = RES(id), d = SRC.conflicts[id]; assert.equal(r.id, id);
    assert.equal(d.default_label, r.default.label); assert.equal(d.tier, r.tier); assert.equal(d.class, r.class); assert.equal(d.resolution_file, `docs/battle-theatre/GOVERNANCE/conflicts/resolutions/${id}.json`);
    assert.ok(['settled', 'weighted', 'irreducible', 'gap'].includes(d.class)); assert.ok(['documented', 'inferred', 'plausible-procedural', 'open gap'].includes(d.tier));
    assert.ok(d.previous_default && d.previous_default.default_label && d.previous_default.date === '2026-11-11', id + ' keeps the first delegated default');
    assert.ok(d.scenarios.some(s => s.id === d.previous_default.default_scenario_id), id + ' previous default stays a scenario');
  }
});
test('no value is lost: every position of a resolution and every scenario of the first pass is a scenario of the default, and is selectable in the viewer', () => {
  for (const c of reg) {
    const r = RES(c.id), d = SRC.conflicts[c.id], sids = new Set(d.scenarios.map(s => s.id)), labels = new Set(c.options.flatMap(o => [norm(o.label), norm(o.text)]));
    for (const p of r.positions) { assert.ok((p.scenario_ids || []).length ? p.scenario_ids.every(x => sids.has(x)) : sids.has(p.id), `${c.id} ${p.id} is carried as a scenario`); assert.ok(d.positions.some(q => q.id === p.id), `${c.id} ${p.id} is in the data file`); }
    for (const s of d.scenarios) if (s.id !== d.default_scenario_id && !/^PDF recommended default/i.test(s.label)) assert.ok(labels.has(norm(s.label)), `${c.id} ${s.id} selectable`);
    const keep = J('app/data/conflict-defaults.json').conflicts[c.id]; assert.equal(keep.positions.length, r.positions.length);
    for (const p of r.positions) if (p.stance !== 'default') assert.ok(p.reason_not_chosen && p.reason_not_chosen.text, `${c.id} ${p.id} has the reason it was not chosen`);
  }
});
test('the source panel text, class and window are in the shipped file and reach the viewer', () => {
  const F = J('app/data/conflict-defaults.json');
  for (const c of reg) {
    const f = F.conflicts[c.id], r = RES(c.id); assert.ok(f.source_panel_text && f.source_panel_text.length > 40, c.id + ' source panel text'); assert.equal(f.source_panel_text, r.source_panel_text.replace(/\s*\((?:r\d{2}-\d\s+)?R\d{2}\.C-\d{3}(?:[^()]*)\)/g, '').replace(/\s{2,}/g, ' ').trim());
    assert.equal(c.delegated.cls, r.class); assert.equal(c.delegated.panel, f.source_panel_text); assert.ok(c.delegated.positions.length === r.positions.length);
    if (['window', 'range', 'unresolved_set'].includes(r.default.mode)) assert.ok(f.window, c.id + ' window shown');
    if (r.class === 'gap') assert.equal(f.animation.at, null, c.id + ' a gap draws no instant');
  }
});
test('the shipped file carries no process wording (copy audit)', () => {
  const t = fs.readFileSync(path.join(BT, 'app/data/conflict-defaults.json'), 'utf8');
  assert.ok(!/\b(?:AI|A\.I\.|Claude|Anthropic|LLMs?|sub-?agents?|agents?|automated(?:ly)?|machine[- ]generated|language[- ]model|chat-?bots?|prompts?)\b/i.test(t));
  assert.ok(!/\b(workstream|shards?|horde|task brief|(research|later|earlier|previous|prior|coding|working) session|(in|during|for) this round)\b/i.test(t));
});

test('panel: a gap, window, range and unresolved set carry a visible chip; settled has none; the chosen value is shown whole beneath the select', async () => {
  const conf = await loadConflicts(BT); const by = id => conf.find(c => c.id === id);
  assert.deepEqual(classChip(by('C-024').delegated), { word: 'Gap', kind: 'gap' });
  assert.equal(classChip(by('C-008').delegated).word, 'Window'); assert.equal(classChip(by('C-014').delegated).word, 'Range'); assert.equal(classChip(by('C-018').delegated).word, 'Unresolved set');
  assert.equal(classChip(by('C-017').delegated), null);
  for (const c of conf.filter(c => c.delegated)) for (const o of c.options) assert.equal(selectedLabel(c, o.key), optionLabel(c, o), c.id + ' ' + o.key);
  assert.match(selectedLabel(by('C-008'), DELEGATED_KEY), /^Morning of 2 July: plan given by about 9 a\.m\.; formal order about 11:00 \(Longstreet\); before about noon \(default, inferred\)$/);
});

test('floor holds: C-005, C-007, C-021 and C-023 each carry a drawn_clamped record that reaches the panel; C-023 has no clock (none is invented) and the panel says so', () => {
  for (const id of ['C-005', 'C-007', 'C-021', 'C-023']) { const c = conf.find(x => x.id === id); assert.ok(c.delegated.clamped, id); assert.ok(/^1863-07-0\d T?|^1863-07-0\dT\d\d:\d\d$/.test(c.delegated.clamped.floor), id + ' floor'); assert.ok(c.delegated.clamped.rows.length > 0, id); }
  const k = conf.find(x => x.id === 'C-023').delegated; assert.equal(k.clamped.resolution_at, null); assert.equal(k.clamped.no_clock, true); assert.equal(k.animation.at, null, 'no clock is invented for C-023'); assert.equal(k.drawnText, null);
  assert.deepEqual(k.clamped.rows, ['cs-cav-flee-chambliss', 'cs-cav-hampton', 'cs-cav-jenkins']);
  const src = fs.readFileSync(path.join(BT, 'app/src/ui/panels.mjs'), 'utf8'); assert.match(src, /d\.clamped\.resolution_at \?/); assert.match(src, /The sources give no hour for this, so none is drawn here/);
});

test('the Sources intro is counted from the list: it does not say every entry opens on a delegated default when some do not', async () => {
  const { sourcesIntro } = await import('../src/scenario-defaults.mjs'); const { loadConflicts } = await import('../src/data.mjs');
  const C = await loadConflicts(); const r = sourcesIntro(C);
  assert.equal(r.nDef + r.rest, C.length); assert.ok(r.rest > 0, 'weather, gun and fire-time entries have none');
  assert.doesNotMatch(r.text, /^Each entry is a place where the sources give different values\. Every entry opens/); assert.match(r.text, new RegExp(`${r.nDef} of the ${C.length} entries`)); assert.match(r.text, new RegExp(`other ${r.rest} have no delegated default`));
  assert.match(sourcesIntro([{ delegated: {} }, { delegated: {} }]).text, /Every entry opens/); assert.doesNotMatch(sourcesIntro([{ delegated: {} }]).text, /other \d+ have no/);
});

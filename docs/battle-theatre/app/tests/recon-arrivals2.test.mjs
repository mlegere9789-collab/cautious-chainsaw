// Round 17 (DEC-RECON-ARRIVALS-2, DEC-ARRIVALS-RULE2-1): the RECONSTRUCTED roads and places of the arrivals classes that DEC-RECON-ARRIVALS-1 left open. Node tests, no browser.
//   - the data file is what the builder gives now; the phrases of every report-words item are at most 15 words and are found again in the held texts (tools/bt/verify_recon_words.py, when tmp/ is present);
//   - the loader refuses what breaks a rule (each mutation below is a negative control: red first);
//   - the units are drawn where the data says, never before their gate, with the marking on the card; a road conflict of reconstructed readings varies only its own units;
//   - the register entries and the decision exist.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { spawnSync } from 'node:child_process';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { build } from '../tools/build-reconstructions.mjs';
import { RECON_LABEL, NAMED_PLACE_SIGMA_M } from '../src/history/placement.mjs';
import { validateProvenance } from '../src/history/contract.mjs';
import { roadConflictsToConflicts } from '../src/scenario-defaults.mjs';

const BT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), ROOT = path.resolve(BT, '..', '..'), helpers = { civilDawn: m => m + 4 * 60 + 3 };
const raw = loadRawFromDisk(), TM = terrainMeta(), clone = o => JSON.parse(JSON.stringify(o)), L = createRealHistory({ raw, T: TM, helpers });
const R = raw.reconstructions, by = new Map(L.units.map(u => [u.id, u]));
const refused = (mutate, re) => { const r = clone(raw); mutate(r.reconstructions); assert.throws(() => createRealHistory({ raw: r, T: TM, helpers }), re); };
const SEMMES = ['10ga', '50ga', '51ga', '53ga'].map(x => 'cs-1c-mclaws-semmes-' + x), WOFFORD = ['16ga', '18ga', '24ga', '3gasharpshooters', 'cobbslegion', 'phillipslegion'].map(x => 'cs-1c-mclaws-wofford-' + x);
const FARNSWORTH = ['5ny', '18pa', '1vt', '1wv'].map(x => 'us-cav-3d-farnsworth-' + x), CUSTER = ['1mi', '5mi', '6mi', '7mi'].map(x => 'us-cav-3d-custer-' + x), MERRITT = ['1us', '2us', '5us', '6pa', '6us'].map(x => 'us-cav-1d-merritt-' + x);
const STUART_W = ['chambliss-10va', 'chambliss-13va', 'chambliss-2nc', 'chambliss-9va', 'jenkins-14va', 'jenkins-16va', 'jenkins-17va', 'jenkins-34vabn', 'jenkins-36vabn'].map(x => 'cs-cav-' + x);
// DEC-RECON-ROSTER-2: the Stuart horse artillery, the Union cavalry artillery and the two reserve battalions are formations of batteries: the batteries are the units
const HORSE_ART = ['breathed', 'chew', 'griffin', 'hart', 'mcgregor', 'moorman'].map(x => 'cs-cav-horse-art-' + x), CAV_ART = ['1useg', '1usk', '2usa', '2usbl', '2usm', '4use', '6ny', '9mi'].map(x => 'us-cav-art-' + x);
const STUART_F = [...['flee-1mdbn', 'flee-1va', 'flee-2va', 'flee-3va', 'flee-4va', 'flee-5va'].map(x => 'cs-cav-' + x), ...HORSE_ART];
const BATTERIES = ['us-11c-art-13ny', 'us-11c-art-1ohk', 'us-11c-art-4usg'], VA_BTYS = ['2and3rh', 'powhatan', 'rockbridge', 'salem'].map(x => 'cs-2c-res-art-1vaartbn-' + x), NELSON_BTYS = ['amherst', 'fluvanna', 'milledge'].map(x => 'cs-2c-res-art-nelson-' + x), RESERVE = [...VA_BTYS, ...NELSON_BTYS];
const NEW_UNITS = [...SEMMES, ...WOFFORD, ...FARNSWORTH, ...CUSTER, ...MERRITT, ...STUART_W, ...STUART_F, ...BATTERIES, 'us-11c-art-1ohi', ...CAV_ART, ...RESERVE];

test('the data file is what the builder gives now; every report-words phrase is at most 15 words; the named places follow the amended rule 2', async () => {
  assert.equal(fs.readFileSync(path.join(BT, 'app/data/reconstructions.json'), 'utf8'), JSON.stringify(await build(), null, 1) + '\n', 'app/data/reconstructions.json is stale: run node docs/battle-theatre/app/tools/build-reconstructions.mjs');
  const words = [...R.roads.flatMap(r => r.words), ...R.road_conflicts.flatMap(c => c.readings.flatMap(x => x.words)), ...R.places.filter(p => p.named).flatMap(p => p.words), ...R.positions.flatMap(e => e.basis.filter(b => b.kind === 'report_words'))];
  assert.ok(words.length >= 40, `${words.length} report-words items`);
  for (const w of words) { assert.ok(w.report && w.page && w.says, JSON.stringify(w)); assert.ok(w.phrase.trim().split(/\s+/).length <= 15, w.phrase); }
  const gaz = new Map(raw.gazetteer.places.map(g => [g.name, g])), struct = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/structures3d.json'), 'utf8'));
  const named = R.places.filter(p => p.named && /^RP-(NELSON|1VAART)/.test(p.id)); assert.equal(named.length, 3);       // the named places of DEC-GROUND-EXTEND-1 (RP-ECF-*, RP-NEILL-*) are checked by tests/ground-extend.test.mjs and the same rules below
  for (const p of named) {
    assert.ok(p.sigma_m >= NAMED_PLACE_SIGMA_M); assert.equal(p.tier, 'plausible-procedural'); assert.equal(p.decision, 'DEC-ARRIVALS-RULE2-1');
    if (p.anchor.kind === 'gazetteer') { const g = gaz.get(p.anchor.name); assert.deepEqual([p.lng, p.lat], [g.center.lng, g.center.lat]); assert.equal(p.sigma_m, Math.max(NAMED_PLACE_SIGMA_M, g.sigma_m || 0, p.distance_m || 0)); }
    else { const b = struct.buildings.find(x => x.id === p.anchor.id), xs = b.ring.map(r => r[0]), ys = b.ring.map(r => r[1]); assert.ok(Math.abs(p.lng - (Math.min(...xs) + Math.max(...xs)) / 2) < 1e-6 && Math.abs(p.lat - (Math.min(...ys) + Math.max(...ys)) / 2) < 1e-6, 'the centre is the footprint centre'); }
  }
  assert.equal(named.find(p => p.id === 'RP-NELSON-AM').distance_m, 402, "Nelson's quarter of a mile (402 m)");
});

test('every phrase of the report words is found again, with its record and page, in the held texts (skipped when tmp/ is absent)', { timeout: 900000 }, () => {
  if (!fs.existsSync(path.join(ROOT, 'tmp/library/or27'))) { console.log('# the held texts (tmp/library) are absent: the phrases were not re-found'); return; }
  const r = spawnSync('python3', ['-I', path.join(ROOT, 'tools/bt/verify_recon_words.py')], { cwd: ROOT, encoding: 'utf8', timeout: 800000 });
  assert.equal(r.status, 0, r.stdout + r.stderr); assert.match(r.stdout, /\d+ phrases: OK \d+\s*$/m);
  // negative control: a phrase that no text holds is reported (the verifier is not vacuous)
  const bad = clone(R); bad.roads[0].words[0].phrase = 'a phrase that no held text contains zzz qqq';
  const tmp = path.join(ROOT, 'tmp', `recon-words-neg-${process.pid}.json`); fs.writeFileSync(tmp, JSON.stringify(bad));
  try { const n = spawnSync('python3', ['-I', '-c', `import sys,json,importlib.util;sp=importlib.util.spec_from_file_location('v','${path.join(ROOT, 'tools/bt/verify_recon_words.py')}');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);m.DATA='${tmp}';sys.exit(m.main())`], { cwd: ROOT, encoding: 'utf8', timeout: 800000 }); assert.equal(n.status, 1, n.stdout); assert.match(n.stdout, /NOT FOUND/); } finally { fs.unlinkSync(tmp); }
});

test('the loader refuses what breaks a rule (negative controls, red first)', () => {
  const road = r => r.roads.find(x => x.id === 'RR-01'), att = r => r.roads.find(x => x.id === 'RR-04'), named = (r, id) => r.places.find(p => p.id === id), cf = (r, id) => r.road_conflicts.find(c => c.id === id);
  refused(r => { road(r).label = 'documented'; }, /the product marking is/);
  refused(r => { road(r).tier = 'documented'; }, /inferred or plausible-procedural/);
  refused(r => { road(r).words = []; }, /report words are required/);
  refused(r => { road(r).words[0].phrase = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'; }, /at most 15 words/);
  refused(r => { road(r).road = 'Nowhere Road'; }, /is not a gazetteer line/);
  refused(r => { road(r).leaves = ['cs-cav-flee-1va']; }, /is not under us-cav-3d-farnsworth/);
  refused(r => { road(r).unit = 'us-cav-3d-custer'; road(r).leaves = ['us-cav-3d-custer-1mi']; }, /a road conflict already carries/);
  refused(r => { road(r).decision = ''; }, /the decision, the register entry and a why are named/);
  refused(r => { att(r).road = 'Emmitsburg Road'; }, /the formation's records disagree/);                         // the attachment record cannot name another road than the division's documented one
  refused(r => { att(r).attached_to = 'us-11c-1d-nobody'; }, /unknown formation/);
  refused(r => { named(r, 'RP-NELSON-AM').sigma_m = 300; }, /the uncertainty is the greatest/);                  // less than the stated distance and the anchor's own
  refused(r => { named(r, 'RP-NELSON-AM').lng += 0.001; }, /the centre is the anchor's own/);
  refused(r => { named(r, 'RP-NELSON-AM').words = []; }, /report words are required/);
  refused(r => { named(r, 'RP-NELSON-AM').anchor.name = 'Chambersburg Pike'; }, /is not a point or area of the gazetteer/);   // a road line is no place to stand
  refused(r => { named(r, 'RP-1VAART-RIGHT').lng = -77.1; named(r, 'RP-1VAART-RIGHT').anchor = { kind: 'structure', name: 'x', file: 'f', id: 'i' }; }, /outside the loaded ground/);
  refused(r => { named(r, 'RP-NELSON-COLLEGE').tier = 'documented'; }, /plausible-procedural/);
  refused(r => { cf(r, 'CF-ROAD-CUSTER').readings[0].words = []; }, /report words are required/);
  refused(r => { cf(r, 'CF-ROAD-CUSTER').readings[1].basis = 'claims'; }, /edge_only_ok is true only|no evidence/);   // edge_only_ok with a claim reading is refused
  refused(r => { cf(r, 'CF-ROAD-CUSTER').start = 'nonexistent'; }, /the starting reading/);
  refused(r => { R.positions; r.positions.find(e => e.id === 'RC-NELSON-1').basis = [{ kind: 'report_words', report: 'OR27-2-R533', phrase: 'x' }]; }, /report-words item names its report/);
  refused(r => { r.positions.find(e => e.id === 'RC-NELSON-1').basis[0].kind = 'rumour'; }, /basis kind rumour/);
  refused(r => { r.positions.find(e => e.id === 'RC-SEMMES-1').t = '1863-07-02T18:00'; }, /not inside its window/);
  refused(r => { r.places.find(p => p.id === 'RP-SEMMES-EVE').lng += 0.001; }, /the coordinates and the sigma are the claim's own/);
});

test('Semmes and Wofford (10 regiments), the reserve battalions, Farnsworth, Merritt, the Stuart units, Custer, the batteries and the cavalry artillery are drawn; none before its gate; the marking is on the card', () => {
  for (const id of NEW_UNITS) { const u = by.get(id); assert.equal(u.drawn, true, id); assert.ok(u.strength.drawn > 0, id); }
  for (const id of [...SEMMES, ...WOFFORD, ...FARNSWORTH, ...MERRITT, ...RESERVE]) assert.equal(by.get(id).render.status, 'moving', id);
  for (const id of [...CUSTER, ...CAV_ART, ...STUART_W.filter(x => /jenkins/.test(x)), ...HORSE_ART]) assert.equal(by.get(id).render.status, 'moving', id);     // DEC-GROUND-EXTEND-1: the ground now holds the East Cavalry Field, so they stand at a place (before it, the edge only)
  const both = L.both({}), ev = both.events;
  for (const id of NEW_UNITS) { const g = L.model.effective(id, {}, helpers).earliest, first = ev.filter(e => e.unit === id).reduce((a, e) => Math.min(a, e.t), Infinity); assert.ok(first >= g - 1e-6, `${id} appears at ${first}, before its gate ${g}`); }
  const card = id => by.get(id).approach;
  for (const id of FARNSWORTH) { const a = card(id); assert.equal(a.kind, 'reconstructed'); assert.equal(a.label, RECON_LABEL); assert.equal(a.road, 'Baltimore Pike'); assert.match(a.text, /RECONSTRUCTED, NOT DOCUMENTED/); assert.ok(a.words.length >= 2); assert.equal(a.register, 'EG-RECON-ARRIVALS-2-03'); }
  assert.equal(card('us-11c-art-1ohi').kind, 'reconstructed'); assert.equal(card('us-11c-art-1ohi').road, 'Taneytown Road');
  for (const id of [...CUSTER, ...STUART_W, ...STUART_F, ...BATTERIES, ...CAV_ART]) { const a = card(id); assert.equal(a.kind, 'conflict'); assert.match(a.text, /Default chosen under delegated authority, reversible by the owner/); assert.ok(a.road_conflict.readings.every(r => r.words.length >= 1)); }
  for (const id of [...SEMMES, ...WOFFORD]) { assert.match(card(id).text, /MODELLED APPROACH/); const prov = by.get(id).provenance, stops = prov.entries.filter(e => e.reconstructed); assert.ok(stops.length >= 1); for (const s of stops) { assert.equal(s.register, 'EG-RECON-ARRIVALS-2-01'); assert.equal(s.decision, 'DEC-RECON-ARRIVALS-2'); assert.match(s.note, /^RECONSTRUCTED, not documented\./); assert.equal(s.applied, true); } }
  assert.equal(by.get('cs-1c-mclaws-wofford-16ga').provenance.entries.filter(e => e.reconstructed).length, 3); assert.equal(by.get('cs-1c-mclaws-semmes-10ga').provenance.entries.filter(e => e.reconstructed).length, 1);
  for (const id of NELSON_BTYS) assert.equal(by.get(id).provenance.entries.filter(e => e.reconstructed).length, 3, id); for (const id of VA_BTYS) assert.equal(by.get(id).provenance.entries.filter(e => e.reconstructed).length, 1, id);      // DEC-RECON-ROSTER-2: each battery carries the stops of its battalion
  for (const id of NEW_UNITS) assert.deepEqual(validateProvenance(by.get(id).provenance), [], id);       // contract 1.10
  // the units that stay open are the ones the register names: headquarters and persons with no figure, and nothing else
  const open = L.units.filter(u => u.render.status === 'not_drawn').map(u => u.id).sort(); assert.deepEqual(open, []);      // DEC-RECON-Q20-2: the seven headquarters escort companies are drawn (EG-RECON-Q20-16, -17); none is an open gap. Before (DEC-RECON-ROSTER-3): the seven were the only units not drawn      // DEC-RECON-ROSTER-3: only the seven headquarters escort companies of the cavalry lane stay open (EG-RECON-Q20-14); the six units that had no figure, place or road (cs-1c-art, cs-anv-hq, us-11c-hq-8ny-co, us-5c-hq-12ny-d-e, us-aop-hq-signal, us-hancock-acting) have them now (EG-RECON-ROSTER-7, -8); DEC-RECON-Q20-1: Jackson's battery is drawn (a unit of CF-ROAD-STUART-WLEE), the Provost Marshal General's command is a formation of two companies, seven headquarters escort companies are in the roster and not drawn (EG-RECON-Q20-14); DEC-RECON-ROSTER-2: the Army headquarters is a formation now; five units with no kit record and no figure join (EG-RECON-ROSTER-6)
});

test('a road conflict of reconstructed readings: every reading selectable, the units of the conflict move and no other unit does; the picker offers them with their words and no PDF value', () => {
  const base = L.both({}), key = (r, id) => JSON.stringify([r.arrivals.filter(a => a.unit === id), r.events.filter(e => e.unit === id)]), enter = (r, id) => r.events.find(e => e.unit === id && e.type === 'enter').at;
  for (const [c, k, own] of [['CF-ROAD-CUSTER', 'hanover-road', CUSTER], ['CF-ROAD-STUART-FLEE', 'hunterstown-road', STUART_F], ['CF-ROAD-STUART-WLEE', 'harrisburg-road', STUART_W], ['CF-ROAD-11C-ARTY', 'emmitsburg-road', BATTERIES], ['CF-ROAD-CAV-ART', 'baltimore-pike', CAV_ART]]) {
    const o = L.both({ choices: { [c]: k }, optionText: {} }), rd = R.road_conflicts.find(x => x.id === c).readings.find(x => x.key === k);
    assert.equal(L.plansFor({ choices: { [c]: k } }).get(own[0]).road, rd.road, `${c}/${k} draws ${own[0]} on ${rd.road}`);
    assert.notDeepEqual(enter(o, own[0]), enter(base, own[0]), `${c}/${k}: the entry moves`);
    const roads = new Set([L.plansFor({}).get(own[0]).road, rd.road]), plans = L.plansFor({});                              // a unit on the same road may queue behind the conflict's columns (placement.mjs planTracks): every unit on another road is unchanged
    const centres = id => ((plans.get(id) || {}).stops || []).map(st => st.placeObj && st.placeObj.center).filter(Boolean), near = (p, q) => Math.hypot((p.lng - q.lng) * 85500, (p.lat - q.lat) * 111200) < 2500, ownC = own.flatMap(centres), placesOf = id => centres(id).filter(p => ownC.some(q => near(p, q))), ownPlaces = { has: pl => !!pl };       // DEC-GROUND-EXTEND-1: units that stand at the same place (the East Cavalry Field) are packed together, so a unit that shares a place with the conflict's units may move inside it
    for (const x of L.units) if (!own.includes(x.id) && plans.get(x.id) && !roads.has(plans.get(x.id).road) && ![...placesOf(x.id)].some(pl => ownPlaces.has(pl))) assert.equal(key(o, x.id), key(base, x.id), `${x.id} must not move with ${c}/${k}`);
  }
  const conf = roadConflictsToConflicts(R.road_conflicts); assert.equal(conf.length, 5);
  for (const c of conf) { assert.equal(c.kind, 'road'); assert.equal(c.noPdfDefault, true); assert.ok(c.options.length >= 1); assert.match(c.printed.values, /p\. \d/); assert.ok(c.printed.recommended.includes('no PDF recommended value')); }
  assert.deepEqual(R.road_conflicts.map(c => c.start), ['york-pike', 'york-pike', 'baltimore-pike', 'taneytown-road', 'taneytown-road']);
});

test('the register entries, the search logs and the decision exist; no shipped word names a build tool', () => {
  const G = path.join(BT, 'GOVERNANCE'), idx = JSON.parse(fs.readFileSync(path.join(G, 'register_index.json'), 'utf8')), log = fs.readFileSync(path.join(G, 'decision_log.md'), 'utf8');
  for (let i = 1; i <= 8; i++) { const id = `EG-RECON-ARRIVALS-2-0${i}`; assert.ok(fs.existsSync(path.join(G, 'register', id + '.md')), id); assert.ok(fs.existsSync(path.join(G, 'register/search_logs', id + '.json')), id); const e = idx.find(x => x.id === id); assert.ok(e && e.tier === 'plausible-procedural' && e.status === 'open', id); const rows = JSON.parse(fs.readFileSync(path.join(G, 'register/search_logs', id + '.json'), 'utf8')); assert.ok(rows.length >= 2 && rows.every(r => r.date_searched && ['found', 'negative'].includes(r.result)), id); }
  assert.match(log, /### DEC-RECON-ARRIVALS-2\./); assert.match(log, /### DEC-ARRIVALS-RULE2-1\./); assert.ok(!/DECIDED/.test(log.split('## DEC-RECON-ARRIVALS-2')[1] || ''), 'the word DECIDED is never written');
  const text = JSON.stringify(R) + fs.readFileSync(path.join(BT, 'app/tools/build-reconstructions.mjs'), 'utf8').split('\n').filter(l => /\bnote:|says:|why:/.test(l)).join('\n');
  assert.ok(!/\b(Claude|Anthropic|artificial intelligence|language model|chatbot)\b/i.test(text), 'no word of the shipped data names a build tool');
});

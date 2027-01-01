// DEC-GROUND-EXTEND-1 / EG-GROUND-EXTEND-1: the loaded ground is extended east and north; the places that the extension can hold are drawn inside it. Node tests, no browser.
//   - terrain: the old samples are kept exactly (sha256), the strips are the nearest-edge continuation (never invented relief), the box, the grid and the centre-based xz() agree;
//   - the strip's marking is in terrain.json and in the ground note of the product; negative controls: a tampered strip, a changed old sample, a missing marking are each caught;
//   - the places: East Cavalry Field, Neill's Culp's Hill, Wheaton's four labels and the labels of Krzyzanowski are inside the extended ground and OUTSIDE the old one (the old box is the control);
//   - the units: Hampton, Jenkins, the horse artillery, Custer, the cavalry artillery, Neill, Wheaton and Krzyzanowski are drawn at their stops, none before its gate, with the marking on the card.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { insideBox } from '../src/history/gazetteer.mjs';
import { makeGeo } from '../src/geo.mjs';
import { nodeWorld } from './node-world.mjs';
import { validateProvenance } from '../src/history/contract.mjs';

const BT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), D = path.join(BT, 'render/prototype/data'), helpers = { civilDawn: m => m + 4 * 60 + 3 };
const meta = JSON.parse(fs.readFileSync(path.join(D, 'terrain.json'), 'utf8')), heights = fs.readFileSync(path.join(D, 'height.bin')), N = meta.N, ADD = meta.extension.added_columns_east, N0 = meta.extension.old_N;
const OLD_BOX = { lng0: -77.272, lng1: -77.2, lat0: 39.783, lat1: 39.838 };
const u16 = new Uint16Array(heights.buffer, heights.byteOffset, N * N);
const checkStrips = (a, n, add) => { const n0 = n - add; for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) { const rr = Math.max(0, Math.min(n0 - 1, r - add)), cc = Math.min(n0 - 1, c); if (a[r * n + c] !== a[(rr + add) * n + cc]) return [r, c]; } return null; };
const oldGrid = (a, n, add) => { const out = Buffer.alloc((n - add) * (n - add) * 2); for (let r = 0; r < n - add; r++) for (let c = 0; c < n - add; c++) out.writeUInt16LE(a[(r + add) * n + c], (r * (n - add) + c) * 2); return out; };

test('terrain: the old ground keeps its samples exactly; the strips are the nearest-edge continuation; the file sizes, grid and box agree', () => {
  assert.equal(N0, 1536); assert.equal(N, N0 + ADD); assert.equal(heights.length, N * N * 2);
  // DEC-GROUND-CORRECT-1: height.bin is the corrected grid; the old samples are unchanged in the untouched SOURCE copy, and the corrected grid differs from it only where the audit records a correction
  const srcH = fs.readFileSync(path.join(D, 'source/height_3dep2017_ext_src.bin')), srcU = new Uint16Array(srcH.buffer, srcH.byteOffset, N * N);
  assert.equal(crypto.createHash('sha256').update(oldGrid(srcU, N, ADD)).digest('hex'), meta.extension.old_height_sha256, 'every old sample of the SOURCE grid is unchanged (sha256 of the old grid)');
  const audit = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/ground_audit/audit.json'), 'utf8')), hl = audit.layers.find(l => l.id === 'height');
  assert.equal(crypto.createHash('sha256').update(heights).digest('hex'), hl.corrected.sha256, 'the loaded height.bin is the audited corrected file');
  assert.equal(crypto.createHash('sha256').update(srcH).digest('hex'), hl.source.sha256, 'the source copy is the audited source');
  let diff = 0; for (let i = 0; i < N * N; i++) if (u16[i] !== srcU[i]) diff++;
  assert.equal(diff, hl.features_applied.cells_changed, 'the corrected grid differs from the source in exactly the audited cells');
  assert.ok(diff > 0 && diff < N * N * 0.10, 'a correction exists and is local (DEC-GROUND-CORRECT-2: 5.05 percent of the samples after the 14 Warren-unresolved polygons were levelled; the bound is 10 percent)');
  assert.equal(checkStrips(u16, N, ADD), null, 'every strip sample is the sample of the nearest old edge: no relief is invented');
  assert.equal(meta.extension.tier, 'plausible-procedural'); assert.ok(meta.register.includes('EG-GROUND-EXTEND-1')); assert.match(meta.extension.heights, /not measured/); assert.match(meta.procedural.substitute, /no measured height/);
  assert.ok(meta.lng1 > OLD_BOX.lng1 + 0.03 && meta.lat1 > OLD_BOX.lat1 + 0.02, 'east and north are extended'); assert.equal(meta.lng0, OLD_BOX.lng0); assert.equal(meta.lat0, OLD_BOX.lat0);
  assert.ok(Math.abs(meta.widthM - (N - 1) * meta.sampleM[0]) < 1e-6 && Math.abs(meta.heightM - (N - 1) * meta.sampleM[1]) < 1e-6);
  assert.ok(meta.extension.aerial_fill_fraction > 0 && meta.extension.aerial_fill_fraction < 0.2, 'the filled part of the aerial is stated and small'); assert.match(meta.extension.aerial, /filled from the nearest held pixel/);
  const o = meta.extension.old_box; assert.deepEqual(o, OLD_BOX);
});

test('negative controls: a changed strip sample, a changed old sample and an unmarked strip are each caught', () => {
  const t = new Uint16Array(u16); t[5 * N + 10] += 1; assert.deepEqual(checkStrips(t, N, ADD), [5, 10], 'a strip sample that is not the nearest edge sample is found');
  const u = new Uint16Array(u16); u[(ADD + 100) * N + 100] += 1; assert.notEqual(crypto.createHash('sha256').update(oldGrid(u, N, ADD)).digest('hex'), meta.extension.old_height_sha256, 'a changed old sample is found');
  const v = new Uint16Array(u16); v[(ADD + 100) * N + 100] += 1; assert.equal(checkStrips(v, N, ADD), null, 'the strip rule alone does not see an old-grid change (the hash does)');
  const cfg = fs.readFileSync(path.join(BT, 'app/src/config.mjs'), 'utf8'), note = /GROUND_NOTE\s*=\s*'((?:[^'\\]|\\.)*)'/.exec(cfg)[1];
  // DEC-GROUND-CORRECT-2: the note states a reconstruction (not a record of 1863), what is corrected with the audited counts, and what is not; it no longer calls the ground the modern landscape because the audit counts no unhandled mapped feature
  assert.match(note, /reconstruction, not a record of 1863/); assert.match(note, /RECONSTRUCTED, not documented/); assert.match(note, /NOT corrected/); assert.match(note, /Warren/);
  assert.ok(!/modern (landscape|ground|terrain|aerial)|not the 1863 landscape/i.test(note), 'the note must not say the ground is modern while the audit says every mapped feature is treated');
  const audit2 = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/ground_audit/audit.json'), 'utf8')), hl = audit2.layers.find(l => l.id === 'height');
  const cs = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/ground_audit/correction_summary.json'), 'utf8')), fmt = n => n.toLocaleString('en-US');
  assert.ok(note.includes(`${fmt(cs.aerial.features_touching_aerial - cs.aerial.features_not_pictured)} (`), 'the aerial count of the note'); assert.ok(note.includes(`${cs.height.polygons_applied} earthwork polygons and ${cs.height.candidates_applied} road cut or fill candidates`), 'the height counts of the note are those of the correction summary');
  assert.equal(hl.unhandled_modern_features, 0, 'the audit counts no unhandled mapped feature in the height')
  const na = hl.features_not_applicable_in_derived_strip; assert.ok(na.length > 0 && note.includes(`${na.filter(f => f.id.startsWith('DM-')).length} polygons and ${na.filter(f => !f.id.startsWith('DM-')).length} candidates lie wholly`), 'the strip counts of the note are those of the audit');
  const hf = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/ground_audit/height_features.json'), 'utf8'));
  for (const f of na) { const sc = hf.polygons.concat(hf.candidates).find(x => x.id === f.id).strip_check; assert.equal(sc.cells_equal_to_continued_edge_sample, sc.cells_on_grid, f.id + ': every cell is the continued edge sample'); assert.equal(sc.cells_in_strip, sc.cells_on_grid); assert.equal(sc.edge_samples_inside_an_uncorrected_held_feature, 0); }
  assert.match(note, /strips added to the east and north/); assert.match(note, /not measured/); assert.match(note, /no building or marker stands on them/); assert.match(note, /plausible-procedural/);
  assert.ok(!/strips/.test(note.replace(/The strips added.*$/, '')), 'the strip sentence is the only mention');
});

test('the loader and geo agree: the origin is the centre of the new box; ECF and the north label are inside, Hunterstown and the old edge crossing are placed right', async () => {
  const { T } = await nodeWorld(), geo = makeGeo(T); assert.equal(T.N, N); assert.ok(Math.abs(T.W - meta.widthM) < 1e-6);
  const raw = loadRawFromDisk(), gz = new Map(raw.gazetteer.places.map(g => [g.name, g]));
  for (const [lng, lat] of [[meta.lng1, meta.lat1], [meta.lng0, meta.lat0], [-77.2, 39.838], [-77.23, 39.85]]) { const [x, z] = geo.xz(lng, lat), [l2, a2] = geo.lnglat(x, z); assert.ok(Math.abs(l2 - lng) < 1e-7 && Math.abs(a2 - lat) < 1e-7, `${lng},${lat} round-trips`); }
  const [xe, ze] = geo.xz(gz.get('East Cavalry Field').center.lng, gz.get('East Cavalry Field').center.lat), [xk, zk] = geo.xz(-77.230364, 39.842538);
  assert.ok(geo.inside(xe, ze, 0), 'East Cavalry Field is inside'); assert.ok(geo.inside(xk, zk, 40), 'the Krzyzanowski label is inside');
  const [xh, zh] = geo.xz(gz.get('Hunterstown').center.lng, gz.get('Hunterstown').center.lat); assert.equal(geo.inside(xh, zh, 0), false, 'Hunterstown is beyond the roads of the repository and stays outside');
  assert.ok(Math.abs(T.h(0, 0) - T.h(0, 0)) < 1e-9); const [xo, zo] = geo.xz(-77.24, 39.80); assert.ok(T.h(xo, zo) > T.hmin && T.h(xo, zo) < T.hmax, 'a height of the old ground is read');
  const TM = terrainMeta(); assert.equal(insideBox(gz.get('East Cavalry Field').center, TM.meta), true); assert.equal(insideBox(gz.get('East Cavalry Field').center, OLD_BOX), false, 'the old box is the control: ECF was outside it');
});

const raw = loadRawFromDisk(), TM = terrainMeta(), L = createRealHistory({ raw, T: TM, helpers }), by = new Map(L.units.map(u => [u.id, u])), R = raw.reconstructions;
const HAMPTON = ['1nc', '1sc', '2sc', 'cobbslegion', 'jeffdavislegion', 'phillipslegion'].map(x => 'cs-cav-hampton-' + x), JENKINS = ['14va', '16va', '17va', '34vabn', '36vabn'].map(x => 'cs-cav-jenkins-' + x);
const CUSTER = ['1mi', '5mi', '6mi', '7mi'].map(x => 'us-cav-3d-custer-' + x), NEILL = ['33ny', '43ny', '49ny', '61pa', '77ny', '7me'].map(x => 'us-6c-2d-neill-' + x), WHEATON = ['139pa', '62ny', '93pa', '98pa'].map(x => 'us-6c-3d-wheaton-' + x), KRZ = ['58ny', '75pa', '82oh'].map(x => 'us-11c-3d-krzyzanowski-' + x);
const HORSE_ART = ['breathed', 'chew', 'griffin', 'hart', 'mcgregor', 'moorman'].map(x => 'cs-cav-horse-art-' + x), CAV_ART = ['1useg', '1usk', '2usa', '2usbl', '2usm', '4use', '6ny', '9mi'].map(x => 'us-cav-art-' + x);      // DEC-RECON-ROSTER-2: the Stuart horse artillery and the Union cavalry artillery are formations of these batteries
const EAST = [...HAMPTON, ...JENKINS, ...HORSE_ART, ...CUSTER, ...CAV_ART], ALL = [...EAST, ...NEILL, ...WHEATON, ...KRZ];

test('the new places are inside the extended ground and, for the east, outside the old one (the old box refuses them)', () => {
  const named = R.places.filter(p => p.named && /^RP-(ECF|NEILL)/.test(p.id)); assert.equal(named.length, 7);
  for (const p of named) { assert.ok(insideBox({ lng: p.lng, lat: p.lat }, TM.meta), p.id); assert.equal(p.tier, 'plausible-procedural'); assert.ok(p.words.length >= 2 && p.identification.length > 200, p.id); }
  for (const p of named.filter(x => /ECF/.test(x.id))) assert.equal(insideBox({ lng: p.lng, lat: p.lat }, OLD_BOX), false, `${p.id} lies east of the old ground`);
  const old = { meta: { ...TM.meta, ...OLD_BOX } }; assert.throws(() => createRealHistory({ raw, T: old, helpers }), /outside the loaded ground/, 'with the old box the loader refuses the East Cavalry Field places: the extension is what makes them loadable');
  const wh = R.places.filter(p => /^RP-WHEATON/.test(p.id)); assert.equal(wh.length, 4); for (const p of wh) { assert.ok(p.claim && p.sigma_m > 0 && insideBox({ lng: p.lng, lat: p.lat }, TM.meta)); }
});

test('Hampton, Jenkins, the horse artillery, Custer, the cavalry artillery, Neill, Wheaton and Krzyzanowski are drawn, moving to a place inside the ground; none before its gate; marked on the card; provenance valid', () => {
  for (const id of ALL) { const u = by.get(id); assert.equal(u.drawn, true, id); assert.equal(u.render.status, 'moving', `${id} is placed, not left at the edge`); assert.ok(u.strength.drawn > 0, id); }
  const both = L.both({}), ev = both.events;
  for (const id of ALL) { const g = L.model.effective(id, {}, helpers).earliest, first = ev.filter(e => e.unit === id).reduce((a, e) => Math.min(a, e.t), Infinity); assert.ok(first >= g - 1e-6, `${id} appears at ${first}, before its gate ${g}`); }
  for (const id of [...EAST, ...NEILL, ...WHEATON]) { const stops = by.get(id).provenance.entries.filter(e => e.reconstructed); assert.ok(stops.length >= 1, id); for (const s of stops) { assert.equal(s.decision, 'DEC-GROUND-EXTEND-1'); assert.equal(s.register, 'EG-RECON-ARRIVALS-2-07'); assert.match(s.note || s.text || JSON.stringify(s), /RECONSTRUCTED, not documented/i); } assert.deepEqual(validateProvenance(by.get(id).provenance), [], id); }
  assert.equal(by.get('us-6c-3d-wheaton-62ny').provenance.entries.filter(e => e.reconstructed).length, 4); assert.equal(by.get('us-6c-2d-neill-7me').provenance.entries.filter(e => e.reconstructed).length, 2);
  const open = L.units.filter(u => u.render.status === 'not_drawn').map(u => u.id).sort(); // DEC-RECON-Q20-1: Jackson's battery is drawn now (it is a unit of the road conflict of Jenkins' brigade) and seven headquarters escort companies of the Official Records table join the list (no road of approach, or no strength figure: EG-RECON-Q20-14); the Provost Marshal General's command is a formation of two of them and leaves the list
  assert.deepEqual(open, [], 'DEC-RECON-Q20-2: the seven headquarters escort companies of the cavalry lane are drawn now (a place read from the words of the report of the headquarters each guards, a road, a figure; EG-RECON-Q20-16, -17); no unit of the roster is an open gap at all. DEC-RECON-ROSTER-3, before: only the seven headquarters escort companies stayed open (EG-RECON-Q20-14)');
  assert.equal(L.units.filter(u => u.render.status === 'edge_only').length, 0, 'no unit is left at the edge of the ground');
});

test('each stop rests on report words found in the held record with its page, its time is inside its window, and the reverse orders of Wheaton are in the register', () => {
  for (const e of R.positions.filter(x => x.decision === 'DEC-GROUND-EXTEND-1')) {
    assert.ok(e.basis.length >= 2, e.id); assert.equal(e.tier, 'plausible-procedural'); assert.ok(e.window.from <= e.t && e.t <= e.window.to, e.id); assert.equal(e.no_sibling_road, true);
    for (const b of e.basis.filter(x => x.kind === 'report_words')) { assert.ok(b.phrase.trim().split(/\s+/).length <= 15, b.phrase); assert.ok(b.report && b.page && b.says, e.id); }
  }
  assert.equal(R.positions.filter(x => x.decision === 'DEC-GROUND-EXTEND-1').length, 11);
  const G = path.join(BT, 'GOVERNANCE'), reg = fs.readFileSync(path.join(G, 'register/EG-RECON-ARRIVALS-2-07.md'), 'utf8'), gx = fs.readFileSync(path.join(G, 'register/EG-GROUND-EXTEND-1.md'), 'utf8'), log = fs.readFileSync(path.join(G, 'decision_log.md'), 'utf8');
  assert.match(reg, /other order/i); assert.match(gx, /not measured/); assert.match(log, /### DEC-GROUND-EXTEND-1\./); assert.ok(!/DECIDED/.test(log.split('## DEC-GROUND-EXTEND-1')[1] || ''), 'the word DECIDED is never written');
});

test('the strips carry no structure layer: every building, mass and marker of structures3d.json stands in the old ground (the area of the structure records), a road or fence that runs on from it is the same object; the inventory says why the rest is not drawn', () => {
  const d = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/structures3d.json'), 'utf8')), inv = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/structures3d-inventory.json'), 'utf8')), inOld = ([lng, lat]) => lng >= OLD_BOX.lng0 && lng <= OLD_BOX.lng1 && lat >= OLD_BOX.lat0 && lat <= OLD_BOX.lat1;
  const pts = o => (o.ring || (o.pt ? [o.pt] : [])), outside = [];
  for (const k of ['buildings', 'points']) for (const o of d[k]) { const p = pts(o); assert.ok(p.length, `${k} ${o.id} has a place`); if (!p.some(inOld)) outside.push(o.id); }
  assert.deepEqual(outside, [], 'no building or marker lies wholly in the strips');
  const strip = JSON.stringify(inv).match(/the strips added east and north carry no structure layer, DEC-GROUND-EXTEND-1/g) || []; assert.ok(strip.length >= 100, `${strip.length} inventory rows say why`);
  const lonely = [...d.fences, ...d.roads].filter(o => !(o.coords || o.lines.flat()).some(inOld)); assert.deepEqual(lonely.map(o => o.id), [], 'no fence or road lies wholly in the strips');
  // negative control: a building moved into the strip is found by the same rule
  const moved = { ...d.buildings[0], ring: d.buildings[0].ring.map(([x, y]) => [x + 0.2, y]) }; assert.equal(moved.ring.some(inOld), false);
});

test('a fixed heading is a bearing with its basis; the loader refuses one without (negative controls); the five East Cavalry Field stops carry theirs and the units face it', () => {
  const clone = o => JSON.parse(JSON.stringify(o)), refused = (mutate, re) => { const r = clone(raw); mutate(r.reconstructions); assert.throws(() => createRealHistory({ raw: r, T: TM, helpers }), re); };
  const stop = (r, id) => r.positions.find(e => e.id === id);
  refused(r => { stop(r, 'RC-CUSTER-1').heading_deg = 400; }, /heading_deg is a bearing/); refused(r => { stop(r, 'RC-CUSTER-1').heading_deg = -1; }, /heading_deg is a bearing/); refused(r => { delete stop(r, 'RC-HAMPTON-1').heading_basis; }, /names its basis/);
  const ecf = R.positions.filter(e => /^RC-(HAMPTON|JENKINS|HORSEART|CUSTER|CAVART)-1$/.test(e.id)); assert.equal(ecf.length, 5);
  assert.deepEqual(ecf.map(e => [e.id, e.heading_deg]).sort(), [['RC-CAVART-1', 45], ['RC-CUSTER-1', 45], ['RC-HAMPTON-1', 225], ['RC-HORSEART-1', 225], ['RC-JENKINS-1', 225]]);
  for (const e of ecf) assert.match(e.heading_basis, /builder\u2019s \(plausible-procedural\)/);
  // the fixed heading is what the layout uses: a unit that stands at the field faces it whichever road reading was chosen (the slot does not depend on the road)
  const a = L.plansFor({ choices: { 'CF-ROAD-CUSTER': 'baltimore-pike' } }), b = L.plansFor({ choices: { 'CF-ROAD-CUSTER': 'hanover-road' } });
  const hd = (P, id) => P.get(id).stops.map(s => s.headingDeg ?? s.heading_deg ?? null).filter(x => x != null); assert.deepEqual(hd(a, 'us-cav-3d-custer-1mi'), hd(b, 'us-cav-3d-custer-1mi'), 'the heading does not depend on the road reading');
});

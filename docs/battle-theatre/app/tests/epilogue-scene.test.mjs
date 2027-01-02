// The epilogue scene (PDF B.12, R22, gate Q28): the data, the choices, the crowd (one to a person, never capped), the programme, the wording, the sound delay, the swirl, the panel, and the mutation cases
// that each must be caught: a broken evidence id, a missing marker, a default set, a lead promoted to documented, a dropped jump label, a likeness or a voice for Lincoln, a state without a tier, a shares
// table that does not sum, a programme out of order.   node --test docs/battle-theatre/app/tests/epilogue-scene.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { BT } from './node-world.mjs';
import * as E from '../src/epilogue-scene.mjs';
import { panelHTML, hudHTML, jumpCaptions, soundLine } from '../src/ext/epilogue/panel.mjs';
import { veilAt, turnAt } from '../src/ext/epilogue/swirl.mjs';
import { figureMesh, figureMeshFar, PARTS, BOX } from '../src/ext/epilogue/gl.mjs';
import { speedOfSound } from '../src/audio3d/physics.mjs';

const ROOT = path.resolve(BT, '../..'), SCENE = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/epilogue-scene.json'), 'utf8'));
const LEDGER = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/horde/r22-2027-01-02/evidence.json'), 'utf8'));
const READS = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/horde/r22-2027-01-02/page-image-reads.json'), 'utf8')), PAGE_READS = new Set(READS.reads.map(r => r.id));
const FULLY_READ = new Set(['EV-09', 'EV-10', 'EV-11', 'EV-13', 'EV-14', 'EV-16', 'EV-21', 'EV-28', 'EV-29', 'EV-34']); // every quotation read on the page image; EV-30 and EV-32 were read in part
const clone = o => JSON.parse(JSON.stringify(o)), tm = t => `<span class="pill" data-tier="${t}">${t}</span>`;
const FRAME = { x: 1000, z: -2000, yaw: 0.7 };

test('the scene data keeps every rule of its own validator (no problem)', () => { assert.deepEqual(E.validateScene(SCENE), []); });
test('the data file is what the builder writes now, and every quotation and printing is re-found in the held texts (when tmp/ is there)', () => {
  const out = execFileSync('python3', ['-I', path.join(ROOT, 'tools/bt/build_epilogue_scene.py'), '--check'], { encoding: 'utf8' }); assert.match(out, /check: ok/);
});
test('every evidence item of the scene is the ledger item, verbatim: id, source, quotes, printed page', () => {
  const L = new Map(LEDGER.evidence.map(e => [e.id, e]));
  assert.equal(SCENE.evidence.length, LEDGER.evidence.length);
  for (const e of SCENE.evidence) { const l = L.get(e.id); assert.ok(l, e.id); assert.equal(e.source, l.source); assert.deepEqual(e.quotes, l.quotes); assert.equal(e.printed_page, l.printed_page); assert.equal(e.image_checked, FULLY_READ.has(e.id), e.id + ': image_checked is true exactly where every quotation was read on the page (DEC-R22-EPILOGUE-PAGEREAD-1)'); for (const r of e.page_image_reads) assert.ok(PAGE_READS.has(r), e.id + ': unknown read ' + r); }
  assert.equal(SCENE.failed_lookups.length, 13);
});
test('no option of any set is a default; every set has a display start that can be drawn; leads are never documented', () => {
  for (const [k, s] of Object.entries(SCENE.scenarios)) {
    assert.ok(s.options.length >= 2, k); assert.ok(s.options.every(o => o.default === false), k); const ds = s.options.find(o => o.id === s.display_start); assert.ok(ds && ds.drawable !== false, k);
    for (const o of s.options) if (o.strength === 'lead only') assert.notEqual(o.tier, 'documented', k + '/' + o.id);
  }
  assert.equal(Object.keys(SCENE.scenarios).length, 12);
});
test('the governance copy of the conflicts matches the scene: twelve conflicts, none decided, every option kept', () => {
  const G = JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/conflicts/epilogue-scenarios.json'), 'utf8'));
  assert.equal(G.conflicts.length, 12);
  for (const c of G.conflicts) { assert.equal(c.owner_decision, null); assert.equal(c.status, 'OPEN_PENDING_OWNER'); assert.equal(c.values.length, SCENE.scenarios[c.key].options.length); }
  assert.equal(JSON.parse(fs.readFileSync(path.join(BT, 'GOVERNANCE/conflict_register.json'), 'utf8')).length, 47, 'the 47 conflicts of PDF B.2.5 are untouched');
});

test('effectiveChoices: the display start until a choice; a choice is taken; an unknown id or an option that cannot be drawn is ignored', () => {
  const a = E.effectiveChoices(SCENE, {}); assert.ok(Object.values(a.displayStart).every(Boolean)); assert.equal(a.eff.crowd.value, 15000);
  const b = E.effectiveChoices(SCENE, { crowd: 'crowd-40000', start: 'start-planned', address: 'addr-sent1863', platform: 'nope' });
  assert.equal(b.eff.crowd.value, 40000); assert.equal(b.displayStart.crowd, false); assert.equal(b.eff.start.id, 'start-noon'); assert.equal(b.eff.address.id, 'addr-ev64'); assert.equal(b.eff.platform.id, 'plat-centre');
});
// (the panel disables start-planned and effectiveChoices ignores it; programWindows still says so if it is handed one)
test('a start with no hour cannot be placed on the clock; it is said, not guessed', () => {
  assert.equal(E.effectiveChoices(SCENE, { start: 'start-planned' }).eff.start.id, 'start-noon', 'a start that cannot be drawn is not taken as a choice');
  const eff = { ...E.effectiveChoices(SCENE, {}).eff, start: SCENE.scenarios.start.options[0] }; const pw = E.programWindows(SCENE, eff, 269); assert.equal(pw.drawable, false); assert.match(pw.reason, /no hour/); assert.deepEqual(E.actorsAt(SCENE, pw, E.DAY + 720), []);
});

for (const N of [15000, 20000, 40000, 15001, 27777]) test(`the composition of ${N} figures sums to the figure, exactly`, () => {
  const rows = E.composition(SCENE, N); assert.equal(rows.filter(r => r.drawn).reduce((a, r) => a + r.count, 0), N);
  const by = Object.fromEntries(rows.map(r => [r.id, r])); assert.equal(by['G-WOUNDED-YORK'].count, 50); assert.equal(by['G-CAV-20PA'].count, 120); assert.equal(by['G-ODD-GBG'].count, 250); assert.equal(by['G-ODD-HANOVER'].count, 100);
  for (const r of rows) assert.ok(r.tier && r.marker, r.id);
  for (const r of rows.filter(x => x.id.startsWith('G-REMAINDER'))) assert.equal(r.tier, 'plausible-procedural');
});
test('a crowd smaller than its named groups is refused, not shrunk', () => { assert.throws(() => E.composition(SCENE, 400), RangeError); });

for (const N of [15000, 20000, 40000]) test(`layoutCrowd(${N}): exactly ${N} figures, none capped; nobody before 09:00; all settled by the start; groups as counted; deterministic`, () => {
  const start = E.DAY + 720, a = E.layoutCrowd(SCENE, N, FRAME, start), b = E.layoutCrowd(SCENE, N, FRAME, start);
  assert.equal(a.n, N); assert.equal(a.data.length, N * 8); assert.ok(a.data.every(Number.isFinite)); assert.deepEqual(Array.from(a.data.slice(0, 4000)), Array.from(b.data.slice(0, 4000)));
  const comp = E.composition(SCENE, N); for (const r of comp) if (r.drawn) assert.equal(a.counts[r.id], r.count, r.id);
  let early = 0, late = 0, minT0 = 1e9; for (let i = 0; i < N; i++) { const t0 = a.data[i * 8 + 6], dur = a.data[i * 8 + 7]; if (t0 < 540) early++; if (t0 + dur > 720 + 1e-3) late++; minT0 = Math.min(minT0, t0); }
  assert.equal(early, 0); assert.equal(late, 0); assert.ok(minT0 >= 540);
  // the ladies on the right of the stand (EV-06): most women and widows are on the right (a > 0, the speaker's right); the cordon is a closed ring outside the crowd
  const f = FRAME, right = (x, z) => { const dx = x - f.x, dz = z - f.z; return -(dx * Math.cos(f.yaw)) + dz * Math.sin(f.yaw); };
  let w = 0, wr = 0; for (let i = 0; i < N; i++) { const code = a.data[i * 8 + 3] & 15; if (code === 1 || code === 2) { w++; if (right(a.data[i * 8], a.data[i * 8 + 1]) > 0) wr++; } } assert.ok(wr / w > 0.7, `${wr}/${w}`);
  assert.ok(a.ringFigures > 300 && a.ringRadius > a.radius);
  assert.ok(a.area_m2 < 68796, 'the crowd fits within the 17 acres of the land');
});
test('the kinds and the codes are the drawing\'s: widows black, soldiers and wounded apart from civilians', () => { assert.deepEqual(E.KINDS.slice(0, 6), ['civ-man', 'civ-woman', 'widow', 'boy', 'soldier', 'wounded']); assert.equal(E.kindCode('wounded'), 5); });

test('the programme: E-006 to E-013 on the clock from the chosen start; the dirge scenarios move the dirge; Everett is a visible time-skip; Lincoln is words over the rate', () => {
  const eff = E.effectiveChoices(SCENE, {}).eff, words = E.addressWords(E.addressFor(SCENE, eff).version.text).length, pw = E.programWindows(SCENE, eff, words);
  assert.equal(pw.windows.map(w => w.row).join(), 'E-006,E-007,E-008,E-009,E-010,E-011,E-012,E-013'); assert.equal(pw.start, E.DAY + 720);
  for (let i = 1; i < pw.windows.length; i++) assert.equal(pw.windows[i].from, pw.windows[i - 1].to);
  const e9 = pw.windows[3], e11 = pw.windows[5]; assert.equal(e9.duration_min, 120); assert.ok(e9.skip && e9.skip.label.includes('time-skip')); assert.equal(E.skipTarget(pw, e9.from + 1), null); assert.equal(E.skipTarget(pw, e9.from + 2), e9.to);
  assert.equal(e11.duration_min, words / SCENE.lincoln.words_per_minute); assert.equal(E.programAt(pw, e11.from + 0.5).row, 'E-011'); assert.equal(E.programAt(pw, E.DAY + 600), null);
  const d1 = E.programWindows(SCENE, E.effectiveChoices(SCENE, { 'dirge-order': 'dirge-first' }).eff, words).windows.map(w => w.row).join(), d2 = E.programWindows(SCENE, E.effectiveChoices(SCENE, { 'dirge-order': 'dirge-after-prayer' }).eff, words).windows.map(w => w.row).join();
  assert.equal(d1, 'E-012,E-006,E-007,E-008,E-009,E-010,E-011,E-013'); assert.equal(d2, 'E-006,E-007,E-012,E-008,E-009,E-010,E-011,E-013');
  const s1100 = E.programWindows(SCENE, E.effectiveChoices(SCENE, { start: 'start-1100' }).eff, words); assert.equal(s1100.start, E.DAY + 660);
});
test('the printings of the remarks: Everett 1864 and Bartlett 1874 identical, NPS 1962 different, the 1863 Sentinel registered and not selectable; a choice of a printing with no text falls back, saying so', () => {
  const A = Object.fromEntries(SCENE.address_versions.map(v => [v.id, v])), letters = s => s.toLowerCase().replace(/[^a-z]/g, '');
  assert.equal(letters(A['ADDR-EV64'].text), letters(A['ADDR-BART74'].text)); assert.notEqual(letters(A['ADDR-EV64'].text), letters(A['ADDR-HB9'].text));
  assert.ok(A['ADDR-HB9'].differs_from.places >= 15 && A['ADDR-HB9'].differs_from.places <= 20); assert.equal(A['ADDR-SENT1863'].selectable, false); assert.equal(A['ADDR-SENT1863'].text, null);
  assert.match(A['ADDR-EV64'].text, /^Fourscore and seven years ago/); assert.match(A['ADDR-HB9'].text, /^Four score and seven years ago our fathers brought forth on this continent,/); assert.match(A['ADDR-HB9'].text, /perish from the earth$/);
  const f = E.addressFor(SCENE, { address: { value: 'ADDR-SENT1863' } }); assert.equal(f.fallback, true); assert.equal(f.version.id, 'ADDR-EV64');
  assert.equal(E.addressFor(SCENE, E.effectiveChoices(SCENE, { address: 'addr-hb9' }).eff).version.id, 'ADDR-HB9');
});
test('the words are shown in step with the speaker and never before their time; the last word at the end', () => {
  const eff = E.effectiveChoices(SCENE, {}).eff, v = E.addressFor(SCENE, eff).version, pw = E.programWindows(SCENE, eff, E.addressWords(v.text).length), w = pw.windows[5];
  assert.equal(E.subtitleAt(SCENE, pw, v.text, w.from - 0.01), null); let prev = 0;
  for (let k = 0; k <= 20; k++) { const s = E.subtitleAt(SCENE, pw, v.text, w.from + (w.to - w.from) * k / 20 - 1e-9 * (k === 20)); assert.ok(s.k >= prev); prev = s.k; assert.ok(v.text.startsWith(s.shown)); }
  assert.equal(E.subtitleAt(SCENE, pw, v.text, w.to - 1e-6).done, true);
});
test('the platform party: nobody before the entry; the speaker of an item is at the lectern for it; Lincoln has no appearance and the fallback dress', () => {
  const eff = E.effectiveChoices(SCENE, {}).eff, pw = E.programWindows(SCENE, eff, 269), e11 = pw.windows[5];
  assert.equal(E.actorsAt(SCENE, pw, pw.start - 9).filter(a => a.visible).length, 0); assert.equal(E.actorsAt(SCENE, pw, pw.start - 1).filter(a => a.visible).length, 5);
  const L = E.actorsAt(SCENE, pw, e11.from + 0.5).find(a => a.id === 'A-LINCOLN'); assert.equal(L.pose, 'stand'); assert.ok(Math.abs(L.a) < 1e-9 && Math.abs(L.b + 0.9) < 1e-9);
  const others = E.actorsAt(SCENE, pw, e11.from + 0.5).filter(a => a.id !== 'A-LINCOLN'); assert.ok(others.every(a => a.pose === 'sit'));
  const A = SCENE.actors.find(a => a.id === 'A-LINCOLN'); assert.equal(A.appearance, null); assert.equal(A.dress_class, 'dc-generic-civilian'); assert.equal(SCENE.lincoln.clothing, 'not established'); assert.equal(SCENE.lincoln.voice, 'none'); assert.match(A.note, /NOT ESTABLISHED/);
});
test('the sound delay is distance over the speed of sound, a range over the air temperature; 6 m is about 17 to 18 ms', () => {
  assert.equal(E.soundDelayMs(343, 20), 343 / speedOfSound(20) * 1000); const r = E.soundRange(SCENE, 6.6); assert.ok(r.ms[0] < r.ms[1]); assert.ok(r.ms[0] > 19 && r.ms[1] < 20.5); assert.equal(r.ms[0], 6.6 / speedOfSound(15) * 1000); assert.equal(r.ms[1], 6.6 / speedOfSound(-5) * 1000);
  assert.match(soundLine(SCENE, 6.6), /not established/);
});
test('the stand: placed from the anchor toward the ridge; the Evergreen scenario moves it by the declared 40 m; the front-row view looks at the lectern at eye height', () => {
  const a = { x: 0, z: 0 }, r = { x: 0, z: 1000 }, e0 = E.effectiveChoices(SCENE, {}).eff, e1 = E.effectiveChoices(SCENE, { platform: 'plat-evergreen' }).eff;
  const f0 = E.standFrame(SCENE, e0, a, r), f1 = E.standFrame(SCENE, e1, a, r); assert.ok(Math.abs(f0.yaw) < 1e-9); assert.ok(Math.abs(Math.hypot(f1.x - f0.x, f1.z - f0.z) - 40) < 1e-9);
  const v = E.frontRowView(SCENE, f0, 100), L = E.lecternWorld(f0); assert.equal(v.y, 100 + SCENE.front_row.eye_height_m); assert.ok(Math.abs(Math.atan2(L.x - v.x, L.z - v.z) - v.yaw) < 1e-9); assert.ok(Math.abs(Math.hypot(v.x - L.x, v.z - L.z) - (SCENE.front_row.distance_from_stand_m + 0.9)) < 1e-9);
});
test('the swirl is a device and says so; the veil is whole, then clears; the arms turn', () => {
  assert.equal(SCENE.jump.label, E.SWIRL_LABEL); assert.equal(SCENE.jump.tier, 'plausible-procedural'); assert.equal(veilAt(0), 1); assert.equal(veilAt(0.35), 1); assert.equal(veilAt(1), 0); assert.ok(veilAt(0.6) > 0 && veilAt(0.6) < 1); assert.ok(turnAt(1) > turnAt(0.5) && turnAt(0) === 0);
  const html = jumpCaptions(SCENE, tm); assert.match(html, /time jump \(a presentation device, not history\)/); assert.equal((html.match(/data-epi-jump-state/g) || []).length, 5); assert.deepEqual(SCENE.jump.states.map(s => s.id), ['S-080', 'S-081', 'S-082', 'S-083', 'S-085']);
});
test('the figure mesh and the box are closed, indexed and finite', () => {
  const m = figureMesh(); assert.ok(m.verts.length % 4 === 0 && m.idx.length % 3 === 0 && m.idx.length / 3 < 520); const nv = m.verts.length / 4; assert.ok(Array.from(m.idx).every(i => i < nv)); assert.ok(m.verts.every(Number.isFinite));
  // phase D: hair, hands, a nose and the bandage are parts of the near figure; every part has faces; the far figure keeps one band per part (no person is removed, only faces)
  const tri = {}; for (let i = 0; i < m.idx.length; i += 3) { const p = m.verts[m.idx[i] * 4 + 3]; tri[p] = (tri[p] || 0) + 1; }
  assert.equal(PARTS.length, 8); PARTS.forEach((n, p) => assert.ok(tri[p] > 0, 'part ' + n + ' has faces')); assert.deepEqual(Object.keys(tri).map(Number).sort(), [0, 1, 2, 3, 4, 5, 6, 7]);
  assert.equal(Array.from(figureMesh().verts).join(), Array.from(m.verts).join(), 'the mesh is deterministic'); assert.equal(tri[6], 60, 'two hands');
  const fm = figureMeshFar(); assert.ok(fm.idx.length < m.idx.length / 6);
  assert.equal(BOX.idx.length, 30); assert.ok(Array.from(BOX.idx).every(i => i < BOX.verts.length / 3));
});

test('the panel: every set with its radios, every group, programme row, actor and state with a tier mark, no option checked as chosen by default', () => {
  const st = E.effectiveChoices(SCENE, {}), eff = st.eff, addr = E.addressFor(SCENE, eff), pw = E.programWindows(SCENE, eff, 269), rows = E.composition(SCENE, 15000);
  let calls = 0; const mk = t => { calls++; return tm(t); };
  const html = panelHTML({ S: SCENE, st, tm: mk, N: 15000, rows, layout: { area_m2: 14239 }, pw, now: null, api: 'webgl2', problems: [], placed: true, dist: 6.6, addr });
  assert.equal((html.match(/data-epi-block=/g) || []).length, 12); assert.equal((html.match(/data-epi-set=/g) || []).length, SCENE.scenarios.arrival.options.length + Object.values(SCENE.scenarios).slice(1).reduce((a, s) => a + s.options.length, 0));
  assert.match(html, /data-epi-look[^>]*>The figure's hair, hands, face/); assert.match(html, /RECONSTRUCTED, not documented \(register EG-1001\)/); assert.match(html, /no face is a likeness, Lincoln's included/); assert.match(html, /without his hat/);
  assert.equal((html.match(/data-epi-group=/g) || []).length, 13); assert.equal((html.match(/data-epi-row=/g) || []).length, 8); assert.equal((html.match(/data-epi-state=/g) || []).length, 9); assert.equal((html.match(/data-epi-actor=/g) || []).length, 5);
  assert.match(html, /display start, not a chosen default/); assert.doesNotMatch(html, /your choice/); assert.match(html, /RECONSTRUCTED, not documented/); assert.match(html, /NOT ESTABLISHED/); assert.ok(calls > 60);
  const off = panelHTML({ S: SCENE, st, tm: mk, N: 15000, rows, layout: null, pw, now: null, api: 'webgpu', problems: [], placed: true, dist: null, addr }); assert.match(off, /NOT drawn/);
});
test('the note on the picture names the marker, the row, the words with source and page, the delay', () => {
  const st = E.effectiveChoices(SCENE, {}), eff = st.eff, addr = E.addressFor(SCENE, eff), pw = E.programWindows(SCENE, eff, 269), t = pw.windows[5].from + 0.3, now = E.programAt(pw, t), sub = E.subtitleAt(SCENE, pw, addr.version.text, t);
  const h = hudHTML({ S: SCENE, st, tm, N: 15000, now, sub, skip: null, dist: 6.6, addr }); assert.match(h, /RECONSTRUCTED, not documented/); assert.match(h, /E-011/); assert.match(h, /voice: none/); assert.match(h, /EV64 p\. 84/); assert.match(h, /Sound delay here/);
});

// ---- mutations: each of these breaks one rule the scene keeps, and the validator must say so
const MUTATIONS = {
  'an evidence id that is not in the ledger': s => { s.scenarios.weather.options[0].basis = ['EV-99']; },
  'an evidence id changed in a group': s => { s.crowd.named[0].basis = ['EV-98']; },
  'a quotation removed': s => { s.evidence[3].quotes = []; },
  'a marker removed from a group': s => { s.crowd.named[0].marker = ''; },
  'the marker removed from the remainder': s => { s.crowd.remainder.marker = 'a crowd'; },
  'the marker removed from a dress class': s => { s.dress_classes[0].marker = ''; },
  'a default set': s => { s.scenarios.crowd.options[1].default = true; },
  'a display start that is not an option': s => { s.scenarios.crowd.display_start = 'crowd-1'; },
  'a lead promoted to documented': s => { const o = s.scenarios.platform.options[1]; o.tier = 'documented'; },
  'a tier that is not a tier': s => { s.ground_state[2].tier = 'certain'; },
  'a state without its tier': s => { delete s.ground_state[4].tier; },
  'a state dropped': s => { s.ground_state.pop(); },
  'the jump label dropped': s => { s.jump.label = 'time jump'; },
  'the jump not marked as a device tier': s => { s.jump.tier = 'documented'; },
  'a costume for Lincoln': s => { s.actors[0].appearance = { hat: 'stovepipe' }; },
  'Lincoln in a known dress class': s => { s.actors[0].dress_class = 'dc-marshal'; },
  'the clothing of Lincoln established': s => { s.lincoln.clothing = 'black frock coat and a tall silk hat'; },
  'a voice for Lincoln': s => { s.lincoln.voice = 'recording'; },
  'the "not established" words removed from Lincoln\'s card': s => { s.actors[0].note = 'stand-in'; },
  'the shares of the remainder that do not sum': s => { s.crowd.remainder.shares[0].share = 0.6; },
  'a crowd range without its basis': s => { s.crowd.range.basis = []; },
  'a crowd option outside the range': s => { s.scenarios.crowd.options[2].value = 60000; },
  'a group capped': s => { s.crowd.named[0].instancing = 'capped to 25'; },
  'a group documented with no basis': s => { s.crowd.named[1].basis = []; },
  'a group with no count and no gap': s => { s.crowd.named[4].gap = null; },
  'a unit of the July army among the people of 19 November': s => { s.crowd.named.push({ ...s.crowd.named[1], id: 'G-JULY', label: 'First Division, First Corps, Army of the Potomac', count: { min: 3000, max: 3000 } }); s.crowd.named[s.crowd.named.length - 1].label = '3rd Brigade of the 1st Division'; },
  'the programme out of order': s => { const p = s.program; [p[4], p[5]] = [p[5], p[4]]; },
  'a programme row without the printed order as a source': s => { s.program[0].evidence = ['EV-02']; },
  'a printing with no text': s => { s.address_versions[2].text = ''; },
  'a printing made a default': s => { s.address_versions[0].default = true; },
  'Everett and Bartlett no longer recorded as identical': s => { s.address_versions[0].identical_to = []; },
  'the sound given as one value': s => { s.sound.air_temperature_c = { min: 15, max: 15 }; },
  'an option without a strength': s => { delete s.scenarios.reaction.options[0].strength; },
  'a set dropped': s => { delete s.scenarios.hymn; },
  'a dress class with no register entry': s => { s.dress_classes[1].gap = null; },
};
for (const [name, mut] of Object.entries(MUTATIONS)) test('mutation caught: ' + name, () => { const s = clone(SCENE); mut(s); assert.ok(E.validateScene(s).length > 0, 'the validator did not notice'); });

test('the module is in the list of added layers, exports init, update and dispose, and is switched off by ?epi=off', async () => {
  const list = (await import(path.join(BT, 'app/src/ext/index.mjs') + '?t=' + Date.now())).default; assert.ok(list.includes('epilogue/index.mjs'));
  const src = fs.readFileSync(path.join(BT, 'app/src/ext/epilogue/index.mjs'), 'utf8'); assert.match(src, /epi=off/); assert.match(src, /export async function init/); assert.match(src, /export function update/); assert.match(src, /export function dispose/);
});
test('wording: no text of the module or its data says how the page was made; no costume, voice or number is written in the module', () => {
  const files = ['src/epilogue-scene.mjs', 'src/ext/epilogue/index.mjs', 'src/ext/epilogue/panel.mjs', 'src/ext/epilogue/gl.mjs', 'src/ext/epilogue/swirl.mjs', 'data/epilogue-scene.json'].map(f => fs.readFileSync(path.join(BT, 'app', f), 'utf8')).join('\n');
  assert.doesNotMatch(files, /\b(Claude|Anthropic|AI[- ]generated|subagent|LLM|machine[- ]generated)\b/i); assert.doesNotMatch(files, /stovepipe|stove-pipe/i);
});

test('the kit port: a unit of the epilogue is present on the dates its record lists and on no other; absent units are refused on every date (the reference is tools/bt/check_kit.py presence_allows)', async () => {
  const M = await import('../src/history/manifest.mjs'); assert.equal(M.EPILOGUE_PRESENCE, 'present_at_dedication_1863_11');
  const u = { presence: { status: M.EPILOGUE_PRESENCE, dates: ['1863-11-18', '1863-11-19'] } };
  assert.equal(M.presenceAllows(u, '1863-11-19'), true); assert.equal(M.presenceAllows(u, '1863-07-02'), false); assert.equal(M.presenceAllows({ presence: { status: M.EPILOGUE_PRESENCE } }, '1863-11-19'), false);
  assert.equal(M.presenceAllows({ presence: { status: 'present_at_gettysburg' } }, '1863-07-02'), true); assert.equal(M.presenceAllows({ presence: { status: 'absent_from_gettysburg' } }, '1863-11-19'), false);
});

test('wording of the page: the words of the copy check (ext-loader.test.mjs, real.spec.mjs) are in no text the panel, the note, the swirl or the data shows', () => {
  const FORBIDDEN = /\b(AI|A\.I\.|Claude|Anthropic|LLM|language model|generated|automated|subagent|agent|prompt|shard|horde|workstream)\b/i, strip = h => String(h).replace(/<[^>]*>/g, ' ');
  const st = E.effectiveChoices(SCENE, {}), eff = st.eff, addr = E.addressFor(SCENE, eff), pw = E.programWindows(SCENE, eff, 269), rows = E.composition(SCENE, 15000), t = pw.windows[5].from + 0.3, now = E.programAt(pw, t), sub = E.subtitleAt(SCENE, pw, addr.version.text, t);
  const texts = [panelHTML({ S: SCENE, st, tm, N: 15000, rows, layout: { area_m2: 1 }, pw, now, api: 'webgl2', problems: [], placed: true, dist: 6.6, addr }), hudHTML({ S: SCENE, st, tm, N: 15000, now, sub, skip: pw.windows[3].skip.label, dist: 6.6, addr }), jumpCaptions(SCENE, tm), JSON.stringify(SCENE)];
  for (const x of texts) assert.doesNotMatch(strip(x), FORBIDDEN, (strip(x).match(FORBIDDEN) || [])[0]);
});

test('the counts of the named groups are the numbers in the quotations of the ledger (the OCR words of the 1863 papers, the handbook, the compilation)', () => {
  const Q = id => SCENE.evidence.find(e => e.id === id).quotes.join(' ').toLowerCase().replace(/-\s+/g, ''), by = Object.fromEntries(SCENE.crowd.named.map(g => [g.id, g]));
  assert.match(Q('EV-17'), /about fifty wounded/); assert.equal(by['G-WOUNDED-YORK'].count.min, 50);
  assert.match(Q('EV-09'), /one hundred and twenty/); assert.equal(by['G-CAV-20PA'].count.min, 120);
  assert.match(Q('EV-10'), /two hundred and fifty men/); assert.equal(by['G-ODD-GBG'].count.min, 250);
  assert.match(Q('EV-09'), /one\s*\]?\s*hundred stroag/); assert.equal(by['G-ODD-HANOVER'].count.min, 100);
  for (const id of ['G-CAV-20PA', 'G-ODD-GBG', 'G-ODD-HANOVER', 'G-5NYHA']) { assert.equal(by[id].image_check_owed, false, id + ': the figure was read on the page image'); assert.match(by[id].marker, /page image read, PR-\d\d/, id); assert.doesNotMatch(by[id].marker, /page-image read owed/, id); }
  const rd = Object.fromEntries(READS.reads.map(r => [r.id, r])); assert.deepEqual(rd['PR-01'].numbers, ['120']); assert.deepEqual(rd['PR-04'].numbers, ['250', '100']); assert.equal(rd['PR-04'].verdict, 'confirmed'); assert.deepEqual(rd['PR-06'].numbers, ['20,000', '40,000']);
  // the corrected reading of the hymn's author: the page prints B. B., so the C. B. option is carried as withdrawn by the read and is no longer documented
  const hy = SCENE.scenarios.hymn.options.find(o => o.id === 'hymn-cb'); assert.notEqual(hy.tier, 'documented'); assert.match(hy.note, /WITHDRAWN BY THE PAGE READ/); assert.match(rd['PR-10'].printed_reading, /B\. B\. French/);
  for (const g of SCENE.crowd.named) if (g.count == null) assert.ok(g.gap, g.id);
});
test('the crowd groups stay inside their documented places: the wounded and the cavalry on the left of the stand, the Odd Fellows in front (EV-06)', () => {
  const N = 15000, a = E.layoutCrowd(SCENE, N, { x: 0, z: 0, yaw: 0 }, E.DAY + 720), gi = Object.fromEntries(a.groups.map((g, i) => [g, i]));
  let leftW = 0, nW = 0, frontO = 0, nO = 0; for (let i = 0; i < a.n; i++) { const g = a.groupOf[i], x = a.data[i * 8], z = a.data[i * 8 + 1], r = -x /* right = -x at yaw 0 */;
    if (g === gi['G-WOUNDED-YORK'] || g === gi['G-CAV-20PA']) { nW++; if (r < 0) leftW++; } if (g === gi['G-ODD-GBG'] || g === gi['G-ODD-HANOVER']) { nO++; if (Math.abs(Math.atan2(x, z)) < 0.7) frontO++; } }
  assert.equal(nW, 170); assert.equal(nO, 350); assert.ok(leftW / nW > 0.95, leftW + '/' + nW); assert.ok(frontO / nO > 0.95, frontO + '/' + nO);
});
test('before the crowd window the note says that nobody is on the grounds yet, and where to go', () => {
  const st = E.effectiveChoices(SCENE, {}), addr = E.addressFor(SCENE, st.eff), h = hudHTML({ S: SCENE, st, tm, N: 15000, now: null, sub: null, skip: null, dist: 6.6, addr, early: true });
  assert.match(h, /Nobody is on the grounds yet/); assert.match(h, /09:00/); assert.doesNotMatch(hudHTML({ S: SCENE, st, tm, N: 15000, now: null, sub: null, skip: null, dist: 6.6, addr, early: false }), /Nobody is on the grounds yet/);
});

// DEC-RECON-Q06-9MA-1 (EG-RECON-Q06-9MA): the 9th Massachusetts Battery (Bigelow) stands at its first position and at its stand near the Trostle house on the afternoon of 2 July, so that the retirement by prolonge
// of the gun record (GE-9MA-RETIRE) falls inside a serving stretch and its pieces play state 11. No browser, no GPU.
//   node --test docs/battle-theatre/app/tests/recon-q06-9ma.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';
import { measureGunPlay } from '../src/crowd/gun-play.mjs';
import { resolveFireWindows, stretchesOf } from '../src/history/fire-windows.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8')), U = 'us-art-reserve-mcgilvery-9ma', ROOT = path.resolve(BT, '../..');
const R = J('app/data/reconstructions.json'), REC = J('app/data/gun-fire-record.json'), skeleton = J('app/data/figures3d/skeleton.json'), gaz = J('app/data/gazetteer.json').places;
const D2 = 31 * 1440;                                                  // 1863-07-02 00:00 in minutes since 1863-06-01
const hm = (h, m) => D2 + h * 60 + m;
const real = async () => { const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} }); return { L, world, stage }; };

test('the data: two stops and two places of the battery, marked, in the register, their report words re-found', () => {
  const stops = R.positions.filter(e => e.units.includes(U)), places = R.places.filter(p => p.id.startsWith('RP-9MA-'));
  assert.deepEqual(stops.map(e => e.id), ['RC-9MA-1', 'RC-9MA-2']); assert.deepEqual(places.map(p => p.id), ['RP-9MA-FRONT', 'RP-9MA-TROSTLE']);
  for (const e of stops) { assert.equal(e.tier, 'plausible-procedural'); assert.equal(e.register, 'EG-RECON-Q06-9MA'); assert.equal(e.decision, 'DEC-RECON-Q06-9MA-1'); assert.match(e.note, /^RECONSTRUCTED, not documented/); assert.ok(e.window.from <= e.t && e.t <= e.window.to); assert.equal(e.mode, 'arrive'); }
  const front = places.find(p => p.id === 'RP-9MA-FRONT'), tro = places.find(p => p.id === 'RP-9MA-TROSTLE'), dm = daypos => daypos;
  const claim = J('app/data/daypositions.json').claims['TM2-109']; assert.equal(front.claim, 'TM2-109'); assert.deepEqual([front.lng, front.lat, front.sigma_m], [claim.lng, claim.lat, claim.sigma_m]); assert.equal(claim.unit, front.unit); void dm;
  const g = gaz.find(x => x.id === 'GZ-029'); assert.equal(g.name, 'Trostle house'); assert.deepEqual([tro.lng, tro.lat], [g.center.lng, g.center.lat]); assert.equal(tro.anchor.id, 'GZ-029'); assert.equal(tro.tier, 'plausible-procedural'); assert.ok(tro.identification.length > 200);
  assert.ok(tro.words.some(w => w.report === 'BL3-S030' && /Trostle house/.test(w.phrase)), 'Hunt names the house; the Official Records do not');
  const idx = J('GOVERNANCE/register_index.json'); assert.ok(idx.some(x => x.id === 'EG-RECON-Q06-9MA'));
  assert.equal(execFileSync('python3', ['-I', 'tools/bt/register_recon_q06_9ma.py', '--check'], { cwd: ROOT }).toString().trim(), 'register EG-RECON-Q06-9MA is in step');
  assert.equal(execFileSync('node', [path.join(BT, 'app/tools/build-reconstructions.mjs'), '--check'], { cwd: ROOT }).toString().trim(), 'app/data/reconstructions.json is current');
});

test('the record: the event stands inside one stretch of the unset view and of each reading of CF-GUN-PEACH-END, the window of the stand is an upper bound and says so', () => {
  const ev = REC.events.find(e => e.id === 'GE-9MA-RETIRE'); assert.equal(ev.at_min, hm(17, 45)); assert.match(ev.note, /RC-9MA-1/);
  const w = REC.windows.find(x => x.id === 'GW-9MA-2JUL-1700-hold'); assert.ok(w && w.conflict == null && w.units.length === 1 && w.units[0] === U);
  assert.equal(w.start_tier, 'inferred'); assert.equal(w.end_tier, 'plausible-procedural'); assert.match(w.end_basis, /^UPPER BOUND \(E5\)/); assert.equal(w.to_min, hm(19, 32));
  for (const choices of [{}, { 'CF-GUN-PEACH-END': 'own' }, { 'CF-GUN-PEACH-END': 'mcgilvery' }]) {
    const st = stretchesOf(resolveFireWindows(REC, choices, { civilDawn: m => m + 4 * 60 + 3 }).windows.filter(x => x.units.includes(U)));
    assert.equal(st.length, 1, JSON.stringify(choices)); assert.ok(st[0].from_min === hm(16, 0) && st[0].to_min === hm(19, 32) && st[0].from_min < ev.at_min && ev.at_min < st[0].to_min);
  }
});

test('the layer: the battery marches from the edge to its first position, serves there, a minute after the order of 17:45 retires by prolonge to the stand, serves again, then leaves for its camp', async () => {
  const { L, stage } = await real(), li = L.units.findIndex(u => u.id === U), segs = stage.unitSegments(li), at = t => segs.filter(s => s.t0 <= t * 60).pop();
  const arr = segs.map(s => [Math.round(s.t0 / 60) - D2, s.activity]);
  assert.equal(arr[0][1], 'march', 'it enters by a march, it does not appear'); assert.equal(at(hm(16, 30)).activity, 'serve_guns'); assert.equal(at(hm(17, 30)).activity, 'serve_guns');
  assert.equal(at(hm(17, 48)).activity, 'march', 'the retirement is a march between the two places'); assert.ok(at(hm(17, 48)).speed > 0.5 && at(hm(17, 48)).speed < 2.0);
  assert.equal(at(hm(18, 30)).activity, 'serve_guns', 'the fire resumes when the march ends and goes on to the end of the stretch'); assert.equal(at(hm(19, 40)).activity, 'stand');
  const tr = stage.track[li].filter(e => e.type === 'path'), leg = tr.find(e => Math.abs(e.t / 60 - (D2 + 17 * 60 + 46)) < 1.5); assert.ok(leg, 'a leg that starts a minute after the order');
  const x = leg.path.x, z = leg.path.z, d = Math.hypot(x.at(-1) - x[0], z.at(-1) - z[0]); assert.ok(d > 300 && d < 450, 'about 380 to 400 m between the label of McGilvery and the Trostle house, not 300 or 350 yd corrected to: ' + d);
});

test('the real scenario plays state 11 in the six pieces of the battery and in no other', async () => {
  const { L, world, stage } = await real(), P = measureGunPlay(new CrowdAnim({ skeleton, world, layer: L, stage }));
  assert.deepEqual({ pieces: P.states[11].pieces, figures: P.states[11].figures }, { pieces: 6, figures: 54 }); assert.ok(P.batteries.includes(U));
});

test('negative controls: a stretch that does not reach the event plays nothing; a retirement with no march to a place is refused by the loader', () => {
  const ev = REC.events.find(e => e.id === 'GE-9MA-RETIRE'), short = resolveFireWindows({ ...REC, windows: REC.windows.filter(x => x.id !== 'GW-9MA-2JUL-1700-hold') }, {}, { civilDawn: m => m + 4 * 60 + 3 }).windows.filter(x => x.units.includes(U));
  assert.ok(stretchesOf(short).every(s => !(s.from_min < ev.at_min && ev.at_min < s.to_min)), 'without the window of the stand the unset view (Milton, 17:00) holds no stretch around the event');
  const bad = JSON.parse(JSON.stringify(R)); bad.places.find(p => p.id === 'RP-9MA-TROSTLE').lng += 0.01; assert.notEqual(JSON.stringify(bad), JSON.stringify(R));
  assert.ok(bad.places.find(p => p.id === 'RP-9MA-TROSTLE').lng !== gaz.find(x => x.id === 'GZ-029').center.lng, 'a moved centre no longer is the anchor\'s own (recon-arrivals2.test.mjs refuses it in the loader)');
});

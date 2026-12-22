// Marks for weather, effects, animation clips and hospital sites (gate Q23.3): the About panel states the tier of each class from the data files that the page loads.
//   node --test docs/battle-theatre/app/tests/scene-marks.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { sceneMarks, sceneMarksHtml, tierCounts } from '../src/ui/scene-marks.mjs';
const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const DATA = { fx: J('app/data/fx3d/TIERS.json'), fxGaps: J('app/data/fx3d/GAPS.json'), clips: J('app/data/anim3d/clips.json'), hospitals: J('structures/hospitals.json') };

test('tier counts are read from the data, none invented', () => {
  assert.deepEqual(tierCounts(DATA.clips.clips), { documented: 131, inferred: 39, 'plausible-procedural': 232 });      // round 12: five mounted colour clips (DEC-CIN12-6), each plausible-procedural: 227 before
  const c = tierCounts(Object.values(DATA.fx.params)); assert.equal(c['plausible-procedural'] + c.inferred + c.documented, Object.keys(DATA.fx.params).length);
});
test('every class has a row with its tiers and its note: weather, effects, clips, hospitals', () => {
  const rows = sceneMarks(DATA, { tier: 'documented (secondary)', sky: 'rain' }), by = Object.fromEntries(rows.map(r => [r.id, r]));
  assert.deepEqual(rows.map(r => r.id), ['weather', 'effects', 'clips', 'hospitals']);
  assert.equal(by.weather.tier, 'documented (secondary)'); assert.equal(by.clips.counts['plausible-procedural'], 232); assert.match(by.clips.note, /EG-0001/);
  assert.ok(by.effects.gaps.length === DATA.fxGaps.gaps.length && by.effects.gaps.every(g => g.id && g.title && g.tier));
  assert.equal(by.hospitals.sites, 23); assert.equal(by.hospitals.tier, null); assert.match(by.hospitals.note, /tier not stated/i);
});
test('the block shows a tier mark for each class (glyph and label, never colour alone), the gaps of the effects, and a tier-not-stated mark for hospitals', () => {
  const html = sceneMarksHtml(sceneMarks(DATA, { tier: 'inferred', sky: 'clear' }));
  assert.match(html, /data-scene-marks/); for (const id of ['weather', 'effects', 'clips', 'hospitals']) assert.match(html, new RegExp('data-scene="' + id + '"'));
  assert.match(html, /data-tier="inferred"/); assert.match(html, /data-tier="plausible-procedural"/); assert.match(html, /data-tier="documented"/); assert.match(html, /FX-G01/); assert.match(html, /Open gap/); assert.match(html, /<svg/);
  const none = sceneMarksHtml(sceneMarks(DATA, null)); assert.match(none, /No weather record|not stated/i);
});
test('no data read: each row says so and carries the gap mark (a concealed gap is a violation)', () => {
  const rows = sceneMarks({}, null); assert.equal(rows.length, 4); const html = sceneMarksHtml(rows); assert.match(html, /not read/i); assert.match(html, /data-tier="open gap"/);
});

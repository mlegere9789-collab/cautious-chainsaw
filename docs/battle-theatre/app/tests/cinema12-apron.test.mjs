// Round 12 (DEC-CIN12-8, gap G4): the apron reads less like a plain: field parcels, hedgerow lines and woodlots, procedural and marked as such. The shader is GLSL (compiled natively by vegetation-glsl.py); here the text of the rule is pinned
// and the notice says what the pattern is and is not.
//   node --test docs/battle-theatre/app/tests/cinema12-apron.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { APRON_NOTICE } from '../src/ext/vegetation/apron.mjs';
const gl = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8'), fs_ = gl.slice(gl.indexOf('const APRON_FS'), gl.indexOf('const DECAL_VS'));
test('the apron\'s colour is cut into parcels of about 300 by 190 m on a turned frame with wandering borders, each with a use and a tone, with a darker thread on every border and woodlots of their own; the aerial\'s edge still holds for the first 60 m', () => {
  assert.match(fs_, /mat2\(0\.94, -0\.34, 0\.34, 0\.94\) \* wq \/ vec2\(300\.0, 190\.0\)/, 'parcels of 300 by 190 m on a frame turned 20 degrees'); assert.match(fs_, /vec2 wq = wp\.xz \+ 70\.0 \*/, 'wandering borders: a warp, no ruled grid'); assert.match(fs_, /bool merged = mg < 0\.4/, 'a third of the parcels are merged into blocks');
  assert.match(fs_, /vec3 pc = ph < [\d.]+ \? pasture : ph < [\d.]+ \? field : ph < [\d.]+ \? stubble : ph < [\d.]+ \? crop : ph < [\d.]+ \? plough : wood;/, 'six uses: pasture, hay (field), stubble, crop, ploughed ground, wood');
  assert.match(fs_, /hedge = 1\.0 - 0\.30 \* \(1\.0 - smoothstep\(0\.0, merged \? 0\.0175 : 0\.035, bd\)\)/, 'the border of a parcel is a darker thread');
  assert.match(fs_, /float wl = smoothstep\(0\.70, 0\.76, an\(wp\.xz \* 0\.0019 \+ 9\.0\)/, 'woodlots of their own');
  assert.match(fs_, /smoothstep\(0\.0, 60\.0, dOut\)/, 'the edge colour of the aerial holds for the first 60 m'); assert.equal((fs_.match(/texture\(uAerial/g) || []).length, 5, 'five taps average the edge texel (no streaks)'); assert.match(fs_, /smoothstep\(40\.0, 400\.0, dOutP\)/, 'the parcels come in between 40 and 400 m');
  assert.ok(!/texture\(uCov|uTree|decal/i.test(fs_), 'no tree, cover or decal is read by the apron');
});
test('the notice names the pattern and what it is not: procedural, no record, no tree, road or structure, no parcel, hedge or wood is a place of 1863', () => {
  assert.match(APRON_NOTICE, /field parcels \(pasture, hay, stubble, crop, ploughed ground\), hedgerow lines and woodlots/); assert.match(APRON_NOTICE, /Plausible-procedural: no record; no tree, road or structure is drawn on it/); assert.match(APRON_NOTICE, /no parcel, hedge or wood is a place of 1863/);
});

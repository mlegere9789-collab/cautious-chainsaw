// Round 8 (DEC-CIN8-7, render-quality gap G5): on 3 to 5 July the weather layer put the FULL mist of the foggy dawn on every rainy minute (the air is damp, 'rain' matched the exemption of the humid share) and the rain's own extinction on top:
// visibility 850 to 1,020 m, and at 150 m the picture was half white (round 6, before/4jul-seminary-1400.jpg). The record gives rain, not a fog bank. The mist that comes from rain is now a share of the full mist that rises with the
// rain's intensity (render parameters, plausible-procedural, W3D-G02 still the gap: no visibility figure is recorded), so visibility in rain is 1.1 to 2.3 km; the foggy dawn of 2 July keeps its full mist (1.2 km), clear days add nothing.
//   node --test docs/battle-theatre/app/tests/cinema8-weather.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { Environment } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
import { WeatherTimeline } from '../src/weather3d/timeline.mjs'; import { flat } from '../src/weather3d/params.mjs';
const APP = path.resolve(BT, 'app'), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8')), D = f => JSON.parse(fs.readFileSync(path.join(APP, 'data/fx3d', f), 'utf8'));
const environment = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json')), w = new WeatherTimeline(environment, { fxParams: D('params.json') }), at = (m, d, h, mi = 0) => minOf(m, d, h, mi) * 60, f = t => w.at(t, {});
test('rain no longer carries the full mist of the foggy dawn: visibility in rain is between 1.1 and 3 km, lower in heavier rain, and the heavy storm of 3 July evening is lower than the drizzle of 5 July morning', () => {
  const rain = f(at(7, 4, 14)), storm = f(at(7, 3, 18)), drizzle = f(at(7, 5, 6)); assert.ok(rain.fog.visibilityM >= 1400 && rain.fog.visibilityM <= 3000, 'rain 4 July 14:00: ' + Math.round(rain.fog.visibilityM));
  assert.ok(storm.fog.visibilityM >= 1000 && storm.fog.visibilityM < rain.fog.visibilityM, 'the storm: ' + Math.round(storm.fog.visibilityM)); assert.ok(drizzle.fog.visibilityM > rain.fog.visibilityM, 'drizzle: ' + Math.round(drizzle.fog.visibilityM));
  assert.ok(rain.fog.extra > 0 && drizzle.fog.extra > 0, 'rain still thickens the air');
});
test('the foggy dawn keeps its full mist (visibility under 1.5 km), clear days add nothing, and the mist share of rain is a registered look parameter with a tier and a basis', () => {
  const dawn = f(at(7, 2, 4, 30)); assert.ok(dawn.fog.mist > 0.8 && dawn.fog.visibilityM < 1500, 'dawn ' + Math.round(dawn.fog.visibilityM)); assert.equal(f(at(7, 1, 13)).fog.extra, 0);
  const P = flat(); for (const k of ['fog.rain_mist_base', 'fog.rain_mist_per_intensity']) { assert.ok(P[k], k); assert.equal(P[k].tier, 'plausible-procedural'); assert.ok(P[k].basis.length >= 60 && /W3D-G02|visibility/.test(P[k].basis), k); }
});

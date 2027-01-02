// Sun, moon, light level and weather state at any minute.
//  - sun and moon: the project's per-minute table (environment/ephemeris_1863.json: 26 Jun-6 Jul and 18-19 Nov 1863, LMT) where it exists; for 7-14 Jul the
//    low-precision formula of astro.mjs (flagged 'formula' in every sample).
//  - light: night is dimmed but never black. `nightFloor` is the luminance floor: the exposure never falls below it (gate Q10).
//  - weather: read from environment/weather_timeline.json (secondary-source Jacobs readings and the PDF's schedule). Where that file has no record the
//    state says so; nothing is invented. Source conflicts in the weather file are scenario choices.
import { isoToMin, minOf, parts } from './clock.mjs';
import { sunMoon } from './astro.mjs';
const R = Math.PI / 180;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const lerpAz = (a, b, t) => { const d = ((b - a + 540) % 360) - 180; return (a + d * t + 360) % 360; };
export const band = alt => alt >= -0.833 ? 0 : alt >= -6 ? 1 : alt >= -12 ? 2 : alt >= -18 ? 3 : 4;
export const BAND_NAMES = ['Day', 'Civil twilight', 'Nautical twilight', 'Astronomical twilight', 'Night'];
const isoKey = day => { const p = parts(day * 1440); return `1863-${String(p.month).padStart(2, '0')}-${String(p.dom).padStart(2, '0')}`; };

// ---- night illuminance. A model of the light that reaches level ground, in lux, from three sources. These are physical formulas applied to the project's own sun and moon positions (the dates are real: the moon's
// illuminated share and altitude come from the ephemeris table, or from astro.mjs for 7-14 Jul); the constants are textbook values written from memory (Krisciunas and Schaefer 1991 for the moon's magnitude against
// phase angle, 0.21 mag per air mass for V-band extinction, a Rozenberg-style air mass, the usual twilight and starlight illuminances) and are NOT re-checked against the papers in this repository. They set the look
// of the night only (render parameters, plausible-procedural), never a historical fact.
export const LUX_STAR = 0.001;                                     // clear starlight and airglow on the ground, order of magnitude
export function moonLux(illumPct, altDeg) {
  if (!(altDeg > 0)) return 0;
  const f = Math.min(1, Math.max(0, illumPct / 100)), a = Math.acos(2 * f - 1) / R;                        // phase angle in degrees: 0 = full
  const mag = -12.73 + 0.026 * a + 4e-9 * a ** 4, lux0 = 10 ** (-0.4 * (mag + 14.18));                        // 0.26 lux at full moon, outside the air
  const sn = Math.sin(altDeg * R), X = 1 / (sn + 0.025 * Math.exp(-11 * sn)), ext = 10 ** (-0.4 * 0.21 * X);   // air mass and extinction
  return lux0 * ext * sn;                                                                                     // on a horizontal surface
}
export function twilightLux(sunAltDeg) {                           // sky light after sunset: log-linear between the usual values (0 deg 400 lux, -6 3.4, -12 0.008, -18 0.0005), 0 above the horizon handled by the day branch
  const pts = [[0, 2.6], [-6, 0.53], [-12, -2.1], [-18, -3.3]]; if (sunAltDeg >= 0) return 400; if (sunAltDeg <= -20) return 0;
  for (let i = 0; i < 3; i++) if (sunAltDeg >= pts[i + 1][0]) { const t = (sunAltDeg - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); return 10 ** (pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t); }
  return 10 ** pts[3][1] * (1 - smooth(18, 20, -sunAltDeg));          // below -18 the sky glow (5e-4 lux there) was cut to 0 in one step: the night's whole light fell by a third in one minute (about 21:30 on the clear evenings). It now fades out between -18 and -20 degrees, so nothing downstream steps there.
}
export function nightLux(s, cloud = 0.3) {
  const sky = 1 - 0.55 * Math.min(1, Math.max(0, cloud));         // cloud takes up to about half of the moon's and the twilight's light (an overcast night is dimmer, not black)
  return LUX_STAR + (twilightLux(s.sunAlt) + (s.moonUp ? moonLux(s.moonIllum, s.moonAlt) : 0)) * sky;
}
export const nightLum = lux => 0.05 + 0.30 * Math.min(1, Math.max(0, (Math.log10(lux) + 3.2) / 3.6));       // -3.2 (starlight) to +0.4 (end of civil twilight): 0.05 to 0.35

// ---- low-light exposure adaptation (tier: plausible-procedural; a presentation choice, never a historical fact).
// The exposure formula above sets the night's brightness from the sky's illuminance, and the darkest minutes (a low moon, a thin crescent, starlight alone) fall under the gate Q10 luminance floor (frame mean 24 of 255) even though
// nothing in them is black. The eye, and a camera on automatic exposure, take more light out of a dark scene the darker it is. This models that as a gain on the exposure, a power law of the illuminance below a knee
// (GAIN = (KNEE / lux) ^ K, i.e. about a third of a stop of exposure gained per stop of light lost, of the order of the exponent usually quoted for brightness in the dark-adapted eye, about 1/3, which is written from memory and not re-checked here; the value is a look choice, and it is nowhere near full compensation: the night still reads as night), joined to 1 at the knee with a short quadratic (so the lift starts without
// a kink), capped by GAIN_MAX, and with the lifted exposure held under CEILING (under the dimmest day exposure, 0.789 at the floor default and full overcast). Above the knee (bright night, twilight, day) the gain is exactly 1.
// It is a pure function of the minute's CLOUD-FREE illuminance (sun, moon, starlight: continuous in time through the ephemeris interpolation; the weather record's cloud readings change in steps and adapting to them would turn each reading into a visible jump), so it adds no step and no pumping and it works the same when the timeline is scrubbed. It scales the one exposure
// number every layer already uses (terrain, figures, effects, sky), so hue, tint, contrast ratios and the day/night strip are untouched.
// Basis (for the Settings panel and the register): PDF p. 114 B.10.5 criterion 3, readability floor: "an artistic exposure choice, applied on top of a physically motivated light setup, and is stated openly"; the owner's
// requirement 11 (night looks like night, but every soldier, fire, gun and bit of activity stays visible); gate Q10 (minimum luminance and contrast). Values are tuned to those, not measured in 1863 or taken from a camera standard.
export const NIGHT_ADAPT = Object.freeze({
  tier: 'plausible-procedural', label: 'Low-light adaptation: raises the exposure on the darkest nights (a low moon, starlight alone) and lifts the shadows a little toward the night sky\'s colour, so units and ground stay readable',
  basis: 'Presentation choice, not a historical fact. PDF p. 114 B.10.5 criterion 3 (readability floor): "an artistic exposure choice, applied on top of a physically motivated light setup, and is stated openly"; owner requirement 11 and gate Q10 (night is night but every soldier, gun and activity stays readable). Constants tuned to the readability requirement, not measured. The shadow lift is part of it: at most 12 of 255 levels in the sky ambient colour, in proportion to the gain in play.',
  note: 'Presentation choice, not a historical fact: an artistic exposure choice, applied on top of a physically motivated light setup and stated openly, so that every soldier, gun and fire stays readable at night. The amounts are tuned for readability, not measured.',
  knee: 0.03, exponent: 0.33, soft: 0.7, gainMax: 2.2, bend: 0.62, ceiling: 0.78, fixedKey: 2.8, keyFrom: -0.833, keyTo: 12, dawnFloor: 0.58, dawnEdge: 0.01,
});
// the lifted exposure bends smoothly (tanh) onto the ceiling instead of clipping on it, so the floor dial keeps raising the picture all the way up: strictly increasing, C1, equal to its input below `bend`, never above `ceiling`.
const softCeiling = x => { const { bend, ceiling } = NIGHT_ADAPT; return x <= bend ? x : bend + (ceiling - bend) * Math.tanh((x - bend) / (ceiling - bend)); };
// The renderer's key light at night (light() below) is a blend of two lights, by the MOON'S ALTITUDE and not by the moon-up flag: a fixed high key (55 degrees up, from 200 degrees) while no moon is up, the moon's own direction
// (its altitude held at 22 degrees or more) once it is well up, and a smooth blend between, from the horizon (-0.833 degrees, where the table's flag turns) to `keyTo` (12 degrees, about 50 minutes after a moonrise): a smoothstep, zero slope at both ends,
// so nothing in the key steps or turns suddenly at a moonrise or a moonset (the earlier rule switched the whole key at the flag: a swing of 73 to 94 degrees in a minute and a fall of the frame mean from 28.5 to 21.9 at 3 Jul 21:16).
// keyShift (e-folds, 0 by default) moves the knee: with no moon up the renderer lights the scene from the fixed high key, which already makes the ground read brighter than under a low moon (open-camera frame means
// 28.5 moonless against 19.5 to 23 under a low moon at the same illuminance, 2026-12-20 probes), so a night with no moon is lifted by far less; the shift is `fixedKey` times the fixed key's share (1 - the weight above), so the lift and the key light change together, continuously.
export const moonKeyWeight = alt => smooth(NIGHT_ADAPT.keyFrom, NIGHT_ADAPT.keyTo, alt);
// The dawn floor. At each dawn the lift ends where the cloud-free illuminance crosses the knee, and there the exposure is at its trough (the base exposure, about 0.46) while the sky has only begun to brighten: the open-camera mean fell to 22.81 at
// 10 Jul 03:35 (16 minutes under the gate's 24, 03:31 to 03:46; 24.56 at 9 Jul 03:33). In the morning twilight only (sun between -17 and -5 degrees, in the east) the exposure is held at no less than `dawnFloor` (0.54 to round 10; 0.58 since round 11, DEC-CIN11-4: the colour guard took the sea of bright flags out of the frame and the trough fell to 28.4, under the margin of 5 over the gate's 24; under the 0.78 ceiling and far under the day), by a smooth positive part
// (so no kink where the exposure crosses it) weighted by the twilight window (a smoothstep in and out): the lift's end no longer dips, the exposure runs level through the trough and then follows the brightening sky. The evening and the deep night are the earlier frames to the digit.
const dawnWeight = s => s.sunAz < 180 ? smooth(-17, -14, s.sunAlt) * (1 - smooth(-8, -5, s.sunAlt)) : 0;
const dawnAdd = (ex, s) => { const w = dawnWeight(s); if (w === 0) return 0; const d = NIGHT_ADAPT.dawnFloor - ex, e = NIGHT_ADAPT.dawnEdge; return w * (d + Math.sqrt(d * d + e * e)) / 2; };

export function nightAdaptGain(lux, keyShift = 0) {
  const { knee, exponent, soft, gainMax } = NIGHT_ADAPT, x = Math.log(knee / Math.max(lux, 1e-9)) - keyShift;
  if (!(x > 0)) return 1; const sx = x < soft ? x * x / (2 * soft) : x - soft / 2;
  return Math.min(gainMax, Math.exp(exponent * sx));
}

// the direction between unit vectors a and b at weight w, along the arc between them (equal turning for equal steps of w). Used for the night key (the fixed high key and the moon). Exactly a at w <= 0 and exactly b at w >= 1, so the minutes outside the moon's ramp
// are the earlier ones to the digit; both lights are always above the horizon (alt 22 and 55 degrees), so the arc is never a half turn. (The twilight blend of sun key and night key stays the earlier straight blend on purpose: a straight blend turns the key up to 7.4 degrees
// a minute at a sunrise with the moon opposite, but it is continuous, and changing it would change the golden hour and dawn frames, which are held as they were.)
export function blendDir(a, b, w) {
  if (!(w > 0)) return [a[0], a[1], a[2]]; if (!(w < 1)) return [b[0], b[1], b[2]];
  const d = Math.min(1, Math.max(-1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])), th = Math.acos(d), sn = Math.sin(th);
  if (sn < 1e-9) return [a[0], a[1], a[2]]; const ka = Math.sin((1 - w) * th) / sn, kb = Math.sin(w * th) / sn;
  return [a[0] * ka + b[0] * kb, a[1] * ka + b[1] * kb, a[2] * ka + b[2] * kb];
}

export class Environment {
  constructor(eph, weather) {
    this.segs = eph.segments.map(s => ({
      from: isoToMin(s.first_lmt_date), n: s.n_rows, events: s.events_lmt_minutes_since_midnight,
      c: Object.fromEntries(Object.entries(s.columns).map(([k, v]) => [k, Float32Array.from(v)])),
    }));
    this.weather = weather; this._wx = buildWeather(weather);
  }
  tableCovers(min) { return this.segs.some(s => min >= s.from && min < s.from + s.n - 1); }
  // sun/moon at a (fractional) minute; `out` is reused so the frame loop makes no garbage
  sample(min, out = {}) {
    for (const s of this.segs) {
      const k = min - s.from;
      if (k >= 0 && k < s.n - 1) {
        const i = Math.floor(k), f = k - i, c = s.c;
        out.sunAlt = lerp(c.sun_alt_deg[i], c.sun_alt_deg[i + 1], f); out.sunAz = lerpAz(c.sun_az_deg[i], c.sun_az_deg[i + 1], f);
        out.moonAlt = lerp(c.moon_alt_deg[i], c.moon_alt_deg[i + 1], f); out.moonAz = lerpAz(c.moon_az_deg[i], c.moon_az_deg[i + 1], f);
        out.moonIllum = lerp(c.moon_illum_pct[i], c.moon_illum_pct[i + 1], f); out.moonUp = c.moon_up[i] > 0.5; out.src = 'table';
        out.band = band(out.sunAlt); return out;
      }
    }
    const r = sunMoon(min); Object.assign(out, r); out.moonUp = r.moonAlt > -0.833; out.src = 'formula'; out.band = band(r.sunAlt); return out;
  }
  // light parameters for the renderer. lum (0..1) is the scene luminance before the floor; exposure = floor + (1 - floor) * lum.
  light(s, opts = {}, wx = null, out = {}) {
    const floor = opts.nightFloor ?? 0.38, cloud = wx && wx.cloud != null ? wx.cloud : 0.3;
    const dayW = smooth(-4, 10, s.sunAlt), moonLum = s.moonUp ? (s.moonIllum / 100) * smooth(0, 25, s.moonAlt) : 0;
    // night: the relative scene luminance from the horizontal illuminance of the real sky of that minute (moon phase and altitude from the ephemeris table or the formula, twilight, starlight, cloud),
    // mapped by its logarithm (the eye's response) onto 0.05 to 0.35 (the earlier moon term spanned 0.06 to 0.22; the mapping is a look choice, not a measurement). Day is untouched.
    out.nightLux = nightLux(s, cloud); out.lum = dayW * (1 - 0.32 * cloud) + (1 - dayW) * nightLum(out.nightLux); out.dayW = dayW;
    out.exposure = Math.min(1.05, floor + (1 - floor) * out.lum);
    // low-light adaptation (NIGHT_ADAPT above): a gain on the exposure that is 1 in daylight and bright night; never below the exposure the floor dial gave. opts.nightAdapt (or env.nightAdapt, the Settings switch) = false gives the earlier formula.
    const kw = moonKeyWeight(s.moonAlt); out.keyMoon = kw; out.exposureBase = out.exposure; out.adapt = 1;
    if ((opts.nightAdapt ?? this.nightAdapt) !== false) { const keyShift = NIGHT_ADAPT.fixedKey * (1 - kw); out.adapt = 1 + (nightAdaptGain(nightLux(s, 0), keyShift) - 1) * (1 - dayW); out.exposure = Math.max(out.exposure, softCeiling(out.exposure * out.adapt)); if (opts.dawnLift !== false) out.exposure += dawnAdd(out.exposure, s); }
    const sunAlt = Math.max(s.sunAlt, 9) * R, sunAz = s.sunAz * R, mAlt = Math.max(s.moonAlt, 22) * R, mAz = s.moonAz * R, fAlt = 55 * R, fAz = 200 * R;
    // world axes: x east, z south, y up. direction TO the light. The night key: the fixed high key and the moon, blended along the arc by the moon's altitude (moonKeyWeight; exactly the fixed key with no moon, exactly the moon from 12 degrees up); the sun key joins it by dayW as before.
    const sd = [Math.sin(sunAz) * Math.cos(sunAlt), Math.sin(sunAlt), -Math.cos(sunAz) * Math.cos(sunAlt)];
    const md = [Math.sin(mAz) * Math.cos(mAlt), Math.sin(mAlt), -Math.cos(mAz) * Math.cos(mAlt)], fd = [Math.sin(fAz) * Math.cos(fAlt), Math.sin(fAlt), -Math.cos(fAz) * Math.cos(fAlt)];
    const nd = blendDir(fd, md, kw), v = [0, 1, 2].map(i => sd[i] * dayW + nd[i] * (1 - dayW)), l = Math.hypot(v[0], v[1], v[2]) || 1;      // the sun/night blend of the twilight is the earlier straight blend, untouched: dusk, dawn and day frames are the earlier ones to the digit wherever the moon key is not in its ramp
    out.sunDir = [v[0] / l, v[1] / l, v[2] / l];
    const warm = smooth(-6, 0, s.sunAlt) * (1 - smooth(0, 12, s.sunAlt)), night = 1 - smooth(-10, 2, s.sunAlt);
    // shadow: how much of the low-light adaptation is in play, 0 (none: day, twilight, bright night, adaptation off) to 1 (the full gain). The grade (grade.mjs) lifts the shadows a little toward the night sky's ambient colour in proportion to it
    // (plausible-procedural, the same basis as the gain: a gain scales the whole picture and leaves the shadow sides near navy; this raises them, hue kept, and nothing else).
    out.tint = { night: night * (0.8 - 0.2 * moonLum), warm: warm * 0.16, grey: cloud * dayW * 0.14, shadow: Math.min(1, Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1))) };   // grade laid over the canvas
    return out;
  }
  weatherAt(min, choices = {}) { return this._wx(min, choices); }
  // day/night strip for the scrubber: scene luminance per column
  strip(from, to, cols) {
    const out = new Float32Array(cols), s = {}, o = {};
    for (let i = 0; i < cols; i++) { this.sample(from + (to - from) * (i + 0.5) / cols, s); this.light(s, { nightFloor: 0 }, null, o); out[i] = o.lum; }
    return out;
  }
  sunEvents(min) {
    const day = Math.floor(min / 1440), key = isoKey(day);
    for (const s of this.segs) { const e = s.events && s.events[key]; if (e) { const at = k => e[k] ? day * 1440 + e[k][0] : null; return { sunrise: at('sunrise'), sunset: at('sunset'), civil_dawn: at('civil_dawn'), civil_dusk: at('civil_dusk'), moonrise: at('moonrise') }; } }
    return null;
  }
}

function buildWeather(w) {
  const temps = [];
  for (const r of w.jacobs_readings || []) if (r.readings_F) for (const [hm, f] of Object.entries(r.readings_F)) { const [h, m] = hm.split(':').map(Number); temps.push([isoToMin(r.date) + h * 60 + m, f]); }
  temps.sort((a, b) => a[0] - b[0]);
  const clouds = (w.cloud_readings || []).map(c => ({ t: isoToMin(c.lmt), f: c.fraction_covered, d: c.description, tier: c.tier }));
  const byDay = (k, day) => { const e = w.elements_by_day[k]; return e && e.by_day[isoKey(day)] ? { text: e.by_day[isoKey(day)], tier: e.tier_as_printed } : null; };
  const wet = w.wetness_schedule.segments.map(s => ({ a: isoToMin(s.from_lmt.slice(0, 16)), b: isoToMin(s.to_lmt.slice(0, 16)), v: typeof s.wetness_pdf === 'number' ? s.wetness_pdf : (/0\.3/.test(String(s.wetness_pdf)) ? 0.3 : null), text: s.wetness_pdf, tier: s.tier }));
  const D = { j1: minOf(7, 1) / 1440, j2: minOf(7, 2) / 1440, j3: minOf(7, 3) / 1440, j4: minOf(7, 4) / 1440, j5: minOf(7, 5) / 1440 };
  // 4-5 July rain: three carried schedules (CF-JUL4-RAIN-TIMING). Intensity values are render parameters (inferred), not measurements.
  const h4 = x => minOf(7, 4) + x * 60;
  const RAIN = {
    recommended: [[h4(0), h4(12), 0.3, 'showery'], [h4(12), h4(24), 0.6, 'heaviest from afternoon to night']],
    opt0: [[h4(6), h4(12), 0.35, 'showers 6 am to noon'], [h4(13), h4(14), 0.7, 'heavier 1 to 2 pm'], [h4(21), h4(24), 0.95, 'very heavy from 9 pm']],
    opt1: [[h4(6), h4(6.5), 0.35, 'showers at 6 am'], [h4(14.25), h4(16), 0.55, 'showers 2:15 to 4 pm'], [h4(28), h4(28.5), 0.35, 'showers at 4 am on 5 Jul']],
  };
  const jul5Morning = [minOf(7, 5), minOf(7, 5, 12), 0.25, 'morning rain on 5 Jul (hours not recorded; shown to noon, inferred)'];
  return function weatherState(min, ch) {
    const day = Math.floor(min / 1440), st = { min, record: true, flags: [], conflicts: [] };
    if (day < minOf(6, 26) / 1440 || day > D.j5) {
      Object.assign(st, { record: false, sky: 'No weather record is loaded for this date', cloud: null, precip: { kind: 'none', intensity: 0, text: 'not recorded' }, wetness: { v: null, text: 'not specified' }, tempF: null, wind: { text: 'not recorded', mph: null }, fog: 'not recorded', tier: 'open gap' });
      return st;
    }
    let pre = { kind: 'none', intensity: 0, text: 'none reported', tier: 'documented (secondary)' };
    if (min >= minOf(6, 25, 8) && min < minOf(6, 27, 7)) pre = { kind: 'rain', intensity: 0.3, text: 'intermittent rain (ends 07:00 on 27 Jun)', tier: 'documented (secondary)' };
    const stormC = minOf(7, 3, 18);
    if (Math.abs(min - stormC) < 30) pre = { kind: 'storm', intensity: 0.95 * (1 - Math.abs(min - stormC) / 30), text: 'thunderstorm about 18:00 (duration not recorded; 30 min either side drawn, inferred)', tier: 'documented (secondary)' };
    if (day === D.j4 || day === D.j5) {
      const sched = RAIN[ch['CF-JUL4-RAIN-TIMING']] || RAIN.recommended; let best = null;
      for (const [a, b, k, lab] of [...sched, jul5Morning]) if (min >= a && min < b && (!best || k > best.intensity)) best = { kind: 'rain', intensity: k, text: lab, tier: 'documented (secondary), timing a range' };
      if (best) pre = best; else if (day === D.j4) pre = { kind: 'none', intensity: 0, text: 'between showers', tier: 'documented (secondary), timing a range' };
      st.conflicts.push('CF-JUL4-RAIN-TIMING');
    }
    if (day === D.j2) {
      const v = ch['CF-JUL2-SKY'] || 'recommended'; st.conflicts.push('CF-JUL2-SKY', 'CF-JUL2-CLOUD-2PM');
      st.flags.push(v === 'opt0' ? 'foggy dawn and mizzling afternoon (Strategypage)' : v === 'opt1' ? 'clearing in the afternoon (Boston Globe; Emerging Civil War)' : 'foggy or overcast morning, brief drizzle possible midday, clearing late afternoon (PDF recommended; drizzle not drawn)');
    }
    st.precip = pre;
    // cloud cover (fraction covered): Jacobs readings at 08:00, 14:00, 21:00 interpolated; the 2 pm reading on 2 Jul is carried as ambiguous
    const pick = c => Array.isArray(c.f) ? (ch['CF-JUL2-CLOUD-2PM'] === 'opt0' ? c.f[0] : ch['CF-JUL2-CLOUD-2PM'] === 'opt1' ? c.f[1] : (c.f[0] + c.f[1]) / 2) : c.f;
    let cloud = null; const nums = clouds.filter(c => Math.floor(c.t / 1440) === day && c.f != null).map(c => ({ t: c.t, f: pick(c) }));
    if (day === D.j1 || day === D.j4) cloud = 1;
    else if (nums.length) { cloud = nums[0].f; for (let i = 0; i < nums.length; i++) if (min >= nums[i].t) cloud = i + 1 < nums.length && min < nums[i + 1].t ? lerp(nums[i].f, nums[i + 1].f, (min - nums[i].t) / (nums[i + 1].t - nums[i].t)) : nums[i].f; }
    st.cloud = cloud; st.sky = byDay('clouds', day)?.text || 'No sky description in the weather record for this date';
    if (day === D.j2 && min >= minOf(7, 2, 12) && min < minOf(7, 2, 16)) st.flags.push('the 2 pm cloud reading (3/10) is ambiguous: clear or covered; the light uses ' + (ch['CF-JUL2-CLOUD-2PM'] ? 'the chosen value' : 'the midpoint of the carried range'));
    st.tempF = null;
    for (let i = 0; i + 1 < temps.length; i++) if (min >= temps[i][0] && min <= temps[i + 1][0] && temps[i + 1][0] - temps[i][0] <= 14 * 60 + 1) { st.tempF = lerp(temps[i][1], temps[i + 1][1], (min - temps[i][0]) / (temps[i + 1][0] - temps[i][0])); break; }
    const ws = wet.find(s => min >= s.a && min < s.b); st.wetness = ws ? { v: ws.v, text: ws.v == null ? String(ws.text) : ws.v.toFixed(1), tier: ws.tier } : { v: null, text: 'not specified in the weather record' };
    const wcv = ch['CF-WIND-SPEED'] || 'recommended';
    st.wind = { text: byDay('wind', day)?.text || 'not recorded', mph: wcv === 'opt0' ? [12, 12] : wcv === 'opt1' ? [2, 2] : [2, 6], note: wcv === 'recommended' ? '2 to 6 mph (PDF recommended, pending owner; the sources say 2 and 12)' : wcv === 'opt0' ? '12 mph (Emerging Civil War)' : '2 mph (TeachersFirst)' };
    st.conflicts.push('CF-WIND-SPEED');
    st.fog = byDay('fog', day)?.text || 'not recorded'; st.heat = byDay('temperature_feel', day)?.text || null; st.tier = 'documented (secondary)';
    return st;
  };
}

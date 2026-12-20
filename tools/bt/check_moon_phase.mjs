// Independent check of the moon's phase on 1-3 July 1863 (and the altitude the night model uses), three ways that share no table:
//   A  the project's per-minute table (docs/battle-theatre/environment/ephemeris_1863.json, astropy builtin ephemeris), as the renderer reads it (src/environment.mjs)
//   B  src/astro.mjs: Meeus, Astronomical Algorithms 2nd ed. ch.47 (abbreviated) + ch.25 for the sun, evaluated at the same minute
//   C  a phase interpolation that uses ONLY the principal-phase times held in data-src/environment/astro_by_day.json (NASA/GSFC Espenak "Phases of the Moon 1801-1900", minutes in UT, as recorded there):
//      elongation from the sun is taken linear in time between first quarter (90 deg), full moon (180 deg) and last quarter (270 deg); illuminated fraction k = (1 - cos(elongation)) / 2.
//      Linear-in-time is only a rough model (the moon's elongation rate varies about +-10 percent over a month), so C bounds the table; it does not replace it.
//   node tools/bt/check_moon_phase.mjs [out.json]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), BT = path.join(ROOT, 'docs/battle-theatre');
const { Environment } = await import(pathToFileURL(path.join(BT, 'app/src/environment.mjs')).href), { sunMoon } = await import(pathToFileURL(path.join(BT, 'app/src/astro.mjs')).href), { minOf } = await import(pathToFileURL(path.join(BT, 'app/src/clock.mjs')).href);
const env = new Environment(JSON.parse(fs.readFileSync(path.join(BT, 'environment/ephemeris_1863.json'))), JSON.parse(fs.readFileSync(path.join(BT, 'environment/weather_timeline.json'))));
const held = JSON.parse(fs.readFileSync(path.join(ROOT, 'data-src/environment/astro_by_day.json'))).principal_phases;
const ph = n => held.find(p => p.phase === n && p.cross_check && p.cross_check.nasa_ut.startsWith(n === 'Full Moon' ? '1863-07-01' : n === 'First Quarter' ? '1863-06-24' : '1863-07-07'));
const utMs = s => Date.parse(s.replace(' ', 'T') + ':00Z'), T_FQ = utMs(ph('First Quarter').cross_check.nasa_ut), T_FM = utMs(ph('Full Moon').cross_check.nasa_ut), T_LQ = utMs(ph('Last Quarter').cross_check.nasa_ut);
const LMT_H = 5 + 8.92 / 60;                                   // LMT = UT - 5 h 8.92 min at 77.2311 W (astro_by_day.json time_conventions); the table's own site is 77.23 W
const utOfLmt = (d, h, m) => Date.UTC(1863, 6, d, h, m) + LMT_H * 3600e3;
function illumC(ms) { let e; if (ms <= T_FM) e = 90 + 90 * (ms - T_FQ) / (T_FM - T_FQ); else e = 180 + 90 * (ms - T_FM) / (T_LQ - T_FM); return (1 - Math.cos(e * Math.PI / 180)) / 2 * 100; }
const rows = [];
for (const [d, h, m] of [[1, 21, 0], [1, 23, 30], [2, 21, 0], [2, 22, 0], [2, 23, 0], [2, 23, 30], [3, 21, 0], [3, 22, 0], [3, 23, 30], [4, 1, 0]]) {
  const t = minOf(7, d, h, m), A = env.sample(t, {}), B = sunMoon(t); rows.push({ lmt: `1863-07-${String(d).padStart(2, '0')} ${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`, table_src: A.src, A_table_illum_pct: +A.moonIllum.toFixed(2), B_astro_mjs_illum_pct: +B.moonIllum.toFixed(2), C_held_phases_illum_pct: +illumC(utOfLmt(d, h, m)).toFixed(2), A_moon_alt: +A.moonAlt.toFixed(2), B_moon_alt: +B.moonAlt.toFixed(2), A_moon_up: !!A.moonUp });
}
const maxAB = Math.max(...rows.map(r => Math.abs(r.A_table_illum_pct - r.B_astro_mjs_illum_pct))), maxAC = Math.max(...rows.map(r => Math.abs(r.A_table_illum_pct - r.C_held_phases_illum_pct))), maxAltAB = Math.max(...rows.filter(r => r.A_moon_up).map(r => Math.abs(r.A_moon_alt - r.B_moon_alt)));
const out = { generated_by: 'tools/bt/check_moon_phase.mjs', held_phase_times_ut: { first_quarter: ph('First Quarter').cross_check.nasa_ut, full_moon: ph('Full Moon').cross_check.nasa_ut, last_quarter: ph('Last Quarter').cross_check.nasa_ut }, rows, max_abs_diff_table_vs_astro_mjs_pct_points: +maxAB.toFixed(3), max_abs_diff_table_vs_held_phase_interpolation_pct_points: +maxAC.toFixed(3), max_abs_diff_moon_altitude_table_vs_astro_mjs_deg: +maxAltAB.toFixed(3) };
console.log(JSON.stringify(out, null, 1)); if (process.argv[2]) fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 1));

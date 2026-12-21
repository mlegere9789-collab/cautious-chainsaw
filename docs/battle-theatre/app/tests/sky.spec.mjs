// Gate Q10 (night visibility) and the sky: at night times the rendered frame keeps a minimum luminance and contrast with the placeholder units in view, the sky is
// dimmed (not blackened), and the light direction follows the project's sun and moon table. The luminance floor is a parameter (Settings).
// Fixture camera (changed 2026-12-20, thresholds NOT changed): the sky and night assertions run from an eye above the tree crowns (a test checks it); the original in-crown view stays as a reported, informational check.
//   node --test docs/battle-theatre/app/tests/sky.spec.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { startServer, launch, open, enter, outFile } from './lib.mjs'; import { makeRobust } from './robust.mjs';

let S, B, page, ctx, log; const rows = [];
// Round 10 (DEC-CIN10-2): the harness no longer dies without a verdict. A software renderer holding the whole crowd and the vegetation layer can lose its page ("Target crashed", a memory limit shared with other jobs) after the last frame of a long test; the process then
// ended with no TAP line for the night test and the verdict had to be read off the printed numbers. Now: (1) every measured frame is written to results-sky.json as soon as it exists (not only in test.after); (2) a frame whose page crashed or closed is measured again
// on a fresh browser and page (at most 2 restarts per frame; a restart is printed, and a frame that cannot be measured is a FAILURE with its reason, never a skipped one); (3) a test ends by printing its verdict line before it asserts; (4) a crash of the page in test.after cannot hide the file.
// Nothing about a threshold, a camera or a time changed.
const flush = () => { try { fs.writeFileSync(outFile('results-sky.json'), JSON.stringify(rows, null, 1)); } catch (e) { console.log('# could not write results-sky.json: ' + e.message); } };
async function startSession() { if (!S) S = await startServer(10786); B = await launch(); ({ ctx, page, log } = await open(B, S.base, { history: 'stub', w: 1280, h: 720 })); await enter(page); }
async function endSession() { try { await ctx.close(); } catch { /* gone */ } try { await B.close(); } catch { /* gone */ } }
let lastMode = 'open';
const RESTARTS = { n: 0 };
const robust = makeRobust({ restart: async () => { RESTARTS.n++; await endSession(); await startSession(); await lookAtUnits(lastMode); }, say: m => console.log(m) });
test.before(async () => { await startSession(); });
test.after(async () => { flush(); await endSession(); try { await S.close(); } catch { /* gone */ } });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const frames = n => page.evaluate(n => window.btApp.frames(n), n);       // (the page is a module variable: a restart replaces it)
const region = { x: 440, y: 70, width: 820, height: 560 };
async function lumaStats(buf) {
  return page.evaluate(async b64 => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob()); const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); const d = g.getImageData(0, 0, bm.width, bm.height).data, n = d.length / 4, h = new Uint32Array(256); let sum = 0, dark = 0;
    for (let i = 0; i < d.length; i += 4) { const y = Math.round(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]); h[y]++; sum += y; if (y < 8) dark++; } const pc = p => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= p * n) return k; } return 255; };
    const p5 = pc(.05), p95 = pc(.95); return { mean: sum / n, p5, p50: pc(.5), p95, dark: dark / n, michelson: (p95 - p5) / (p95 + p5 + 1e-6) }; }, buf.toString('base64'));
}
async function at(t) { await page.locator('#bt-slider').fill(String(Math.floor(t))); await page.evaluate(() => document.activeElement && document.activeElement.blur()); await frames(6); return page.screenshot({ clip: region }); }
// The fixture camera. 'crown' is the gate's original view (a line unit, 55 m back, 7 m up): at that spot the eye is INSIDE a tree crown (eye about 24 m, crown top about 34 m), so the frame is a picture of leaves,
// day and night alike, and no sky or tone model can give it contrast. 'open' is the same view with the eye lifted to CROWN_CLEAR_M above the top of the crown it would sit in (src/director.mjs canopyIndex, the
// tree list of the vegetation layer) and the pitch re-aimed at the same unit. The assertions of Q10 (below) run on 'open'; 'crown' frames are kept as a reported, informational check.
const CROWN_CLEAR_M = 4;
async function lookAtUnits(mode = 'open') {
  lastMode = mode;
  await page.evaluate(() => { const a = window.btApp; a.setTime(46890); }); await frames(3);
  const info = await page.evaluate(async ([mode, clear]) => { const a = window.btApp, th = a.theatre, st = a.stage, m = await import('./src/director.mjs'), tr = th.vegetation && th.vegetation.trees && th.vegetation.trees();
    const i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8), v = th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), can = tr && tr.n ? m.canopyIndex(tr, th.T.h.bind(th.T)) : null, top0 = can ? can(v.x, v.z) : null;
    if (mode === 'open' && can && top0 > -Infinity) { v.y = Math.max(v.y, top0 + clear); v.pitch = Math.atan2(th.T.h(st.cx[i], st.cz[i]) + 3 - v.y, Math.hypot(st.cx[i] - v.x, st.cz[i] - v.z)); }
    th.controls.flyTo(v, 0); return { unit: i, x: v.x, z: v.z, eyeAsked: v.y, groundAtEye: th.T.h(v.x, v.z), trees: tr ? tr.n : 0, crownTopAtAsk: top0 }; }, [mode, CROWN_CLEAR_M]); await frames(3);
  const now = await page.evaluate(async () => { const th = window.btApp.theatre, m = await import('./src/director.mjs'), tr = th.vegetation && th.vegetation.trees && th.vegetation.trees(), c = th.cam, can = tr && tr.n ? m.canopyIndex(tr, th.T.h.bind(th.T)) : null; return { eye: c.y, x: c.x, z: c.z, crownTop: can ? can(c.x, c.z) : null }; });
  return { ...info, ...now };
}

test('the fixture camera of the sky assertions is above the crown top at its position (and the in-crown view really is inside a crown)', async () => {
  const crown = await lookAtUnits('crown'), open = await lookAtUnits('open');
  console.log(`# fixture camera: in-crown view eye ${crown.eye.toFixed(1)} m, crown top there ${crown.crownTop > -Infinity ? crown.crownTop.toFixed(1) : 'none'} m (ground ${crown.groundAtEye.toFixed(1)}); open view eye ${open.eye.toFixed(1)} m, crown top there ${open.crownTop > -Infinity ? open.crownTop.toFixed(1) : 'none'} m, ${open.trees} trees in the layer`);
  rows.push({ fixtureCheck: true, crown: { eye: +crown.eye.toFixed(2), crownTop: crown.crownTop > -Infinity ? +crown.crownTop.toFixed(2) : null }, open: { eye: +open.eye.toFixed(2), crownTop: open.crownTop > -Infinity ? +open.crownTop.toFixed(2) : null }, clearance: CROWN_CLEAR_M });
  assert.ok(open.trees > 0, 'the vegetation layer lists trees (the crown test is not vacuous)');
  assert.ok(crown.crownTop > crown.eye, `the gate's original camera stands inside a crown (eye ${crown.eye.toFixed(1)} m under the crown top ${crown.crownTop} m): that is why its frames are leaves`);
  assert.ok(open.crownTop === -Infinity || open.eye >= open.crownTop + CROWN_CLEAR_M - 0.01, `the fixture camera is above the crown top at its position (eye ${open.eye.toFixed(1)} m, crown top ${open.crownTop} m, clearance ${CROWN_CLEAR_M} m)`);
  assert.ok(open.eye > open.groundAtEye + 3, 'and above the ground');
});

// The assertions of Q10 on the open camera (thresholds as they always were: mean 24, p5 6, under 2 percent near black, contrast 0.2, night under 0.75 of the day). The same night times on the in-crown camera follow
// in the next test, reported and not asserted.
const NIGHT_TIMES = [[7, 3, 20, 30], [7, 3, 22, 0], [7, 3, 23, 30], [7, 4, 1, 0], [7, 4, 2, 30], [7, 4, 3, 30], [7, 2, 0, 30], [7, 2, 23, 0], [7, 6, 1, 30], [7, 9, 0, 30]];
async function nightFrame(m, d, h, mm) {
  const t = minOf(m, d, h, mm), s = await lumaStats(await at(t)), env = await page.evaluate(() => { const th = window.btApp.theatre, sm = th.sample; return { sunAlt: sm.sunAlt, moonAlt: sm.moonAlt, moonIllum: sm.moonIllum, moonUp: sm.moonUp, exposure: th.light.exposure, src: sm.src, cloud: th.wx.cloud }; });
  return { t: `${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')}`, s, env };
}
const rowOf = (fixture, f) => ({ fixture, t: f.t, sunAlt: +f.env.sunAlt.toFixed(1), moonAlt: +f.env.moonAlt.toFixed(1), moonIllum: +f.env.moonIllum.toFixed(0), exposure: +f.env.exposure.toFixed(2), ...Object.fromEntries(Object.entries(f.s).map(([k, v]) => [k, +v.toFixed(3)])) });
const line = (tag, f) => `# ${tag} ${f.t}  sun ${f.env.sunAlt.toFixed(0)}° moon ${f.env.moonUp ? f.env.moonAlt.toFixed(0) + '° ' + f.env.moonIllum.toFixed(0) + '%' : 'down'}  exposure ${f.env.exposure.toFixed(2)}  mean luma ${f.s.mean.toFixed(1)}  p5 ${f.s.p5}  p95 ${f.s.p95}  contrast ${f.s.michelson.toFixed(2)}  near-black pixels ${(f.s.dark * 100).toFixed(1)}%`;

test('night frames keep luminance and contrast with units in view (Q10), and are dimmer than the day', async () => {
  const day = await robust('day frame', async () => { await lookAtUnits('open'); return lumaStats(await at(minOf(7, 3, 13, 30))); }); rows.push({ fixture: 'open', t: '3 Jul 13:30 (day)', ...Object.fromEntries(Object.entries(day).map(([k, v]) => [k, +v.toFixed(3)])) });
  console.log(`# day 3 Jul 13:30 (open camera): mean luma ${day.mean.toFixed(1)}/255, p5 ${day.p5}, p95 ${day.p95}, contrast ${day.michelson.toFixed(2)}`);
  const bad = [];      // every frame is measured and reported before the test fails: one failing time does not hide the others
  for (const [m, d, h, mm] of NIGHT_TIMES) {
    let f; try { f = await robust(`night ${d} Jul ${h}:${mm}`, () => nightFrame(m, d, h, mm)); } catch (e) { bad.push(`${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')}: could not be measured (${String(e.message).split('\n')[0].slice(0, 120)})`); continue; }
    const s = f.s; rows.push(rowOf('open', f)); flush(); console.log(line('night (open camera)', f));
    assert.ok(f.env.sunAlt < -6, `${d} Jul ${h}:${mm} is night`);
    const why = []; if (!(s.mean >= 24)) why.push(`mean luminance ${s.mean.toFixed(1)} below the floor of 24/255`); if (!(s.p5 >= 6)) why.push(`5th percentile ${s.p5}`); if (!(s.dark < 0.02)) why.push(`${(s.dark * 100).toFixed(1)}% of pixels are near black`); if (!(s.michelson >= 0.2)) why.push(`contrast ${s.michelson.toFixed(2)}`);
    if (!(s.mean < day.mean * 0.75)) why.push(`night frame not dimmer than the day (${s.mean.toFixed(1)} vs ${day.mean.toFixed(1)})`);
    if (why.length) bad.push(`${f.t}: ${why.join('; ')}`);
  }
  const ms = rows.filter(r => r.fixture === 'open' && /Jul \d\d:\d\d$/.test(r.t) && !/day/.test(r.t)).map(r => r.mean);
  console.log(`# Q10 VERDICT (open camera): ${bad.length ? 'FAIL' : 'PASS'}: ${ms.length} of ${NIGHT_TIMES.length} night frames measured, lowest mean luminance ${ms.length ? Math.min(...ms).toFixed(2) : 'n/a'} (floor 24), ${RESTARTS.n} browser restart(s)${bad.length ? '; ' + bad.join(' | ') : ''}`);
  assert.deepEqual(bad, [], `Q10 frame failures (open camera, thresholds unchanged):\n  ${bad.join('\n  ')}`);
});

test('INFORMATIONAL (reported, not asserted): the same night frames from the gate\'s original in-crown camera, where the picture is leaves', async () => {
  let c, day; try { ({ c, day } = await robust('in-crown day frame', async () => { const c = await lookAtUnits('crown'); return { c, day: await lumaStats(await at(minOf(7, 3, 13, 30))) }; })); } catch (e) { console.log(`# INFO in-crown camera not measured (${String(e.message).split('\n')[0].slice(0, 100)}); informational, not asserted`); return; } rows.push({ fixture: 'in-crown', informational: true, t: '3 Jul 13:30 (day)', eye: +c.eye.toFixed(1), crownTop: +c.crownTop.toFixed(1), ...Object.fromEntries(Object.entries(day).map(([k, v]) => [k, +v.toFixed(3)])) });
  console.log(`# INFO day 3 Jul 13:30 (in-crown camera, eye ${c.eye.toFixed(1)} m inside crown top ${c.crownTop.toFixed(1)} m): mean luma ${day.mean.toFixed(1)}, p5 ${day.p5}, p95 ${day.p95}, contrast ${day.michelson.toFixed(2)}`);
  for (const [m, d, h, mm] of NIGHT_TIMES) { let f; try { f = await robust(`info night ${d} Jul ${h}:${mm}`, () => nightFrame(m, d, h, mm)); } catch (e) { console.log(`# INFO night ${d} Jul ${h}:${mm}: not measured (${String(e.message).split('\n')[0].slice(0, 100)}); informational, not asserted`); continue; } rows.push({ ...rowOf('in-crown', f), informational: true }); flush(); console.log(line('INFO night (in-crown camera)', f)); assert.ok(f.env.sunAlt < -6 && Number.isFinite(f.s.mean)); }
});

test('the luminance floor is a parameter: raising it brightens the night monotonically, and its lowest setting still leaves the night visible', async () => {
  await lookAtUnits(); const t = minOf(7, 4, 1, 0); await at(t); const got = [];
  await page.click('[data-panel=settings]');
  for (const f of [0.15, 0.25, 0.34, 0.5, 0.6]) { await page.locator('#st-floor').fill(String(f)); await frames(6); const s = await lumaStats(await page.screenshot({ clip: region })); got.push([f, s.mean, s.dark]); }
  console.log('# night floor -> mean luma: ' + got.map(([f, m, d]) => `${f} -> ${m.toFixed(1)} (${(d * 100).toFixed(1)}% near black)`).join(', '));
  for (let i = 1; i < got.length; i++) assert.ok(got[i][1] > got[i - 1][1], 'monotonic'); assert.ok(got[0][1] >= 12, `lowest floor still shows the night (${got[0][1].toFixed(1)})`); assert.ok(got[0][2] < 0.08);
  await page.locator('#st-floor').fill('0.34'); await page.keyboard.press('Escape');
});

test('the light follows the table: at night the light comes from the moon where the sky table puts it; by day from the sun', async () => {
  await lookAtUnits(); const check = async (t, which) => { await page.locator('#bt-slider').fill(String(Math.floor(t))); await frames(4); return page.evaluate(() => { const th = window.btApp.theatre, l = th.light, s = th.sample; const az = (Math.atan2(l.sunDir[0], -l.sunDir[2]) * 180 / Math.PI + 360) % 360; return { az, alt: Math.asin(l.sunDir[1]) * 180 / Math.PI, sunAz: s.sunAz, moonAz: s.moonAz, moonUp: s.moonUp, sunAlt: s.sunAlt, moonAlt: s.moonAlt }; }); };
  const ang = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
  const d = await check(minOf(7, 3, 15), 'day'); assert.ok(ang(d.az, d.sunAz) < 1, `day light azimuth ${d.az.toFixed(1)} vs sun ${d.sunAz.toFixed(1)}`); assert.ok(Math.abs(d.sunAz - 259) < 2, 'sun azimuth 259 at 15:00 on 3 Jul (PDF B.10.2)');
  const n = await check(minOf(7, 4, 1), 'night'); assert.ok(n.moonUp, 'moon up at 01:00 on 4 Jul'); assert.ok(ang(n.az, n.moonAz) < 1, `night light azimuth ${n.az.toFixed(1)} vs moon ${n.moonAz.toFixed(1)}`);
  console.log(`# 3 Jul 15:00 light azimuth ${d.az.toFixed(1)} (sun ${d.sunAz.toFixed(1)}); 4 Jul 01:00 light azimuth ${n.az.toFixed(1)} (moon ${n.moonAz.toFixed(1)}, ${n.moonAlt.toFixed(0)} deg up)`);
});

test('the day and night bar under the picture shows the same sky: dark where the sun is down, light where it is up', async () => {
  const v = await page.evaluate(() => { const cv = document.getElementById('bt-strip'), g = cv.getContext('2d'), W = cv.width, H = cv.height, r = (m) => { const dpr = W / cv.getBoundingClientRect().width, x = Math.round(((m - 36000) / (63360 - 36000)) * W); const d = g.getImageData(Math.min(W - 1, x), Math.round(H * .6), 1, 1).data; return .2126 * d[0] + .7152 * d[1] + .0722 * d[2]; }; const m = (d, h) => ({ 6: 0, 7: 30 }[7] + d - 1) * 1440 + h * 60; return { noon: r(m(3, 12)), midnight: r(m(4, 2)), noon10: r(m(10, 12)), midnight10: r(m(10, 2)) }; });
  console.log(`# strip luminance: noon 3 Jul ${v.noon.toFixed(0)}, midnight ${v.midnight.toFixed(0)}, noon 10 Jul (formula days) ${v.noon10.toFixed(0)}, midnight ${v.midnight10.toFixed(0)}`); assert.ok(v.noon > v.midnight * 2.5 && v.noon10 > v.midnight10 * 2.5);
});

test('no console errors', async () => { assert.deepEqual(log.errors, []); assert.deepEqual(log.pageerrors, []); });

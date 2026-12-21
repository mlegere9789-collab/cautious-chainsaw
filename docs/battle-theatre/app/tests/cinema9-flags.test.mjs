// Round 9 (DEC-CIN9-2, gap G9): the cloth of a flag in the crowd. The shaders are checked natively in tests/cinema9-flags-glsl.py (llvmpipe) and tests/crowd-lod-naga.py (WGSL); this file holds the JavaScript side:
// the wind is the foliage's wind, the cloth's bytes (v and the marker) are written for flags only, the two shader languages carry the same constants, the star count follows the date, and the host is given the wind every frame.
//   node --test docs/battle-theatre/app/tests/cinema9-flags.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { windOf as vegWind, swayShare, FROM_DEG as VEG_FROM } from '../src/ext/vegetation/wind.mjs';
import { windOf, flagShare, flagWindOf, FROM_DEG, STARS35_FROM } from '../src/flag-wind.mjs';
import { MeshStore } from '../src/crowd/meshes.mjs';
import { buildFlagCloth } from '../src/figures3d/flags.mjs';
import { buildStaff } from '../src/figures3d/gear.mjs';
import { FLAG_GLSL, FLAG_WGSL, FLAG_CONST, FLAG_MATS } from '../src/crowd/flag-shader.mjs';
import { FLAG_SIZE, STAR_ROWS, FLAG_KINDS } from '../src/figures3d/flags.mjs';
import { COLOUR, MAT } from '../src/figures3d/palette.mjs';
import { unionStarsOn } from '../src/figures3d/evidence.mjs';
import { isoToMin } from '../src/clock.mjs';
import { MID_VS, NEAR_VS, FIG_FS, HEAD } from '../src/crowd/shaders-gl.mjs';
import { wgsl } from '../src/crowd/shaders-wgsl.mjs';
const read = f => fs.readFileSync(new URL('../src/' + f, import.meta.url), 'utf8');
test('the wind of the cloth is the wind of the foliage: the weather timeline first, else the environment layer with the plan\'s direction; the share is the same; no figure, no wind', () => {
  assert.equal(FROM_DEG, VEG_FROM);
  const cases = [{ fxInfo: { wind: { speed: 5, toX: 3, toZ: 4 } } }, { wx: { wind: { mph: [8, 12] } } }, { fxInfo: { wind: { toX: 0, toZ: 0 } } }, {}, { wx: { wind: { mph: [0, 0] } } }, null];
  for (const th of cases) { const a = windOf(th), b = vegWind(th); assert.deepEqual(a === null ? null : [a.x, a.z, a.speed], b === null ? null : [b.x, b.z, b.speed], JSON.stringify(th)); }
  for (const sp of [0, 1, 2, 8, 50, NaN]) for (const rm of [false, true]) assert.equal(flagShare(sp, rm), swayShare(sp, rm));
  assert.equal(flagWindOf({}, 100, 1, false).speed, 0, 'no wind figure: the cloth hangs'); assert.ok(flagWindOf({ wx: { wind: { mph: [10, 10] } } }, 100, 1, false).speed > 4); assert.equal(flagWindOf({ wx: { wind: { mph: [10, 10] } } }, 100, 1, true).speed, 0, 'reduced motion: still');
  assert.ok(flagWindOf({}, 125, 1, false).t < 3600 && flagWindOf({}, 125, 1, false).t === 5 * 60, 'the clock inside the hour');
});
test('the star count follows the statute of the date: 34 to 3 July 1863, 35 from 4 July (West Virginia); the shader is given it every frame', () => {
  assert.equal(STARS35_FROM, isoToMin('1863-07-04')); assert.equal(unionStarsOn('1863-07-03'), 34); assert.equal(unionStarsOn('1863-07-04'), 35);
  assert.equal(flagWindOf({}, STARS35_FROM - 1, 1, false).stars, 34); assert.equal(flagWindOf({}, STARS35_FROM, 1, false).stars, 35); assert.equal(flagWindOf({}, 0, 1, false).anvStars, 13, 'the battle flag: 13 stars by default (DD-01), 12 by the PDF page 70 scenario');
});
test('the mesh store writes v and a marker byte for the cloth of a flag and nothing for any other part (the staff, the gear)', () => {
  const st = new MeshStore(1 << 12, 1 << 13), cloth = buildFlagCloth('us_national', 'intact', 0).finalize ? buildFlagCloth('us_national', 'intact', 0).finalize() : buildFlagCloth('us_national', 'intact', 0), staff = buildStaff(0), sm = staff.finalize ? staff.finalize() : staff;
  const a = st.add('cloth', cloth), b = st.add('staff', sm), O = i => i * 28;
  let nz = 0, maxv = 0, minv = 255; for (let i = 0; i < cloth.nv; i++) { const o = O(a.firstVertex + i); assert.equal(st.vb[o + 19], 255, 'marker'); const v = st.vb[o + 18]; maxv = Math.max(maxv, v); minv = Math.min(minv, v); if (st.vb[o + 17] > 0) nz++; assert.ok(Math.abs(st.vb[o + 18] / 255 - cloth.uv[i * 2 + 1]) <= 1 / 255 + 1e-6, 'v is the cloth\'s v'); }
  assert.equal(minv, 0); assert.equal(maxv, 255); assert.ok(nz > cloth.nv * 0.9, 'u (the flag byte) is set away from the staff');
  for (let i = 0; i < sm.nv; i++) { const o = O(b.firstVertex + i); assert.equal(st.vb[o + 19], 0, 'no marker on the staff'); assert.equal(st.vb[o + 18], 0); }
});
test('the two shader languages carry the same constants, and they are the product\'s: colours of the palette, sizes and star rows of flags.mjs', () => {
  for (const k of ['red', 'white', 'blue', 'green', 'anvRed', 'anvBlue', 'gap']) { const t = FLAG_CONST[k].join(', '); assert.ok(FLAG_GLSL.includes(t) && FLAG_WGSL.includes(t), k + ' in both'); }
  const lin = v => Math.pow(v / 255, 2.2).toFixed(5); assert.deepEqual(FLAG_CONST.red, COLOUR.flag_red.map(lin)); assert.deepEqual(FLAG_CONST.gap, COLOUR.gap_marker.map(lin)); assert.deepEqual(FLAG_CONST.anvBlue, COLOUR.anv_blue.map(lin));
  FLAG_KINDS.forEach((k, i) => { assert.equal(+FLAG_CONST.hoist[i], FLAG_SIZE[k][0]); assert.equal(+FLAG_CONST.fly[i], FLAG_SIZE[k][1]); });
  assert.deepEqual(STAR_ROWS[34], [6, 5, 6, 5, 6, 6]); assert.deepEqual(STAR_ROWS[35], [7, 7, 7, 7, 7]); assert.equal(STAR_ROWS[34].reduce((a, b) => a + b), 34); assert.equal(STAR_ROWS[35].reduce((a, b) => a + b), 35);
  for (const f of ['smoothstep(0.30, 2.50', '0.42 * fly', 'hoist * 7.0 / 13.0']) { assert.ok(FLAG_GLSL.includes(f), 'GLSL ' + f); assert.ok(FLAG_WGSL.includes(f.replace('smoothstep', 'smoothstep')), 'WGSL ' + f); }
  assert.deepEqual(FLAG_CONST.axis, [0.4, 0, 0.06]);
  assert.equal(FLAG_MATS.red, MAT.FLAG_RED); assert.equal(FLAG_MATS.white, MAT.FLAG_WHITE); assert.equal(FLAG_MATS.gap, MAT.GAP);
});
test('the figure shaders (GLSL and WGSL) displace only the vertices the mesh store marks as cloth, give every other vertex uv -1, read the wind from uFlagA / cfg.flagA, and the host writes 64 bytes of config with the wind at byte 32', () => {
  for (const vs of [MID_VS, NEAR_VS]) { assert.ok(vs.includes('aMF.w == 255u') && vs.includes('flagCloth(sp, sn, axp, fdr') && vs.includes('vUV = cl ?') && vs.includes('vec2(-1.0)')); }
  assert.ok(FIG_FS.includes('vUV.x >= 0.0') && FIG_FS.includes('flagAlb(fk, vUV)') && FIG_FS.includes('gl_FrontFacing')); assert.ok(HEAD.includes('uniform vec4 uFlagA'));
  const w = wgsl(''); assert.ok(w.includes('flagA: vec4f, flagB: vec4f') && w.includes('if (cl) { let c2 = flagCloth(sp0, ax, fd,') && w.includes('v.mf.w == 255u') && w.includes('flagAlb(fk, i.uv, cfg.flagB)') && w.includes('front_facing'));
  const gpu = read('crowd/gpu.mjs'); assert.ok(gpu.includes('size: 64,') && gpu.includes('writeBuffer(this.impCfg, 32, ff)') && gpu.includes('F.flag.stars'));
  const gl = read('crowd/gl.mjs'); assert.ok(gl.includes("vertexAttribIPointer(2, 4, gl.UNSIGNED_BYTE") && gl.includes("'uFlagA'") && gl.includes('fw.speed'));
});
test('the theatre gives the host the wind every frame, before the frame is drawn; the host passes it to the crowd, which hands it to both backends', () => {
  const th = read('theatre.mjs'), i = th.indexOf('this.host.setFlagWind(flagWindOf('), j = th.indexOf('const rs = this.host.frame('); assert.ok(i > 0 && j > i, 'set before the frame'); assert.ok(read('render-host.mjs').includes('setFlagWind(o) { if (this.crowd) this.crowd.setFlagWind(o); }'));
  const c = read('crowd/crowd.mjs'); assert.ok(c.includes('F.flag = this.flagWind') && c.includes('setFlagWind(o)'));
});
test('no device, motto, name or text is drawn on any cloth: the pattern functions know the stripes, the canton and its stars, the saltire and its stars, the hatching and flat colour, nothing else', () => {
  for (const t of [FLAG_GLSL, FLAG_WGSL]) { assert.ok(!/texture|sampler|motto|harp|eagle|text/i.test(t), 'no texture, no device'); assert.ok(/flagStar/.test(t)); }
  const g = FLAG_GLSL.slice(FLAG_GLSL.indexOf('vec3 flagAlb')); assert.equal((g.match(/flagStar\(/g) || []).length, 3, 'a star only in the canton and on the battle flag (12 along the arms, the centre one)');
});

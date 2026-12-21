// The cloth of a flag in the figure pass (round 9, DEC-CIN9-2; gap G9): GLSL for the WebGL2 shaders and WGSL for the WebGPU ones, the same arithmetic in both.
//  * the cloth moves: in the vertex program, from the cloth's own vertex bytes (u along the fly, v down the hoist, a marker) and four numbers of the frame (the wind of the weather timeline in the theatre's frame, its speed, the clock):
//    in a calm the fly end hangs down along the staff, in a breeze it streams downwind (turned about the staff toward the wind as seen in the bearer's own frame) and waves in a travelling ripple that grows with the wind and with the distance from
//    the staff; the normal follows the ripple, so the folds are lit. Nothing is animated by the viewer's clock speed beyond the share the vegetation layer already uses (swayShare). The wind is the layer's own (wind.mjs); no wind figure, no wind.
//  * the cloth is coloured from the documented evidence only (the rules of figures3d/flags.mjs, EG-FIG-0003 and EG-FIG-0005): the national colour has its 13 stripes and a canton of the statutory number of stars for the date (34 to 3 July, 35 from 4 July: FIG-EV-STAR-COUNT-1863;
//    the arrangement is plausible-procedural), the Confederate battle flag is the documented type (St Andrew's cross, 12 or 13 stars by the scenario), a guidon is the national pattern (designation not drawn); every regimental colour of the Union, the Irish Brigade's green
//    and the ambulance flag keep the marked GAP colour with the edge hatching that says the pattern is not in any record. No device, motto or name is drawn that no record gives.
import { MAT, COLOUR } from '../figures3d/palette.mjs';
import { FLAG_SIZE, STAR_ROWS, FLAG_KINDS } from '../figures3d/flags.mjs';
const lin = v => Math.pow(v / 255, 2.2), c3 = c => [c[0], c[1], c[2]].map(v => lin(v).toFixed(5));      // COLOUR holds [r, g, b] in 0..255; the palette of the shaders is linear (tables.mjs lin)
export const FLAG_CONST = Object.freeze({
  red: c3(COLOUR.flag_red), white: c3(COLOUR.flag_white), blue: c3(COLOUR.flag_blue), green: c3(COLOUR.flag_green), anvRed: c3(COLOUR.anv_red), anvBlue: c3(COLOUR.anv_blue), gap: c3(COLOUR.gap_marker),
  hoist: FLAG_KINDS.map(k => FLAG_SIZE[k][0].toFixed(3)), fly: FLAG_KINDS.map(k => FLAG_SIZE[k][1].toFixed(3)),
  starRows: STAR_ROWS, axis: [0.40, 0.0, 0.06],        // the staff's origin in the rest pose (skeleton.mjs: prop_pole)
});
export const FLAG_MATS = Object.freeze({ red: MAT.FLAG_RED, white: MAT.FLAG_WHITE, gap: MAT.GAP });
export const WIND_CALM_MS = 0.3, WIND_BREEZE_MS = 2.5;            // below the first the cloth hangs, above the second it streams (smooth between): look numbers, plausible-procedural
const v3 = a => `${a[0]}, ${a[1]}, ${a[2]}`, v3w = a => `vec3f(${a[0]}, ${a[1]}, ${a[2]})`;
const KH = FLAG_CONST.hoist.join(', '), KF = FLAG_CONST.fly.join(', ');

export const FLAG_GLSL = `
uniform vec4 uFlagA; uniform vec4 uFlagB;      // A = (wind x, wind z, speed, clock seconds), B = (stars of the national colour, stars of the battle flag, 0, 0)
const vec3 FL_RED = vec3(${v3(FLAG_CONST.red)}), FL_WHITE = vec3(${v3(FLAG_CONST.white)}), FL_BLUE = vec3(${v3(FLAG_CONST.blue)}), FL_GREEN = vec3(${v3(FLAG_CONST.green)}), ANV_RED = vec3(${v3(FLAG_CONST.anvRed)}), ANV_BLUE = vec3(${v3(FLAG_CONST.anvBlue)}), FL_GAP = vec3(${v3(FLAG_CONST.gap)});
const float FL_HOIST[7] = float[7](1.0, ${KH}), FL_FLY[7] = float[7](1.0, ${KF});
// the cloth of a flag: displaced about the staff in the bearer's frame. sp, sn: the skinned position and normal; ax: the skinned point of the staff at this height; fd: the skinned fly direction; u: 0 at the staff, 1 at the fly edge
void flagCloth(inout vec3 sp, inout vec3 sn, vec3 ax, vec3 fd, float u, float yaw) {
  vec3 r = sp - ax; vec2 fx = normalize(fd.xz + vec2(1e-5, 0.0)); vec3 wl = rotY(-yaw, vec3(uFlagA.x, 0.0, uFlagA.y));
  float k = smoothstep(${WIND_CALM_MS.toFixed(2)}, ${WIND_BREEZE_MS.toFixed(2)}, uFlagA.z);
  vec2 th = normalize(mix(fx, normalize(wl.xz + vec2(1e-5, 0.0)), k) + vec2(1e-5, 0.0));
  float c = dot(fx, th), s = fx.x * th.y - fx.y * th.x; r.xz = vec2(c * r.x - s * r.z, s * r.x + c * r.z);
  vec3 tf = vec3(th.x, 0.0, th.y), tn = vec3(-th.y, 0.0, th.x);
  float psi = (1.0 - k) * 1.25, L = dot(r, tf), Y = r.y, L2 = L * cos(psi) + Y * sin(psi), Y2 = -L * sin(psi) + Y * cos(psi);
  r = tf * L2 + vec3(0.0, Y2, 0.0) + tn * dot(r, tn);
  float amp = (0.025 + 0.11 * k) * u, kk = 7.0 * (0.8 + 0.5 * k), ph = kk * u - uFlagA.w * (2.2 + 3.6 * k) + ax.y * 2.3, w = sin(ph);
  r += tn * (amp * w) + vec3(0.0, 0.3 * amp * sin(ph * 1.3 + 1.0), 0.0) - tf * (0.5 * amp * amp * 6.0 * w * w);
  sp = ax + r; sn = normalize(tn - tf * (amp * kk * cos(ph) / 1.9));
}
float flagStar(vec2 p, float R) {            // 1 inside a five-pointed star of outer radius R (point up; p in metres, y down)
  float r = length(p); if (r > R) return 0.0; float a = atan(p.x, -p.y), q = mod(a, 1.2566371), t = min(q, 1.2566371 - q), ri = 0.382 * R;
  vec2 P = vec2(r * cos(t), r * sin(t)), A = vec2(R, 0.0), B = vec2(ri * 0.809017, ri * 0.587785);
  return (B.x - A.x) * (P.y - A.y) - (B.y - A.y) * (P.x - A.x) > 0.0 ? 1.0 : 0.0;
}
vec3 flagAlb(int kind, vec2 uv) {            // uv: along the fly 0..1, down the hoist 0..1; kind: 1 national, 2 Union regimental (gap), 3 Irish green (gap), 4 battle flag, 5 guidon, 6 ambulance (gap)
  float hoist = FL_HOIST[kind], fly = FL_FLY[kind];
  if (kind == 1 || kind == 5) {
    vec3 c = (int(floor(uv.y * 13.0)) & 1) == 0 ? FL_RED : FL_WHITE; float cw = 0.42 * fly, ch = hoist * 7.0 / 13.0; vec2 m = vec2(uv.x * fly, uv.y * hoist);
    if (m.x < cw && m.y < ch) {
      c = FL_BLUE; bool s35 = uFlagB.x > 34.5; int nr = s35 ? 5 : 6, cols = s35 ? 7 : 6, rI = int(floor(m.y / (ch / float(nr))));
      int cnt = s35 ? 7 : ((rI == 1 || rI == 3) ? 5 : 6); float off = (!s35 && cnt == 5) ? 0.5 : 0.0, cx = cw / float(cols), ry = ch / float(nr); int k = int(floor(m.x / cx - off));
      if (k >= 0 && k < cnt && rI < nr) { vec2 cen = vec2((float(k) + 0.5 + off) * cx, (float(rI) + 0.5) * ry); if (flagStar(m - cen, min(cx, ry) * 0.42) > 0.5) c = FL_WHITE; }
    }
    return c;
  }
  if (kind == 4) {
    float d = min(abs(uv.x - uv.y), abs(uv.x + uv.y - 1.0)) / 1.41421356; vec3 c = ANV_RED; if (d < 0.115) c = d < 0.085 ? ANV_BLUE : FL_WHITE;
    vec2 m = uv * fly;
    for (int k = 0; k < 4; k++) for (int s = 0; s < 3; s++) { float t = 0.16 + float(s) * 0.12; vec2 cen = vec2(k < 2 ? t : 1.0 - t, (k % 2 == 0) ? t : 1.0 - t); if (flagStar(m - cen * fly, 0.034 * fly) > 0.5) c = FL_WHITE; }
    if (uFlagB.y > 12.5 && flagStar(m - vec2(0.5 * fly), 0.034 * fly) > 0.5) c = FL_WHITE;
    return c;
  }
  vec2 px = vec2(uv.x * 256.0, uv.y * 192.0); vec3 base = kind == 3 ? FL_GREEN : FL_GAP; float edge = min(min(px.x, px.y), min(255.0 - px.x, 191.0 - px.y));
  bool hatch = (((int(floor(px.x + px.y)) >> 3) & 1) == 0) && (kind != 3 || edge < 10.0);
  return hatch ? base * 0.6 : base;
}
`;

export const FLAG_WGSL = `
struct FlagU { a: vec4f, b: vec4f }
const FL_RED = vec3f(${v3(FLAG_CONST.red)}); const FL_WHITE = vec3f(${v3(FLAG_CONST.white)}); const FL_BLUE = vec3f(${v3(FLAG_CONST.blue)}); const FL_GREEN = vec3f(${v3(FLAG_CONST.green)}); const ANV_RED = vec3f(${v3(FLAG_CONST.anvRed)}); const ANV_BLUE = vec3f(${v3(FLAG_CONST.anvBlue)}); const FL_GAP = vec3f(${v3(FLAG_CONST.gap)});
var<private> FL_HOIST: array<f32, 7> = array<f32, 7>(1.0, ${KH}); var<private> FL_FLY: array<f32, 7> = array<f32, 7>(1.0, ${KF});
fn flagCloth(sp0: vec3f, ax: vec3f, fd: vec3f, u: f32, yaw: f32, fa: vec4f) -> array<vec3f, 2> {
  var r = sp0 - ax; let fx = normalize(fd.xz + vec2f(1e-5, 0.0)); let wl = rotY(-yaw, vec3f(fa.x, 0.0, fa.y));
  let k = smoothstep(${WIND_CALM_MS.toFixed(2)}, ${WIND_BREEZE_MS.toFixed(2)}, fa.z);
  let th = normalize(mix(fx, normalize(wl.xz + vec2f(1e-5, 0.0)), k) + vec2f(1e-5, 0.0));
  let c = dot(fx, th); let s = fx.x * th.y - fx.y * th.x; let rxz = vec2f(c * r.x - s * r.z, s * r.x + c * r.z); r = vec3f(rxz.x, r.y, rxz.y);
  let tf = vec3f(th.x, 0.0, th.y); let tn = vec3f(-th.y, 0.0, th.x);
  let psi = (1.0 - k) * 1.25; let L = dot(r, tf); let Y = r.y; let L2 = L * cos(psi) + Y * sin(psi); let Y2 = -L * sin(psi) + Y * cos(psi);
  r = tf * L2 + vec3f(0.0, Y2, 0.0) + tn * dot(r, tn);
  let amp = (0.025 + 0.11 * k) * u; let kk = 7.0 * (0.8 + 0.5 * k); let ph = kk * u - fa.w * (2.2 + 3.6 * k) + ax.y * 2.3; let w = sin(ph);
  r += tn * (amp * w) + vec3f(0.0, 0.3 * amp * sin(ph * 1.3 + 1.0), 0.0) - tf * (0.5 * amp * amp * 6.0 * w * w);
  return array<vec3f, 2>(ax + r, normalize(tn - tf * (amp * kk * cos(ph) / 1.9)));
}
fn flagStar(p: vec2f, R: f32) -> f32 {
  let r = length(p); if (r > R) { return 0.0; } let a = atan2(p.x, -p.y); let q = a - 1.2566371 * floor(a / 1.2566371); let t = min(q, 1.2566371 - q); let ri = 0.382 * R;
  let P = vec2f(r * cos(t), r * sin(t)); let A = vec2f(R, 0.0); let B = vec2f(ri * 0.809017, ri * 0.587785);
  if ((B.x - A.x) * (P.y - A.y) - (B.y - A.y) * (P.x - A.x) > 0.0) { return 1.0; } return 0.0;
}
fn flagAlb(kind: i32, uv: vec2f, fb: vec4f) -> vec3f {
  let hoist = FL_HOIST[kind]; let fly = FL_FLY[kind];
  if (kind == 1 || kind == 5) {
    var c = FL_WHITE; if ((i32(floor(uv.y * 13.0)) & 1) == 0) { c = FL_RED; } let cw = 0.42 * fly; let ch = hoist * 7.0 / 13.0; let m = vec2f(uv.x * fly, uv.y * hoist);
    if (m.x < cw && m.y < ch) {
      c = FL_BLUE; let s35 = fb.x > 34.5; var nr = 6; var cols = 6; if (s35) { nr = 5; cols = 7; } let rI = i32(floor(m.y / (ch / f32(nr))));
      var cnt = 6; if (s35) { cnt = 7; } else if (rI == 1 || rI == 3) { cnt = 5; } var off = 0.0; if (!s35 && cnt == 5) { off = 0.5; } let cx = cw / f32(cols); let ry = ch / f32(nr); let k = i32(floor(m.x / cx - off));
      if (k >= 0 && k < cnt && rI < nr) { let cen = vec2f((f32(k) + 0.5 + off) * cx, (f32(rI) + 0.5) * ry); if (flagStar(m - cen, min(cx, ry) * 0.42) > 0.5) { c = FL_WHITE; } }
    }
    return c;
  }
  if (kind == 4) {
    let d = min(abs(uv.x - uv.y), abs(uv.x + uv.y - 1.0)) / 1.41421356; var c = ANV_RED; if (d < 0.115) { if (d < 0.085) { c = ANV_BLUE; } else { c = FL_WHITE; } }
    let m = uv * fly;
    for (var k = 0; k < 4; k++) { for (var s = 0; s < 3; s++) { let t = 0.16 + f32(s) * 0.12; var cx = 1.0 - t; if (k < 2) { cx = t; } var cy = 1.0 - t; if (k % 2 == 0) { cy = t; } if (flagStar(m - vec2f(cx, cy) * fly, 0.034 * fly) > 0.5) { c = FL_WHITE; } } }
    if (fb.y > 12.5 && flagStar(m - vec2f(0.5 * fly), 0.034 * fly) > 0.5) { c = FL_WHITE; }
    return c;
  }
  let px = vec2f(uv.x * 256.0, uv.y * 192.0); var base = FL_GAP; if (kind == 3) { base = FL_GREEN; } let edge = min(min(px.x, px.y), min(255.0 - px.x, 191.0 - px.y));
  let hatch = (((i32(floor(px.x + px.y)) >> 3u) & 1) == 0) && (kind != 3 || edge < 10.0);
  if (hatch) { return base * 0.6; } return base;
}
`;

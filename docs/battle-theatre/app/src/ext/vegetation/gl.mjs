// Draws the vegetation of July 1863 into the theatre's WebGL2 scene through the renderer's hook (host.addSceneHook): the ground cover of every unit (crop, meadow, stubble, trampled
// ground, woodlot floor) as a mesh laid on the terrain, and the trees (woodlots, orchards, tree clusters, witness trees) as instanced, shape-parametrised crowns. Everything drawn is a
// function of the clock, the camera, the choices and the switches: the per-unit state is written to a small float texture from model.stateAt at a quantised minute, the trample table
// is a texture of first-visit minutes, and the shaders read both. WebGL2 only: on WebGPU nothing here draws (the module says so in its panel).
import { buildApron } from './apron.mjs';
import { LAYER, CHUNK_M, TREE_STRIDE, selectChunks } from './mesh.mjs';
import { stateAt, sceneMinute } from './model.mjs';
import { SEAM } from './coverage.mjs';
import { SHELL, SHELL_VS, SHELL_FS, buildShellChunks, refineChunk, selectShellChunks, ChunkCache } from './shell.mjs';
import { perspective, lookAt, mul, frustumPlanes, sphereInFrustum } from '../../../../render/prototype/src/math.mjs';

export const STATE_TEX_W = 1024;
let TEX_STATE = 28, TEX_VISIT = 29, TEX_COV = 27, TEX_IDS = 26;               // texture units: above the renderer's own (0 to 15), the weather's (12 to 15) and the crowd's (16 to 23); lowered to the last two a small driver offers
export const CROPCODE = { forest_floor: 0, wheat: 1, rye: 2, barley: 3, oats: 4, corn: 5, hay: 6, pasture: 7, open_rock: 8, marsh: 9, rock: 10 };
export const STAGECODE = { being_cut: 1, cut_shocked: 2, stubble: 3, mown: 4, hay_stubble: 5, plowed: 6, winter_grain_sprouts: 7, corn_stubble: 8, dormant_grass: 9, dormant_marsh: 9, rock: 10, shaded_litter: 11, leaf_litter: 11 };
const TIERCODE = { documented: 0, inferred: 1, 'plausible-procedural': 2, 'open gap': 3 };
export const STATE_K = 5;                                    // texels per unit
const smooth01 = x => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/**
 * The state of one unit as the 16 floats the shaders read (4 texels of 4), written at out[o..o+15]:
 *   texel 0  colour (sRGB), crop code             texel 1  height now (m, after trampling and laying flat), trampled share, cut share, laid-flat share
 *   texel 2  tier code, leaf cover, stripped share, row direction (degrees)
 *   texel 3  stage code, then for a crop: shock height, standing height before any trampling (m); for a wood: its canopy as seen from above (sRGB)
 *   texel 4  the share of the unit's trees that is drawn (1 unless a reading of Little Round Top or of Houck's ground leaves it lightly wooded or unwooded or clear-cut), the burnt share of the ground (a farmyard where a house and barn burned), then two zeros
 * Pure: the same (model, unit, minute, choices) always writes the same numbers.
 */
export function packUnitState(M, u, tq, choices, canopy, out, o, co = 0) {
  const s = stateAt(M, u, tq, choices), g = s.ground, tr = s.trees;
  if (g) {
    const code = CROPCODE[g.crop] ?? 0;
    out[o] = g.color[0]; out[o + 1] = g.color[1]; out[o + 2] = g.color[2]; out[o + 3] = code;
    out[o + 4] = (g.h[0] + g.h[1]) / 2; out[o + 5] = g.trample; out[o + 6] = g.cut; out[o + 7] = g.lodging; out[o + 12] = STAGECODE[g.stage] ?? 0; out[o + 13] = g.shockH ? (g.shockH[0] + g.shockH[1]) / 2 : 0;
    out[o + 14] = g.hStanding ? (g.hStanding[0] + g.hStanding[1]) / 2 : 0; out[o + 15] = 0;
  } else { out.fill(0, o, o + STATE_K * 4); }
  if (u.woods && tr) {                                                // texel 3, y z w: the canopy as seen from above (sRGB)
    const k = smooth01((tr.leaf - 0.35) / 0.45), bare = [0.27, 0.22, 0.17];
    for (let c = 0; c < 3; c++) out[o + 13 + c] = bare[c] + (canopy[co + c] - bare[c]) * k;
  }
  out[o + 8] = TIERCODE[s.tiers.stage || s.tiers.species || s.tier] ?? 2; out[o + 9] = tr ? tr.leaf : 1; out[o + 10] = tr ? tr.strip : 0; out[o + 11] = (u.p && u.p.rows_deg) || 0;
  out[o + 16] = tr && tr.keep != null ? tr.keep : 1; out[o + 17] = g && g.burn ? g.burn : 0; out[o + 18] = out[o + 19] = 0;
}
const unpackPlain = gl => { gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); };   // the pixel-store state is the context's, shared with every other layer

const COMMON = /* glsl */`
uniform sampler2D uVegState;
vec4 stx(int u, int k) { int i = u * ${STATE_K} + k; return texelFetch(uVegState, ivec2(i & 1023, i >> 10), 0); }
float hv2(vec2 p) { ivec2 q = ivec2(floor(p)); return hsh((uint(q.x + 8192) * 73856093u) ^ (uint(q.y + 8192) * 19349663u)); }
float vn2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f); return mix(mix(hv2(i), hv2(i + vec2(1.0, 0.0)), u.x), mix(hv2(i + vec2(0.0, 1.0)), hv2(i + vec2(1.0, 1.0)), u.x), u.y); }
vec3 terrN(vec3 p) { float e = 3.0; float hx = hAt(p.x + e, p.z) - hAt(p.x - e, p.z); float hz = hAt(p.x, p.z + e) - hAt(p.x, p.z - e); return normalize(vec3(-hx, 2.0 * e, -hz)); }
const vec4 HID = vec4(2.0, 2.0, 2.0, 1.0);
// The table of first visits (plan.mjs) has one value per 8 m cell and is read without filtering (a float texture has none in WebGL2), so a field trampled by marching men showed the lattice: square steps
// of ground. visitSoft reads the four cells around the point and blends what each says (trampled yet, 0 to 1) with the smooth step of the cubic, after bending the lattice by up to half a cell with a
// low-frequency noise, so the edge of the trampled ground is a ragged line, not a staircase. Which cells were walked on, and when, is exactly the table's: nothing is added or moved, only the look of the edge
// (plausible-procedural, like the matted straw itself). A cell nobody walked on (1e9) counts as 0.
float visitCell(sampler2D tex, ivec2 c, ivec2 sz, float t) { float v = texelFetch(tex, clamp(c, ivec2(0), sz - 1), 0).r; return v < 1.0e8 ? smoothstep(v, v + 25.0, t) : 0.0; }
float visitSoft(sampler2D tex, vec4 grid, float t, vec2 xz) {
  ivec2 sz = textureSize(tex, 0); vec2 bend = (vec2(vn2(xz * 0.13), vn2(xz * 0.13 + 41.0)) - 0.5) * 9.0;
  vec2 g = (xz + bend - grid.xy) * grid.zw * vec2(sz) - 0.5; ivec2 i0 = ivec2(floor(g)); vec2 f = fract(g); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(visitCell(tex, i0, sz, t), visitCell(tex, i0 + ivec2(1, 0), sz, t), f.x), mix(visitCell(tex, i0 + ivec2(0, 1), sz, t), visitCell(tex, i0 + ivec2(1, 1), sz, t), f.x), f.y);
}

float hln(float x, float period, float w) { float d = abs(fract(x / period) - 0.5) * 2.0; return smoothstep(1.0 - w, 1.0, d); }      // a thin line at every whole period
vec3 s2l(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }                 // the data's colours are sRGB (0 to 1); the renderer lights linear albedo (the same 2.2 the structures use)
`;

// round 11 (DEC-CIN11-5, gap G4): the apron (apron.mjs): the ring of ground round the loaded ground. Flat-shaded from the screen derivatives (the CPU heights are its own), the colour of the aerial's edge texel near the edge and a procedural field / pasture / wood
// pattern farther out; no ground cover, no trees.
const APRON_VS = /* glsl */`
layout(location=0) in vec3 a;
out vec3 vWp;
void main() { vWp = a; gl_Position = vp * vec4(a, 1.0); }`;
const APRON_FS = /* glsl */`
in vec3 vWp; out vec4 o;
float an(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hsh(uint(abs(i.x * 73.0 + i.y * 311.0)) + 11u), hsh(uint(abs((i.x + 1.0) * 73.0 + i.y * 311.0)) + 11u), f.x), mix(hsh(uint(abs(i.x * 73.0 + (i.y + 1.0) * 311.0)) + 11u), hsh(uint(abs((i.x + 1.0) * 73.0 + (i.y + 1.0) * 311.0)) + 11u), f.x), f.y); }
void main() {
  vec3 wp = vWp; vec2 q = abs(wp.xz) - terr.xy * 0.5; float dOut = length(max(q, vec2(0.0))), dOutP = dOut;
  vec2 uv = clamp(vec2(wp.x / terr.x + 0.5, wp.z / terr.y + 0.5), vec2(0.0006), vec2(0.9994)); vec3 edge = (texture(uAerial, uv).rgb + texture(uAerial, clamp(uv + vec2(0.006, 0.0), vec2(0.0006), vec2(0.9994))).rgb + texture(uAerial, clamp(uv - vec2(0.006, 0.0), vec2(0.0006), vec2(0.9994))).rgb + texture(uAerial, clamp(uv + vec2(0.0, 0.006), vec2(0.0006), vec2(0.9994))).rgb + texture(uAerial, clamp(uv - vec2(0.0, 0.006), vec2(0.0006), vec2(0.9994))).rgb) * 0.2;      // round 12 (DEC-CIN12-8): the edge texel stretched outward made streaks: five taps about 37 m apart average it
  float big = an(wp.xz * 0.0011 + 3.0), mid = an(wp.xz * 0.0045 + 17.0), fine = an(wp.xz * 0.05), cls = an(wp.xz * 0.0023 + 41.0);
  vec3 pasture = vec3(0.36, 0.45, 0.20), field = vec3(0.58, 0.52, 0.27), wood = vec3(0.12, 0.20, 0.09), stubble = vec3(0.66, 0.60, 0.36), crop = vec3(0.30, 0.46, 0.17), plough = vec3(0.45, 0.36, 0.24);
  vec3 pat = mix(pasture, field, smoothstep(0.50, 0.62, cls)); pat = mix(pat, wood, smoothstep(0.58, 0.70, big * 0.7 + mid * 0.3)); pat *= 0.85 + 0.3 * mid + 0.12 * (fine - 0.5);
  // round 12 (DEC-CIN12-8): FIELD PARCELS, HEDGEROWS AND WOODLOTS, procedural and marked as such (no record: no road, building or tree is drawn). The ground is cut into parcels of about 300 by 190 m on a frame turned 20 degrees with wandering borders, a third merged into blocks twice the size, each with its
  // own use (pasture, hay, stubble, a green crop, ploughed ground, a woodlot) and tone; the border of a parcel is a darker thread (a hedgerow's line, 8 m wide); woodlots have a ragged edge from the fine noise. The pattern of the aerial's own colours holds for the first 90 m, as before.
  vec2 wq = wp.xz + 70.0 * (vec2(an(wp.xz * 0.0035 + 5.0), an(wp.xz * 0.0035 + 23.0)) - 0.5);      // the borders wander (a low-frequency warp of up to 35 m): no ruled grid
  vec2 pq = mat2(0.94, -0.34, 0.34, 0.94) * wq / vec2(300.0, 190.0), pi = floor(pq), pf = fract(pq);      // parcels of about 300 by 190 m on a frame turned 20 degrees, a third of them merged with their neighbours into blocks twice the size
  float mg = hsh(uint(abs(floor(pi.x * 0.5) * 57.0 + floor(pi.y * 0.5) * 113.0)) + 7u); bool merged = mg < 0.4; vec2 pk = merged ? floor(pi * 0.5) * 2.0 : pi, pfm = merged ? fract(pq * 0.5) : pf;
  float ph = hsh(uint(abs(pk.x * 131.0 + pk.y * 517.0)) + 5u), ph2 = hsh(uint(abs(pk.x * 71.0 + pk.y * 239.0)) + 29u), ph3 = hsh(uint(abs(pk.x * 29.0 + pk.y * 97.0)) + 61u);
  vec3 pc = ph < 0.26 ? pasture : ph < 0.46 ? field : ph < 0.62 ? stubble : ph < 0.78 ? crop : ph < 0.88 ? plough : wood;
  pc *= 0.88 + 0.24 * ph2; pc = mix(pc, pc * (0.92 + 0.16 * mid), 0.6);
  float wl = smoothstep(0.70, 0.76, an(wp.xz * 0.0019 + 9.0) + 0.10 * (fine - 0.5));      // a woodlot of its own, across the parcels
  pc = mix(pc, wood * (0.9 + 0.2 * ph3), wl);
  float bd = min(min(pfm.x, 1.0 - pfm.x), min(pfm.y, 1.0 - pfm.y)), hedge = 1.0 - 0.30 * (1.0 - smoothstep(0.0, merged ? 0.0175 : 0.035, bd)) * (1.0 - wl);
  pat = mix(pat, pc * hedge, smoothstep(40.0, 400.0, dOutP));
  vec3 alb = mix(edge * (0.9 + 0.2 * mid), pat, smoothstep(0.0, 60.0, dOut));      // the edge texel of the aerial is stretched outward by the clamp (streaks): it holds for the first metres only
  vec3 N = normalize(cross(dFdx(wp), dFdy(wp))); if (N.y < 0.0) N = -N; N = normalize(mix(vec3(0.0, 1.0, 0.0), N, 0.35));      // the edge height carried outward makes ridges that point away from the box: their lit and shaded faces are only hinted at (a plain, not rays)
  vec3 col = lit(alb * vec3(1.0, 1.02, 0.95), 0.9, 0.0, N, wp, shadowAt(wp), 1.0); o = vec4(fogged(col, wp), 1.0);
}`;

const DECAL_VS = /* glsl */`
layout(location=0) in vec4 a;            // x, z, unit, layer
out vec3 vWp; flat out float vU;
void main() {
  float g = hAt(a.x, a.y); float dist = length(vec3(a.x, g, a.y) - cam.xyz);
  float s6 = 6.0, lap = abs(hAt(a.x + s6, a.y) + hAt(a.x - s6, a.y) + hAt(a.x, a.y + s6) + hAt(a.x, a.y - s6) - 4.0 * g);      // round 14: the plane of a 12 m square lies below a swell by about half the curvature of the ground over the square: lift by it (zero on a plane or a plain slope)
  float lift = 0.05 + dist * 0.0011 + min(0.3 * lap, 1.2);      // round 15: 0.3 (from 0.9) of the curvature: the mesh is cut where the ground bends (mesh.mjs refineCover), so the plane is much nearer the ground; measured over the cover mesh 40 m from the eye, 4.6 times fewer samples have ground more than 0.1 m above the plane than with 0.9 on the uncut mesh, and the share of the cover lifted more than 0.5 m is 9 percent (13 percent before)
  // round 15 (DEC-CIN15-5): what separates the LAYERS (the upper layers, woodlot floors and orchards, over the fields: 0.045 m a layer and 0.00055 m per metre of distance a layer) is a DEPTH margin taken along the ray to the eye: the vertex keeps its place on the screen. It was a height: a woodlot floor (layer 3)
  // stood 1 m above the field beside it at 650 m, and the strip of terrain that shows under the raised edge (the pale aerial) was a pale rim round every woodlot floor, wider the lower the camera. The part every layer shares (0.05 m, 0.0011 m per metre, the curvature of the ground) stays a height: it is what keeps the terrain from
  // showing through the cover, and a margin along the ray is worth less the lower the camera (a height H shows at 10 degrees as a depth H / 0.17).
  vWp = vec3(a.x, g + lift, a.y); vU = a.z; vec3 toEye = cam.xyz - vWp; gl_Position = vp * vec4(vWp + toEye * (a.w * (0.045 + dist * 0.00055) / max(length(toEye), 1.0)), 1.0);
}`;

const DECAL_FS = /* glsl */`
uniform sampler2D uVisit; uniform float uT; uniform vec4 uGrid; uniform float uOverlay; uniform float uVisitOn; uniform vec3 uTierCol[4]; uniform sampler2D uCov; uniform vec4 uCovG; uniform highp usampler2D uIds; uniform vec4 uIdG;
in vec3 vWp; flat in float vU; out vec4 o;
// software-GL review 2026-12-24, D4: the colour a unit's ground has seen from this far (a wood is its canopy beyond 70 m), and the colour of the grounds round a fragment (coverage.mjs buildGroundIds / seamShare: the same taps and weights)
vec3 groundAlb(int u, float dist) { vec4 s0 = stx(u, 0); vec3 a = s2l(s0.rgb); if (int(s0.w + 0.5) == 0) a = mix(a, s2l(stx(u, 3).yzw), 0.9 * smoothstep(70.0, 520.0, dist)); return a; }
vec3 seamAlb(int u, vec2 xz, float dist, vec3 own) {
  if (uIdG.z <= 0.0 || uOverlay > 0.5 || dist > ${SEAM.skipBeyond.toFixed(1)}) return own;
  ivec2 sz = textureSize(uIds, 0); vec3 acc = vec3(0.0); float cnt = 0.0;
  for (int r = 0; r < 2; r++) { float R = r == 0 ? ${SEAM.far.toFixed(1)} : ${SEAM.near.toFixed(1)}, wt = r == 0 ? 0.5 : 1.0;
    for (int k = 0; k < 8; k++) { float an = float(k) * 0.7853982 + 0.3926991; ivec2 c = clamp(ivec2(floor((xz + vec2(cos(an), sin(an)) * R - uIdG.xy) * uIdG.z)), ivec2(0), sz - 1); int n = int(texelFetch(uIds, c, 0).r) - 1;
      if (n >= 0 && n != u) { acc += groundAlb(n, dist) * wt; cnt += wt; } } }
  if (cnt <= 0.0) return own;
  return mix(own, acc / cnt, min(cnt / 12.0, ${SEAM.maxShare.toFixed(2)}));
}
void main() {
  // round 10 (DEC-CIN10-7, gap G6): the feather of the cover (coverage.mjs): inside the outline, opacity 0 at the outline to 1 about 10 m in; the tier overlay paints the polygons exactly; presentation only
  float a = 1.0; if (uCovG.z > 0.0) { float cov = texture(uCov, (vWp.xz - uCovG.xy) * uCovG.zw).r; a = smoothstep(0.50, 0.95, cov); } if (uOverlay > 0.5) a = 1.0; if (a < 0.01) discard;
  int u = int(vU + 0.5);
  vec4 s0 = stx(u, 0), s1 = stx(u, 1), s2 = stx(u, 2), s3 = stx(u, 3), s4 = stx(u, 4);
  int crop = int(s0.w + 0.5);
  float hgt = s1.x, tr = s1.y, cutf = s1.z, lodge = s1.w; float tier = s2.x; float rows = s2.w; float stage = s3.x;
  vec2 xz = vWp.xz; float dist = length(vWp - cam.xyz);
  vec3 alb = s2l(s0.rgb);
  if (crop == 0) alb = mix(alb, s2l(s3.yzw), 0.9 * smoothstep(70.0, 520.0, dist));      // seen from far off, a wood is its canopy (in winter its bare crowns), not its floor; close to, the floor
  alb = seamAlb(u, xz, dist, alb);      // round 17 (DEC-CIN16-VISUAL-1, D4): near the seam of two grounds the colour goes over to the neighbour's: no hard line between a woodlot floor and a field
  float n1 = vn2(xz * 0.045), n2 = vn2(xz * 0.31), n3 = vn2(xz * 1.9), n4 = vn2(xz * 7.3);
  bool ground = crop >= 1 && crop <= 7;
  float trV = (uVisitOn > 0.5 && ground) ? visitSoft(uVisit, uGrid, uT, xz) : 0.0;
  float pch = n1 * 0.55 + n2 * 0.45;
  float trU = ground ? smoothstep(pch - 0.12, pch + 0.12, tr * 1.25) : 0.0;
  float trampled = max(trU, trV);
  float lodged = ground ? smoothstep(pch - 0.2, pch + 0.2, lodge * 1.4) : 0.0;
  vec3 col = alb * (0.88 + 0.24 * n1) * (0.93 + 0.14 * n2) * (0.95 + 0.1 * n3);
  float fine = 1.0 - smoothstep(30.0, 130.0, dist);
  float th = rows * 0.0174533;
  float across = dot(xz, vec2(cos(th), sin(th))), along = dot(xz, vec2(sin(th), -cos(th)));
  if (crop == 5 && stage < 0.5) { float r = abs(fract(across / 0.95) - 0.5) * 2.0; col *= 1.0 - 0.28 * fine * smoothstep(0.35, 0.95, r); }                        // corn rows
  else if (crop >= 1 && crop <= 4 && stage < 0.5) { float r = abs(fract(across / 0.19) - 0.5) * 2.0; col *= 1.0 - 0.07 * fine * r + 0.05 * fine * n4; }          // drilled grain
  else if (stage > 1.5 && stage < 2.5) { vec2 c = floor(vec2(across, along) / 3.2); float h = hv2(c); vec2 f = fract(vec2(across, along) / 3.2) - 0.5; float shock = step(h, 0.55) * (1.0 - smoothstep(0.1, 0.22, length(f))); col = mix(col, col * vec3(1.18, 1.1, 0.92), shock * fine); col *= 1.0 - 0.1 * (1.0 - fine) * 0.0; }  // shocks of cut grain
  else if (stage > 2.5 && stage < 3.5) { float r = abs(fract(across / 0.3) - 0.5) * 2.0; col *= 1.0 - 0.1 * fine * r; }                                              // stubble
  else if (stage > 3.5 && stage < 5.5) { float r = abs(fract(across / 3.4) - 0.5) * 2.0; col = mix(col, col * vec3(1.12, 1.06, 0.9), 0.35 * (1.0 - smoothstep(0.0, 0.5, r)) * fine); } // windrows
  else if (stage > 5.5 && stage < 6.5) { float r = abs(fract(across / 0.8) - 0.5) * 2.0; col *= 0.82 + 0.3 * r * fine + 0.1 * (1.0 - fine); }                              // plough furrows
  // trampled ground: matted straw, darker and browner than the standing crop, with bare soil showing through in patches where the ground was most trodden. The soil colour and the patches are
  // plausible-procedural stand-ins (the record gives the share trampled and when, not what the ground looked like); the share and the time are the state of the data.
  float mat = 0.6 * vn2(xz * 0.9) + 0.4 * vn2(xz * 3.3);
  vec3 flatCol = col * vec3(0.62, 0.54, 0.40) * (0.74 + 0.5 * mat);
  float bare = smoothstep(0.58, 0.82, 0.45 * n2 + 0.35 * n3 + 0.25 * mat);
  flatCol = mix(flatCol, s2l(vec3(0.43, 0.34, 0.23)) * (0.8 + 0.4 * n4), 0.5 * bare);
  col = mix(col, flatCol, clamp(trampled, 0.0, 1.0));
  col = mix(col, col * vec3(0.80, 0.74, 0.58) * (0.85 + 0.3 * mat), lodged * 0.6);
  // burnt ground (a farmyard where the house and barn burned): charred grass and ash, in patches that grow with the share; a plausible-procedural stand-in, the record gives the fire, not the look of the ground
  float burnt = ground ? smoothstep(pch - 0.1, pch + 0.1, s4.y * 1.3) : 0.0;
  col = mix(col, s2l(vec3(0.075, 0.066, 0.058)) * (0.8 + 0.5 * n4) + s2l(vec3(0.34, 0.33, 0.31)) * 0.12 * mat, burnt * 0.9);
  if (uOverlay > 0.5) {
    int ti = int(tier + 0.5); vec3 tc = uTierCol[ti]; float hatch = 0.0;
    if (ti == 1) hatch = hln(xz.x + xz.y, 7.0, 0.2);
    else if (ti == 2) hatch = max(hln(xz.x + xz.y, 5.0, 0.2), hln(xz.x - xz.y, 5.0, 0.2));
    else if (ti == 3) hatch = step(0.5, fract(xz.x / 6.0)) * step(0.5, fract(xz.y / 6.0));
    col = mix(col, tc, 0.28 + 0.5 * hatch);
  }
  vec3 N = terrN(vWp);
  float bump = (crop >= 1 && crop <= 7) ? clamp(hgt, 0.0, 1.6) * 0.25 * (1.0 - 0.8 * trampled) : 0.0;
  vec3 Nb = normalize(N + bump * vec3(vn2(xz * 3.1) - 0.5, 0.0, vn2(xz * 3.1 + 17.0) - 0.5));
  float sh = shadowAt(vWp);
  o = vec4(fogged(lit(col, 0.97, 0.0, Nb, vWp, sh, 1.0), vWp), a);
}`;

// Round 7 (DEC-CIN7-2): the crowns. Where there were a few ellipsoid-like blobs with a faceted hash on the radius, a crown is now a lobed, slightly lopsided body whose outline is made of foliage clusters (3D value noise on the
// crown's own coordinates, seeded by the tree), a conifer has tiers, the lit side is shaded by cluster and by height, the silhouette is open in proportion to how open the species' crown is, and the sun shows through the thin edge.
// NOTHING here decides where a tree stands, which species it is or how big it is (those are the data's and the seeded scatter's, unchanged: the same instances, the same x, z, height, radius, species, seed): it is only how
// the crown of that species is drawn (plausible-procedural, the layer's own marking). The look parameters of a species are in SPECIES_LOOK; a species the table does not know gets DEFAULT_LOOK.
/** how the crown of each species the data names is DRAWN: [lobe amplitude (0.1 smooth to 0.35 deeply clustered), lobe scale (cluster size: 1 = about 7 to 11 lobes round the crown, more is finer), openness (0 dense to 0.3 airy)].
 * plausible-procedural look parameters read from the species' growth habit as the data's own labels and shapes describe it (broad, oval, column, cone, round); not measured from any tree. */
/** round 8: the trunk's rings (a flared foot), the limbs (count, sides x segments of the tube, the eye distance they are drawn within) */
export const TRUNK_RINGS = [0, 0.04, 0.12, 0.4, 1], LIMB_COUNT = 7, TWIG_COUNT = 14, BRANCH_COUNT = LIMB_COUNT + TWIG_COUNT, BRANCH_MESH = [8, 4], NEAR_BRANCH_M = 60;       // round 9 (DEC-CIN9-5): 14 twigs leave the 7 limbs (mesh part 2 + limb, then the twigs)
export const SPECIES_LOOK = Object.freeze({
  oak: [0.32, 0.9, 0.16], hickory: [0.22, 1.2, 0.18], chestnut: [0.30, 0.95, 0.14], tulip_poplar: [0.14, 0.9, 0.08], black_walnut: [0.26, 1.15, 0.24], black_locust: [0.22, 1.3, 0.28],
  mixed_hardwood: [0.26, 1.05, 0.16], red_cedar: [0.16, 1.0, 0.04], white_pine: [0.18, 0.9, 0.2], apple: [0.24, 1.0, 0.1], peach: [0.2, 1.1, 0.14], cherry: [0.22, 1.1, 0.12], pear: [0.2, 1.0, 0.08], plum: [0.2, 1.1, 0.12],
  black_cherry: [0.24, 1.1, 0.14], butternut: [0.28, 1.1, 0.22], shrub: [0.3, 1.4, 0.1],
});
export const DEFAULT_LOOK = Object.freeze([0.24, 1.0, 0.14]);
const TREE_VS_BODY = /* glsl */`
layout(location=0) in vec3 m;            // angle 0..1, v along the part 0..1, part (0 trunk, 1 crown)
layout(location=1) in vec4 ia;           // x, z, height, crown radius
layout(location=2) in vec4 ib;           // species, seed, strip draw, shape
layout(location=3) in float iu;          // unit
uniform float uFar; uniform float uTrunk; uniform vec4 uWind; uniform float uSway; uniform vec3 uSpC[24]; uniform float uNearBranch;
const float NB = ${LIMB_COUNT}.0;
float hash1(float x) { return fract(sin(x * 127.1 + 311.7) * 43758.5453); }
float h3(vec3 q) { ivec3 k = ivec3(floor(q)); return hsh((uint(k.x + 8192) * 73856093u) ^ (uint(k.y + 8192) * 19349663u) ^ (uint(k.z + 8192) * 83492791u)); }
float vn3(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); vec3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  return mix(mix(mix(h3(i), h3(i + vec3(1.0, 0.0, 0.0)), u.x), mix(h3(i + vec3(0.0, 1.0, 0.0)), h3(i + vec3(1.0, 1.0, 0.0)), u.x), u.y),
             mix(mix(h3(i + vec3(0.0, 0.0, 1.0)), h3(i + vec3(1.0, 0.0, 1.0)), u.x), mix(h3(i + vec3(0.0, 1.0, 1.0)), h3(i + vec3(1.0, 1.0, 1.0)), u.x), u.y), u.z); }
// the crown's surface point for (angle fraction a01, v along the crown) of a tree of height h, crown radius r: object space, before the tree's own yaw. lobe returns the cluster value there (0..1)
vec3 crownP(float a01, float v, int shape, float h, float r, float seed, vec3 look, float farK, out float lobe) {
  float ang = a01 * 6.2831853; float ca = cos(ang), sa = sin(ang);
  float q2 = 2.0 * v - 1.0; float ell = sqrt(max(0.0, 1.0 - q2 * q2)); float rad; float y0 = 0.34; float lobeAmp = look.x;
  if (shape == 0) { rad = pow(ell, 0.74); y0 = 0.30; }
  else if (shape == 1) { rad = ell * 0.8; y0 = 0.32; }
  else if (shape == 2) { rad = pow(ell, 0.85) * 0.62 * (1.12 - 0.35 * v); y0 = 0.28; }
  else if (shape == 3) { float nW = 3.0 + 0.2 * h; float w = fract(v * nW + 0.37 * seed); rad = (1.0 - v) * 0.92 * (0.64 + 0.36 * pow(w, 0.7)); y0 = 0.08; lobeAmp *= 0.5; }
  else { rad = ell * 0.96; y0 = 0.36; }
  float kA = (0.9 + 0.1 * r) * look.y;
  vec3 sp = vec3(ca * kA, sa * kA, v * 2.2 * look.y) + seed * 41.0;
  float n1 = vn3(sp), n2 = vn3(sp * 2.1 + 7.0); float bulge = smoothstep(0.28, 0.72, n1); lobe = bulge;
  float amp = lobeAmp * mix(1.0, 0.5, farK);
  rad *= 1.0 + amp * (0.75 * (bulge - 0.5) * 2.0   /* clusters: a bulge where the noise is high, a recess between */ + (n2 - 0.5) * 0.8 * (1.0 - farK));
  float ax = 1.0 + 0.16 * (hash1(seed * 3.3) - 0.5), az = 1.0 + 0.16 * (hash1(seed * 5.9) - 0.5);          // a crown is not a body of revolution
  vec2 off = (vec2(hash1(seed * 13.1), hash1(seed * 7.7)) - 0.5) * 0.3 * r * smoothstep(0.0, 1.0, v);       // and leans to one side with height
  float cy = y0 + v * (1.0 - y0) + (n1 - 0.5) * 0.05 * amp * 4.0 * ell;
  return vec3(ca * rad * r * ax + off.x, cy * h, sa * rad * r * az + off.y);
}
// the trunk's radius at fraction t of its height: the old taper with a flared foot (round 8)
float trunkR(float h, float t) { return (0.5 - 0.28 * t) * min(0.55, 0.011 * h + 0.14) * (1.0 + 0.9 * exp(-t * 16.0)); }
// round 8: limb b (0..NB-1) of a tree, in the tree's own frame before its yaw: a curved tube from the trunk's upper part up and out into the crown, ending inside the crown's surface (so it shows through the gaps of the
// leaves and not as a stick outside them); a01 round the tube, s along it. The path, the angle and the length are seeded by the tree and the limb: plausible-procedural, no measured tree.
vec3 limbAxis(float b, float s, int shape, float h, float r, float seed, vec3 look, out vec3 T, out float rad) {
  float hb = hash1(seed * 17.3 + b * 3.71), hc = hash1(seed * 9.1 + b * 7.13), hd = hash1(seed * 5.3 + b * 1.77);
  float phi = (b + hb * 0.8) / NB, trh = 0.42 * h, ts = 0.55 + 0.45 * hc, ve = shape == 3 ? 0.12 + 0.55 * hd : 0.26 + 0.46 * hd, lobe;
  vec3 ce = crownP(phi, ve, shape, h, r, seed, look, 0.0, lobe), e = vec3(ce.x * 0.8, ce.y, ce.z * 0.8), st = vec3(0.0, trh * ts, 0.0), ax = e - st; float len = max(length(ax), 0.5);
  vec3 c = st + ax * s; c.y += sin(3.14159 * s) * 0.12 * len; T = ax / len; rad = trunkR(h, ts) * 0.85 * mix(1.0, 0.16, pow(s, 0.8)); return c;
}
// round 9: twig j (part 2 + NB + j) leaves limb (j mod NB) at 36 to 78 percent of its length, in a seeded direction that follows the limb and rises, a fifth to a third of a crown radius long, a third of the limb's thickness there: plausible-procedural
vec3 branchP(float b, float a01, float s, int shape, float h, float r, float seed, vec3 look, out vec3 nrm) {
  vec3 T, c; float rad;
  if (b < NB) c = limbAxis(b, s, shape, h, r, seed, look, T, rad);
  else {
    float j = b - NB, pb = mod(j, NB), hs = hash1(seed * 3.3 + j * 5.19), hl = hash1(seed * 8.1 + j * 2.77), ha = hash1(seed * 1.9 + j * 9.41), hv = hash1(seed * 6.7 + j * 4.03);
    float s0 = 0.36 + 0.42 * hs, r0; vec3 T0, c0 = limbAxis(pb, s0, shape, h, r, seed, look, T0, r0); float an0 = ha * 6.2831853;
    vec3 d = normalize(T0 * 0.5 + vec3(cos(an0), 0.25 + 0.5 * hv, sin(an0))); float L = r * (0.2 + 0.14 * hl);
    c = c0 + d * (L * s); c.y += sin(3.14159 * s) * 0.1 * L; T = d; rad = r0 * 0.33 * mix(1.0, 0.12, pow(s, 0.8));
  }
  vec3 U = normalize(cross(T, vec3(0.0, 1.0, 0.0)) + vec3(1e-4, 0.0, 0.0)), V = cross(T, U); float an = a01 * 6.2831853;
  nrm = U * cos(an) + V * sin(an); return c + nrm * rad;
}
void treeGeom(out vec3 wp, out vec3 nrm, out float leaf, out float stripT, out float keepOut, out float lobeOut) {
  int u = int(iu + 0.5); vec4 s2 = stx(u, 2); leaf = s2.y; float stripU = s2.z; float seed = ib.y; lobeOut = 0.5;
  stripT = step(ib.z, stripU);
  float dist = length(vec2(ia.x, ia.y) - cam.xz);
  float keep = uFar > 0.5 ? clamp(2.3 - dist * 0.00105, 0.32, 1.0) : 1.0; keepOut = min(keep, stx(u, 4).x); if (m.z > 1.5 && dist > uNearBranch) keepOut = 0.0;          // trees are thinned with distance (and enlarged to keep the cover) and by the share the reading of the unit keeps
  float h = ia.z, r = ia.w * (uFar > 0.5 ? inversesqrt(keep) : 1.0);
  r *= 1.0 - 0.25 * stripT; h *= 1.0 - 0.04 * stripT;
  float g = hAt(ia.x, ia.y); float ang = m.x * 6.2831853; float ca = cos(ang), sa = sin(ang); vec3 p;
  int shape = int(ib.w + 0.5); int spi = int(ib.x + 0.5); vec3 look = uSpC[spi];
  if (m.z < 0.5) { float trh = 0.42 * h; float tr = trunkR(h, m.y); p = vec3(ca * tr, m.y * trh, sa * tr); nrm = vec3(ca, 0.0, sa); }
  else if (m.z > 1.5) { p = branchP(floor(m.z - 1.5), m.x, m.y, shape, h, r, seed, look, nrm); }
  else {
    float v = m.y; float farK = uFar > 0.5 ? 1.0 : 0.0; float lobe, l1, l2;
    p = crownP(m.x, v, shape, h, r, seed, look, farK, lobe); lobeOut = lobe;
    float da = 0.02, dv = v > 0.5 ? -0.05 : 0.05;
    vec3 pa = crownP(m.x + da, v, shape, h, r, seed, look, farK, l1) - p, pv = crownP(m.x, v + dv, shape, h, r, seed, look, farK, l2) - p;
    vec3 nn = cross(pa, pv);
    float y0c = shape == 3 ? 0.08 : (shape == 0 ? 0.30 : (shape == 1 ? 0.32 : (shape == 2 ? 0.28 : 0.36)));
    vec3 outward = p - vec3(0.0, h * (0.5 + 0.5 * y0c), 0.0);
    float q2 = 2.0 * v - 1.0, ell = sqrt(max(0.0, 1.0 - q2 * q2));
    vec3 an = normalize(vec3(ca * max(ell, 0.15), (v - 0.5) * (shape == 3 ? 0.9 : 1.2) + 0.15, sa * max(ell, 0.15)));        // the analytic normal: where the grid collapses (the crown's poles)
    float nl = length(nn);
    if (nl > 1e-6 * r * r) { nn /= nl; if (dot(nn, outward) < 0.0) nn = -nn; nrm = normalize(mix(an, nn, smoothstep(0.02, 0.14, min(v, 1.0 - v)))); } else nrm = an;
  }
  float yaw = seed * 6.2831853; float cy2 = cos(yaw), sy2 = sin(yaw); p = vec3(p.x * cy2 - p.z * sy2, p.y, p.x * sy2 + p.z * cy2); nrm = vec3(nrm.x * cy2 - nrm.z * sy2, nrm.y, nrm.x * sy2 + nrm.z * cy2);
  wp = vec3(ia.x + p.x, g + p.y, ia.y + p.z);
  // sway (the engine spec's wind_response): the crown leans downwind with the square of its height fraction and gusts, and the leaves flutter; a pure function of the minute and the wind
  float hf = clamp(p.y / max(h, 1.0), 0.0, 1.3);
  float gust = 0.65 + 0.35 * sin(uWind.w * 0.8 + seed * 40.0 + ia.x * 0.02) + 0.15 * sin(uWind.w * 2.3 + seed * 17.0);
  float lean = 0.004 * uWind.z * h * hf * hf * gust;
  float flutter = (m.z > 0.5 && m.z < 1.5) ? 0.025 * uWind.z * sin(uWind.w * 3.1 + seed * 31.0 + m.x * 12.566 + m.y * 9.0) : 0.0;
  wp.xz += uWind.xy * (lean + flutter) * uSway;
}`;

const TREE_VS = `${TREE_VS_BODY}
out vec3 vWp; out vec3 vN; flat out vec4 vInfo; flat out float vPart; out float vV; out float vL;
void main() {
  vec3 wp, nrm; float leaf, stripT, keep, lobe; treeGeom(wp, nrm, leaf, stripT, keep, lobe);
  if (ib.y > keep || ((m.z < 0.5 || m.z > 1.5) && uTrunk < 0.5)) { gl_Position = HID; vWp = vec3(0.0); vN = vec3(0.0, 1.0, 0.0); vInfo = vec4(0.0); vPart = 0.0; vV = 0.0; vL = 0.5; return; }
  vWp = wp; vN = nrm; vInfo = vec4(ib.x, ib.y, leaf * (1.0 - 0.75 * stripT), stripT); vPart = m.z; vV = m.y; vL = lobe; gl_Position = vp * vec4(wp, 1.0);
}`;
const TREE_SHADOW_VS = `${TREE_VS_BODY}
flat out float vCov; out vec3 vWs;
void main() { vec3 wp, nrm; float leaf, stripT, keep, lobe; treeGeom(wp, nrm, leaf, stripT, keep, lobe); vCov = leaf * (1.0 - 0.75 * stripT); vWs = wp; if (ib.y > keep || m.z < 0.5 || m.z > 1.5) { gl_Position = HID; return; } gl_Position = vp * vec4(wp, 1.0); }`;
// A crown that is thin or bare (the November epilogue, a stripped wood) casts the shadow of what is there, not of a solid ball: the shadow pass drops fragments with the same cover curve the colour pass uses to dither the crown,
// and the shadow filter averages the holes into a lighter, softer shadow. A full canopy (cover 0.9 and up) keeps every fragment, exactly as before.
const REVEAL_FN = `// the share of a crown the canopy reveal removes at a ground position: the disc's strength inside its inner 55 percent, falling to none at its edge (reveal.mjs)
float revealShare(vec2 xz, vec4 R) { return R.w * (1.0 - smoothstep(0.55 * R.z, R.z, length(xz - R.xy))); }`;
const TREE_SHADOW_FS = `#version 300 es
precision highp float; uniform vec4 uReveal; flat in float vCov; in vec3 vWs; out vec4 o;
${REVEAL_FN}
float hs2(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
void main() { if (uReveal.w > 0.0) { float rv = revealShare(vWs.xz, uReveal); if (hs2(gl_FragCoord.xy + vec2(31.0, 57.0)) < 0.9 * rv) discard; } float c = clamp(vCov, 0.0, 1.0), keepP = 0.10 + 0.90 * smoothstep(0.0, 0.9, c); if (keepP < 0.999) { float h = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); if (h > keepP) discard; } o = vec4(0.0); }`;
const TREE_FS = /* glsl */`
uniform vec3 uSpA[24]; uniform vec3 uSpB[24]; uniform vec3 uSpC[24]; uniform vec4 uReveal;
${REVEAL_FN}
in vec3 vWp; in vec3 vN; flat in vec4 vInfo; flat in float vPart; in float vV; in float vL; out vec4 o;
float h3(vec3 q) { ivec3 k = ivec3(floor(q)); return hsh((uint(k.x + 8192) * 73856093u) ^ (uint(k.y + 8192) * 19349663u) ^ (uint(k.z + 8192) * 83492791u)); }
float vn3(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); vec3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  return mix(mix(mix(h3(i), h3(i + vec3(1.0, 0.0, 0.0)), u.x), mix(h3(i + vec3(0.0, 1.0, 0.0)), h3(i + vec3(1.0, 1.0, 0.0)), u.x), u.y),
             mix(mix(h3(i + vec3(0.0, 0.0, 1.0)), h3(i + vec3(1.0, 0.0, 1.0)), u.x), mix(h3(i + vec3(0.0, 1.0, 1.0)), h3(i + vec3(1.0, 1.0, 1.0)), u.x), u.y), u.z); }
// round 8: leaf cards. On the surface of the crown, in its tangent plane, two offset layers of cells (about 0.2 m), each with one leaf (an ellipse with a random turn and offset) of the size of a leaf of these trees;
// a fragment outside every leaf is dropped (the inside of the crown and the limbs show through), the others carry the tone of their leaf and its midrib. grow takes the leaf towards the whole cell as the eye goes away, so that the
// cut-out fades into the smooth crown. x: 1 where a leaf is, y: the leaf's tone, z: the midrib's dark line. plausible-procedural look, not a measured leaf.
float lh(vec2 q, float k) { return hsh((uint(int(q.x) + 8192) * 73856093u) ^ (uint(int(q.y) + 8192) * 19349663u) ^ uint(k * 4093.0)); }
// round 10 (DEC-CIN10-6): the leaf is a pointed ovate (widest a little below the middle, a tip, a slight curve of the midrib) instead of an ellipse; each leaf is tilted a little by its own cell (tilt, so the light finds a different face on each), and the leaf of the lower of the two layers is darker (the one over it shades it): depth, plausible-procedural.
vec3 leafCards(vec3 P, vec3 Nn, float seed, float grow, out vec2 tilt) {
  vec3 Tn = normalize(cross(Nn, vec3(0.0, 1.0, 0.0)) + vec3(1e-3, 0.0, 0.0)); vec3 Bn = cross(Nn, Tn); float hit = 0.0, tone = 0.5, rib = 0.0; tilt = vec2(0.0);
  for (int L = 0; L < 2; L++) {
    float fl = float(L); vec2 uv = vec2(dot(P, Tn), dot(P, Bn)) * (2.7 + 0.7 * fl) + fl * vec2(0.37, 0.61) + seed * 7.0; vec2 cell = floor(uv), f = fract(uv) - 0.5;
    float th = lh(cell, 1.0 + fl + seed) * 6.2831853, c = cos(th), sn = sin(th); vec2 off = (vec2(lh(cell, 5.0 + fl), lh(cell, 9.0 + fl)) - 0.5) * 0.3;
    vec2 q = vec2(c * f.x + sn * f.y, -sn * f.x + c * f.y) - off; float yn = q.y / (0.47 * grow), qx = q.x - 0.07 * grow * yn * yn, wl = pow(max(0.0, 1.0 - yn), 0.85) * pow(max(0.0, 1.0 + yn), 0.5) / 1.05;      // the outline: width 0 at the tip (yn 1) and at the base (yn -1)
    if (abs(yn) < 1.0 && abs(qx) < 0.30 * grow * wl && hit < 0.5) { hit = 1.0; tone = lh(cell, 13.0 + fl) * (fl > 0.5 ? 0.78 : 1.0); rib = 1.0 - smoothstep(0.0, 0.045, abs(qx)); tilt = vec2(lh(cell, 21.0 + fl), lh(cell, 25.0 + fl)) - 0.5; }
  }
  return vec3(hit, tone, rib);
}
void main() {
  float rvS = uReveal.w > 0.0 ? revealShare(vWp.xz, uReveal) : 0.0;      // the share of the crowns the canopy reveal removes here (0 outside its disc)
  float seed = vInfo.y; float leaf = vInfo.z; float stripT = vInfo.w; int sp = int(vInfo.x + 0.5);
  vec3 N = normalize(vN);
  vec3 col; float trans = 0.0; bool bark = vPart < 0.5 || vPart > 1.5;
  if (bark) {
    float dB = length(vWp - cam.xyz), nb = 1.0 - smoothstep(18.0, 70.0, dB);                                              // furrows and plates of bark: close to the eye only (they would shimmer far off)
    float f1 = vn3(vec3(vWp.x * 9.0, vWp.y * 1.1, vWp.z * 9.0) + seed * 17.0), f2 = vn3(vec3(vWp.x * 31.0, vWp.y * 3.3, vWp.z * 31.0) + seed * 3.0);
    vec3 base = mix(s2l(vec3(0.38, 0.30, 0.22)), s2l(vec3(0.46, 0.40, 0.33)), fract(seed * 5.1));       // round 9: lighter, a shaded trunk was near black; round 10: lighter again (in a wood by day it was still the darkest thing)
    col = base * (0.8 + 0.4 * hv2(vWp.xz * 3.0)); col *= mix(1.0, (0.5 + 0.9 * f1) * (0.78 + 0.44 * f2), nb);
    if (vPart > 1.5) col *= 0.85;
    N = normalize(N + vec3(f1 - 0.5, 0.0, f2 - 0.5) * 0.9 * nb);
  }
  else {
    vec3 look = uSpC[sp]; vec3 V = normalize(cam.xyz - vWp); float dC = length(vWp - cam.xyz);
    float cover = clamp(leaf, 0.0, 1.0);
    float keep = hsh(uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(seed * 65535.0));
    if (keep > 0.12 + 0.88 * smoothstep(0.0, 0.9, cover)) discard;                 // a full canopy (0.92 to 1) has no holes; a thinning one is dithered
    if (rvS > 0.0) { float rv = rvS; if (hsh(uint(gl_FragCoord.x) * 2711u + uint(gl_FragCoord.y) * 7723u + 17u) < 0.9 * rv) discard; }     // the canopy reveal (reveal.mjs): the crowns are thinned where the camera looks, trunks and shadows stay
    float nearK = 1.0 - smoothstep(10.0, 34.0, dC); vec3 lc = vec3(1.0, 0.5, 0.0); bool inside = dot(N, V) < 0.0;
    if (nearK > 0.01) {                                                              // between the leaves the sky shows at the edge of the crown (a grazing view) and through the gaps of the clusters; elsewhere it is the dark inside of the crown
      vec2 ltilt; lc = leafCards(vWp, N, seed, mix(2.7, 1.0, nearK), ltilt); if (lc.x > 0.5) N = normalize(N + vec3(ltilt.x, 0.5 * ltilt.y, ltilt.x * ltilt.y) * 1.0 * nearK); float rim0 = 1.0 - abs(dot(N, V)), cg = vn3(vWp * 1.9 + seed * 5.0);
      if (lc.x < 0.5 && (inside ? cg > 0.93 : (rim0 > 0.62 || cg > 0.76))) discard;      // round 11 (DEC-CIN11-6): seen from under or inside a crown (the inner face of its shell) the gaps are few and the face is in shade: a roof of leaves with a few dapples, not a stipple of sky
    }
    float fd = 1.0 - smoothstep(70.0, 260.0, dC);                                  // fine detail fades with distance (it would only shimmer)
    float rim = 1.0 - abs(dot(N, V));
    // an open crown: the silhouette and, less, the face are broken by gaps; the gaps are fixed to the tree (world position), so they do not crawl when the camera moves
    float hole = vn3(vWp * 1.35 + seed * 29.0), open = look.z * 1.5 * rim * rim * rim * (1.0 - smoothstep(120.0, 300.0, dC));
    if (hole > 1.0 - open) discard;
    // round 9: past the leaf cards, the rim of a crown is scalloped by clusters of leaves (about a metre across) instead of the smooth edge of a lobed ball; the clusters are fixed to the tree (world position), and fade out far off
    { float sc = 0.6 * vn3(vWp * 0.95 + seed * 3.0) + 0.4 * vn3(vWp * 2.7 + seed * 11.0); if (rim > 0.45 && sc < (rim - 0.45) * 1.25 * (1.0 - smoothstep(160.0, 420.0, dC))) discard; }
    float cl = vn3(vWp * (0.52 / max(look.y, 0.5)) + seed * 13.0);                  // clusters of leaves, 2 m across
    float lf = vn3(vWp * 2.3 + seed * 5.0);                                          // leaves and twigs
    vec3 gn = vec3(vn3(vWp * 1.7 + 5.0), vn3(vWp * 1.7 + 19.0), vn3(vWp * 1.7 + 31.0)) - 0.5;
    N = normalize(N + gn * 0.7 * fd);
    vec3 green = mix(uSpA[sp], uSpB[sp], fract(seed * 7.31));
    vec3 bare = s2l(vec3(0.27, 0.22, 0.17)) * (0.8 + 0.4 * fract(seed * 3.7));
    col = mix(bare, green, smoothstep(0.35, 0.8, cover));
    float up = smoothstep(0.05, 0.95, vV);
    float shade = mix(0.78, 1.18, up) * (0.86 + 0.28 * mix(0.5, cl, 0.9)) * (0.93 + 0.14 * mix(0.5, lf, fd)) * (0.86 + 0.28 * vL);
    col *= shade * 1.04; if (inside) col *= 0.66; if (nearK > 0.01) col *= mix(1.0, lc.x > 0.5 ? (0.72 + 0.5 * lc.y) * (1.0 - 0.22 * lc.z) : 0.4, nearK);
    col *= mix(vec3(1.0), vec3(1.07, 1.05, 0.80), up * 0.45);                       // the lit top turns yellow-green, the inside of the crown blue-green
    col = mix(col, col * vec3(0.7, 0.66, 0.6), stripT * 0.6);
    trans = (1.0 - up * 0.5) * (0.25 + 0.75 * rim);
  }
  float sh = shadowAt(vWp); float ao = bark ? 0.82 : (0.5 + 0.5 * vV); ao = mix(ao, 1.0, rvS);       // round 9: a trunk in shade is lit by the sky and the ground round it (0.5 left it near black)
  vec3 c = lit(col, 0.95, 0.0, N, vWp, sh, ao);
  if (bark) c += col * vec3(0.48, 0.45, 0.40) * smoothstep(0.05, 1.2, sun.w) * (1.0 - 0.6 * sh);       // round 9: a trunk under its own crown is lit by the sky and by the sunlit ground round it (the lit() ambient alone gave about 18 of 255): in daylight only, and less where the sun reaches it
  if (!bark) { vec3 V2 = normalize(cam.xyz - vWp); float tb = pow(max(dot(V2, -sun.xyz), 0.0), 3.0); c += col * vec3(1.0, 0.93, 0.82) * sun.w * tb * trans * 0.32 * sh; float back = max(dot(-N, sun.xyz), 0.0); c += col * vec3(1.0, 0.95, 0.78) * sun.w * back * 0.30 * (0.35 + 0.65 * sh); }      // the sun through a thin leaf edge: only against the light
  o = vec4(fogged(c, vWp), 1.0);
}`;

// ---------------------------------------------------------------------------------------------------------------------------------------------------------- meshes
/** the two levels of crown mesh: (angular segments, rings): the near level is within 190 m of the camera (round 7: it was 11 x 6) */
export const NEAR_MESH = [16, 11], FAR_MESH = [12, 6];      // round 11 (DEC-CIN11-6): the far crown was 8 x 4 (an octagon for a silhouette, 64 triangles); 12 x 6 gives 144 triangles and a rim of 12 lobes
/** crown and trunk as a parametrised grid: attributes (angle, v, part); a trunk of two rings only at the high level */
export function treeMesh(nAng, nCrown, withTrunk) {
  const v = [], idx = [];
  const ring = (vv, part) => { const base = v.length / 3; for (let i = 0; i < nAng; i++) v.push(i / nAng, vv, part); return base; };
  const link = (r0, r1) => { for (let i = 0; i < nAng; i++) { const j = (i + 1) % nAng; idx.push(r0 + i, r0 + j, r1 + i, r0 + j, r1 + j, r1 + i); } };
  if (withTrunk) { let pr = -1; for (const t of TRUNK_RINGS) { const r = ring(t, 0); if (pr >= 0) link(pr, r); pr = r; } }
  let prev = -1;
  for (let k = 0; k <= nCrown; k++) { const r = ring(k / nCrown, 1); if (prev >= 0) link(prev, r); prev = r; }
  // close the crown top and underside with the first and last rings collapsing to the axis through the profile (rad -> 0 at v=0,1 for ellipsoids)
  return { verts: new Float32Array(v), idx: new Uint16Array(idx) };
}

/** the limbs as one mesh: `nb` tubes of `ns` segments round `na` sides; attributes (side 0..1, along 0..1, part 2 + limb); the vertex program bends each one from its seeded path (branchP) */
export function branchMesh(na, ns, nb) {
  const v = [], idx = []; for (let b = 0; b < nb; b++) { const base = v.length / 3; for (let k = 0; k <= ns; k++) for (let i = 0; i < na; i++) v.push(i / na, k / ns, 2 + b); for (let k = 0; k < ns; k++) for (let i = 0; i < na; i++) { const j = (i + 1) % na, r0 = base + k * na, r1 = base + (k + 1) * na; idx.push(r0 + i, r0 + j, r1 + i, r0 + j, r1 + j, r1 + i); } }
  return { verts: new Float32Array(v), idx: new Uint16Array(idx) };
}

export class VegGL {
  constructor(host, model, decals, trees, opts = {}) {
    this.host = host; this.R = host.R; this.gl = host.R.gl; this.model = model; this.decals = decals; this.trees = trees; this.dead = false; this.stats = { decalTris: decals.triangles, trees: trees.n, treesDrawn: 0, chunksNear: 0, chunksFar: 0, stateWrites: 0 };
    const gl = this.gl, R = this.R; this.wind = { dirX: 0, dirZ: 0, speed: 0, t: 0, share: 0 }; this.on = { ground: true, trees: true, overlay: false, visit: true, shell: false, feather: true, apron: true }; this.ground = opts.ground || null; this.shell = null; this.shellWhy = '';
    const units = gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS); if (units < 30) { TEX_STATE = units - 3; TEX_VISIT = units - 2; TEX_COV = units - 4; TEX_IDS = units - 5; } else { TEX_STATE = 28; TEX_VISIT = 29; TEX_COV = 27; TEX_IDS = 26; }
    const H = COMMON, made = [];
    try {
      const mk = (name, vs, fs) => { const p = R.prog(name, vs, fs); made.push(p); return p; };
      this.P = { decal: mk('veg-decal', H + DECAL_VS, H + DECAL_FS), tree: mk('veg-tree', H + TREE_VS, H + TREE_FS), shadow: mk('veg-tree-shadow', H + TREE_SHADOW_VS, TREE_SHADOW_FS), apron: mk('veg-apron', H + APRON_VS, H + APRON_FS) };
      R.finishProgs();
    } catch (e) {
      // a program that failed to compile or link stays in the renderer's list, and the renderer's own check of the list would then fail for every layer that starts after this one: take ours out
      if (Array.isArray(R.progs)) for (const p of made) { const i = R.progs.indexOf(p); if (i >= 0) R.progs.splice(i, 1); }
      for (const p of made) { try { gl.deleteProgram(p); } catch { /* gone */ } }
      throw e;
    }
    const set = (p, f) => { gl.useProgram(p); f(p); };
    for (const k of ['decal', 'tree', 'shadow']) set(this.P[k], p => { const l = gl.getUniformLocation(p, 'uVegState'); if (l) gl.uniform1i(l, TEX_STATE); });
    set(this.P.decal, p => { const l = gl.getUniformLocation(p, 'uVisit'); if (l) gl.uniform1i(l, TEX_VISIT); const c = gl.getUniformLocation(p, 'uCov'); if (c) gl.uniform1i(c, TEX_COV); const d = gl.getUniformLocation(p, 'uIds'); if (d) gl.uniform1i(d, TEX_IDS); });
    this.U = { decal: Object.fromEntries(['uT', 'uGrid', 'uOverlay', 'uVisitOn', 'uTierCol', 'uCovG', 'uIdG'].map(n => [n, gl.getUniformLocation(this.P.decal, n)])), tree: Object.fromEntries(['uFar', 'uTrunk', 'uSpA', 'uSpB', 'uSpC', 'uWind', 'uSway', 'uReveal', 'uNearBranch'].map(n => [n, gl.getUniformLocation(this.P.tree, n)])), shadow: Object.fromEntries(['uFar', 'uTrunk', 'uSpC', 'uWind', 'uSway', 'uNearBranch', 'uReveal'].map(n => [n, gl.getUniformLocation(this.P.shadow, n)])) };
    const buf = (target, data, usage = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, data, usage); return b; };
    this.mem = 0;
    // ground cover
    this.B = { decal: buf(gl.ARRAY_BUFFER, decals.verts), tree: buf(gl.ARRAY_BUFFER, trees.data) }; this.mem += decals.verts.byteLength + trees.data.byteLength;
    try { const w = R.w, T = w && w.T; if (T && T.W) { const ap = buildApron(T.W, T.H, (x, z) => T.h(x, z)); this.apron = { tris: ap.tris, W: T.W, H: T.H }; this.B.apron = buf(gl.ARRAY_BUFFER, ap.verts); this.B.apronI = buf(gl.ELEMENT_ARRAY_BUFFER, ap.idx); this.mem += ap.verts.byteLength + ap.idx.byteLength; } } catch (e) { console.warn('vegetation: no apron', e); this.apron = null; }      // round 11 (DEC-CIN11-5)
    this.V = {}; this.V.decal = gl.createVertexArray(); gl.bindVertexArray(this.V.decal); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.decal); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0);
    if (this.apron) { this.V.apron = gl.createVertexArray(); gl.bindVertexArray(this.V.apron); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.apron); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 12, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.B.apronI); gl.bindVertexArray(null); }
    // trees: two levels
    this.mesh = { near: treeMesh(NEAR_MESH[0], NEAR_MESH[1], true), far: treeMesh(FAR_MESH[0], FAR_MESH[1], false), branch: branchMesh(BRANCH_MESH[0], BRANCH_MESH[1], BRANCH_COUNT) }; this.M = {};
    for (const k of ['near', 'far', 'branch']) {
      const me = this.mesh[k], vao = gl.createVertexArray(); gl.bindVertexArray(vao);
      const vb = buf(gl.ARRAY_BUFFER, me.verts), ib = buf(gl.ELEMENT_ARRAY_BUFFER, me.idx); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 12, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.B.tree); for (const [loc, n, off] of [[1, 4, 0], [2, 4, 16], [3, 1, 32]]) { gl.enableVertexAttribArray(loc); gl.vertexAttribDivisor(loc, 1); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, TREE_STRIDE * 4, off); }
      this.M[k] = { vao, vb, ib, n: me.idx.length }; this.mem += me.verts.byteLength + me.idx.byteLength;
    }
    gl.bindVertexArray(null);
    // textures: per-unit state, first-visit table
    this.rows = Math.max(1, Math.ceil((model.units.length + 1) * STATE_K / STATE_TEX_W)); this.stateBuf = new Float32Array(STATE_TEX_W * this.rows * 4);
    this.tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + TEX_STATE); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, STATE_TEX_W, this.rows);
    for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    this.mem += this.stateBuf.byteLength;
    this.visitTex = null; this.grid = null; this.tq = null; this.choicesKey = null; this.cov = opts.coverage || null; this.covTex = null; if (this.cov) this._makeCoverage(); this.ids = opts.groundIds || null; this.idsTex = null; if (this.ids) this._makeIds();
    this.spA = new Float32Array(24 * 3); this.spB = new Float32Array(24 * 3); this.spC = new Float32Array(24 * 3); model.speciesList.forEach((n, i) => this.spC.set(SPECIES_LOOK[n] || DEFAULT_LOOK, i * 3)); const lin = c => c.map(v => Math.pow(Math.max(0, v), 2.2)); model.speciesList.forEach((n, i) => { const c = model.species[n].color; this.spA.set(lin(c[0]), i * 3); this.spB.set(lin(c[1]), i * 3); });
    this.tierCol = new Float32Array([0.30, 0.78, 0.38, 0.95, 0.72, 0.18, 0.62, 0.36, 0.86, 0.60, 0.60, 0.60].map(v => Math.pow(v, 2.2)));
    // the colour of a woodlot seen from above: the mean of its species' mid colours (the data's shares), sRGB; the leaf cover mixes it with bare crowns at each time
    this.canopy = new Float32Array((model.units.length + 1) * 3);
    model.units.forEach((u, i) => { if (!u.woods) return; let w = 0, c = [0, 0, 0]; for (const [n, share] of Object.entries(u.woods.species)) { const sp = model.species[n]; if (!sp) continue; for (let k = 0; k < 3; k++) c[k] += share * (sp.color[0][k] + sp.color[1][k]) / 2; w += share; } for (let k = 0; k < 3; k++) this.canopy[i * 3 + k] = w ? c[k] / w : [0.2, 0.34, 0.13][k]; });
    this.vp = new Float32Array(16); this.view = new Float32Array(16); this.proj = new Float32Array(16); this.planes = new Float32Array(24);
    gl.activeTexture(gl.TEXTURE0);
    if (opts.shell) this.enableShell(true);
  }

  /** round 8: the canopy reveal of this frame (reveal.mjs revealState): { x, z, r, w }; w 0 draws none */
  setReveal(r) { this.reveal = r || { x: 0, z: 0, r: 1, w: 0 }; }

  /** the wind of this frame (wind.mjs swayUniforms): the trees and the standing crop sway in it; zeros draw none */
  setWind(u) { this.wind = u || { dirX: 0, dirZ: 0, speed: 0, t: 0, share: 0 }; }

  /** writes the per-unit state texture for the quantised minute and the choices (only when either changed) */
  setTime(tq, choices, key) {
    if (tq === this.tq && key === this.choicesKey) return false; this.tq = tq; this.choicesKey = key; const gl = this.gl, b = this.stateBuf, M = this.model;
    for (let i = 0; i < M.units.length; i++) packUnitState(M, M.units[i], tq, choices, this.canopy, b, i * STATE_K * 4, i * 3);
    // the witness trees share the last pseudo-unit: full leaf
    const w = M.units.length * STATE_K * 4; if (w + STATE_K * 4 <= b.length) { b.fill(0, w, w + STATE_K * 4); b[w + 9] = 1; b[w + 16] = 1; }
    gl.activeTexture(gl.TEXTURE0 + TEX_STATE); gl.bindTexture(gl.TEXTURE_2D, this.tex); unpackPlain(gl); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, STATE_TEX_W, this.rows, gl.RGBA, gl.FLOAT, b); gl.activeTexture(gl.TEXTURE0); this.stats.stateWrites++; return true;
  }

  /** the trees drawn again after a choice that changes them (the understory reading of CF-VEG-UNDER): the buffer every tree mesh reads is rewritten and the chunk lists are those of the new set; nothing else is touched */
  setTrees(trees) {
    const gl = this.gl; gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.tree); gl.bufferData(gl.ARRAY_BUFFER, trees.data, gl.STATIC_DRAW);
    this.mem += trees.data.byteLength - this.trees.data.byteLength; this.trees = trees; this.stats.trees = trees.n;
  }

  /** round 10 (coverage.mjs): the raster of the ground cover's outlines, R8, linear, on its own unit; the decal program reads it for the feather */
  _makeCoverage() {
    const gl = this.gl, c = this.cov; this.covTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + TEX_COV); gl.bindTexture(gl.TEXTURE_2D, this.covTex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R8, c.nx, c.nz);
    for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    unpackPlain(gl); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, c.nx, c.nz, gl.RED, gl.UNSIGNED_BYTE, c.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0); this.mem += c.tex.byteLength;
  }

  /** software-GL review 2026-12-24, D4 (coverage.mjs buildGroundIds): which ground is on top at each 4 m cell, R16UI, nearest, on its own unit; the decal program reads the grounds round a fragment from it to blend a seam toward the neighbour's colour */
  _makeIds() {
    const gl = this.gl, d = this.ids; this.idsTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + TEX_IDS); gl.bindTexture(gl.TEXTURE_2D, this.idsTex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R16UI, d.nx, d.nz);
    for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    unpackPlain(gl); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, d.nx, d.nz, gl.RED_INTEGER, gl.UNSIGNED_SHORT, d.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0); this.mem += d.tex.byteLength;
  }

  /** the table of first visits (grid from plan.mjs): uploaded whole when the plan is done (or on a refresh while it runs) */
  setVisit(grid) {
    const gl = this.gl; this.grid = grid;
    if (!this.visitTex) { this.visitTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + TEX_VISIT); gl.bindTexture(gl.TEXTURE_2D, this.visitTex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R32F, grid.nx, grid.nz); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); this.mem += grid.nx * grid.nz * 4; }
    gl.activeTexture(gl.TEXTURE0 + TEX_VISIT); gl.bindTexture(gl.TEXTURE_2D, this.visitTex); unpackPlain(gl); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, grid.nx, grid.nz, gl.RED, gl.FLOAT, grid.visit); gl.activeTexture(gl.TEXTURE0);
  }

  /**
   * Switches the standing crop near the camera (shell.mjs) on or off. The first time it is switched on its program is made; a driver that refuses it leaves the crop off, the reason is kept
   * (shellWhy, shown in the panel) and nothing else of the layer is touched.
   */
  enableShell(v) {
    if (!v) { this.on.shell = false; return true; }
    if (this.shell === false) return false;
    if (!this.shell) this.shell = this._makeShell();
    this.on.shell = !!this.shell; return !!this.shell;
  }
  _makeShell() {
    const gl = this.gl, R = this.R; let p = null;
    const refuse = why => { this.shellWhy = why; if (p) { if (Array.isArray(R.progs)) { const i = R.progs.indexOf(p); if (i >= 0) R.progs.splice(i, 1); } try { gl.deleteProgram(p); } catch { /* gone */ } } return false; };
    if (!this.ground) return refuse('the size of the loaded ground was not given');
    try {
      p = R.prog('veg-shell', COMMON + SHELL_VS, COMMON + SHELL_FS);
      // the renderer's own check of its list throws (and logs) for a program that does not link: look at ours first, and keep the driver's words
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { const log = [gl.getProgramInfoLog && gl.getProgramInfoLog(p), p.v && gl.getShaderInfoLog && gl.getShaderInfoLog(p.v), p.f && gl.getShaderInfoLog && gl.getShaderInfoLog(p.f)].filter(Boolean).join(' | '); return refuse('the graphics driver did not accept the program' + (log ? ': ' + String(log).replace(/\s+/g, ' ').slice(0, 300) : '')); }
      R.finishProgs();
    } catch (e) { return refuse('the program could not be made: ' + (e && e.message)); }
    gl.useProgram(p); const loc = n => gl.getUniformLocation(p, n), l0 = loc('uVegState'), l1 = loc('uVisit'), l2 = loc('uCov'); if (l0) gl.uniform1i(l0, TEX_STATE); if (l1) gl.uniform1i(l1, TEX_VISIT); if (l2) gl.uniform1i(l2, TEX_COV);
    const data = buildShellChunks(this.decals, this.model.units, this.ground);
    const cache = new ChunkCache(SHELL.cache, ci => this._makeChunk(data, ci), e => this._dropChunk(e));
    this.shellWhy = '';
    return { P: p, U: Object.fromEntries(['uT', 'uGrid', 'uVisitOn', 'uRange', 'uLayers', 'uWind', 'uSway', 'uCovG'].map(n => [n, loc(n)])), data, cache };
  }
  _makeChunk(data, ci) {
    const gl = this.gl, verts = refineChunk(this.decals, data, ci, SHELL.maxEdge), vao = gl.createVertexArray(), buf = gl.createBuffer();
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0); gl.bindVertexArray(null);
    this.mem += verts.byteLength; return { vao, buf, n: verts.length / 4, bytes: verts.byteLength, used: 0 };
  }
  _dropChunk(e) { const gl = this.gl; try { gl.deleteVertexArray(e.vao); gl.deleteBuffer(e.buf); } catch { /* gone */ } this.mem -= e.bytes; }
  _drawShell(gl, cam, tMin) {
    const sh = this.shell, st = this.stats, planes = this.planes; st.shellChunks = 0; st.shellTris = 0;
    const list = selectShellChunks(sh.data, cam.x, cam.z, SHELL.range + 30, (cx, cz, r) => sphereInFrustum(planes, cx, 20, cz, r + 60)), keep = new Set(list);
    if (list.length) {
      const U = sh.U, g = this.grid; gl.useProgram(sh.P); gl.uniform1f(U.uT, tMin); gl.uniform1f(U.uVisitOn, this.on.visit && g ? 1 : 0); gl.uniform1f(U.uRange, SHELL.range); gl.uniform1f(U.uLayers, SHELL.layers); const wd = this.wind; gl.uniform4f(U.uWind, wd.dirX, wd.dirZ, wd.speed, wd.t); gl.uniform1f(U.uSway, wd.share);
      gl.uniform4f(U.uGrid, g ? g.x0 : 0, g ? g.z0 : 0, g ? 1 / (g.nx * g.cell) : 1, g ? 1 / (g.nz * g.cell) : 1);
      const cv = this.cov && this.covTex && this.on.feather !== false ? this.cov : null; if (cv) { gl.activeTexture(gl.TEXTURE0 + TEX_COV); gl.bindTexture(gl.TEXTURE_2D, this.covTex); gl.uniform4f(U.uCovG, cv.x0, cv.z0, 1 / cv.W, 1 / cv.H); } else gl.uniform4f(U.uCovG, 0, 0, 0, 0);
      let allow = SHELL.buildsPerFrame;
      for (const ci of list) {
        const had = sh.cache.map.has(ci), e = sh.cache.get(ci, allow); if (!e) continue; if (!had) allow--;
        gl.bindVertexArray(e.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, e.n, SHELL.layers); st.shellChunks++; st.shellTris += (e.n / 3) * SHELL.layers;
      }
    }
    sh.cache.trim(keep);
  }

  _view(cam, aspect) {
    const cp = Math.cos(cam.pitch), eye = [cam.x, cam.y, cam.z], ctr = [cam.x + Math.sin(cam.yaw) * cp, cam.y + Math.sin(cam.pitch), cam.z + Math.cos(cam.yaw) * cp];
    lookAt(eye, ctr, [0, 1, 0], this.view); perspective(cam.fov, aspect, cam.near, cam.far, this.proj); mul(this.proj, this.view, this.vp); frustumPlanes(this.vp, this.planes);
  }

  scene(gl, R, cam, tMin) {
    if (this.dead) return; const o = this.on, st = this.stats; st.treesDrawn = 0; st.chunksNear = st.chunksFar = 0; st.treesNear = st.treesFar = 0; st.treeTris = 0;
    gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.depthMask(true); gl.disable(gl.BLEND);
    gl.activeTexture(gl.TEXTURE0 + TEX_STATE); gl.bindTexture(gl.TEXTURE_2D, this.tex); if (this.visitTex) { gl.activeTexture(gl.TEXTURE0 + TEX_VISIT); gl.bindTexture(gl.TEXTURE_2D, this.visitTex); }
    const aspect = R.W > 0 && R.H > 0 ? R.W / R.H : 1.6; this._view(cam, aspect); const planes = this.planes;
    if (o.apron !== false && this.apron && !o.overlay) { const P = this.P.apron; gl.useProgram(P); gl.bindVertexArray(this.V.apron); gl.drawElements(gl.TRIANGLES, this.apron.tris * 3, gl.UNSIGNED_INT, 0); gl.bindVertexArray(null); st.apronTris = this.apron.tris; }      // round 11 (DEC-CIN11-5): the ground beyond the loaded ground, before the ground cover
    if (o.ground && this.decals.triangles) {
      const P = this.P.decal, U = this.U.decal; gl.useProgram(P); gl.uniform1f(U.uT, tMin); gl.uniform1f(U.uOverlay, o.overlay ? 1 : 0); gl.uniform1f(U.uVisitOn, o.visit && this.grid ? 1 : 0); gl.uniform3fv(U.uTierCol, this.tierCol);
      const g = this.grid; gl.uniform4f(U.uGrid, g ? g.x0 : 0, g ? g.z0 : 0, g ? 1 / (g.nx * g.cell) : 1, g ? 1 / (g.nz * g.cell) : 1);
      const cv = this.cov && this.covTex && this.on.feather !== false ? this.cov : null; if (cv) { gl.activeTexture(gl.TEXTURE0 + TEX_COV); gl.bindTexture(gl.TEXTURE_2D, this.covTex); gl.uniform4f(U.uCovG, cv.x0, cv.z0, 1 / cv.W, 1 / cv.H); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); } else gl.uniform4f(U.uCovG, 0, 0, 0, 0);
      const sm = this.ids && this.idsTex && this.on.feather !== false && !o.overlay ? this.ids : null; if (sm) { gl.activeTexture(gl.TEXTURE0 + TEX_IDS); gl.bindTexture(gl.TEXTURE_2D, this.idsTex); gl.uniform4f(U.uIdG, sm.x0, sm.z0, 1 / sm.cell, 1); } else gl.uniform4f(U.uIdG, 0, 0, 0, 0);       // the seam blend goes with the feather switch and is off while the tier overlay paints the polygons exactly
      gl.bindVertexArray(this.V.decal); gl.drawArrays(gl.TRIANGLES, 0, this.decals.triangles * 3); if (cv) gl.disable(gl.BLEND);
      if (o.shell && this.shell && !o.overlay) this._drawShell(gl, cam, tMin);       // the standing crop near the camera, over the ground cover (not while the tier overlay paints the ground)
    }
    if (o.trees && this.trees.n) {
      const rv = this.reveal || { x: 0, z: 0, r: 1, w: 0 }, sel = selectChunks(this.trees, cam.x, cam.z, 190, 2300, (cx, cz, r) => sphereInFrustum(planes, cx, 40, cz, r * 1.2 + 60));
      const P = this.P.tree, U = this.U.tree; gl.useProgram(P); gl.uniform3fv(U.uSpA, this.spA); gl.uniform3fv(U.uSpB, this.spB); gl.uniform3fv(U.uSpC, this.spC); const wd = this.wind; gl.uniform4f(U.uWind, wd.dirX, wd.dirZ, wd.speed, wd.t); gl.uniform1f(U.uSway, wd.share);
      gl.uniform4f(U.uReveal, rv.x, rv.z, rv.r, rv.w); gl.uniform1f(U.uNearBranch, NEAR_BRANCH_M); st.branchTris = 0; const rc = CHUNK_M * 0.75;
      for (const [lvl, list] of [['near', sel.near], ['far', sel.far]]) {
        if (!list.length) continue; gl.uniform1f(U.uFar, lvl === 'far' ? 1 : 0); gl.uniform1f(U.uTrunk, lvl === 'near' ? 1 : 0); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.tree);
        for (const ci of list) {
          const c = this.trees.chunks[ci], base = c.off * TREE_STRIDE * 4;
          // the limbs (round 8) are drawn for a chunk only if some tree of it can be within NEAR_BRANCH_M of the eye
          for (const mk of lvl === 'near' ? (Math.hypot(c.cx - cam.x, c.cz - cam.z) - rc < NEAR_BRANCH_M ? ['near', 'branch'] : ['near']) : ['far']) {
            const M = this.M[mk]; gl.bindVertexArray(M.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.tree); for (const [loc, n, off] of [[1, 4, 0], [2, 4, 16], [3, 1, 32]]) gl.vertexAttribPointer(loc, n, gl.FLOAT, false, TREE_STRIDE * 4, base + off);
            gl.drawElementsInstanced(gl.TRIANGLES, M.n, gl.UNSIGNED_SHORT, 0, c.n); st.treeTris += c.n * (M.n / 3); if (mk === 'branch') st.branchTris += c.n * (M.n / 3);
          }
          st.treesDrawn += c.n; if (lvl === 'near') st.treesNear += c.n; else st.treesFar += c.n;
        }
        if (lvl === 'near') st.chunksNear = list.length; else st.chunksFar = list.length;
      }
    }
    gl.bindVertexArray(null); gl.activeTexture(gl.TEXTURE0);
  }

  shadow(gl, cascade, R, cam) {
    if (this.dead || !this.on.trees || !this.trees.n) return;
    const sel = selectChunks(this.trees, cam.x, cam.z, 420, 420, null); if (!sel.near.length) return;      // the chunks within 420 m of the camera cast shadows (all go into the near list)
    gl.activeTexture(gl.TEXTURE0 + TEX_STATE); gl.bindTexture(gl.TEXTURE_2D, this.tex);
    const P = this.P.shadow, U = this.U.shadow; gl.useProgram(P); gl.uniform1f(U.uFar, 1); gl.uniform1f(U.uTrunk, 0); gl.uniform3fv(U.uSpC, this.spC); const wd = this.wind; gl.uniform4f(U.uWind, wd.dirX, wd.dirZ, wd.speed, wd.t); gl.uniform1f(U.uSway, wd.share); const rv = this.reveal || { x: 0, z: 0, r: 1, w: 0 }; gl.uniform4f(U.uReveal, rv.x, rv.z, rv.r, rv.w); const M = this.M.far; gl.bindVertexArray(M.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.tree);
    for (const ci of sel.near) { const c = this.trees.chunks[ci], base = c.off * TREE_STRIDE * 4; for (const [loc, n, off] of [[1, 4, 0], [2, 4, 16], [3, 1, 32]]) gl.vertexAttribPointer(loc, n, gl.FLOAT, false, TREE_STRIDE * 4, base + off); gl.drawElementsInstanced(gl.TRIANGLES, M.n, gl.UNSIGNED_SHORT, 0, c.n); }
    gl.bindVertexArray(null); gl.activeTexture(gl.TEXTURE0);
  }

  destroy() {
    if (this.dead) return; this.dead = true; const gl = this.gl;
    try {
      for (const b of Object.values(this.B)) gl.deleteBuffer(b); for (const k of ['near', 'far', 'branch']) { gl.deleteBuffer(this.M[k].vb); gl.deleteBuffer(this.M[k].ib); gl.deleteVertexArray(this.M[k].vao); } gl.deleteVertexArray(this.V.decal);
      if (this.shell) { this.shell.cache.clear(); gl.deleteProgram(this.shell.P); this.shell = null; }
      for (const p of Object.values(this.P)) gl.deleteProgram(p); gl.deleteTexture(this.tex); if (this.visitTex) gl.deleteTexture(this.visitTex); if (this.covTex) gl.deleteTexture(this.covTex);
    } catch (e) { console.warn('vegetation teardown', e); }
  }
}

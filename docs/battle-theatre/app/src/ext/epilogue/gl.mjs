// Draws the epilogue scene of 19 November 1863 into the theatre's WebGL2 scene through the renderer's hook (host.addSceneHook): the crowd, one figure to a person and never capped, the figures on the
// platform, the deck and (when a scenario says so) the graves. Everything drawn is a function of the clock, the camera and the layout (ext/epilogue/index.mjs): no random number, no wall clock.
// The figures are a low-poly stand-in of seven parts (legs or skirt, coat with arms, head, headwear, a crutch), flat-shaded. Their dress is the dress of the person: each figure carries the row of the dress table
// (data/epilogue-dress.json, baked from the person's own kit manifest through the battle figures' outfit resolution: figures3d/epilogue-dress.mjs) and the shader reads coat, trousers or skirt, headwear and its form,
// shoes, drapes (shawl, cloak, overcoat), a sling, a crutch, gloves, belt and cartridge box from it. A procedural drawing, marked as such in the panel; the forms are stand-ins, the colours tuning values (F-COLOUR-RGB).
// WebGL2 only: on WebGPU nothing here draws (the panel says so).
const HID = 'const vec4 HID = vec4(2.0, 2.0, 2.0, 1.0);';
const N8 = 8;
const DRESS_UNIT = 13;                                    // the texture unit of the dress table (the renderer's own passes use 0 to 11 and 15; the vegetation module the top units)

// ---- the figure mesh, in units of the figure's height: x, y, z and the part (0 legs or skirt, 1 coat, 2 head, 3 headwear)
export function figureMesh() {
  const V = [], I = [];
  const ring = (y, rx, rz, part, n = N8, cx = 0) => { const b = V.length; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI; V.push([cx + Math.sin(a) * rx, y, Math.cos(a) * rz, part]); } return b; };
  const band = (a, b, n = N8) => { for (let i = 0; i < n; i++) { const j = (i + 1) % n; I.push(a + i, b + i, b + j, a + i, b + j, a + j); } };
  const cap = (r, y, part, up, n = N8, cx = 0) => { const c = V.length; V.push([cx, y, 0, part]); for (let i = 0; i < n; i++) { const j = (i + 1) % n; if (up) I.push(c, r + j, r + i); else I.push(c, r + i, r + j); } };
  const legs = [ring(0.0, 0.085, 0.085, 0), ring(0.27, 0.095, 0.095, 0), ring(0.50, 0.105, 0.105, 0)];
  band(legs[0], legs[1]); band(legs[1], legs[2]); cap(legs[0], 0.0, 0, false);
  const coat = [ring(0.50, 0.125, 0.085, 1), ring(0.66, 0.135, 0.090, 1), ring(0.80, 0.150, 0.085, 1), ring(0.835, 0.075, 0.060, 1)];
  band(coat[0], coat[1]); band(coat[1], coat[2]); band(coat[2], coat[3]);
  for (const sx of [-1, 1]) { const x = sx * 0.168, a = [ring(0.79, 0.040, 0.040, 1, 6, x), ring(0.62, 0.034, 0.034, 1, 6, x), ring(0.49, 0.030, 0.030, 1, 6, x)]; band(a[0], a[1], 6); band(a[1], a[2], 6); cap(a[2], 0.49, 1, false, 6, x); }
  const head = [ring(0.840, 0.050, 0.050, 2), ring(0.885, 0.074, 0.076, 2), ring(0.935, 0.074, 0.076, 2), ring(0.975, 0.050, 0.050, 2)];
  band(head[0], head[1]); band(head[1], head[2]); band(head[2], head[3]); cap(head[3], 0.998, 2, true);
  const hat = [ring(0.945, 0.110, 0.110, 3), ring(0.952, 0.080, 0.080, 3), ring(1.02, 0.074, 0.074, 3)];
  band(hat[0], hat[1]); band(hat[1], hat[2]); cap(hat[2], 1.02, 3, true);
  const cr = [ring(0.0, 0.011, 0.011, 4, 4, 0.27), ring(0.80, 0.014, 0.014, 4, 4, 0.19)]; band(cr[0], cr[1], 4);       // a crutch at the right side (part 4): drawn only for a person whose dress row has one
  return { verts: new Float32Array(V.flat()), idx: new Uint16Array(I) };
}
// the same figure with fewer faces for the figures beyond the near radius (one figure still stands for one person: nothing is removed, only faces): legs, coat, head and hat in one band each
export function figureMeshFar() {
  const V = [], I = [], n = 6;
  const ring = (y, rx, rz, part) => { const b = V.length; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI; V.push([Math.sin(a) * rx, y, Math.cos(a) * rz, part]); } return b; };
  const band = (a, b) => { for (let i = 0; i < n; i++) { const j = (i + 1) % n; I.push(a + i, b + i, b + j, a + i, b + j, a + j); } };
  const top = (r, y, part) => { const c = V.length; V.push([0, y, 0, part]); for (let i = 0; i < n; i++) I.push(c, r + (i + 1) % n, r + i); };
  const l0 = ring(0, 0.09, 0.09, 0), l1 = ring(0.5, 0.105, 0.105, 0); band(l0, l1);
  const c0 = ring(0.5, 0.13, 0.09, 1), c1 = ring(0.82, 0.15, 0.09, 1); band(c0, c1);
  const h0 = ring(0.84, 0.07, 0.072, 2), h1 = ring(0.96, 0.07, 0.072, 2); band(h0, h1);
  const t0 = ring(0.945, 0.10, 0.10, 3), t1 = ring(1.02, 0.074, 0.074, 3); band(t0, t1); top(t1, 1.02, 3);
  return { verts: new Float32Array(V.flat()), idx: new Uint16Array(I) };
}
export const BOX = (() => { // a unit box, base on y = 0, centred on x and z
  const v = [], i = [], f = (a, b, c, d) => { const k = v.length / 3; v.push(...a, ...b, ...c, ...d); i.push(k, k + 1, k + 2, k, k + 2, k + 3); };
  const x0 = -.5, x1 = .5, z0 = -.5, z1 = .5;
  f([x0, 0, z1], [x1, 0, z1], [x1, 1, z1], [x0, 1, z1]); f([x1, 0, z0], [x0, 0, z0], [x0, 1, z0], [x1, 1, z0]); f([x1, 0, z1], [x1, 0, z0], [x1, 1, z0], [x1, 1, z1]);
  f([x0, 0, z0], [x0, 0, z1], [x0, 1, z1], [x0, 1, z0]); f([x0, 1, z1], [x1, 1, z1], [x1, 1, z0], [x0, 1, z0]);
  return { verts: new Float32Array(v), idx: new Uint16Array(i) };
})();

const FIG_VS = /* glsl */`${HID}
layout(location=0) in vec4 mv; layout(location=1) in vec4 a1; layout(location=2) in vec4 a2;
uniform float uT; uniform vec2 uDeck; uniform vec3 uLod; uniform sampler2D uDress;      // uLod: the near radius (m), the ground height under the eye, the mode (0 every figure, 1 near figures only, 2 far figures only)
out vec3 vWp; out vec3 vLoc; flat out vec4 vInfo; flat out float vSit; flat out float vRow;
void main() {
  int code = int(a1.w + 0.5); int kind = code & 15; int row = ((code >> 4) & 31) | ((code >> 11) << 5); bool sit = (code & 512) != 0;
  if (uT < a2.z) { gl_Position = HID; vWp = vec3(0.0); vLoc = vec3(0.0); vInfo = vec4(0.0); vSit = 0.0; vRow = 0.0; return; }        // nobody is on the grounds before the time of their own arrival
  float k = a2.w > 0.0 ? clamp((uT - a2.z) / a2.w, 0.0, 1.0) : 1.0; k = k * k * (3.0 - 2.0 * k);
  vec2 pos = mix(a2.xy, a1.xy, k); bool walking = k > 0.001 && k < 0.999;
  if (uLod.z > 0.5) { float dh = length(pos - cam.xz), dv = max(cam.y - uLod.y, 0.0), near = length(vec2(dh, dv)) < uLod.x ? 1.0 : 0.0; if ((uLod.z < 1.5) != (near > 0.5)) { gl_Position = HID; vWp = vec3(0.0); vLoc = vec3(0.0); vInfo = vec4(0.0); vSit = 0.0; vRow = 0.0; return; } }
  vec4 c0 = texelFetch(uDress, ivec2(0, row), 0), c2 = texelFetch(uDress, ivec2(2, row), 0), c3 = texelFetch(uDress, ivec2(3, row), 0);
  int cut = int(c0.a * 255.0 + 0.5), shape = int(c2.a * 255.0 + 0.5), bits = int(c3.a * 255.0 + 0.5); bool skirt = (cut & 4) != 0;
  int part = int(mv.w + 0.5);
  if (part == 4 && (bits & 16) == 0) { gl_Position = HID; vWp = vec3(0.0); vLoc = vec3(0.0); vInfo = vec4(0.0); vSit = 0.0; vRow = 0.0; return; }       // no crutch
  float seed = hsh(uint(gl_InstanceID) * 7u + uint(code) * 131u + 3u);
  float H = 1.70 * (0.95 + 0.10 * seed); if (kind == 3) H *= 0.72; if (kind == 1 || kind == 2) H *= 0.94;
  vec3 p = mv.xyz; vLoc = mv.xyz;
  if (part == 0 && skirt) { p.xz *= mix(2.2, 1.0, smoothstep(0.0, 0.5, p.y)); }            // a long skirt
  if (part == 1) { p.x *= skirt ? 0.85 : 1.0; if ((bits & 2) != 0) p.xz *= 1.10; else if ((bits & 4) != 0) p.xz *= 1.04; }       // a cloak and an overcoat stand off the body
  if (part == 3) {
    if (shape == 1) { p.xz *= 1.05; p.y = 0.945 + (p.y - 0.945) * 0.5; } else if (shape == 2) { p.xz *= 1.08; p.y = 0.945 + (p.y - 0.945) * 0.62; }
    else if (shape == 3) { p.y = 0.945 + (p.y - 0.945) * 0.4; p.xz *= 0.9; } else if (shape == 4) { p.y = 0.945 + (p.y - 0.945) * 0.55; p.xz *= 0.92; } else if (shape == 5) { p.xz *= 1.12; p.y = 0.945 + (p.y - 0.945) * 0.95; }
  }
  if (sit) { p.y = p.y < 0.5 ? p.y * 0.5 : p.y - 0.25; }
  float bob = walking ? 0.012 * abs(sin(uT * 60.0 * 1.9 + seed * 6.28)) : 0.0;
  float gy = (code & 1024) != 0 ? uDeck.x + uDeck.y : hAt(pos.x, pos.y);        // a figure of the platform stands on the deck: its base height and the height of the deck
  float c = cos(a1.z), s = sin(a1.z); vec3 l = p * H; vec3 w = vec3(pos.x + l.x * c + l.z * s, gy + l.y + bob * H, pos.y - l.x * s + l.z * c);
  vWp = w; vInfo = vec4(float(kind), 0.0, mv.w, seed); vRow = float(row); vSit = sit ? 1.0 : 0.0; gl_Position = vp * vec4(w, 1.0);
}`;
const FIG_FS = /* glsl */`
in vec3 vWp; in vec3 vLoc; flat in vec4 vInfo; flat in float vSit; flat in float vRow; uniform sampler2D uDress; out vec4 o;
vec3 s2l(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
vec3 skin(float v) { return v < 2.5 ? vec3(0.78, 0.60, 0.48) : v < 5.5 ? vec3(0.66, 0.50, 0.40) : vec3(0.52, 0.38, 0.30); }
void main() {
  int kind = int(vInfo.x + 0.5); int part = int(vInfo.z + 0.5); float seed = vInfo.w; int row = int(vRow + 0.5); float y = vLoc.y, ax = abs(vLoc.x);
  vec3 N = normalize(cross(dFdx(vWp), dFdy(vWp))); if (dot(N, normalize(cam.xyz - vWp)) < 0.0) N = -N;
  vec4 t0 = texelFetch(uDress, ivec2(0, row), 0), t1 = texelFetch(uDress, ivec2(1, row), 0), t3 = texelFetch(uDress, ivec2(3, row), 0), t4 = texelFetch(uDress, ivec2(4, row), 0);
  int cut = int(t0.a * 255.0 + 0.5), bits = int(t3.a * 255.0 + 0.5), hand = int(t4.a * 255.0 + 0.5); bool skirt = (cut & 4) != 0; int len = cut & 3;
  float tone = 0.93 + 0.14 * fract(seed * 17.0);                                          // the lot of the cloth: a small tuning variation from the person's seed (procedural)
  vec3 coat = t0.rgb * tone, drape = t3.rgb * tone, alb;
  if (part == 2) { alb = skin(fract(seed * 3.7) * 8.0); if (kind == 5 && fract(seed * 13.0) < 0.3) alb = vec3(0.80, 0.78, 0.72); }        // some of the wounded carry a bandage on the head (procedural)
  else if (part == 3) { vec4 t2 = texelFetch(uDress, ivec2(2, row), 0); int shape = int(t2.a * 255.0 + 0.5); alb = t2.rgb; if ((shape == 1 || shape == 2) && y < 0.955) alb = texelFetch(uDress, ivec2(5, row), 0).rgb; }
  else if (part == 4) alb = vec3(0.415, 0.29, 0.18);                                                   // the wood of a crutch
  else if (part == 0) {
    alb = skirt ? coat : t1.rgb * tone;
    if (!skirt && ((len == 2 && y > 0.36) || (len == 1 && y > 0.44))) alb = coat;                      // the skirts of a frock coat and of a sack coat over the thighs
    if ((bits & 4) != 0 && y > 0.33) alb = drape; if ((bits & 2) != 0 && y > 0.20) alb = drape;     // an overcoat and a cloak to the knee
    if (!skirt) { float hy = vWp.y - hAt(vWp.x, vWp.z); if (hy < 0.09 || (vSit > 0.5 && y < 0.07)) alb = t4.rgb; }            // shoes
  } else {
    alb = coat;
    if ((bits & 1) != 0 && y > 0.70) alb = drape;                                                      // a shawl over the shoulders
    if ((bits & 2) != 0 || (bits & 4) != 0) alb = drape;                                               // a cloak or an overcoat over the coat
    if (ax > 0.15 && y < 0.56) { if ((hand & 1) != 0) alb = vec3(0.725, 0.66, 0.55); else if ((hand & 2) != 0) alb = vec3(0.91, 0.90, 0.87); else if (kind != 1 && kind != 2) alb = skin(fract(seed * 3.7) * 8.0); }   // gloves, else bare hands
    if ((bits & 8) != 0 && vLoc.x < -0.10) alb = vec3(0.85, 0.83, 0.76);                              // a linen sling: the arm and the band across the chest
    if ((bits & 8) != 0 && vLoc.x > -0.10 && vLoc.x < 0.10 && y > 0.62 && y < 0.70 + 0.2 * vLoc.x) alb = vec3(0.85, 0.83, 0.76);
    if ((bits & 32) != 0 && abs((y - 0.66) + vLoc.x * 1.4) < 0.035) alb = vec3(0.93, 0.92, 0.89);       // the white satin scarf across the breast (marshals)
    if ((bits & 64) != 0 && length(vLoc.xy - vec2(0.07, 0.74)) < 0.028) alb = vec3(0.70, 0.13, 0.18);   // the rosette (marshals)
    if ((hand & 4) != 0 && y > 0.50 && y < 0.535) alb = vec3(0.09, 0.08, 0.08);                        // a belt
    if ((hand & 8) != 0 && abs(vLoc.x - 0.09) < 0.04 && y > 0.52 && y < 0.60) alb = vec3(0.12, 0.10, 0.09);      // a cartridge box at the hip
  }
  float ao = 0.55 + 0.45 * smoothstep(0.0, 1.4, vWp.y - hAt(vWp.x, vWp.z));
  vec3 col = lit(s2l(alb), 0.92, 0.0, N, vWp, shadowAt(vWp), ao); o = vec4(fogged(col, vWp), 1.0);
}`;
const BOX_VS = /* glsl */`${HID}
layout(location=0) in vec3 mv; layout(location=1) in vec4 a1;
uniform vec3 uSize; uniform float uBase; uniform float uRise;
out vec3 vWp; flat out float vKind;
void main() {
  // a1.w: 0 the deck, 1 a grave on the ground, 2 furniture on the deck
  float c = cos(a1.z), s = sin(a1.z); float gy = a1.w < 0.5 ? uBase : a1.w < 1.5 ? hAt(a1.x, a1.y) : uBase + uRise; vec3 l = vec3(mv.x * uSize.x, mv.y * uSize.y, mv.z * uSize.z);
  vec3 w = vec3(a1.x + l.x * c + l.z * s, gy + l.y, a1.y - l.x * s + l.z * c); vWp = w; vKind = a1.w; gl_Position = vp * vec4(w, 1.0);
}`;
const BOX_FS = /* glsl */`
in vec3 vWp; flat in float vKind; out vec4 o;
void main() {
  vec3 N = normalize(cross(dFdx(vWp), dFdy(vWp))); if (dot(N, normalize(cam.xyz - vWp)) < 0.0) N = -N;
  vec3 alb = vKind < 0.5 ? vec3(0.42, 0.36, 0.28) : vKind < 1.5 ? vec3(0.24, 0.17, 0.11) : vec3(0.30, 0.22, 0.14);      // deck boards (0), the turned earth of a grave (1), a chair or the lectern (2): procedural
  alb = pow(alb, vec3(2.2)); vec3 col = lit(alb, 0.95, 0.0, N, vWp, shadowAt(vWp), 0.8); o = vec4(fogged(col, vWp), 1.0);
}`;
const NOFS = '#version 300 es\nprecision highp float; out vec4 o; void main() { o = vec4(0.0); }';

export class EpiGL {
  constructor(host) {
    this.host = host; this.R = host.R; this.gl = host.R.gl; this.dead = false; this.stats = { figures: 0, actors: 0, graves: 0, tris: 0 };
    const gl = this.gl, R = this.R, made = [];
    try {
      const mk = (n, vs, fs) => { const p = R.prog(n, vs, fs); made.push(p); return p; };
      this.P = { fig: mk('epi-fig', FIG_VS, FIG_FS), figS: mk('epi-fig-shadow', FIG_VS, NOFS), box: mk('epi-box', BOX_VS, BOX_FS), boxS: mk('epi-box-shadow', BOX_VS, NOFS) };
      R.finishProgs();
    } catch (e) {
      if (Array.isArray(R.progs)) for (const p of made) { const i = R.progs.indexOf(p); if (i >= 0) R.progs.splice(i, 1); }
      for (const p of made) { try { gl.deleteProgram(p); } catch { /* gone */ } }
      throw e;
    }
    this.U = {}; for (const k of ['fig', 'figS']) this.U[k] = { uDress: gl.getUniformLocation(this.P[k], 'uDress'), uT: gl.getUniformLocation(this.P[k], 'uT'), uDeck: gl.getUniformLocation(this.P[k], 'uDeck'), uLod: gl.getUniformLocation(this.P[k], 'uLod') }; for (const k of ['box', 'boxS']) this.U[k] = { uSize: gl.getUniformLocation(this.P[k], 'uSize'), uBase: gl.getUniformLocation(this.P[k], 'uBase'), uRise: gl.getUniformLocation(this.P[k], 'uRise') };
    for (const k of ['fig', 'figS']) { gl.useProgram(this.P[k]); gl.uniform1i(this.U[k].uDress, DRESS_UNIT); }
    this.dressTex = null;
    const buf = (target, data, usage = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, data, usage); return b; };
    this.mesh = figureMesh(); this.far = figureMeshFar(); this.B = { fv: buf(gl.ARRAY_BUFFER, this.mesh.verts), fi: buf(gl.ELEMENT_ARRAY_BUFFER, this.mesh.idx), fv2: buf(gl.ARRAY_BUFFER, this.far.verts), fi2: buf(gl.ELEMENT_ARRAY_BUFFER, this.far.idx), bv: buf(gl.ARRAY_BUFFER, BOX.verts), bi: buf(gl.ELEMENT_ARRAY_BUFFER, BOX.idx), crowd: null, actors: buf(gl.ARRAY_BUFFER, new Float32Array(16 * 8), gl.DYNAMIC_DRAW), deck: buf(gl.ARRAY_BUFFER, new Float32Array(4), gl.DYNAMIC_DRAW), graves: null, seats: buf(gl.ARRAY_BUFFER, new Float32Array(16 * 4), gl.DYNAMIC_DRAW), lect: buf(gl.ARRAY_BUFFER, new Float32Array(4), gl.DYNAMIC_DRAW) };
    this.V = {}; this.n = { crowd: 0, actors: 0, graves: 0, deck: 0, seats: 0, lect: 0 }; this.size = { deck: [9, 1.3, 5], grave: [0.9, 0.3, 1.9], seat: [0.55, 0.45, 0.55], lect: [0.6, 1.1, 0.45] }; this.deck = { base: 0, h: 1.3, drop: 1.2 }; this.uT = 0; this.day = 0; this.nearR = 70; this.eyeGround = 0; this.on = { crowd: true, actors: true, deck: true, graves: true };
    this.vaoFigures('actors'); this.vaoBoxes('seats', this.B.seats); this.vaoBoxes('lect', this.B.lect);
  }
  // key: the buffer of the instances; far: the figure with fewer faces (the same instances)
  vaoFigures(key, far = false, name = key) {
    const gl = this.gl; if (this.V[name]) gl.deleteVertexArray(this.V[name]); const vao = this.V[name] = gl.createVertexArray(); gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, far ? this.B.fv2 : this.B.fv); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, far ? this.B.fi2 : this.B.fi);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.B[key]); for (const [loc, off] of [[1, 0], [2, 16]]) { gl.enableVertexAttribArray(loc); gl.vertexAttribDivisor(loc, 1); gl.vertexAttribPointer(loc, 4, gl.FLOAT, false, 32, off); }
    gl.bindVertexArray(null);
  }
  vaoBoxes(key, buffer) {
    const gl = this.gl; if (this.V[key]) gl.deleteVertexArray(this.V[key]); const vao = this.V[key] = gl.createVertexArray(); gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.B.bv); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 12, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.B.bi);
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer); gl.enableVertexAttribArray(1); gl.vertexAttribDivisor(1, 1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 16, 0); gl.bindVertexArray(null);
  }
  // the dress table (epilogue-dress.mjs EpilogueDress.texture(): RGBA8, 6 texels wide, one row to a distinct appearance); bound on its own unit in every pass that draws a figure
  setDress(t) {
    const gl = this.gl; if (this.dressTex) gl.deleteTexture(this.dressTex); const tex = this.dressTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + DRESS_UNIT); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, t.width, t.height); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, t.width, t.height, gl.RGBA, gl.UNSIGNED_BYTE, t.data);
    for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    gl.activeTexture(gl.TEXTURE0); this.stats.dressRows = t.height;
  }
  bindDress() { const gl = this.gl; if (!this.dressTex) return; gl.activeTexture(gl.TEXTURE0 + DRESS_UNIT); gl.bindTexture(gl.TEXTURE_2D, this.dressTex); gl.activeTexture(gl.TEXTURE0); }
  // the whole crowd: Float32Array of 8 floats per figure (layoutCrowd); uploaded once per layout, never thinned
  setCrowd(data, n) {
    const gl = this.gl; if (this.B.crowd) gl.deleteBuffer(this.B.crowd); this.B.crowd = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.crowd); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    this.n.crowd = n; this.stats.figures = n; this.vaoFigures('crowd'); this.vaoFigures('crowd', true, 'crowdFar'); this.stats.trisNearMax = n * this.mesh.idx.length / 3; this.stats.trisFar = this.far.idx.length / 3;
  }
  // the figures of the platform: [x, z, yaw, code, x, z, 0, 0] each (settled: no arrival)
  setActors(rows) { const gl = this.gl, d = new Float32Array(16 * 8); rows.forEach((r, i) => d.set(r, i * 8)); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.actors); gl.bufferSubData(gl.ARRAY_BUFFER, 0, d); this.n.actors = rows.length; this.stats.actors = rows.length; }
  // the deck: centre (x, z), heading, size [width, height, depth] and the ground height at its centre; the box reaches drop metres below the ground so that a slope shows no gap under it
  setDeck(x, z, yaw, size, base) { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.B.deck); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([x, z, yaw, 0]), gl.DYNAMIC_DRAW); this.n.deck = 1; this.deck.base = base; this.deck.h = size[1]; this.size.deck = [size[0], size[1] + this.deck.drop, size[2]]; this.vaoBoxes('deck', this.B.deck); }
  // the chairs of the seated figures and the lectern: [x, z, yaw, 2] each, on the deck (procedural furniture, marked like the deck)
  setSeats(rows) { const gl = this.gl, d = new Float32Array(16 * 4); rows.slice(0, 16).forEach((r, i) => d.set(r, i * 4)); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.seats); gl.bufferSubData(gl.ARRAY_BUFFER, 0, d); this.n.seats = Math.min(16, rows.length); }
  setLectern(x, z, yaw) { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.B.lect); gl.bufferSubData(gl.ARRAY_BUFFER, 0, new Float32Array([x, z, yaw, 2])); this.n.lect = 1; }
  // the ground height under the eye (the near radius measures from the eye, height included)
  setEye(groundY) { this.eyeGround = groundY; }
  setTime(tMin) { this.uT = tMin - this.day; }
  setGraves(data, n) { const gl = this.gl; if (this.B.graves) gl.deleteBuffer(this.B.graves); this.B.graves = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.B.graves); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); this.n.graves = n; this.stats.graves = n; this.vaoBoxes('graves', this.B.graves); }

  scene(gl, R, tMin) {
    if (this.dead) return; const uT = tMin - this.day; this.uT = uT;
    gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.depthMask(true); gl.disable(gl.BLEND);
    const idx = this.mesh.idx.length;
    this.bindDress(); gl.useProgram(this.P.fig); gl.uniform1f(this.U.fig.uT, uT); gl.uniform2f(this.U.fig.uDeck, this.deck.base, this.deck.h);
    if (this.on.crowd && this.n.crowd) {      // every figure is drawn once: with the full faces within the near radius of the eye, with the few faces beyond it
      gl.uniform3f(this.U.fig.uLod, this.nearR, this.eyeGround, 1); gl.bindVertexArray(this.V.crowd); gl.drawElementsInstanced(gl.TRIANGLES, idx, gl.UNSIGNED_SHORT, 0, this.n.crowd);
      gl.uniform3f(this.U.fig.uLod, this.nearR, this.eyeGround, 2); gl.bindVertexArray(this.V.crowdFar); gl.drawElementsInstanced(gl.TRIANGLES, this.far.idx.length, gl.UNSIGNED_SHORT, 0, this.n.crowd);
    }
    gl.uniform3f(this.U.fig.uLod, this.nearR, this.eyeGround, 0);
    if (this.on.actors && this.n.actors) { gl.bindVertexArray(this.V.actors); gl.drawElementsInstanced(gl.TRIANGLES, idx, gl.UNSIGNED_SHORT, 0, this.n.actors); }
    gl.useProgram(this.P.box); gl.uniform1f(this.U.box.uBase, this.deck.base - this.deck.drop);
    if (this.on.deck && this.n.deck) { gl.uniform3fv(this.U.box.uSize, this.size.deck); gl.bindVertexArray(this.V.deck); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, 1); }
    gl.uniform1f(this.U.box.uRise, this.deck.drop + this.deck.h);
    if (this.on.deck && this.n.seats) { gl.uniform3fv(this.U.box.uSize, this.size.seat); gl.bindVertexArray(this.V.seats); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, this.n.seats); }
    if (this.on.deck && this.n.lect) { gl.uniform3fv(this.U.box.uSize, this.size.lect); gl.bindVertexArray(this.V.lect); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, 1); }
    if (this.on.graves && this.n.graves) { gl.uniform3fv(this.U.box.uSize, this.size.grave); gl.bindVertexArray(this.V.graves); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, this.n.graves); }
    gl.bindVertexArray(null);
  }
  // the shadow passes cast the platform and its figures only: a shadow pass over tens of thousands of figures is not drawn (the crowd receives shadows, it does not cast them: stated in the panel)
  shadow(gl, cascade, R) {
    if (this.dead) return; const idx = this.mesh.idx.length;
    this.bindDress(); gl.useProgram(this.P.figS); gl.uniform3f(this.U.figS.uLod, this.nearR, this.eyeGround, 0); gl.uniform1f(this.U.figS.uT, this.uT); gl.uniform2f(this.U.figS.uDeck, this.deck.base, this.deck.h); if (this.on.actors && this.n.actors) { gl.bindVertexArray(this.V.actors); gl.drawElementsInstanced(gl.TRIANGLES, idx, gl.UNSIGNED_SHORT, 0, this.n.actors); }
    gl.useProgram(this.P.boxS); gl.uniform1f(this.U.boxS.uBase, this.deck.base - this.deck.drop); gl.uniform1f(this.U.boxS.uRise, this.deck.drop + this.deck.h); if (this.on.deck && this.n.lect) { gl.uniform3fv(this.U.boxS.uSize, this.size.lect); gl.bindVertexArray(this.V.lect); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, 1); } if (this.on.deck && this.n.deck) { gl.uniform3fv(this.U.boxS.uSize, this.size.deck); gl.bindVertexArray(this.V.deck); gl.drawElementsInstanced(gl.TRIANGLES, BOX.idx.length, gl.UNSIGNED_SHORT, 0, 1); }
    gl.bindVertexArray(null);
  }
  destroy() {
    if (this.dead) return; this.dead = true; const gl = this.gl;
    try { if (this.dressTex) gl.deleteTexture(this.dressTex); for (const b of Object.values(this.B)) if (b) gl.deleteBuffer(b); for (const v of Object.values(this.V)) gl.deleteVertexArray(v); for (const p of Object.values(this.P)) gl.deleteProgram(p); } catch (e) { console.warn('epilogue teardown', e); }
  }
}

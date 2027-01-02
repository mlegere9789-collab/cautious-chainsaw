// The epilogue scene of 19 November 1863 (requirement R22, PDF B.12, gate Q28): the platform, the crowd (one figure to a person, 15,000 to 40,000, never capped), the President and the platform party as
// marked stand-ins, the programme E-006 to E-013 on the clock, the printings of the remarks as selectable alternatives, the swirl that leads here, the front-row camera and the sound delay.
// The data is data/epilogue-scene.json (every value is a quotation of the evidence ledger or a marked procedural parameter); the logic is the pure ../../epilogue-scene.mjs; the drawing is gl.mjs (WebGL2 only: on
// WebGPU the panel says so and nothing is drawn). No source conflict has a chosen default: the picture uses each set's display start until the viewer chooses, and says so. ?epi=off keeps it out of a visit.
import { EpilogueDress } from '../../figures3d/epilogue-dress.mjs';
import { DAY, packCode, SIT, ON_DECK, validateScene, effectiveChoices, crowdFigure, composition, layoutCrowd, programWindows, programAt, skipTarget, subtitleAt, addressFor, addressWords, standFrame, actorsAt, deckOf, toWorld, frontRowView, lecternWorld, soundRange, kindCode } from '../../epilogue-scene.mjs';
import { EpiGL } from './gl.mjs';
import { panelHTML, hudHTML, jumpCaptions } from './panel.mjs';
import { Swirl } from './swirl.mjs';

export const ID = 'epilogue-scene';
export const TITLE = 'Epilogue scene, 19 Nov 1863';
let S = null;                                              // the state of one visit: set by init, cleared by dispose

export async function init(ctx) {
  S = null;
  if (/[?&]epi=off\b/.test(globalThis.location ? globalThis.location.search : '')) return;
  const th = ctx.theatre, res = await fetch(ctx.urls.data + 'epilogue-scene.json');
  if (!res.ok) throw new Error(`the epilogue scene data could not be read (HTTP ${res.status})`);
  const scene = await res.json(); if (th.dead) return;
  const dres = await fetch(ctx.urls.data + 'epilogue-dress.json');             // the dress of every person, baked from the kit manifests
  if (!dres.ok) throw new Error(`the epilogue dress data could not be read (HTTP ${dres.status})`);
  const dress = new EpilogueDress(await dres.json()); if (th.dead) return;
  const problems = validateScene(scene);
  const s = S = { ctx, th, scene, dress, problems, api: ctx.host.api, choices: {}, st: null, N: 0, rows: [], layout: null, pw: null, addr: null, frame: null, anchor: null, toward: null, placed: false, gl: null, hook: null, hud: null, swirl: null, on: true,
    lastChapter: th.state.chapter, skipped: new Set(), panel: null, toggle: null, key: '', offs: [], now: null, lastT: th.state.t, dist: null, status: '', stats: {}, jumps: 0, view: null };
  await th.ensureGazetteer(); if (th.dead) return;
  s.anchor = th.gazetteerCenter('Evergreen Cemetery gatehouse'); s.toward = th.gazetteerCenter('Cemetery Ridge'); s.placed = !!(s.anchor && s.toward);
  recompute(s);
  s.status = ctx.host.api !== 'webgl2' ? 'not drawn: the renderer in use is ' + ctx.host.api + '; the scene is drawn on WebGL2 only' : !s.placed ? 'not placed: the cemetery is outside the loaded ground' : 'drawn on WebGL2';
  if (ctx.host.api === 'webgl2' && s.placed) {
    s.gl = new EpiGL(ctx.host); s.gl.day = DAY; upload(s);
    s.hook = ctx.host.addSceneHook({ scene: (gl, R) => { if (S && S.on && S.gl && S.th.state.chapter === 'epilogue') S.gl.scene(gl, R, S.th.state.t); }, shadow: (gl, c, R) => { if (S && S.on && S.gl && S.th.state.chapter === 'epilogue') S.gl.shadow(gl, c, R); } });
  }
  s.toggle = ctx.registerLayerToggle(ID, 'Epilogue: the crowd, the platform and the President', () => !!(S && S.on), v => { if (S) { S.on = !!v; if (S.hud) S.hud.hidden = !v; S.th.announce(v ? 'Epilogue scene shown.' : 'Epilogue scene hidden.'); } });
  s.panel = ctx.registerPanel(ID, TITLE, renderPanel);
  s.swirl = new Swirl(th, jumpCaptions(scene, ctx.tierMark));
  mountHud(s);
  th.epilogueScene = api(s);
}

// ---- the state that the choices decide: the figure, the composition, the wording, the programme, the stand, the layout
function recompute(s) {
  const sc = s.scene, st = s.st = effectiveChoices(sc, s.choices);
  s.N = crowdFigure(sc, st.eff); s.rows = composition(sc, s.N); s.addr = addressFor(sc, st.eff);
  s.pw = programWindows(sc, st.eff, addressWords(s.addr.version.text).length);
  if (s.placed) s.frame = standFrame(sc, st.eff, s.anchor, s.toward);
  const key = [s.N, st.eff.platform.id, s.pw.drawable ? s.pw.start : 'x', st.eff.reburied.id].join('|');
  if (key !== s.key) { s.key = key; s.layout = s.placed ? layoutCrowd(sc, s.N, s.frame, s.pw.drawable ? s.pw.start : DAY + 720, { dress: s.dress }) : null; if (s.gl) upload(s); }
}
function upload(s) {
  const gl = s.gl, T = s.th.T, sc = s.scene, f = s.frame; if (!gl || !f || !s.layout) return;
  gl.setDress(s.dress.texture()); gl.setCrowd(s.layout.data, s.layout.n);
  const d = deckOf(sc), c = toWorld(f, (d.a0 + d.a1) / 2, (d.b0 + d.b1) / 2), size = [d.a1 - d.a0, d.height, d.b1 - d.b0];
  gl.setDeck(c.x, c.z, f.yaw, size, T.h(c.x, c.z)); const lw = lecternWorld(f); gl.setLectern(lw.x, lw.z - 0 + 0, f.yaw);
  // graves: rows behind the platform when a reburial scenario with a count is chosen (the layout of the plots is not established: RECONSTRUCTED, not documented)
  const n = s.st.eff.reburied.value || 0;
  if (n > 0) { const cols = 37, data = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const r = Math.floor(i / cols), col = i % cols, w = toWorld(f, (col - (cols - 1) / 2) * 1.0, -14 - r * 2.3); data.set([w.x, w.z, f.yaw, 1], i * 4); } gl.setGraves(data, n); } else gl.setGraves(new Float32Array(4), 0);
  s.tried = false;
}

function choose(set, id) {
  const s = S; if (!s || !s.scene.scenarios[set]) return false; const o = s.scene.scenarios[set].options.find(x => x.id === id); if (!o || o.drawable === false) return false;
  s.choices = { ...s.choices, [set]: id }; recompute(s); s.skipped.clear(); s.th.announce(`${s.scene.scenarios[set].label}: ${o.label}. Your choice; no default is chosen.`); if (s.panel && s.panel.isOpen()) s.panel.refresh(); updateHud(s); return true;
}
function resetChoice(set) { const s = S; if (!s) return; const c = { ...s.choices }; delete c[set]; s.choices = c; recompute(s); if (s.panel && s.panel.isOpen()) s.panel.refresh(); }

// ---- cameras
const groundAt = (s, x, z) => s.th.T.h(x, z);
function frontRow(s, dur) { if (!s.frame) return null; const f = s.frame, g = groundAt(s, toWorld(f, 0, s.scene.front_row.distance_from_stand_m).x, toWorld(f, 0, s.scene.front_row.distance_from_stand_m).z), v = frontRowView(s.scene, f, g); s.th.controls.flyTo(v, dur); return v; }
// the stand from above and from the audience's side: by default 70 m in front and 55 m up (the whole crowd), or nearer (o.dist, o.height) for the platform party
function overview(s, dur, o = {}) {
  if (!s.frame) return null; const f = s.frame, c = lecternWorld(f), g = groundAt(s, c.x, c.z), back = toWorld(f, o.across ?? 0, o.dist ?? 70), y = g + (o.height ?? 55), dx = c.x - back.x, dz = c.z - back.z;
  const v = { x: back.x, y, z: back.z, yaw: Math.atan2(dx, dz), pitch: -Math.atan2(y - g - 2, Math.hypot(dx, dz)), fov: o.fov ?? 58 }; s.th.controls.flyTo(v, dur); return v;
}
function goTo(s, row) {
  const w = s.pw.drawable ? s.pw.windows.find(x => x.row === row) : null; if (!w) { s.th.announce('The chosen start of the exercises has no hour: choose another start.'); return false; }
  s.th.setTime(w.from + (row === 'E-006' ? 0 : 0.01), { chapter: 'epilogue', say: `${w.row}: ${w.label}.` }); return true;
}

// the distance from the camera to the mouth of the speaker at the lectern (1.5 m above the deck): what the sound has to cross
function distToLectern(s) {
  if (!s.frame) return null; const L = lecternWorld(s.frame), c = s.th.cam, y = groundAt(s, L.x, L.z) + s.scene.platform.size_m.height + 1.5;
  return Math.hypot(c.x - L.x, c.y - y, c.z - L.z);
}
// ---- the panel
function view(s) {
  return { S: s.scene, st: s.st, tm: s.ctx.tierMark, N: s.N, rows: s.rows, layout: s.layout, pw: s.pw, now: s.now, api: s.api, problems: s.problems, placed: s.placed, dist: distToLectern(s), addr: s.addr, sub: null, skip: null, dress: s.dress.data };
}
function renderPanel(body, th, scope) {
  const s = S; if (!s) { body.textContent = 'The epilogue scene is not running in this visit.'; return; }
  body.innerHTML = panelHTML(view(s));
  scope.on(body, 'change', e => { const t = e.target; if (t && t.dataset && t.dataset.epiSet) choose(t.dataset.epiSet, t.value); });
  scope.on(body, 'click', e => {
    const b = e.target.closest && e.target.closest('[data-epi-act]'); if (!b) return; const a = b.dataset.epiAct;
    if (a === 'front-row') frontRow(s); else if (a === 'overview') overview(s); else if (a === 'start') goTo(s, s.pw.drawable ? s.pw.windows[0].row : 'E-006'); else if (a === 'lincoln') goTo(s, 'E-011');
  });
}

// ---- the note on the picture
function mountHud(s) {
  const stage = document.getElementById('bt-canvas')?.parentElement; if (!stage) return;
  const el = s.hud = document.createElement('div'); el.id = 'epi-hud'; el.setAttribute('data-epi-hud', ''); el.setAttribute('aria-live', 'off'); el.hidden = true;
  el.style.cssText = 'position:absolute;left:50%;transform:translateX(-50%);bottom:calc(var(--dock-h,118px) + var(--safe-b,0px) + 72px);width:max-content;max-width:min(640px,calc(100% - 2 * (var(--gut,16px) + 380px + 14px)));max-height:34%;overflow:hidden;box-sizing:border-box;background:rgba(16,14,10,.74);color:#f1e6c8;padding:6px 10px;border:1px solid #8a7a52;border-radius:6px;font-size:12px;line-height:1.3;pointer-events:none;z-index:20';
  stage.appendChild(el);
}
// The note stands in the clear part of the picture (PDF A.2 / Law clause 7: a mark is never hidden): right of the evidence legend and the left column, left of an open side drawer, above the time dock and the open-gap tray, and in the cinema view above the caption and the notes at the lower right. The boxes are measured, so a window of any width or height gets its own placement; re-measured only when one of them moves.
const PAD = 8;
function placeHud(s, force) {
  const el = s.hud, stage = el.parentElement, sr = stage.getBoundingClientRect(), W = sr.width, H = sr.height; if (!(W > 0 && H > 0)) return;
  const vis = e => e && !e.hidden && e.getClientRects().length > 0, rect = e => { const r = e.getBoundingClientRect(); return { l: r.left - sr.left, t: r.top - sr.top, r: r.right - sr.left, b: r.bottom - sr.top }; };
  const root = document.querySelector('.theatre'), cine = !!(root && root.dataset.cinema === 'on'), dr = document.getElementById('bt-drawer'), dock = document.querySelector('.dock'), ov = s.th.overlay;
  const gut = parseFloat(getComputedStyle(root || document.body).getPropertyValue('--gut')) || 16, wide = W > 760, tray = ov && ov.trayRect ? { l: ov.trayRect[0], t: ov.trayRect[1], r: ov.trayRect[0] + ov.trayRect[2], b: ov.trayRect[1] + ov.trayRect[3] } : null;
  const drw = !cine && vis(dr) ? rect(dr) : null, side = drw && drw.l > W * 0.4;               // a side drawer (a phone sheet is across the width: the note is then not drawn)
  const sig = [W, H, cine, drw && [drw.l, drw.t, drw.b].join(), ov && ov.trayRect ? ov.trayRect.join() : '', dock && !cine ? rect(dock).t : 0].join('|'); if (!force && sig === s.hudSig) return; s.hudSig = sig;
  el.style.visibility = drw && !side ? 'hidden' : '';                                              // a phone's open sheet covers the whole picture: the note is not drawn under it (the panel in the sheet carries the same words and marks)
  let L = gut, R = W - gut; if (!cine && wide) L = gut + 380 + 14;                                  // the left column (clock face, notes, evidence legend) is 380 wide
  if (side) R = Math.min(R, drw.l - 14);
  const w = Math.max(160, Math.min(640, R - L)), cx = Math.min(Math.max(W / 2, L + w / 2), R - w / 2);
  const x0 = cx - w / 2, x1 = cx + w / 2, hit = b => b.r > x0 && b.l < x1;
  const lows = [], ups = [];
  if (cine) { const bar = document.querySelector('.cine-bot'), cap = document.querySelector('.cine-cap'), tb = document.querySelector('.cine-top'); lows.push({ l: 0, r: W, t: bar && vis(bar) ? rect(bar).t : H }); if (vis(cap)) lows.push(rect(cap)); document.querySelectorAll('.leftcol > *').forEach(c => { if (vis(c)) lows.push(rect(c)); }); ups.push(tb && vis(tb) ? rect(tb).b : 0); }
  else { if (dock && vis(dock)) lows.push(rect(dock)); const rw = document.querySelector('.renderer-warn'); if (vis(rw)) lows.push(rect(rw)); ups.push(0); document.querySelectorAll('.top, .leftcol > *').forEach(c => { if (vis(c)) { const b = rect(c); if (b.t < H * 0.5 && hit(b)) ups.push(b.b); } }); }
  if (tray) lows.push(tray);
  let top = H; for (const b of lows) if (b.t > H * 0.3 && (b.t >= H - 1 || hit(b))) top = Math.min(top, b.t);
  const bottom = Math.max(PAD, H - top + PAD), room = H - bottom - Math.max(...ups) - PAD;   // the room above the obstacles and below the top bar and the clock face
  el.style.left = cx + 'px'; el.style.bottom = bottom + 'px'; el.style.width = w + 'px'; el.style.maxWidth = w + 'px'; el.style.maxHeight = Math.round(Math.max(60, room)) + 'px';
}
function updateHud(s) {
  const el = s.hud; if (!el) return; const show = s.on && s.th.state.chapter === 'epilogue'; el.hidden = !show; if (!show) return; s.hudTick = (s.hudTick || 0) + 1; if (s.hudTick % 6 === 1) placeHud(s, false);
  const t = s.th.state.t, pw = s.pw, now = pw.drawable ? programAt(pw, t) : null, sub = pw.drawable ? subtitleAt(s.scene, pw, s.addr.version.text, t) : null;
  s.now = now;
  const html = hudHTML({ S: s.scene, st: s.st, tm: s.ctx.tierMark, N: s.N, now, sub, skip: now && now.skip ? now.skip.label : null, dist: distToLectern(s), addr: s.addr, early: t < DAY + s.scene.crowd_window.from_min });
  if (html !== s.hudHtml) { s.hudHtml = html; el.innerHTML = html; placeHud(s, true); }
}

export function update(frame) {
  const s = S; if (!s) return; const th = s.th, ch = th.state.chapter, t = th.state.t;
  // the swirl and the camera rise when the chapter changes from the battle to the epilogue
  if (ch === 'epilogue' && s.lastChapter !== 'epilogue' && s.on && s.placed) {
    s.jumps++; s.swirl.play(null);
    if (!th.state.film) { overview(s, 0); th.scope.timeout(() => { if (S === s && !th.state.film) frontRow(s, 5); }, 1800); }      // the director's film has its own cameras
  }
  s.lastChapter = ch;
  if (s.gl && ch === 'epilogue') {
    s.gl.setTime(t); s.gl.setEye(groundAt(s, th.cam.x, th.cam.z));
    if (s.pw.drawable && s.frame) {
      // the platform figures are the generic civilian stand-in (no clothing is established for any of them): person k of EPI.CIV.GENERIC, after the crowd's own persons of that unit, one each in the order of the scene's actors
      const gku = s.scene.dress_classes.find(d => d.id === 'dc-generic-civilian').kit_unit, gbase = (s.layout && s.layout.dressCount[gku]) || 0, order = s.scene.actors.map(a => a.id);
      const rows = actorsAt(s.scene, s.pw, t).filter(a => a.visible).map(a => { const w = toWorld(s.frame, a.a, a.b), yaw = s.frame.yaw, code = packCode('actor', s.dress.rowOf(gku, gbase + order.indexOf(a.id)), (a.pose === 'sit' ? SIT : 0) | ON_DECK); return [w.x, w.z, yaw, code, w.x, w.z, -1e9, 0]; });
      s.gl.setActors(rows);
      const seated = actorsAt(s.scene, s.pw, t).filter(a => a.visible && a.pose === 'sit').map(a => { const w = toWorld(s.frame, a.a, a.b - 0.05); return [w.x, w.z, s.frame.yaw, 2]; });
      s.gl.setSeats(seated);
    } else s.gl.setActors([]);
  }
  // the time-skip of the oration: a visible skip to its end once the opening has been shown, while the clock runs
  if (ch === 'epilogue' && th.state.playing && s.pw.drawable) { const tgt = skipTarget(s.pw, t), w = programAt(s.pw, t); if (tgt && w && !s.skipped.has(w.row)) { s.skipped.add(w.row); th.setTime(tgt, { chapter: 'epilogue', say: w.skip.label }); } }
  s.lastT = t; updateHud(s);
}

function api(s) {
  return {
    scene: s.scene, status: () => ({ on: s.on, api: s.api, status: s.status, problems: s.problems.slice(), figures: s.gl ? s.gl.stats.figures : 0, dressRows: s.dress.nRows, dressDigest: s.dress.data.digest, actors: s.gl ? s.gl.stats.actors : 0, graves: s.gl ? s.gl.stats.graves : 0, trisNearMax: s.gl ? s.gl.stats.trisNearMax : 0, trisFar: s.gl ? s.gl.stats.trisFar : 0, nearR: s.gl ? s.gl.nearR : 0, N: s.N, drawn: s.layout ? s.layout.n : 0,
      placed: s.placed, choices: { ...s.choices }, eff: Object.fromEntries(Object.entries(s.st.eff).map(([k, v]) => [k, v.id])), displayStart: { ...s.st.displayStart }, jumps: s.jumps, frame: s.frame && { ...s.frame }, counts: s.layout && s.layout.counts, area_m2: s.layout && s.layout.area_m2, radius: s.layout && s.layout.radius }),
    choose: (set, id) => choose(set, id), reset: set => resetChoice(set), frontRow: d => frontRow(s, d), overview: (d, o) => overview(s, d, o), goTo: row => goTo(s, row), windows: () => s.pw, layout: () => s.layout, address: () => s.addr,
    sound: () => (s.frame ? soundRange(s.scene, distToLectern(s)) : null), hudText: () => (s.hud ? s.hud.textContent : ''), swirl: () => s.swirl, setCrowdOn: v => { if (s.gl) s.gl.on.crowd = !!v; },
    setGravesOn: v => { if (s.gl) s.gl.on.graves = !!v; }, setActorsOn: v => { if (s.gl) s.gl.on.actors = !!v; },
  };
}

export function dispose() {
  const s = S; S = null; if (!s) return;
  try { if (s.hook) s.hook(); } catch { /* gone */ } try { if (s.gl) s.gl.destroy(); } catch (e) { console.warn('epilogue teardown', e); }
  try { if (s.swirl) s.swirl.dispose(); } catch { /* gone */ } try { if (s.hud) s.hud.remove(); } catch { /* gone */ }
  for (const off of s.offs) try { off(); } catch { /* gone */ } try { delete s.th.epilogueScene; } catch { /* gone */ }
}

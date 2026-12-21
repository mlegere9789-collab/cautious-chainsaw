// Round 8 (DEC-CIN8-2, DEC-CIN8-3): (a) the translucent plate of a unit is a presentation aid and gives way when it would cover much of the picture (a low camera standing at the line): its OUTLINE (colour, pattern),
// glyph and the per-man marks are never touched; (b) a regiment that is firing carries a fire cue in the colour and outline pattern of the tier of its fire window, readable where the smoke is not, and the per-man mark stays
// plausible-procedural (each man's shot time is the plan's pace). Red first: neither existed.
//   node --test docs/battle-theatre/app/tests/cinema8-overlay.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { Overlay, plateFillScale, PLATE_FILL, fireCueText } from '../src/overlay.mjs';
import { infantryWindowAt } from '../src/history/fire-windows.mjs';
import { TIER_STYLE } from '../src/config.mjs';

function recorder() { const log = [], state = {}; const c = new Proxy({}, { get(_, k) { if (k === 'measureText') return s => ({ width: String(s).length * 6 }); if (k === 'setLineDash') return a => log.push(['dash', Array.from(a)]); if (k in state) return state[k]; return (...a) => log.push([String(k), a]); }, set(_, k, v) { state[k] = v; log.push(['set:' + String(k), v]); return true; } }); return { c, log }; }
// an orthographic-like camera as in overlay-marks.test.mjs: screen x = world x, screen y = H - world z; the footprint is a square of half-side `half` metres centred (400, 400)
function mk({ half = 30, W = 800, H = 800, act = null, windows = [], cw = 100 } = {}) {
  const { c, log } = recorder(), k = 2 / W * cw, vp = new Float32Array(16); vp[0] = k; vp[9] = k; vp[10] = 1; vp[15] = cw; vp[12] = -cw; vp[13] = -cw;
  const st = { n: 1, present: new Uint8Array(1).fill(1), cx: new Float32Array(1).fill(400), cz: new Float32Array(1).fill(400), sig: new Float32Array(1), act: [act], choices: {}, footprint(i, o) { o.x = 400; o.z = 400; o.c = 1; o.s = 0; o.b = [-half, half, -half, half]; return o; } };
  const layer = { units: [{ id: 'u0', short: 'u0', tier: 'inferred' }], infantryFireWindows: () => windows };
  const ov = new Overlay({ canvas: { getContext: () => c, width: W, height: H }, stage: st, layer, cam: { vp }, T: { h: () => 0 }, scope: { add() {} } }); ov.resize(W, H, 1); ov.show = true; return { ov, log };
}
const fills = log => log.filter(e => e[0] === 'set:fillStyle' && /^#[0-9a-f]{8}$/i.test(e[1]) && e[1].toLowerCase().startsWith(TIER_STYLE.inferred.color)).map(e => parseInt(e[1].slice(7, 9), 16));

test('the plate fill is the old 20 percent while the plate is a small part of the picture, falls as it takes more of it, and never goes to nothing', () => {
  assert.equal(plateFillScale(0.02), 1); assert.equal(plateFillScale(PLATE_FILL.clearShare), 1);
  assert.ok(plateFillScale(0.2) < 1 && plateFillScale(0.2) > plateFillScale(0.3)); assert.equal(plateFillScale(1), PLATE_FILL.floor); assert.equal(plateFillScale(5), PLATE_FILL.floor); assert.ok(PLATE_FILL.floor > 0, 'the plate is still there');
  for (let a = 0; a < 1; a += 0.05) assert.ok(plateFillScale(a + 0.05) <= plateFillScale(a) + 1e-12, 'monotone');
});
test('a small plate in the overlay keeps its fill (0x33); a plate that covers most of the picture is drawn with a fainter fill, and its outline pattern and colour are the same either way', () => {
  const small = mk({ half: 30 }); small.ov.draw(0, { objects: false }); const big = mk({ half: 330 }); big.ov.draw(0, { objects: false });
  assert.deepEqual(fills(small.log).slice(0, 1), [0x33], 'a plate of 3 percent of the picture keeps the fill it had');
  const f = fills(big.log)[0]; assert.ok(f != null && f < 0x33 && f >= Math.floor(0x33 * PLATE_FILL.floor) - 1, 'a plate of 70 percent of the picture is drawn fainter: ' + f);
  for (const r of [small, big]) { assert.ok(r.log.some(e => e[0] === 'set:strokeStyle' && e[1] === TIER_STYLE.inferred.color), 'outline colour'); assert.ok(r.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(TIER_STYLE.inferred.dash)), 'outline pattern'); }
});
const W5 = { id: 'IW-5MI', units: ['u0'], from_min: 100, to_min: 200, tier: 'plausible-procedural', start_tier: 'documented', end_tier: 'plausible-procedural' };
test('infantryWindowAt finds the window that holds the unit at the minute, and none outside it or for another unit', () => {
  assert.equal(infantryWindowAt([W5], 'u0', 100).id, 'IW-5MI'); assert.equal(infantryWindowAt([W5], 'u0', 199.9).id, 'IW-5MI'); assert.equal(infantryWindowAt([W5], 'u0', 200), null); assert.equal(infantryWindowAt([W5], 'u0', 99), null); assert.equal(infantryWindowAt([W5], 'u9', 150), null); assert.equal(infantryWindowAt(null, 'u0', 150), null);
});
test('a firing regiment is marked: a ring in the outline pattern of the tier of its window and rays in its colour, and the text names the tiers; a regiment that stands, or that fires outside a window, gets none', () => {
  const a = mk({ act: 'fire', windows: [W5], half: 30 }); a.ov.draw(150, { objects: false });
  const P = TIER_STYLE['plausible-procedural'], cue = a.log.filter(e => e[0] === 'set:strokeStyle' && e[1] === P.color).length; assert.ok(cue >= 1, 'a stroke in the window tier colour');
  assert.ok(a.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(P.dash)), 'in its outline pattern'); assert.equal(a.ov.fireCues, 1, 'the overlay counts the cue'); assert.ok(a.log.some(e => e[0] === 'fillText' && /firing/.test(e[1][0])), 'the label says firing');
  const s = mk({ act: 'stand', windows: [W5], half: 30 }); s.ov.draw(150, { objects: false }); assert.equal(s.ov.fireCues, 0);
  const o = mk({ act: 'fire', windows: [W5], half: 30 }); o.ov.draw(250, { objects: false }); assert.equal(o.ov.fireCues, 0, 'an activity of fire outside any window of the record has no tier to show, and no cue');
});
test('the cue text names the tier of the window, of its start and of its end, and says that each man’s shot is plausible-procedural (the plan’s pace), in full words', () => {
  const t = fireCueText(W5); assert.match(t, /documented/); assert.match(t, /plausible-procedural/); assert.match(t, /each man/i); assert.match(fireCueText({ ...W5, start_tier: 'inferred', end_tier: 'inferred', tier: 'inferred' }), /inferred/);
});
test('the per-man mark is the same triangle in the same tier while the regiment fires (the window tier is on the cue, not on the men)', () => {
  const a = mk({ act: 'fire', windows: [W5] }); a.ov.stage.w = { units: [{ first: 0, count: 6 }] }; a.ov.stage.individualPlace = (g, out) => { out[0] = 380 + g * 8; out[1] = 400; out[2] = 0; return out; }; a.ov.draw(150, { objects: false });
  assert.equal(a.ov.individualsDrawn, 6); assert.ok(a.log.some(e => e[0] === 'set:strokeStyle' && e[1] === TIER_STYLE['plausible-procedural'].color));
});

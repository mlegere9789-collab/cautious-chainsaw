// Round 9 (DEC-CIN9-6): the recoil of the man's body at the shot is the weapon's momentum, not a drawn gesture: tests/cinema9-recoil.test.mjs holds the arithmetic, the inputs' tiers, and the clip (the torso is back at the shot's end and home before the load)
//   node --test docs/battle-theatre/app/tests/cinema9-recoil.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { RECOIL, RECOIL_INPUTS, recoilOf } from '../src/anim3d/recoil.mjs';
import { fireCycleKeys, fireCycleDef } from '../src/anim3d/musketry.mjs';
const W = JSON.parse(fs.readFileSync(new URL('../../kit/weapons.json', import.meta.url))).weapons, M = (Array.isArray(W) ? W.find(w => w.id === 'm1861_springfield') : W.m1861_springfield).specs;
const FX = JSON.parse(fs.readFileSync(new URL('../data/fx3d/weapons.json', import.meta.url))).weapons.m1861_springfield;
test('the documented inputs are the record\'s: the piece\'s weight, the muzzle velocity range and the 60-grain charge come from kit/weapons.json and the fx weapon table', () => {
  assert.equal(M.weight_lb, 9); assert.deepEqual(M.muzzle_velocity_ft_s, RECOIL_INPUTS.muzzleFtS); assert.ok(Math.abs(RECOIL_INPUTS.pieceKg - 9 * 0.45359237) < 1e-9);
  assert.equal(FX.charge.grains, 60); assert.equal(FX.charge.tier, 'documented'); assert.ok(Math.abs(RECOIL_INPUTS.chargeKg - FX.charge.kg) < 1e-9);
});
test('momentum: the impulse is the ball\'s plus the gas\'s, the free recoil of the piece alone is 3 to 4 m/s, the body\'s part is the same impulse over the piece and the upper body, and the torso moves 1 to 2 cm and rocks 1 to 2 degrees', () => {
  const r = RECOIL; assert.ok(r.impulseNs > 12 && r.impulseNs < 16, 'impulse ' + r.impulseNs); assert.ok(r.pieceFreeMs > 3 && r.pieceFreeMs < 4, 'the piece alone ' + r.pieceFreeMs);
  assert.ok(Math.abs(r.bodyMs - r.impulseNs / (RECOIL_INPUTS.pieceKg + RECOIL_INPUTS.upperBodyKg)) < 1e-12); assert.ok(Math.abs(r.backM - r.bodyMs * r.stopS / 2) < 1e-12); assert.ok(r.backM > 0.01 && r.backM < 0.02, 'back ' + r.backM); assert.ok(r.leanDeg > 1 && r.leanDeg < 2, 'lean ' + r.leanDeg);
  assert.equal(r.tier, 'plausible-procedural'); const heavier = recoilOf({ ...RECOIL_INPUTS, upperBodyKg: 70 }), faster = recoilOf({ ...RECOIL_INPUTS, muzzleFtS: [1400, 1400] }); assert.ok(heavier.backM < r.backM && faster.backM > r.backM, 'a heavier man moves less, a faster ball kicks more');
  assert.ok(recoilOf({ ...RECOIL_INPUTS, ballKg: 0 }).impulseNs < r.impulseNs / 4, 'the ball is the bulk of it');
});
test('the fire clip: the torso goes back by RECOIL.backM and leans back by RECOIL.leanDeg 0.10 s after the shot, is home before the load, and the standing, kneeling and lying clips all carry it; the clip says it is plausible-procedural', () => {
  for (const posture of ['stand', 'kneel', 'lie']) {
    const { keys, fireAt } = fireCycleKeys({ posture }), at = t => keys.find(k => Math.abs(k.t - t) < 1e-9), kick = keys.find(k => Math.abs(k.t - (fireAt + 0.10)) < 1e-6);
    assert.ok(kick, posture + ': a key 0.10 s after the shot'); const ch = kick.ch || kick.c || kick; const pel = ch.pel, spE = ch.spE; assert.ok(pel && spE, posture + ': the kick key sets pel and spE');
    const next = keys[keys.indexOf(kick) + 1], pel2 = (next.ch || next.c || next).pel; assert.ok(Math.abs(pel[2] - pel2[2] + RECOIL.backM) < 1e-9, posture + ': back by backM then home (' + pel[2] + ' to ' + pel2[2] + ')');
    assert.ok(Math.abs(spE[0] - (1 - RECOIL.leanDeg)) < 1e-9, posture + ': the spine rocks back by leanDeg from the clip\'s own 1 degree (' + spE[0] + ')');
  }
  assert.equal(fireCycleDef({ id: 'x' }).meta.recoil.tier, 'plausible-procedural');
});

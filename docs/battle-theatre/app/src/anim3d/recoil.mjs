// The recoil of the man's body at the shot (round 9, DEC-CIN9-6), from the weapon's physical impulse. The record gives the piece's weight (9 lb), the charge (60 grains of musket powder: documented, Gibbon 1860) and a muzzle velocity range
// (1,000 to 1,400 ft/s; kit/weapons.json). It gives no bullet weight for the M1861 beyond the kit's note of the Burton ball, 1.14 oz (about 500 grains), and no figure for how the man takes the kick: those two are this file's own look numbers,
// PLAUSIBLE-PROCEDURAL, and the result is marked so (the clip's meta carries it). What follows is momentum: the shot's impulse J = m_ball v + k m_charge v (the powder gas leaves with about k times the ball's speed), shared by the piece and the
// upper body that holds it (M = piece + upper body); the body stops it in STOP_S, so the torso moves back by V STOP_S / 2 and rocks back by that over the lever of the spine. The piece's own kick (5 cm back, 3.4 degrees up) is the clip's, from before.
export const RECOIL_INPUTS = Object.freeze({
  ballKg: 0.0323, ballBasis: 'Burton ball 1.14 oz (about 500 gr), kit/weapons.json notes: plausible-procedural',
  chargeKg: 0.0038879346, chargeBasis: '60 grains of musket powder, documented (Gibbon 1860, INF-AMMO-06)',
  muzzleFtS: [1000, 1400], muzzleBasis: 'kit/weapons.json (the M1861: 1,000 to 1,400 ft/s), the middle is used',
  pieceKg: 9 * 0.45359237, pieceBasis: 'about 9 lb, kit/weapons.json',
  gasFactor: 1.5, upperBodyKg: 35, stopS: 0.08, leverM: 0.6, gasBasis: 'look numbers of this file: plausible-procedural',
});
const FT = 0.3048;
export function recoilOf(I = RECOIL_INPUTS) {
  const v = (I.muzzleFtS[0] + I.muzzleFtS[1]) / 2 * FT, J = I.ballKg * v + I.gasFactor * I.chargeKg * v, M = I.pieceKg + I.upperBodyKg, V = J / M, dx = V * I.stopS / 2, lean = Math.atan2(dx, I.leverM) * 180 / Math.PI;
  return { muzzleMs: v, impulseNs: J, pieceFreeMs: J / I.pieceKg, bodyMs: V, backM: dx, leanDeg: lean, stopS: I.stopS, tier: 'plausible-procedural' };
}
export const RECOIL = Object.freeze(recoilOf());

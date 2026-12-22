// Flight time and impact for the `impact` event (FX request R-FX-1 in BT-EVENTS.md). Ranges are the PRINTED per-elevation ranges of drill/ordnance_tables.json (Gibbon 1860 appendix, Instruction for Field Artillery
// 1863 p. 43-44; the readings that the checker flags damaged are left out). Time of flight is NOT printed in any acquired text: it is derived as the flight time of the vacuum trajectory that reproduces the printed range
// at that elevation (v_eff^2 = R g / sin 2 theta, T = 2 v_eff sin theta / g). Air drag makes the real flight longer; the derived time is therefore a lower bound within roughly 10-20 percent: tier INFERRED (arithmetic on
// documented ranges), registered in ANIM3D-NOTES. The Bormann time fuze is cut to burst at the target (maximum 5.5 s, ORD-FUZE-FA); a burst earlier or later than the target by `fuzeErrorS` is the Confederate-fuze behaviour
// the plan documents for July 3 (carried as a scenario value, default 0).
const YD = 0.9144, G = 9.80665;
export const RANGE_TABLE_YD = { // elevation (degrees) -> range (yards), shot unless named
  napoleon_12pdr_m1857: { shot: [[0, 325], [1, 620], [2, 875], [3, 1200], [5, 1680]], shell: [[3.75, 1300]], case: [[3.75, 1130]], src: ['ORD-RNG-FA-LT12', 'ORD-RNG-GB-NEW12'] },
  '6pdr_field_gun': { shot: [[1, 675], [2, 870], [3, 1140], [4, 1250], [5, 1523]], src: ['ORD-RNG-FA-6', 'ORD-RNG-GB-6'] },
  '12pdr_howitzer': { shot: [[5, 1072]], src: ['ORD-RNG-GB-12HOW'] },
  '24pdr_howitzer': { shell: [[0, 295], [1, 516], [3, 976]], src: ['ORD-RNG-GB-24HOW'] },      // Gibbon 1860 p. 42, 2.0 lb charge, shell: the three readings Gibbon's own OCR gives cleanly; 2 deg (damaged), 4 deg ("1X29") and 5 deg (read from the Ordnance Manual, not from the cited page) are left out
};
const GENERIC = 'napoleon_12pdr_m1857';
export function elevationForRange(rangeM, weaponId, round = 'shot') {
  const T = RANGE_TABLE_YD[weaponId] || RANGE_TABLE_YD[GENERIC], tab = T[round] || T.shot; if (!tab) return NaN;          // a piece with no table for this projectile (a howitzer's solid shot): no impact is invented
  const rows = tab.map(([e, y]) => [e, y * YD]);
  if (rangeM <= rows[0][1]) return rows[0][0]; for (let i = 1; i < rows.length; i++) if (rangeM <= rows[i][1]) { const [e0, r0] = rows[i - 1], [e1, r1] = rows[i]; return e0 + (e1 - e0) * (rangeM - r0) / (r1 - r0); }
  return NaN;                                    // beyond the printed table: no impact is invented
}
export function flightTimeS(rangeM, elevDeg) { const th = elevDeg * Math.PI / 180; if (!(th > 0) || !isFinite(th)) return NaN; const v2 = rangeM * G / Math.sin(2 * th); return 2 * Math.sqrt(v2) * Math.sin(th) / G; }
// Level fire, inside the first printed range at 0 degrees (the Napoleon's 325 yd: canister and close shot fly level to the target, the vacuum formula has no time at 0 degrees): the speed is the one the NEAREST printed reading above 0 degrees implies
// (v_eff^2 = R g / sin 2 theta, the same derivation as above), the time is range / speed. Inferred, a lower bound like every time here (the descriptor says so: flightBasis 'level_fire_nearest_reading', tier 'inferred'). Any range up to the first reading above 0 degrees takes it (monotone in range: tests/gun-detachment.test.mjs).
export function levelFireTimeS(rangeM, weaponId, round = 'shot') {
  const T = RANGE_TABLE_YD[weaponId] || RANGE_TABLE_YD[GENERIC], tab = T[round] || T.shot; if (!tab) return NaN;
  const row = tab.find(([e]) => e > 0); if (!row) return NaN; const th = row[0] * Math.PI / 180, v = Math.sqrt(row[1] * YD * G / Math.sin(2 * th)); return rangeM / v;
}
export const FUZE_MAX_S = 5.5;
// impact descriptor for one gun shot at a target point: returns null when the range is beyond the printed tables
export function gunImpact(weaponId, round, rangeM, fuzeErrorS = 0, out = {}) {
  const tr = round === 'canister' || round === 'double_canister' ? 'shot' : round === 'shell' ? 'shell' : round === 'case' ? 'case' : 'shot', e = elevationForRange(rangeM, weaponId, tr); if (!isFinite(e)) return null;
  const tab = (RANGE_TABLE_YD[weaponId] || RANGE_TABLE_YD[GENERIC])[tr] || RANGE_TABLE_YD[GENERIC].shot, level = rangeM <= (tab.find(([q]) => q > 0) || tab[0])[1] * YD;           // up to the first printed reading ABOVE 0 degrees (the Napoleon's 620 yd at 1 degree; for a piece whose table starts above 0 degrees, its first reading): level fire. Below it the vacuum formula with a tiny interpolated elevation gives a time that FALLS just past the first printed range (0.75 s at 325 yd, 0.14 s at 330 yd)
  const T = level ? levelFireTimeS(rangeM, weaponId, tr) : flightTimeS(rangeM, e); if (!isFinite(T)) return null;
  out.elevDeg = e; out.flightS = T; out.flightBasis = level ? 'level_fire_nearest_reading' : 'vacuum_from_printed_range'; out.kind = round === 'shell' ? 'shell_burst' : round === 'case' ? 'case_burst' : round === 'canister' || round === 'double_canister' ? 'canister' : 'solid_strike';
  out.fuze = round === 'shell' || round === 'case' ? 'time' : round === 'shot' ? 'none' : 'none'; out.fuzeS = out.fuze === 'time' ? Math.min(FUZE_MAX_S, Math.max(0, T + fuzeErrorS)) : 0; out.burstAtS = out.fuze === 'time' ? out.fuzeS : T; out.tier = 'inferred'; return out;
}

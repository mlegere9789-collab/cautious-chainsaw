// The wind and the clock the cloth of a flag moves in (round 9, DEC-CIN9-2; the shaders are crowd/flag-shader.mjs). The same wind the foliage sways in (ext/vegetation/wind.mjs: the weather timeline's mean speed and direction when the effects
// layer runs, else the environment layer's wind range with the direction the plan gives), kept here as a small pure function of the core so that the core does not import an added layer; tests/cinema9-flags.test.mjs holds the two equal.
// A minute with no wind figure gives no wind: the cloth hangs. Nothing is invented. Pure: no DOM, no GPU.
export const FROM_DEG = 191.25, MPH = 0.44704, STARS35_FROM = (30 + 4 - 1) * 1440;       // the plan's wind direction (S to SSW, PDF B.10.1); metres per second in a mile per hour; 4 July 1863 00:00 in the clock's minutes (West Virginia's star: FIG-EV-STAR-COUNT-1863)
export function windOf(th) {
  const w = th && th.fxInfo && th.fxInfo.wind;
  if (w && Number.isFinite(w.toX) && Number.isFinite(w.toZ)) { const sp = Math.hypot(w.toX, w.toZ); if (sp > 1e-6) return { x: w.toX / sp, z: w.toZ / sp, speed: sp }; return null; }
  const e = th && th.wx && th.wx.wind, mph = e && e.mph;
  if (Array.isArray(mph) && mph.length === 2 && Number.isFinite(mph[0]) && Number.isFinite(mph[1])) { const sp = (mph[0] + mph[1]) / 2 * MPH, b = FROM_DEG * Math.PI / 180; if (sp > 1e-6) return { x: -Math.sin(b), z: Math.cos(b), speed: sp }; }
  return null;
}
/** how much of the movement is drawn: all of it at the pace of the weather, less as the clock runs faster, none for a viewer who asks for reduced motion */
export const flagShare = (speed, reducedMotion) => (reducedMotion ? 0 : 1 / (1 + ((Number.isFinite(speed) && speed > 1 ? speed : 1) - 1) / 4));
/** { x, z, speed (m/s, already scaled by the share), t (seconds of the clock within the hour: the phase stays small and exact in a float, as the foliage's), stars, anvStars } for the host */
export function flagWindOf(th, tMin, clockSpeed, reducedMotion) {
  const w = windOf(th), share = flagShare(clockSpeed, reducedMotion);
  return { x: w ? w.x : 0, z: w ? w.z : 0, speed: w && share > 0 ? w.speed * share : 0, t: (tMin % 60) * 60, stars: tMin >= STARS35_FROM ? 35 : 34, anvStars: 13 };
}

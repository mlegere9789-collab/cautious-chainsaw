// Colour grade of the picture: a pure function of the light state (environment.mjs light().tint), so a node test can prove its limits. Three CSS layers over the canvas:
//   multiply  (the earlier grade, unchanged): night blue, golden hour, overcast grey
//   lift      (screen): raises the blacks. Night gets a cool lift (cold shadows, never black: serves gate Q10), golden hour a warm one; day none. A screen layer can only add light.
//   vignette  (radial, ink): darkens the corners by at most VIGNETTE_MAX (day) or CINEMA_VIGNETTE_MAX (cinema mode). The centre is untouched, so no unit, structure or activity in the
//             middle two thirds of the frame is dimmed by it; at the corners it takes at most 16 percent of the light, never more (the luminance floor is relative to that).
// The grade is presentation only: it adds no content and moves no unit. It is a modern film look, not a claim about how 1863 looked (said in the About panel).
export const VIGNETTE_MAX = 0.12, CINEMA_VIGNETTE_MAX = 0.16, VIGNETTE_INNER = 0.58, NIGHT_KEEP = 0.6;
const clamp01 = v => Math.min(1, Math.max(0, v));
export function computeGrade(tint, { cinema = false } = {}) {
  const m = [1, 1, 1], mix = (c, k) => { for (let i = 0; i < 3; i++) m[i] *= 1 - k * (1 - c[i] / 255); };
  mix([64, 86, 150], tint.night); mix([255, 205, 150], tint.warm); mix([188, 196, 208], tint.grey);
  // The night blue of the multiply is a hue. Multiplying by it also cuts the picture's light to under half, and the exposure (src/environment.mjs) has already set how bright the night is, so the cut is taken out in
  // part: the multiply is divided by its strongest channel to the power NIGHT_KEEP (0 = the earlier grade exactly, 1 = hue only, blue untouched). Day and golden hour (night tint 0) are unchanged.
  const mx = Math.max(m[0], m[1], m[2]), k = tint.night > 0 ? mx ** -NIGHT_KEEP : 1, mul = m.map(v => Math.min(255, Math.round(v * k * 255)));
  // lift: cool at night, warm at golden hour (screen adds this colour: channel values stay below 48, a lift not a wash)
  const night = clamp01(tint.night), warm = clamp01(tint.warm / 0.16);
  const lift = [Math.round(6 * night + 40 * warm), Math.round(9 * night + 22 * warm), Math.round(22 * night + 6 * warm)];
  // vignette: a little deeper at the ends of the day, where the eye wants the frame closed in; capped
  const cap = cinema ? CINEMA_VIGNETTE_MAX : VIGNETTE_MAX, ends = clamp01(Math.max(night, warm)), vignette = +(cap * (0.55 + 0.45 * ends)).toFixed(3);
  return { mul, lift, vignette };
}
// the worst case light the corners keep, relative to the same picture without a vignette (1 = untouched). The vignette colour is near black ink, so this is 1 - alpha.
export const cornerKeep = g => 1 - g.vignette;
export const vignetteCSS = g => `radial-gradient(ellipse at 50% 50%, rgba(6,8,16,0) ${Math.round(VIGNETTE_INNER * 100)}%, rgba(6,8,16,${g.vignette}) 100%)`;

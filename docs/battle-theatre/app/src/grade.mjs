// Colour grade of the picture: a pure function of the light state (environment.mjs light().tint), so a node test can prove its limits. Three CSS layers over the canvas:
//   multiply  (the earlier grade, unchanged): night blue, golden hour, overcast grey
//   lift      (screen): raises the blacks. Night gets a cool lift (cold shadows, never black: serves gate Q10), golden hour a warm one; day none. A screen layer can only add light.
//   vignette  (radial, ink): darkens the corners by at most VIGNETTE_MAX (day) or CINEMA_VIGNETTE_MAX (cinema mode). The centre is untouched, so no unit, structure or activity in the
//             middle two thirds of the frame is dimmed by it; at the corners it takes at most 16 percent of the light, never more (the luminance floor is relative to that).
// The grade is presentation only: it adds no content and moves no unit. It is a modern film look, not a claim about how 1863 looked (said in the About panel).
export const VIGNETTE_MAX = 0.12, CINEMA_VIGNETTE_MAX = 0.16, VIGNETTE_INNER = 0.58, NIGHT_KEEP = 0.6;
const clamp01 = v => Math.min(1, Math.max(0, v));
export const SHADOW_LIFT = 12, SKY_AMBIENT = [0.16, 0.22, 0.34];      // levels (of 255) of blue at full adaptation; the renderer's sky ambient colour (render/prototype/src/shaders.mjs, amb: the upward end)
/** Round 10 (DEC-CIN10-1): where the canopy reveal shows the ground under a thinned wood at night, the eye is looking into shadow: the shadow lift (below) is in play in proportion to the reveal's strength w (0..1) and to how
 *  much night there is (tint.night), at most REVEAL_SHADOW of its full weight, never less than the low-light adaptation already gives. Zero by day, at dusk (tint.night 0), with no reveal, and with the adaptation switched off.
 *  Plausible-procedural, the same basis as the shadow lift; the floor of Q10 is not touched. A pure function of the tint and the reveal strength. */
export const REVEAL_SHADOW = 0.8;
export function withRevealShadow(tint, w, adaptOn = true) {
  if (!adaptOn || !(w > 0) || !(tint && tint.night > 0)) return tint; const k = REVEAL_SHADOW * clamp01(tint.night) * clamp01(w), sh = Math.max(tint.shadow || 0, k);
  return sh === (tint.shadow || 0) ? tint : { ...tint, shadow: sh };
}
export function computeGrade(tint, { cinema = false } = {}) {
  const m = [1, 1, 1], mix = (c, k) => { for (let i = 0; i < 3; i++) m[i] *= 1 - k * (1 - c[i] / 255); };
  mix([64, 86, 150], tint.night); mix([255, 205, 150], tint.warm); mix([188, 196, 208], tint.grey);
  // The night blue of the multiply is a hue. Multiplying by it also cuts the picture's light to under half, and the exposure (src/environment.mjs) has already set how bright the night is, so the cut is taken out in
  // part: the multiply is divided by its strongest channel to the power NIGHT_KEEP (0 = the earlier grade exactly, 1 = hue only, blue untouched). Day and golden hour (night tint 0) are unchanged.
  const mx = Math.max(m[0], m[1], m[2]), k = tint.night > 0 ? mx ** -NIGHT_KEEP : 1, mul = m.map(v => Math.min(255, Math.round(v * k * 255)));
  // lift: cool at night, warm at golden hour (screen adds this colour: channel values stay below 48, a lift not a wash)
  const night = clamp01(tint.night), warm = clamp01(tint.warm / 0.16);
  const lift = [Math.round(6 * night + 40 * warm), Math.round(9 * night + 22 * warm), Math.round(22 * night + 6 * warm)];
  // shadow lift (plausible-procedural, with the low-light adaptation it follows: tint.shadow is 0 unless the adaptation is lifting the exposure): a gain scales the whole picture, so the shadow sides stay near navy (5th percentile 14 to 17 of 255 at the dark minutes).
  // A little more of the night sky's own ambient light, in its colour (the renderer's sky ambient 0.16, 0.22, 0.34: hue kept), is screened over, which lifts the dark pixels by up to SHADOW_LIFT levels in blue and leaves bright ones almost alone (a screen adds less the brighter the pixel is). Bounded, zero by day, at dusk and on bright nights.
  const sh = clamp01(tint.shadow || 0); if (sh > 0) for (let i = 0; i < 3; i++) lift[i] += Math.round(10 * sh * SHADOW_LIFT * SKY_AMBIENT[i] / SKY_AMBIENT[2]) / 10;
  // vignette: a little deeper at the ends of the day, where the eye wants the frame closed in; capped
  const cap = cinema ? CINEMA_VIGNETTE_MAX : VIGNETTE_MAX, ends = clamp01(Math.max(night, warm)), vignette = +(cap * (0.55 + 0.45 * ends)).toFixed(3);
  return { mul, lift, vignette };
}
// the worst case light the corners keep, relative to the same picture without a vignette (1 = untouched). The vignette colour is near black ink, so this is 1 - alpha.
export const cornerKeep = g => 1 - g.vignette;
export const vignetteCSS = g => `radial-gradient(ellipse at 50% 50%, rgba(6,8,16,0) ${Math.round(VIGNETTE_INNER * 100)}%, rgba(6,8,16,${g.vignette}) 100%)`;

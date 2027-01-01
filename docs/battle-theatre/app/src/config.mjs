// Paths and constants of the Battle Theatre page shell. Everything is relative to this file, so the shell works from any static root that
// contains docs/battle-theatre (the prototype renderer, GOVERNANCE, environment and this app are siblings).
const here = new URL('./', import.meta.url);
export const URLS = {
  app: new URL('../', here).href,
  proto: new URL('../../render/prototype/', here).href,          // renderer modules + terrain
  gov: new URL('../../GOVERNANCE/', here).href,
  env: new URL('../../environment/', here).href,
  data: new URL('../data/', here).href,
  hist: new URL('../../history/', here).href,                   // history/units.json, arrivals.json, not_on_field.json
  structures: new URL('../../structures/', here).href,
  kit: new URL('../../kit/', here).href,
};
export const SIM_CODE = 'bt-app-0.1';
export const SEED = 1863;
export const LABEL_PLACEHOLDER = 'Modelled placeholder';
export const TIERS = ['documented', 'inferred', 'plausible-procedural', 'open gap'];
export const TIER_STYLE = {                       // colour + shape + outline pattern, so tier never depends on colour alone
  'documented':           { color: '#6fcf97', dash: [],      glyph: 'circle',   label: 'Documented' },
  'inferred':             { color: '#e0b250', dash: [7, 4],  glyph: 'diamond',  label: 'Inferred' },
  'plausible-procedural': { color: '#b79cf2', dash: [2, 4],  glyph: 'triangle', label: 'Plausible-procedural' },
  'open gap':             { color: '#ef7d6b', dash: [10, 3, 2, 3], glyph: 'square', label: 'Open gap' },
};
export const SPEEDS = [0.25, 0.5, 1, 2, 4, 8, 15, 30, 60];
export const DEFAULTS = { nightFloor: 0.38, nightAdapt: true, renderScale: 1, nearR: 40, midR: 300 };
export const GROUND_NOTE = 'The ground is a reconstruction, not a record of 1863 (RECONSTRUCTED, not documented; plausible-procedural; DEC-GROUND-CORRECT-1, DEC-GROUND-CORRECT-2). Its base is the 2022 aerial photograph and the 2017 lidar bare-earth heights of the 3D Elevation Program. Every mapped post-1863 feature of the held layers that touches it is treated: 15,941 (buildings, roads, paths, parking, monuments, signs, poles, golf and sports land, tree canopy absent in 1863) are painted out of the aerial with ground taken from the same photograph (about a third of its pixels), and 176 earthwork polygons and 22 road cut or fill candidates are levelled in the heights by the smooth surface of the ground around them. Among the 176 are 14 polygons that the 1868-69 Warren survey cannot resolve (it neither shows nor refutes the change): they are levelled, and that conflict is open, no default chosen. 156 polygons and 36 candidates lie wholly in the added east and north ground, where the height is the edge of the elevation data continued flat, so none of their relief is present to level; 26 candidates are within their own stated error and are not applied. NOT corrected: anything that is in none of the held layers (the aerial and the lidar heights still show whatever recent change those layers do not map, such as later fences, tracks, ponds and grading), trees of 1863 that are gone (not added), and the true 1863 shape of the ground, which is not recorded as a raster and is not shown (open gaps EG-GROUND-CORRECT-1, EG-GROUND-AUDIT-1; the Warren-derived raster is not held). The strips added to the east and north (about 2.8 km each, for the East Cavalry Field and the north of the town) carry the same aerial photograph where it is held, but their heights are the height of the edge of the elevation data continued flat, not measured, and a corner of the aerial is filled from its neighbours; the structure records cover the old ground only, so no building or marker stands on them and only the roads and fences that run on from the old ground continue into them: plausible-procedural.';
// The renderer API the shell asks for. The weather and the effects are drawn on WebGL2 only (the WebGPU path computes their state but draws nothing, and it has not been seen),
// so WebGL2 is the default. WebGPU is used only when the address says ?api=webgpu; ?api=auto asks for WebGPU first with a WebGL2 fallback; ?api=webgl2 is the default spelled out.
export function chooseApi(search = '') {
  let v = null; try { v = new URLSearchParams(search).get('api'); } catch { /* none */ }
  return v === 'webgpu' ? 'webgpu' : v === 'auto' ? 'auto' : 'webgl2';
}
export const API_NOTE = 'WebGL2 is the default renderer: it draws the weather and the effects. WebGPU (?api=webgpu) has not been seen drawing them.';

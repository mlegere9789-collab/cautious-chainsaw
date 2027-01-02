// The dress of the epilogue crowd (R22 phase C, DEC-R22-EPILOGUE-DRESS-1): from the per-person kit manifest of the epilogue kit (kit/epilogue_kit.json, src/history/manifest.mjs) through the battle figures' own
// outfit resolution (variants.mjs variantFromManifest with the visuals table visuals.mjs) to ONE DRESS ROW per distinct appearance: six RGBA8 texels the epilogue figure shader reads (ext/epilogue/gl.mjs).
// One person, one manifest: person k of a kit unit is the manifest `${unit}:${k padded to 4}` with the project seed 1863 on 19 November 1863 (the same manifests the figure validator checks against a second, independent generator);
// the crowd of N draws the first indices of each unit. The build script of the dress table bakes the table and the index of every person into data/epilogue-dress.json; the browser reads that file.
// Every colour is plausible-procedural (palette.mjs, F-COLOUR-RGB), every garment a stand-in where visuals.mjs says so; nothing here is documented. Pure: no Math.random, no wall clock.
import { hash4 } from '../../../sim/rng.mjs';
import { ITEM_VISUALS } from './visuals.mjs';
import { COLOUR } from './palette.mjs';

export const DRESS_TEXELS = 6, DRESS_ROW_BYTES = DRESS_TEXELS * 4, DRESS_SCHEMA = 'epilogue-dress-1';
export const DRESS_SEED = 1863, DRESS_DATE = '1863-11-19', DRESS_RANK = 'private';
// texel layout (RGBA8): 0 coat rgb + cut (0 short, 1 mid, 2 long; +4 long skirt) | 1 lower garment rgb | 2 headwear rgb + shape | 3 drape rgb + bits (DRAPE) | 4 shoe rgb + bits (HAND) | 5 headwear trim rgb
export const DRAPE = { shawl: 1, cloak: 2, overcoat: 4, sling: 8, crutch: 16, scarf: 32, rosette: 64 };
export const HAND = { gloves_kid: 1, gloves_white: 2, belt: 4, cartbox: 8 };
export const SHAPES = { felt: 0, bonnet: 1, veil: 2, cap: 3, kepi: 4, wide: 5 };
const SHAPE_OF_KIND = { slouch: 0, straw: 1, cap: 3, forage: 3, kepi: 4, hardee: 5, fez: 3, turban: 3, garibaldi: 0, sprig: 4, deertail_kepi: 4 };
const CUT_LEN = { frock: 2, frock_double: 2, sack: 1, civilian: 1, tunic6: 1 };          // the rest (short_jacket, shell_cs, zouave, shirt) draw short
const h = (seed, k) => hash4(seed >>> 0, k, 0, 7);
export const personId = (unit, k) => `${unit}:${String(k).padStart(4, '0')}`;
const rgb = w => { const c = COLOUR[w]; if (!c) throw new Error('unknown colour word ' + w); return c; };
const pick = (list, seed, salt) => list[h(seed, salt) % list.length];

// Builds the dress row of one person from the kit manifest and its outfit variant (variantFromManifest). Returns { row: number[24], drawn: { item: how }, notes }.
// `drawn` says, for every item of the manifest, what the figure shows of it: the garment, a drape, an aid, or nothing (and why): nothing is left out silently.
export function dressRowOf(m, V) {
  const seed = m.seed, row = new Array(DRESS_ROW_BYTES).fill(0), put = (t, c, a = 0) => { row.splice(t * 4, 4, c[0], c[1], c[2], a); }, drawn = {};
  const items = f => (m.fields[f] ? m.fields[f].items : []);
  const P = V.palette, col = (slot, fallback = 'civ_black_cloth') => P[slot] || rgb(fallback);
  // coat (the field `coat` holds the dress of a woman: a long skirt)
  const coat = V.parts.coat, skirt = !!(items('coat')[0] && ITEM_VISUALS[items('coat')[0]].skirt);
  put(0, col(7), (coat ? CUT_LEN[coat.cut] ?? 0 : 0) | (skirt ? 4 : 0));
  for (const i of items('coat')) drawn[i] = skirt ? 'the bodice and the long skirt (stand-in form)' : 'the coat, in its colour and length';
  // lower garment: trousers of the man and the boy; under a skirt the colour of the dress
  put(1, skirt ? col(7) : V.parts.trousers ? col(10) : col(7));
  for (const i of items('trousers')) drawn[i] = 'the legs, in their colour';
  // headwear
  const hatItem = items('headgear')[0], hs = hatItem ? ITEM_VISUALS[hatItem] : null;
  put(2, col(12), hs ? (hs.shape != null ? hs.shape : SHAPE_OF_KIND[hs.kind] ?? 0) : 0); put(5, col(13, 'civ_black_cloth'));
  if (hatItem) drawn[hatItem] = hs.stand_in ? 'the hat (stand-in form: ' + hs.stand_in + ')' : 'the hat, in its form and colour';
  // shoes
  put(4, col(19, 'black_leather'));
  for (const i of items('shoes')) drawn[i] = 'the feet, black' + (ITEM_VISUALS[i].stand_in ? ' (stand-in form)' : '');
  // drapes, aids, gloves, belt: the accoutrements of the manifest
  let bits = 0, hand = 0, dcol = null;
  for (const i of items('accoutrements')) {
    const s = ITEM_VISUALS[i]; if (!s) throw new Error('no visual for ' + i);
    if (s.acc === 'shawl' || s.acc === 'cloak' || s.acc === 'overcoat') { bits |= DRAPE[s.acc]; dcol = dcol || rgb(pick(s.col, seed, 60)); drawn[i] = s.acc === 'shawl' ? 'a shawl over the shoulders' : s.acc === 'cloak' ? 'a cloak over the shoulders and the back' : 'an overcoat over the coat'; }
    else if (s.acc === 'sling') { bits |= DRAPE.sling; drawn[i] = 'a linen sling, the arm bound'; } else if (s.acc === 'crutch') { bits |= DRAPE.crutch; drawn[i] = 'a wooden crutch at the side'; }
    else if (s.acc === 'scarf') { bits |= DRAPE.scarf; drawn[i] = 'the white satin scarf across the breast'; } else if (s.acc === 'rosette') { bits |= DRAPE.rosette; drawn[i] = 'the rosette on the left breast'; }
    else if (s.acc === 'gloves') { hand |= i === 'civ_gloves_white_marshal' ? HAND.gloves_white : HAND.gloves_kid; drawn[i] = 'the hands, gloved'; }
    else if (i === 'overcoat_sky_blue_caped') { bits |= DRAPE.overcoat; dcol = dcol || rgb('sky_blue'); drawn[i] = 'a caped overcoat over the coat'; }
    else if (s.cls === 'belt') { hand |= HAND.belt; drawn[i] = 'the belt at the waist'; } else if (s.cls === 'cartbox') { hand |= HAND.cartbox; drawn[i] = 'the cartridge box at the hip'; }
    else drawn[i] = 'not drawn: no part of the crowd figure shows it';
  }
  put(3, dcol || [0, 0, 0], bits); row[4 * 4 + 3] = hand;
  for (const i of items('bayonet')) drawn[i] = 'no bayonet (none assigned: EG-0999)';
  return { row, drawn };
}
export const rowKey = row => row.join(',');

// ---- the browser side: the baked file, the table, the person -> row lookup
const b64 = s => { const bin = typeof atob === 'function' ? atob(s) : Buffer.from(s, 'base64').toString('binary'), a = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i); return a; };
export class EpilogueDress {
  constructor(data) {
    if (!data || data.schema !== DRESS_SCHEMA) throw new Error('the epilogue dress data is not ' + DRESS_SCHEMA);
    this.data = data; this.rows = b64(data.rows_b64); this.nRows = this.rows.length / DRESS_ROW_BYTES; this.idx = {};
    for (const [u, r] of Object.entries(data.units)) { const bytes = b64(r.index_b64); this.idx[u] = new Uint16Array(bytes.buffer, bytes.byteOffset, bytes.length / 2); if (this.idx[u].length !== r.figures) throw new Error(`${u}: the index holds ${this.idx[u].length} persons, the record says ${r.figures}`); }
    if (this.nRows * DRESS_ROW_BYTES !== this.rows.length || this.nRows !== data.rows) throw new Error('the dress table is not whole rows');
  }
  // the dress row of person k of a kit unit: the person's own manifest, never a class average; a person beyond the baked count is an error (no wrapping, no thinning)
  rowOf(unit, k) { const a = this.idx[unit]; if (!a) throw new RangeError('no dress baked for the kit unit ' + unit); if (k < 0 || k >= a.length) throw new RangeError(`person ${k} of ${unit} is beyond the ${a.length} baked`); return a[k]; }
  figures(unit) { return this.idx[unit] ? this.idx[unit].length : 0; }
  // the RGBA8 texture the shader reads: DRESS_TEXELS wide, one row per distinct appearance
  texture() { return { width: DRESS_TEXELS, height: this.nRows, data: this.rows }; }
}

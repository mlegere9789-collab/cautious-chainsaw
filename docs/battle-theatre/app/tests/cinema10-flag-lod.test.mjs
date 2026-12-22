// Round 10 (DEC-CIN10-4): the flag at 13 to 75 m. Round 9's frames showed the colours of men beyond 13 m as flat slabs of one mean colour (a dark mauve or pink board the size of a man, lit from behind): the merged mid and low class meshes lost the cloth's
// marker (it was read from the part's meta, which a merged mesh does not have) and carried the NATIONAL cloth for every kind of flag. Now a merged mesh records which of its vertices are cloth (meta.clothRanges), the mesh store marks them like the near parts,
// and the class of a bearer names his kind of flag, so the cloth is the right kind and size and goes through the same cloth program (hang, stream, ripple, stripes, stars) at every distance the figures are drawn as figures.
//   node --test docs/battle-theatre/app/tests/cinema10-flag-lod.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { FigureLibrary, composeMerged, partsForSilhouette, silhouetteKey, silhouetteOf } from '../src/figures3d/library.mjs';
import { MeshStore } from '../src/crowd/meshes.mjs'; import { FLAG_SIZE } from '../src/figures3d/flags.mjs'; import { MAT } from '../src/figures3d/palette.mjs';
const lib = new FigureLibrary(); const sil = flag => ({ army: 'u', coat: 'S', hat: 'kepi', trou: 's', shoe: 'sh', wclass: 'long', load: 0, flag });
test('the class of a bearer names his flag: the national colour keeps the old key, every other kind has its own class; a man with an instrument or none is as before', () => {
  assert.equal(silhouetteKey(sil('F')), 'u|S|kepi|s|sh|long|0|F', 'national: the key of earlier rounds'); assert.notEqual(silhouetteKey(sil('F:anv_battle')), silhouetteKey(sil('F'))); assert.notEqual(silhouetteKey(sil('F:us_regimental_gap')), silhouetteKey(sil('F:anv_battle')));
  const kinds = ['anv_battle', 'us_regimental_gap', 'irish_green_gap', 'cav_guidon', 'ambulance_gap']; for (const k of kinds) { const p = partsForSilhouette(sil('F:' + k)).map(x => x.id); assert.ok(p.includes('staff') && p.includes(`flag:${k}:intact`), k); assert.ok(!p.includes('flag:us_national:intact')); }
  assert.ok(partsForSilhouette(sil('F')).some(x => x.id === 'flag:us_national:intact')); assert.ok(partsForSilhouette(sil('drum')).some(x => x.id === 'instr:drum'));
});
test('silhouetteOf gives F for the national colour and F:kind for the others', () => {
  const V = f => ({ army: 'union', parts: { coat: { cut: 'short_jacket' }, hat: { kind: 'kepi' }, trousers: { cut: 'straight' }, shoes: { kind: 'brogan' } }, weapon: null, flag: f }); assert.equal(silhouetteOf(V('us_national'), 0).flag, 'F'); assert.equal(silhouetteOf(V('anv_battle'), 0).flag, 'F:anv_battle'); assert.equal(silhouetteOf(V(null), 0).flag, '-');
});
for (const [flag, kind] of [['F', 'us_national'], ['F:anv_battle', 'anv_battle'], ['F:us_regimental_gap', 'us_regimental_gap']]) for (const lod of [1, 2]) {
  test(`the merged mesh of a ${kind} bearer at LOD ${lod} knows its cloth vertices (and only them): they are the vertices of the cloth part, with u in the flag byte and v in the uv; the cloth has the size of its kind`, () => {
    const m = composeMerged(lib, partsForSilhouette(sil(flag)), lod, null).finalize(); const cr = m.meta.clothRanges; assert.ok(Array.isArray(cr) && cr.length === 1, 'one cloth part'); const [a, b] = cr[0]; assert.ok(b > a && b <= m.nv);
    let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9; for (let i = a; i < b; i++) { assert.ok(m.uv[i * 2] >= 0 && m.uv[i * 2] <= 1 && m.uv[i * 2 + 1] >= 0 && m.uv[i * 2 + 1] <= 1, 'unit uv'); minX = Math.min(minX, m.pos[i * 3]); maxX = Math.max(maxX, m.pos[i * 3]); minY = Math.min(minY, m.pos[i * 3 + 1]); maxY = Math.max(maxY, m.pos[i * 3 + 1]); }
    const [hoist, fly] = FLAG_SIZE[kind]; if (kind !== 'cav_guidon') { assert.ok(Math.abs((maxY - minY) - hoist) < 0.02, `hoist ${(maxY - minY).toFixed(3)} vs ${hoist}`); assert.ok(Math.abs((maxX - minX) - fly) < 0.02, `fly ${(maxX - minX).toFixed(3)} vs ${fly}`); }
    const st = new MeshStore(1 << 14, 1 << 15), e = st.add('m', m), O = i => i * 28; for (let i = 0; i < m.nv; i++) { const o = O(e.firstVertex + i), inC = i >= a && i < b; assert.equal(st.vb[o + 19], inC ? 255 : 0, 'marker at ' + i); if (inC) { assert.ok(Math.abs(st.vb[o + 18] / 255 - m.uv[i * 2 + 1]) <= 1 / 255 + 1e-6, 'v'); } else assert.equal(st.vb[o + 18], 0); }
  });
}
test('a merged mesh with no flag has no cloth range, and the mesh store marks nothing in it', () => {
  const m = composeMerged(lib, partsForSilhouette(sil('-')), 1, null).finalize(); assert.deepEqual(m.meta.clothRanges, []); const st = new MeshStore(1 << 14, 1 << 15), e = st.add('m', m); for (let i = 0; i < m.nv; i++) assert.equal(st.vb[(e.firstVertex + i) * 28 + 19], 0);
  assert.ok(MAT.FLAG_WHITE >= 0);
});
test('the mesh store still takes the near parts by their own meta (a cloth part marks all its vertices), and the source says the merged mesh is read by its ranges', () => {
  const s = fs.readFileSync(new URL('../src/crowd/meshes.mjs', import.meta.url), 'utf8'); assert.ok(/clothRanges/.test(s)); assert.ok(/m\.meta && m\.meta\.cloth && m\.uv/.test(s), 'the near rule is kept');
});
test('the infantry colours are 6 ft by 6 ft (1.83 m: the owner\'s figure, plausible-procedural, no record in the repository gives a size); the battle flag and the guidon keep their look sizes', () => {
  for (const k of ['us_national', 'us_regimental_gap', 'irish_green_gap']) { assert.ok(Math.abs(FLAG_SIZE[k][0] - 6 * 0.3048) < 0.005 && Math.abs(FLAG_SIZE[k][1] - 6 * 0.3048) < 0.005, k + ' ' + FLAG_SIZE[k]); }
  assert.deepEqual(FLAG_SIZE.anv_battle, [1.0, 1.0]); assert.deepEqual(FLAG_SIZE.cav_guidon, [0.70, 1.05]);
  const t = fs.readFileSync(new URL('../src/figures3d/tiers.mjs', import.meta.url), 'utf8'); assert.ok(/F-FLAG-SIZE[^\n]*plausible-procedural/.test(t), 'still marked plausible-procedural');
});
test('the far impostor classes stay one class per cut: no impostor class names a kind of flag (the atlas does not multiply), while the mid classes of Confederate and regimental bearers do', async () => {
  const { loadRawFromDisk } = await import('../tools/history-report.mjs'), { Kit, manifestFor } = await import('../src/history/manifest.mjs'), { createFigureSystem } = await import('../src/figures3d/index.mjs');
  const raw = loadRawFromDisk(), kit = new Kit({ specs: raw.kit, weapons: raw.kitWeapons, artillery: raw.kitArtillery, cavalry: raw.kitCavalry }), sys = createFigureSystem(), got = new Set();
  for (const unit of ['US.2WI', 'US.6WI', 'CS.3AR', 'CS.1TX']) for (let k = 0; k < 4 && got.size < 6; k++) { const m = manifestFor(kit, { soldierId: `t:${k}`, unitId: unit, seed: 1863, role: 'colour_bearer:' + (k % 2) }), it = m.fields.flag_or_instrument && m.fields.flag_or_instrument.items[0]; if (it && /color|flag/.test(it) && it !== 'flag_none' && !got.has(unit + it)) { got.add(unit + it); sys.instance(m); } }
  const cls = sys.classes(); assert.ok(got.size >= 3, 'bearers of several kinds were found: ' + [...got].join(', '));
  for (const c of cls.impostors) assert.ok(!/^F:/.test(c.spec.flag), 'impostor class ' + c.key); assert.ok(cls.impostors.some(c => c.spec.flag === 'F'), 'the national cloth is the impostor of every bearer');
  const kinds = new Set(cls.silhouettes.map(c => c.spec.flag).filter(f => f[0] === 'F')); assert.ok(kinds.size >= 2, 'the mid classes name their flags: ' + [...kinds].join(', '));
});

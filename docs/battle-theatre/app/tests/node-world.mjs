// Node-side helper: builds the prototype world from the files on disk (fetch is shimmed to read local files), for tests that need no browser.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); export const BT = path.resolve(here, '../..');
const realFetch = globalThis.fetch;
globalThis.fetch = async (url) => {
  const u = String(url);
  if (u.startsWith('file:')) { const p = fileURLToPath(u); if (!fs.existsSync(p)) return new Response('nf', { status: 404 }); const b = fs.readFileSync(p); return new Response(b, { status: 200 }); }
  return realFetch(url);
};
const { loadTerrain, buildWorld } = await import(pathToFileURL(path.join(BT, 'render/prototype/src/world.mjs')).href);
export async function nodeWorld() {
  const T = await loadTerrain(pathToFileURL(path.join(BT, 'render/prototype/')).href); const base = buildWorld(T, { total: 165000 });
  for (let i = 0; i < base.count; i++) base.sold1[i * 4] = 1e9;
  return { T, base };
}
export const cloneWorld = base => ({ ...base, unitF: base.unitF.slice(), gunF: base.gunF.slice() });

/** DEC-GROUND-EXTEND-1: the ground as it was before it was extended east and north (the old box and the old origin), cut out of the real terrain: the same heights over the same lng/lat window.
 *  Tests whose fixed coordinates (x, z) or digests were recorded on the old origin read their terrain through it; a point of the old coordinates is a point of the new ones moved by (ex, -ny). */
export function oldGroundOf(Tn) {
  const X = Tn.meta.extension; if (!X) return Tn;
  const ex = (Tn.W - X.old_widthM) / 2, ny = (Tn.H - X.old_heightM) / 2, meta = { ...Tn.meta, ...X.old_box, z15box: X.old_z15box, widthM: X.old_widthM, heightM: X.old_heightM, N: X.old_N };
  return { ...Tn, N: X.old_N, W: X.old_widthM, H: X.old_heightM, meta, xz: (lng, lat) => { const [x, z] = Tn.xz(lng, lat); return [x + ex, z - ny]; }, h: (x, z) => Tn.h(x - ex, z + ny) };
}

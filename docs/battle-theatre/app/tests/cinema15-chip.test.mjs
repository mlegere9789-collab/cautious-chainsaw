// Round 15 (DEC-CIN15-3, Law clause 7): the vegetation layer is WebGL2 only. On the WebGPU path the on-picture notice must say that the vegetation is NOT drawn (a concealed gap otherwise). The text is chosen by the host's api.
//   node --test docs/battle-theatre/app/tests/cinema15-chip.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const SRC = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/ext/vegetation/index.mjs'), 'utf8');
test('the chip says "shown" only when the layer is drawn (WebGL2) and "NOT drawn on this renderer" otherwise, in the label and in the line', () => {
  const m = SRC.match(/function mountChip[\s\S]*?\n}\n/); assert.ok(m, 'mountChip found'); const t = m[0];
  assert.match(t, /s\.ctx\.host\.api === 'webgl2' \? 'Vegetation of July 1863 is shown' : 'Vegetation of July 1863 is not drawn on this renderer'/);
  assert.match(t, /s\.ctx\.host\.api === 'webgl2' \? 'Vegetation of 1863 shown' : 'Vegetation of 1863 NOT drawn on this renderer \(WebGL2 only\)'/);
  assert.ok(!/<b style="color:var\(--text\)">Vegetation of 1863 shown<\/b>/.test(t), 'no unconditional "shown"');
});

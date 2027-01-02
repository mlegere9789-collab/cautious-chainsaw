import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { rendererWarning } from '../src/ribbon.mjs';
const rd = f => fs.readFileSync(new URL(f, import.meta.url), 'utf8');
test('the WebGPU gap has words on WebGPU and none on WebGL2', () => {
  assert.match(rendererWarning('webgpu'), /^WebGPU: weather and effects are not drawn, they have not been seen on this path/);
  assert.equal(rendererWarning('webgl2'), ''); assert.equal(rendererWarning(undefined), '');
});
test('the warning lives in its own element, outside the ribbon and never under a width rule that hides it (Law clause 7)', () => {
  const html = rd('../index.html'), css = rd('../styles.css'), src = rd('../src/theatre.mjs');
  const ribbon = html.match(/<p class="ribbon" id="bt-ribbon">[\s\S]*?<\/p>/)[0];
  assert.ok(/id="bt-renderer-warn"/.test(html) && !ribbon.includes('bt-renderer-warn'), 'a separate element, not inside the ribbon');
  assert.ok(html.indexOf('id="bt-renderer-warn"') > html.indexOf('</header>'), 'not in the top bar, whose parts shrink and hide');
  assert.ok(!/weather and effects are not drawn/.test(src.replace(/\/\/.*$/gm, '')) , 'theatre.mjs no longer appends the sentence to the ribbon');
  assert.match(src, /rendererWarning\(this\.host\.api\)/); assert.match(src, /#bt-renderer-warn/);
  // no media rule may hide or collapse the element; the only rule that names it moves it
  for (const m of css.matchAll(/@media[^{]*\{([^@]*?)\}\s*(?=@media|@keyframes|\n|$)/g)) for (const r of m[1].matchAll(/([^{}]*renderer-warn[^{}]*)\{([^}]*)\}/g)) assert.ok(!/display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0\b/.test(r[2]), 'a media rule hides the warning: ' + r[0]);
  assert.ok(!/\.renderer-warn[^{]*\{[^}]*display\s*:\s*none/.test(css.replace(/\.renderer-warn\[hidden\]\s*\{[^}]*\}/, '')), 'no rule hides it except the hidden attribute');
  assert.ok(!/\.ribbon-long[^{]*\.renderer-warn|\.renderer-warn[^{]*\.ribbon-long/.test(css));
});

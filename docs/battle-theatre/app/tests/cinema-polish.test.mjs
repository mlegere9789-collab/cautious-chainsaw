// UI and tutorial polish of the cinema view: the cinema layer is exposed to assistive technology while it is on, shots are announced, keys are listed, every cinema Settings switch is explained in the tutorial.
//   node --test docs/battle-theatre/app/tests/cinema-polish.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), rd = f => fs.readFileSync(path.join(APP, f), 'utf8');
test('the cinema layer is aria-hidden only while it is off', () => { assert.match(rd('src/theatre.mjs'), /this\.els\.cine\.setAttribute\('aria-hidden', on \? 'false' : 'true'\)/); assert.match(rd('index.html'), /id="bt-cine" aria-hidden="true" hidden/); });
test('each shot is announced as "Shot n of N" through the live region', () => { assert.match(rd('src/ui/cinema.mjs'), /th\.announce\(`Shot \$\{i \+ 1\} of \$\{SHOTS\.length\}: /); assert.match(rd('index.html'), /id="bt-live" role="status" aria-live="polite"/); });
test('the keys list names the cinema keys; the tutorial has the cinema section and a row for every cinema switch', () => {
  const ui = rd('src/ui/panels.mjs'), tut = rd('docs/TUTORIAL.md'); assert.match(ui, /cinema view on or off/); assert.match(ui, /previous shot, next shot, pause the film/);
  assert.match(tut, /### Cinema view and the director's film/); for (const w of ['depth of field', 'handheld drift', 'sun lens flare', 'colour fringe', 'gun blast jolt']) assert.match(tut, new RegExp(w));
  for (const id of ['st-dof', 'st-blur', 'st-hand', 'st-flare', 'st-fringe', 'st-shake']) { const m = ui.match(new RegExp(`id="${id}"[^>]*> ([^<]+)`)); assert.ok(m, id); }
  for (const id of ['st-hand', 'st-flare', 'st-fringe', 'st-shake']) assert.match(ui.match(new RegExp(`id="${id}"[^>]*> ([^<]+)`))[1], /not a measurement/, id + ' is labelled a director\'s effect');
});
test('no tool or authoring names in the shipped cinema files', () => { for (const f of ['src/cinema-fx.mjs', 'src/ui/cinema.mjs', 'docs/TUTORIAL.md']) assert.doesNotMatch(rd(f), /anthropic|claude|\bAI\b/i, f); });

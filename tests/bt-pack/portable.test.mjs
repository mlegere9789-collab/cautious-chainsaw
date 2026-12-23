// The portable-name guard of tools/bt/pack_theatre.mjs (portableNameProblems): the names that break on Windows or in a case-insensitive extraction are refused. Same rules as
// tools/release/windows_zip_audit.py (tests/release/test_windows_zip_audit.py holds the Python side).   node --test tests/bt-pack/portable.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { portableNameProblems } from '../../tools/bt/pack_theatre.mjs';

const P = (...names) => portableNameProblems(names.map(n => Array.isArray(n) ? n : [n, 10]));

test('ordinary names are portable', () => {
  assert.deepEqual(P('index.html', 'app/src/main.mjs', 'app/data/audio3d/calls.json', '_headers', 'render/prototype/data/height.bin', 'GOVERNANCE/timeline_seed.jsonl'), []);
  assert.deepEqual(P('app/console.mjs', 'app/auxiliary.json', 'app/null-island.json', 'app/com10.json'), [], 'a reserved word as part of a longer name is fine');
});
test('reserved device names, with or without an extension, any case', () => {
  for (const n of ['aux.js', 'app/NUL', 'app/con.txt', 'x/Prn.tar.gz', 'COM1.json', 'lpt9.mjs']) assert.match(P(n).join('\n'), /reserved device name/, n);
});
test('a trailing dot or space, and the characters Windows forbids', () => {
  for (const n of ['app/x.', 'app/x ', 'a:b.json', 'a<b', 'a>b', 'a"b', 'a|b', 'a?b', 'a*b', 'a\\b', 'a\u0001b', 'a\u007fb']) assert.ok(P(n).length > 0, JSON.stringify(n));
});
test('names that differ only by case, normalisation or a trailing dot collide; a name that is a file and a folder', () => {
  assert.match(P('app/Data.json', 'app/data.json').join('\n'), /collide/);
  assert.match(P('Data/a.json', 'data/b.json').join('\n'), /collide/, 'two spellings of one folder');
  assert.match(P('caf\u00e9.json', 'cafe\u0301.json').join('\n'), /collide/);
  assert.match(P('app', 'app/x.json').join('\n'), /file and a folder/);
});
test('length, depth and size', () => {
  assert.match(P('d/' + 'x'.repeat(240)).join('\n'), /over 240/);
  assert.match(P(Array(34).fill('d').join('/')).join('\n'), /depth/);
  assert.match(P(['big.bin', 100e6 + 1]).join('\n'), /over 100 MB/);
  assert.deepEqual(P(['ok.bin', 100e6]), []);
});

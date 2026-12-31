// Marks the viewer owes (Q23.7, Q23.8): the row count of the timeline is a count of plan rows (EG-0006), every Events card shows the row's status, the tiers of its parts and its gaps with their register entries,
// a row with competing values shows them with no default, the units with no documented position are listed as such, and a weapon of a figure manifest is tied to its kit row (a gap marked, with its register entry or an open mark).
//   node --test docs/battle-theatre/app/tests/ui-marks.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import './node-world.mjs';
import { BT } from './node-world.mjs';
import { loadTimeline, loadOverlay } from '../src/data.mjs';
import { rowCounts, rowCountPlaceholder, rowCountLine, rowCountAbout, rowCountNote, timelineTotals, partTierCounts, partTiersHtml, elementsPill, elementsBlock } from '../src/ui/tl-elements.mjs';
import { kitLine, kitRow, isGapRow, registerOf, REGISTER_NAMES, WEAPON_FIELDS } from '../src/ui/kit-links.mjs';
import { PANELS, eventDetail, gapUnitsHtml } from '../src/ui/panels.mjs';
import { epilogueRows, mergeEpilogue } from '../src/epilogue.mjs';

const GOV = path.join(BT, 'GOVERNANCE'), readLines = f => fs.readFileSync(path.join(GOV, f), 'utf8').split(/\r?\n/).filter(Boolean).map(l => JSON.parse(l));
const TL = await loadTimeline(), by = new Map(TL.map(e => [e.id, e]));
const epi = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/epilogue.json'), 'utf8')), MERGED = mergeEpilogue(TL, epilogueRows(epi));
const th = { timeline: MERGED, state: { event: null, tlChoices: {} }, tlOverlay: await loadOverlay(), epilogue: null };

// ---- 1. the row count (EG-0006)
test('the 691 are plan rows: the count is computed from the rows, and the product total adds the epilogue chapter rows by name', () => {
  const c = rowCounts(MERGED); assert.equal(c.plan, 691); assert.equal(c.epilogue, 14); assert.equal(c.total, 705);
  assert.equal(rowCounts(TL).total, 691); assert.equal(rowCounts(TL).epilogue, 0);
});
test('the rows the plan marks "(carry-over)" are counted from the printed time cell, independently of the loader', () => {
  const seed = readLines('timeline_seed.jsonl'), ids = seed.filter(s => { const c = s.text_raw.split(' | '); let h = c.shift(); while (c.length && h.split('(').length > h.split(')').length) h += ' ' + c.shift(); return /\(carry-?\s*over\)/i.test(h) || (c.length && /\(carry-?\s*over\)/i.test(c[0])); }).map(s => s.id).sort();
  assert.equal(ids.length, 14); assert.deepEqual(MERGED.filter(e => e.carry).map(e => e.id).sort(), ids); assert.equal(rowCounts(MERGED).carry, 14);
  assert.ok(ids.every(i => /^T3-0(0[1-9]|1[0-5])$/.test(i)), 'all in T3-001 to T3-015'); assert.ok(!ids.includes('T3-007'), 'T3-007 carries no such mark and is not counted');
});
test('the overlap count only counts July 2 table rows that print one clock inside the stretches the plan names', () => {
  const win = readLines('timeline_windows.jsonl'), J1 = 43200, n = win.filter(w => /^T2-/.test(w.id) && w.parse_status === 'point' && w.default != null && ((w.default >= J1 && w.default < J1 + 1200) || (w.default >= J1 + 2 * 1440 + 180 && w.default < J1 + 3 * 1440))).length;
  assert.equal(rowCounts(MERGED).span, n); assert.ok(n > 0);
});
test('every place that prints the timeline length says plan rows, not distinct events', () => {
  const c = rowCounts(MERGED);
  assert.match(rowCountPlaceholder(c), /691 plan rows and 14 epilogue rows/);
  assert.match(rowCountLine(705, c), /705 of 705 rows: 691 are plan rows, not 691 distinct events; 14 are rows of the epilogue chapter/);
  assert.match(rowCountAbout(c), /691 plan rows, not 691 distinct events, plus 14 rows of the epilogue chapter/);
  const n = rowCountNote(c, (id, t) => `<a>${t}</a>`); assert.match(n, /691 rows, not 691 distinct events/); assert.match(n, /marks 14 rows “carry-over”/); assert.match(n, /no count of distinct events is given/); assert.match(n, /Open the register entry EG-0006/);
  assert.doesNotMatch(rowCountNote(c, undefined, 'span', false), /<b>/);
});
// the three places of panels.mjs, rendered: the search box, the counter, the About text (a recording stand-in for the drawer body)
function renderPanel(name, theatre) {
  const els = new Map(), el = k => { if (!els.has(k)) els.set(k, { textContent: '', innerHTML: '', value: '', checked: false, dataset: {}, addEventListener() {}, removeEventListener() {}, setAttribute() {}, removeAttribute() {}, focus() {}, querySelector: () => null, querySelectorAll: () => [], closest: () => null }); return els.get(k); };
  const body = { innerHTML: '', querySelector: sel => el(sel), querySelectorAll: () => [], addEventListener() {}, removeEventListener() {} };
  const t = { bus: { on() {}, emit() {} }, scope: { clear() {}, timeout() { return 0; } }, announce() {}, ...theatre };
  PANELS[name].render(body, t); return { body, el, th: t };
}
test('Events panel: the search box, the counter and the note state 691 plan rows, not 691 distinct events; the parts totals come from the data', () => {
  const { body, el, th: t } = renderPanel('events', { ...th, jumpEvent() {} });
  assert.match(body.innerHTML, /placeholder="Search 691 plan rows and 14 epilogue rows"/); assert.match(body.innerHTML, /data-row-count-note/); assert.match(body.innerHTML, /691 rows, not 691 distinct events/);
  assert.match(el('#ev-count').textContent, /^705 of 705 rows: 691 are plan rows, not 691 distinct events; 14 are rows of the epilogue chapter$/);
  const T = timelineTotals(MERGED), file = readLines('timeline_elements.jsonl'), seed = new Map(readLines('timeline_seed.jsonl').map(x => [x.id, x]));        // counted again from the files, not from the loader
  const parts = file.reduce((n, r) => n + r.elements.length, 0), ver = file.reduce((n, r) => n + r.elements.filter(x => x.status === 'verified').length, 0), checked = file.filter(r => seed.get(r.id).status === 'verified').length;
  assert.deepEqual([T.rows, T.parts, T.verified, T.checked], [file.length, parts, ver, checked]); assert.equal(T.rows, 691);
  const n = x => x.toLocaleString('en-US'); assert.ok(body.innerHTML.includes(`Parts of the rows checked one by one: ${n(ver)} of ${n(parts)} are verified; ${n(checked)} of 691 rows are source-checked`));
  assert.doesNotMatch(body.innerHTML, /\b705 events\b/); PANELS.events.dispose && PANELS.events.dispose();
});
test('About panel: the timeline row count is the plan-row statement', () => {
  const { body } = renderPanel('info', { ...th, layer: { meta: { stub: true, label: 'x', contract: '1' }, units: [] }, stage: { header: () => ({ events: 0, rejected: 0, seed: 1, code: 'c', inputHash: 'h' }) }, bookmarks: { tour: [], monuments: [] }, conflicts: [], structs: null, state: { t: 0, scenario: {} }, stats: null, world: {}, wx: null, host: { api: 'webgl2', info: {} } });
  assert.match(body.innerHTML, /691 plan rows, not 691 distinct events, plus 14 rows of the epilogue chapter/); assert.match(body.innerHTML, /data-row-count-note/); assert.doesNotMatch(body.innerHTML, /705 rows,/); PANELS.info.dispose && PANELS.info.dispose();
});
test('no panel prints the length of the timeline bare', () => {
  const src = fs.readFileSync(path.join(BT, 'app/src/ui/panels.mjs'), 'utf8'); const bare = src.split('\n').map((l, i) => [i + 1, l]).filter(([, l]) => /\$\{\s*th\.timeline\.length\s*\}/.test(l)).map(([i]) => i);
  assert.deepEqual(bare, [], 'every count goes through rowCounts()');
});

// ---- 2. the Events card: row status, tiers of the parts, gaps linked
const deps = { glyph: (t) => `<i data-g="${t}"></i>`, regLink: (id, text) => `<a href="register/${id}.md">${text}</a>` };
test('T1-018: the card shows the plan tier, the seeded-unverified status, the tiers of the parts (3 inferred, 2 open gap), and says the plan tier is stronger than its weakest part', () => {
  const e = by.get('T1-018'); assert.equal(e.tier, 'documented'); assert.equal(e.status, 'seeded_unverified');
  assert.deepEqual(partTierCounts(e), [{ tier: 'inferred', n: 3 }, { tier: 'open gap', n: 2 }]);
  const h = eventDetail(e, th); assert.match(h, /Plan's tier/); assert.match(h, /data-status="seeded_unverified"/); assert.match(h, /data-elements="gap"/); assert.match(h, /data-part-tier="inferred"[^>]*>[^<]*<svg[\s\S]*?3 inferred/); assert.match(h, /data-part-tier="open gap"[\s\S]*?2 open gap/);
  assert.match(h, /data-tier-stronger/); assert.match(h, /documented\) is stronger than its weakest part \(open gap\)/);
  assert.match(h, /data-element-status="gap" data-gap="true"/); assert.match(h, /EG-TL-T1-018\.md/);
});
test('every Events card (691 rows) shows its status, its element counts, and a register link on every gap part; no gap part is left unlinked', () => {
  const idx = new Set(JSON.parse(fs.readFileSync(path.join(GOV, 'register_index.json'), 'utf8')).map(r => r.id)); let gapParts = 0;
  for (const e of TL) {
    const h = eventDetail(e, th), k = e.elements.counts;
    assert.match(h, e.status === 'verified' ? /data-status="verified"/ : /data-status="seeded_unverified"/, e.id); assert.match(h, /data-elements=/, e.id); assert.match(h, /data-part-tiers/, e.id);
    assert.equal((h.match(/data-element-status=/g) || []).length, e.elements.elements.length, e.id + ' lists every part');
    for (const x of e.elements.elements) if (['gap', 'conflict', 'contradicted', 'partial'].includes(x.status)) { gapParts++; assert.ok(x.register && idx.has(x.register), `${e.id} part ${x.n} (${x.status}) links an entry of the register index`); assert.ok(fs.existsSync(path.join(GOV, 'register', x.register + '.md')), x.register); }
    assert.ok(Object.values(k).reduce((a, b) => a + b, 0) === e.elements.elements.length, e.id);
  }
  assert.ok(gapParts > 2000, 'gap parts counted ' + gapParts);
});
test('a row with competing values shows the selectable alternatives and chooses none', () => {
  const ov = th.tlOverlay, ids = Object.keys((ov && ov.rows) || {}).filter(id => by.has(id)); let shown = 0, many = 0;
  for (const id of ids) {
    const e = by.get(id), h = eventDetail(e, th); if (!/data-tl-values/.test(h)) continue; shown++;
    assert.match(h, /Competing values, no default chosen/, id); assert.match(h, /No value is selected\./, id); assert.doesNotMatch(h, /data-selected="true"/, id);
    const nv = (h.match(/<tr data-selected="false"/g) || []).length; assert.ok(nv >= 1, id + ' shows its values'); many += nv >= 2 ? 1 : 0; assert.doesNotMatch(h, / · selected/, id);
  }
  assert.ok(many >= 5, 'rows with two or more values: ' + many); assert.ok(shown > 0, 'at least one row of the overlay carries competing values');
});
test('a chosen value is marked selected and still no value is the default', () => {
  const ov = th.tlOverlay, id = Object.keys(ov.rows).find(i => by.has(i) && /data-tl-values/.test(eventDetail(by.get(i), th))), e = by.get(id), m = ov.rows[id];
  const cid = (m.conflict && (m.conflict.id || m.conflict)) || null; if (!cid) return; const c = ov.conflicts.find(x => x.id === cid); const opt = c.options.find(o => o.key !== 'none' && o.key !== 'range'); if (!opt) return;
  const h = eventDetail(e, { ...th, state: { event: null, tlChoices: { [cid]: opt.key } } }); assert.match(h, /A value is selected in Sources/); assert.match(h, / · selected/);
});

// ---- 3. units with no documented position
test('a unit with no documented position is listed as such, with the open-gap mark and its register entry; none is drawn', () => {
  const units = [{ id: 'u1', short: '1/1', name: 'First regiment', side: 'union', tier: 'open gap', drawn: false, register: 'EG-0005' }, { id: 'u2', short: '2/1', name: 'Second regiment', side: 'confederate', tier: 'open gap', drawn: false, register: null },
    { id: 'u3', short: '3/1', name: 'Third regiment', side: 'union', tier: 'inferred', drawn: true, register: 'EG-0001' }];
  const h = gapUnitsHtml({ layer: { units } }); assert.match(h, /Position not documented: 2 units \(open gap\)/); assert.equal((h.match(/class="gap-unit"/g) || []).length, 2); assert.equal((h.match(/<b>position not documented<\/b>/g) || []).length, 2);
  assert.match(h, /data-gap-unit="u1" data-tier="open gap"/); assert.match(h, /EG-0005\.md/); assert.match(h, /data-gap-unregistered/); assert.doesNotMatch(h, /Third regiment/);
  assert.match(gapUnitsHtml({ layer: { units } }, 'first'), /Position not documented: 1 of 2 units/); assert.equal(gapUnitsHtml({ layer: { units: [units[2]] } }), '');
});

// ---- 4. weapons tied to the kit row
const KW = JSON.parse(fs.readFileSync(path.join(BT, 'kit/weapons.json'), 'utf8')), KS = JSON.parse(fs.readFileSync(path.join(BT, 'kit/kit_specs.json'), 'utf8')), kit = { weapons: KW.weapons, items: KS.items };
test('REGISTER_NAMES is the list EG-0979 states in its description (no id invented, none left out)', () => {
  const t = fs.readFileSync(path.join(GOV, 'register/EG-0979.md'), 'utf8'), d = /\| Description \|[^\n]*Weapons: ([^|\n]*?)\. \|/.exec(t); assert.ok(d, 'description found');
  assert.deepEqual(d[1].split(', ').sort(), [...REGISTER_NAMES['EG-0979']].sort()); for (const id of REGISTER_NAMES['EG-0979']) assert.ok(KW.weapons[id] || KW.artillery.pieces[id], id + ' is a row of kit/weapons.json (arms or artillery pieces)');
  const st = JSON.parse(fs.readFileSync(path.join(GOV, 'register_index.json'), 'utf8')).find(r => r.id === 'EG-0979'); assert.equal(st.status, 'open');
});
test('every weapon the manifests name has its kit row; a gap row is marked, with EG-0979 where it names it and an open mark where nothing does', () => {
  const l1 = kitLine(kit, 'lorenz_m1854', deps); assert.match(l1, /weapons\.json › weapons\.lorenz_m1854/); // DEC-RECON-Q14-1 (2026-12-30): the Lorenz row (gap G17, EG-0979) is now drawn as a marked class stand-in; its line carries the reconstruction and EG-RECON-Q14-1 instead of the gap mark
  assert.doesNotMatch(l1, /data-kit-gap=/); assert.match(l1, /data-kit-recon="lorenz_m1854"/); assert.match(l1, /Reconstruction \(plausible-procedural\): drawn as p1853_enfield/); assert.match(l1, /Register EG-RECON-Q14-1/); assert.doesNotMatch(l1, /data-kit-gap-unregistered/);
  const l2 = kitLine(kit, 'bowie_knife', deps); assert.match(l2, /data-kit-gap="bowie_knife"/); assert.doesNotMatch(l2, /data-kit-gap-unregistered/, 'the row now carries its register key'); assert.match(l2, /Register EG-UI-0002/); assert.match(l2, /data-g="open gap"/);
  const l2b = kitLine({ weapons: { x_gap: { ...KW.weapons.bowie_knife, id: 'x_gap', register: undefined } } }, 'x_gap', deps); assert.match(l2b, /data-kit-gap-unregistered/, 'a gap row with no register key and no entry that names it keeps the open mark'); assert.match(l2b, /no register entry names this gap yet/);
  const l3 = kitLine(kit, 'm1861_springfield', deps); assert.match(l3, /inferred/); assert.doesNotMatch(l3, /data-kit-gap/); assert.match(kitLine(kit, 'bayonet_fixed', deps), /kit_specs\.json › items\.bayonet_fixed/);
  const l4 = kitLine(kit, 'no_such_arm', deps); assert.match(l4, /data-kit-entry="none"/); assert.match(l4, /marked gap/); assert.match(kitLine(kit, 'm1861_springfield', { ...deps, fileHref: f => 'https://x/' + f }), /href="https:\/\/x\/kit\/weapons\.json"/);
  assert.deepEqual(WEAPON_FIELDS, ['weapon', 'bayonet', 'sidearm_sword']); assert.ok(isGapRow(KW.weapons.bowie_knife) && !isGapRow(KW.weapons.m1861_springfield)); assert.equal(registerOf('bowie_knife', KW.weapons.bowie_knife), 'EG-UI-0002'); assert.equal(registerOf('bowie_knife'), null, 'with no row, only the entries that name the id in their description count'); assert.equal(registerOf('lorenz_m1854'), 'EG-0979');
});
test('the card section: every item of the weapon, bayonet and sidearm fields in the drawn units carries a kit line (real layer)', async () => {
  const { loadRawFromDisk, terrainMeta } = await import('../tools/history-report.mjs'), { createRealHistory } = await import('../src/history/real.mjs'), { figuresSection } = await import('../src/ui/card-sections.mjs');
  const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), TS = [0, 1, 2, 3].map(d => 43200 + d * 1440 + 14 * 60); let units = 0, lines = 0; const gaps = new Set();
  for (const u of L.units) {
    if (!u.drawn) continue; let any = false;
    for (const t of TS) {
      const s = L.figureSummary(u.id, t, {}); if (!s || !s.present || s.disputed) continue; any = true;
      const h = figuresSection({ layer: L, state: { scenario: {} } }, u, t); const ids = new Set(); for (const f of WEAPON_FIELDS) for (const r of (s.by_field[f] || []).slice(0, 3)) for (const i of r.items) ids.add(i);
      for (const i of ids) { assert.match(h, new RegExp(`data-kit-line="${i}"`), u.id + ' ' + i); lines++; if (isGapRow(kitRow(L.figures.kit, i).row)) gaps.add(i); }
    }
    if (any) units++;
  }
  assert.ok(units > 50 && lines > 300, `units ${units}, lines ${lines}`); // 2026-12-30: DEC-RECON-Q14-1 turned 24 gap rows into marked reconstructions (the cards print them with their reconstruction mark): the gap rows that still reach the cards are fewer, and the reconstructed rows are counted beside them
  assert.ok(gaps.size >= 2 && gaps.has('bowie_knife') && gaps.has('m1840_heavy_saber'), 'gap rows reach the cards: ' + [...gaps]);
});
test('every gap row of kit/weapons.json carries a register key that names an open entry with a file (the key gate Q23.8 reads), and the card prints that entry', () => {
  const idx = new Map(JSON.parse(fs.readFileSync(path.join(GOV, 'register_index.json'), 'utf8')).map(e => [e.id, e])), rows = [];
  for (const [k, r] of Object.entries(KW.weapons)) if (r.tier === 'gap') rows.push(['weapons.' + k, r, k]);
  for (const [k, r] of Object.entries(KW.assignments)) if (r.tier === 'gap') rows.push(['assignments.' + k, r, k]);
  for (const [k, r] of Object.entries(KW.artillery.pieces)) if (r.tier === 'gap') rows.push(['artillery.pieces.' + k, r, k]);
  if (KW.artillery.round_totals.tier === 'open_gap') rows.push(['artillery.round_totals', KW.artillery.round_totals, null]);
  // 17 before DEC-RECON-Q14-1 (2026-12-30) drew 24 gap/placeholder arms as marked reconstructions; the rows that are still gaps are these 8
  assert.equal(rows.length, 8, rows.map(r => r[0]).join(', '));
  for (const [p, r, k] of rows) {
    assert.ok(Array.isArray(r.register) && r.register.length >= 1, p + ' has no register key');
    for (const id of r.register) { const e = idx.get(id); assert.ok(e && e.status === 'open', p + ' names ' + id + ', which is not an open entry'); assert.ok(fs.existsSync(path.join(GOV, 'register', id + '.md')), id + ' has no file'); }
    if (p.startsWith('weapons.')) assert.match(kitLine(kit, k, deps), new RegExp('Register ' + r.register[0]));
  }
  const by = id => rows.filter(([, r]) => r.register.includes(id)).map(r => r[0]).sort();
  // EG-0979's 9 gap rows are reconstructions since DEC-RECON-Q14-1 (2026-12-30): no gap row names it any more
  assert.equal(by('EG-0979').length, 0); assert.equal(by('EG-UI-0002').length, 8);
  const d = /\| Description \|[^\n]*Weapons: ([^|\n]*?)\. \|/.exec(fs.readFileSync(path.join(GOV, 'register/EG-0979.md'), 'utf8'))[1].split(', ');
  for (const [p, r, k] of rows) if (r.register.includes('EG-0979')) assert.ok(d.includes(k), p + ' is in the description of EG-0979');
});

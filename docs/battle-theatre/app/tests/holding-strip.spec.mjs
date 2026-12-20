// The holding strip in the running page (DEC-Q23-UNPLACED): the units with no documented position are marks in a labelled band at the bottom margin of the map (the top of the time dock),
// outside the picture. This spec opens the real theatre (software GL on a machine with no GPU), looks at the strip at several times and checks that it never behaves like the field:
// no mark moves, none is a place, no unit of it is present on the stage, the totals do not change when it is shown or hidden, a click opens the card and moves nothing.
//   BT_GL=software tools/horde/bench.sh node docs/battle-theatre/app/tests/holding-strip.spec.mjs [outdir]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), OUT = path.resolve(process.argv[2] || path.join(HERE, 'results', 'holding-strip')); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(10795), B = await launch(), { ctx, page, log } = await open(B, S.base); const stats = { errors: [], checks: {}, shots: [] }, check = (k, ok, v) => { stats.checks[k] = { ok: !!ok, value: v }; if (!ok) stats.errors.push('FAILED: ' + k + ' ' + JSON.stringify(v)); };
try {
  await enter(page);
  const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  const at = async t => { await page.evaluate(t => window.btApp.theatre.setTime(t, { chapter: 'battle' }), t); await frames(3); };
  const shot = async name => { await page.screenshot({ path: path.join(OUT, name + '.png') }); stats.shots.push(name + '.png'); };
  // what the page says about the strip and the field at this moment (numbers read from the page, not assumed)
  const probe = () => page.evaluate(() => {
    const th = window.btApp.theatre, el = document.querySelector('#bt-holding'), dock = document.querySelector('.dock'), stage = document.querySelector('#bt-stage'), marks = [...document.querySelectorAll('#bt-holding .holding-mark')];
    const idx = marks.map(b => +b.dataset.unitIndex), r = n => { const q = n.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top), Math.round(q.width), Math.round(q.height)]; };
    const cs = el && getComputedStyle(el), st = th.stage, k = th.stats || {};
    return { present: !!el, hidden: el ? el.hidden : null, display: cs ? cs.display : null, inDock: !!(el && dock && dock.contains(el)), inStage: !!(el && stage && stage.contains(el)), hold: th.root.dataset.hold,
      marks: marks.length, stripRect: el ? r(el) : null, dockRect: dock ? r(dock) : null, firstRect: marks[0] ? r(marks[0]) : null, lastRect: marks.length ? r(marks[marks.length - 1]) : null,
      presentAny: idx.filter(i => st.present[i]).length, nonDrawn: idx.filter(i => !th.layer.units[i].drawn).length, notOpenGap: idx.filter(i => th.layer.units[i].tier !== 'open gap').length, dups: idx.length - new Set(idx).size,
      coordAttrs: marks.filter(b => b.getAttributeNames().some(a => /^data-(x|z|lng|lat|pos)/.test(a)) || /left|top|transform/.test(b.getAttribute('style') || '')).length,
      soldiers: k.soldiers, units: k.units, placed: th.layer.units.filter(u => u.drawn).length, unplaced: th.layer.units.filter(u => u.tier === 'open gap' && !u.drawn).length, tray: th.overlay.gapTray, label: el ? el.querySelector('.holding-head').innerText : null,
      topAtCentre: el ? (() => { const q = el.getBoundingClientRect(), e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); return e ? (el.contains(e) ? 'strip' : e.id || e.className) : null; })() : null };
  });
  await at(minOf(7, 2, 15)); await page.evaluate(() => window.btApp.theatre.setView('overview', true)); await frames(3);
  const p0 = await probe(); stats.default = p0;
  check('strip exists in the dock, not in the stage', p0.present && p0.inDock && !p0.inStage, { inDock: p0.inDock, inStage: p0.inStage });
  check('108 marks, one per unit with no documented position, no duplicates', p0.marks === 108 && p0.unplaced === 108 && p0.dups === 0, { marks: p0.marks, unplaced: p0.unplaced, dups: p0.dups });
  check('every mark is an open-gap unit that the layer does not draw', p0.nonDrawn === p0.marks && p0.notOpenGap === 0, { nonDrawn: p0.nonDrawn, notOpenGap: p0.notOpenGap });
  check('no mark is present on the stage', p0.presentAny === 0, p0.presentAny);
  check('no mark carries a coordinate or a position style', p0.coordAttrs === 0, p0.coordAttrs);
  check('the strip is opaque chrome: the element under its centre is the strip, not the picture', p0.topAtCentre === 'strip', p0.topAtCentre);
  check('the label and the statement that it is not the field', /Position not documented/.test(p0.label) && /not the field/.test(p0.label) && /108 units/.test(p0.label), p0.label);
  check('the strip lies inside the dock', p0.stripRect[1] >= p0.dockRect[1] && p0.stripRect[1] + p0.stripRect[3] <= p0.dockRect[1] + p0.dockRect[3], { strip: p0.stripRect, dock: p0.dockRect });
  await shot('01-strip-day-overview-1440x900');
  // never moves with time: the strip's own marks keep their rectangles at six times across the battle; the field's totals change, the strip's do not
  const times = [minOf(6, 28, 12), minOf(7, 1, 7), minOf(7, 1, 17), minOf(7, 2, 15), minOf(7, 3, 15), minOf(7, 4, 9)], series = [];
  for (const t of times) { await at(t); const p = await probe(); series.push({ t, first: p.firstRect, last: p.lastRect, marks: p.marks, presentAny: p.presentAny, soldiers: p.soldiers, units: p.units, label: p.label.slice(0, 40) }); }
  stats.series = series;
  check('the marks do not move with time (same rectangles at six times)', series.every(s => JSON.stringify(s.first) === JSON.stringify(series[0].first) && JSON.stringify(s.last) === JSON.stringify(series[0].last)), series.map(s => [s.first, s.last]));
  check('the number of marks does not change with time', series.every(s => s.marks === 108) && series.every(s => s.presentAny === 0), series.map(s => s.marks));
  check('the field does change with time (so the strip is not drawing the field)', new Set(series.map(s => s.units)).size > 1, series.map(s => [s.units, s.soldiers]));
  // totals do not include the strip: shown and hidden give the same placed units, soldiers and clock-panel count
  await at(minOf(7, 2, 15)); const withStrip = await probe(); const panelWith = await page.locator('#bt-count').innerText();
  await page.evaluate(() => window.btApp.theatre.setOverlay(false, true)); await frames(3); const hidden = await probe(); const panelHidden = await page.locator('#bt-count').innerText();
  check('the strip hides with the evidence layer and the dock returns to its height', hidden.hidden === true && hidden.hold === 'off' && hidden.dockRect[3] < withStrip.dockRect[3], { hidden: hidden.hidden, hold: hidden.hold, dockWith: withStrip.dockRect[3], dockWithout: hidden.dockRect[3] });
  check('the totals do not depend on the strip (soldiers, placed units, clock-panel text)', withStrip.soldiers === hidden.soldiers && withStrip.units === hidden.units && panelWith === panelHidden, { withStrip: [withStrip.soldiers, withStrip.units], hidden: [hidden.soldiers, hidden.units], panelWith });
  check('the clock panel counts the 108 as having no place, not as on the field', /108 more units have no place in the record \(open gap\)/.test(panelWith), panelWith);
  await page.evaluate(() => window.btApp.theatre.setOverlay(true, true)); await frames(3);
  // a click on a mark opens that unit's card and moves nothing: the camera, the stage and the strip stay as they were
  const before = await page.evaluate(() => { const th = window.btApp.theatre, c = th.cam; return { cam: [c.x, c.y, c.z], sel: th.state.selected, t: th.state.t }; });
  const pick = await page.evaluate(() => { const m = [...document.querySelectorAll('#bt-holding .holding-mark')]; return +m[Math.floor(m.length / 2)].dataset.unitIndex; }), name = await page.evaluate(i => window.btApp.theatre.layer.units[i].name, pick);
  await page.locator(`#bt-holding .holding-mark[data-unit-index="${pick}"]`).scrollIntoViewIfNeeded(); await page.locator(`#bt-holding .holding-mark[data-unit-index="${pick}"]`).click(); await wait(page, 600);
  const after = await page.evaluate(() => { const th = window.btApp.theatre, c = th.cam, card = document.querySelector('#bt-card'); return { cam: [c.x, c.y, c.z], sel: th.state.selected, t: th.state.t, cardOpen: !card.hidden, title: (document.querySelector('#bt-card-title') || {}).textContent, pos: (document.querySelector('#cd-pos') || {}).textContent, on: (document.querySelector('#cd-on') || {}).textContent,
    flyDisabled: (document.querySelector('#cd-fly') || {}).disabled, followDisabled: (document.querySelector('#cd-follow') || {}).disabled, current: document.querySelectorAll('#bt-holding .holding-mark[aria-current="true"]').length, present: th.stage.present[th.state.selected] }; });
  stats.click = { name, before, after };
  check('a click on a mark selects that unit and opens its card with its name', after.sel === pick && after.cardOpen && after.title === name, { sel: after.sel, title: after.title, name });
  check('the card says there is no position and no place to fly to', after.pos === '—' && after.flyDisabled === true && after.followDisabled === true && after.present === 0, { pos: after.pos, fly: after.flyDisabled, follow: after.followDisabled, present: after.present });
  check('the click moved neither the camera nor the clock', JSON.stringify(before.cam) === JSON.stringify(after.cam) && before.t === after.t, { before: before.cam, after: after.cam });
  check('the selected mark is marked in the strip', after.current === 1, after.current);
  await frames(2); await shot('02-strip-card-opened-from-mark-1440x900');
  await page.keyboard.press('Escape'); await frames(2);
  // a narrow window: the strip wraps its label and keeps its marks (a tablet and a phone)
  await page.setViewportSize({ width: 760, height: 900 }); await frames(3); const narrow = await probe(); stats.narrow = narrow; check('at 760 px wide the strip stays in the dock with its 108 marks', narrow.inDock && narrow.marks === 108 && narrow.hold === 'on', { rect: narrow.stripRect, dock: narrow.dockRect }); await shot('03-strip-760x900');
  await page.setViewportSize({ width: 1440, height: 900 }); await frames(3);
  // the film (cinema) view hides the dock, and the strip with it; leaving it brings it back
  await page.evaluate(() => { const b = document.querySelector('#bt-cinema'); b && b.click(); }); await wait(page, 800); const cin = await page.evaluate(() => { const el = document.querySelector('#bt-holding'); return { shown: !!(el && el.getClientRects().length) }; });
  check('in the film view the strip is not on screen (the dock is hidden)', cin.shown === false, cin);
  await page.evaluate(() => { const b = document.querySelector('#bt-cinema'); b && b.click(); }); await wait(page, 800);
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 900)); }
stats.console = (log.errors ? log.errors : (log.slice ? log : [])).slice(0, 20);
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1));
await ctx.close(); await B.close(); await S.close();
console.log(JSON.stringify({ out: OUT, errors: stats.errors, checks: Object.fromEntries(Object.entries(stats.checks).map(([k, v]) => [k, v.ok])), shots: stats.shots }, null, 1)); process.exit(stats.errors.length ? 1 : 0);

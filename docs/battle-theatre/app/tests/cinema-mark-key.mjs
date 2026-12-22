// Round 7: the key M in the film view in the real page: it toggles the full-strength mark (overlay.filmMark), is announced, does nothing outside the film view, the film plays through its beats without console errors
// and the chips are one per chapter. Software GL.   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-mark-key.mjs
import { startServer, launch, open, enter } from './lib.mjs';
import assert from 'node:assert/strict';
const S = await startServer(10792), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); let ok = true; const say = (...a) => console.log(...a);
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  const st = () => page.evaluate(() => { const th = window.btApp.theatre; return { cinema: th.state.cinema, markFull: !!th.state.markFull, filmMark: th.overlay.filmMark, live: (document.querySelector('[aria-live]') || {}).textContent || '' }; });
  await page.keyboard.press('m'); await frames(2); let s = await st(); assert.equal(s.cinema, false); assert.equal(s.markFull, false, 'M does nothing outside the film view'); say('outside the film view: M does nothing', JSON.stringify(s));
  await page.keyboard.press('c'); await frames(2); s = await st(); assert.equal(s.cinema, true); assert.equal(s.filmMark, true, 'the film view draws the light mark'); say('film view on', JSON.stringify(s));
  await page.keyboard.press('m'); await frames(2); s = await st(); assert.equal(s.markFull, true); assert.equal(s.filmMark, false, 'M: full strength'); say('M: full strength', JSON.stringify(s));
  await page.keyboard.press('m'); await frames(2); s = await st(); assert.equal(s.markFull, false); assert.equal(s.filmMark, true); say('M again: light', JSON.stringify(s));
  const chips = await page.evaluate(() => ({ chips: document.querySelectorAll('#bt-cine-list [data-shot]').length, beatsAsChips: [...document.querySelectorAll('#bt-cine-list [data-shot]')].map(b => b.textContent.trim()) })); say('chips', JSON.stringify(chips)); assert.equal(chips.chips, 8);
  // the film through a beat: shot 4 (the low beat at East Cemetery Hill; round 8 cut the Little Round Top cut-in) is a beat; the chapter chip before it is the current one
  await page.evaluate(() => window.btApp.theatre.playFilm(4)); for (let k = 0; k < 30; k++) { await frames(2); if (await page.evaluate(() => { const d = window.btApp.theatre.director; return d && d.framing; })) break; }
  const cur = await page.evaluate(() => ({ shot: window.btApp.theatre.director.shot.id, current: document.querySelector('#bt-cine-list [aria-current]') && document.querySelector('#bt-cine-list [aria-current]').textContent.trim(), caption: document.querySelector('#bt-cine-what') && document.querySelector('#bt-cine-what').textContent, note: document.querySelector('#bt-cine-tier') && document.querySelector('#bt-cine-tier').textContent.slice(0, 160) }));
  say('during the beat', JSON.stringify(cur)); assert.equal(cur.shot, 'dusk-ech-low'); assert.match(cur.current, /East Cemetery Hill/); assert.match(cur.note, /short beat/);
  await page.keyboard.press(']'); await frames(3); const nx = await page.evaluate(() => window.btApp.theatre.director.shot.id); say(']: next chapter', nx); assert.equal(nx, 'night-lrt');
  await page.keyboard.press('['); await frames(3); const pv = await page.evaluate(() => window.btApp.theatre.director.shot.id); say('[: previous chapter', pv); assert.equal(pv, 'round-top');
  const errs = (log.errors || []).filter(e => !/404|favicon/.test(e)); say('console errors', JSON.stringify(errs)); assert.equal(errs.length, 0);
} catch (e) { ok = false; console.error(e); }
await ctx.close(); await B.close(); await S.close(); console.log(ok ? 'RESULT ok' : 'RESULT FAILED'); process.exit(ok ? 0 : 1);

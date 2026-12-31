// The cinema view and the film button. Cinema: panels hidden, frame closed in (letterbox 2:1 where the window is taller than that, vignette), a caption with the date, the clock and the
// conditions; the evidence legend and the gap tray stay (the tier marks are never taken away by a view). Film: the director's shots (src/director.mjs), each captioned with the timeline row
// it is anchored to, that row's own status and tier, and the line that the camera is the director's choice.
import { fmtDate, fmtTime } from '../clock.mjs';
import { FRAMING_NOTE, SHOTS, chapterOf, stepChapter } from '../director.mjs';
import { skyWord } from './chrome.mjs';

export function mountCinema(th) {
  const sc = th.scope, root = th.root, $ = s => root.querySelector(s), btn = $('#bt-cinema'), exit = $('#bt-cine-exit'), when = $('#bt-cine-when'), what = $('#bt-cine-what'), tier = $('#bt-cine-tier'), gapEl = $('#bt-cine-gap'), list = $('#bt-cine-list');
  let hideT = 0, last = '', shotTitle = '', shotGap = '', shotNote = '', framingNote = '', cur = -1, paused = false;
  const rowOf = id => (th.timeline || []).find(r => r.id === id) || null;
  const paint = () => {
    const t = th.state.t, w = th.wx, s = th.sample, cond = [s ? (s.band === 0 ? 'Day' : s.band === 1 ? 'Twilight' : 'Night') : '', w && w.record ? skyWord(w.cloud) : 'No weather record'].filter(Boolean).join(' · ');
    const k = Math.floor(t * 60) + '|' + cond + '|' + shotTitle + '|' + shotGap; if (k === last) return; last = k;
    when.textContent = `${fmtDate(t, true)} · ${fmtTime(t, true)} local mean time`; what.textContent = shotTitle || cond; tier.textContent = shotNote || (shotTitle ? '' : cond ? 'Tier marks stay on: Evidence shows what the record supports. A dress colour the record does not give is drawn in the army\u2019s generic colour here and in the gap colour in the analysis view.' : '');
    if (gapEl) { gapEl.textContent = shotGap; gapEl.hidden = !shotGap; }       // round 9 (DEC-CIN9-8): a shot of a registered gap says so on the picture, for as long as it runs
  };
  // the chapters of the film: one chip per shot (the shots of src/director.mjs, each anchored to a timeline row), a pause chip, and the keys [ and ] for the previous and next shot, P to pause.
  // Chosen from the list the film plays from that shot on. The chips are buttons in the page's tab order; the list shows with the exit button and while it holds the focus.
  let chN = 0; list.innerHTML = SHOTS.map((s, i) => s.beat ? '' : `<button type="button" class="cine-chip" data-shot="${i}" title="${s.title.replace(/"/g, '&quot;')}"><span class="n">${++chN}</span>${s.chip || s.title}</button>`).join('') + '<button type="button" class="cine-chip cine-pause" data-pause aria-pressed="false" title="Pause or resume the film (P)">Pause</button>';
  const mark = () => { for (const b of list.querySelectorAll('[data-shot]')) { const on = +b.dataset.shot === (cur < 0 ? -1 : chapterOf(cur)); if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); } const pb = list.querySelector('[data-pause]'); pb.setAttribute('aria-pressed', String(paused)); pb.textContent = paused ? 'Resume' : 'Pause'; };
  const showList = () => { list.classList.add('on'); showExit(); };
  sc.on(list, 'click', e => { const b = e.target.closest && e.target.closest('button'); if (!b) return; if (b.dataset.pause != null) { if (th.director && th.director.active) th.director.pause(); } else th.playFilm(+b.dataset.shot); showList(); });
  sc.on(list, 'focusin', () => { clearTimeout(hideT); list.classList.add('on'); exit.hidden = false; });
  const set = on => { th.setCinema(on); btn.setAttribute('aria-pressed', String(on)); if (on) { paint(); showExit(); } };
  const showExit = () => { exit.hidden = !th.state.cinema; list.classList.toggle('on', !!th.state.cinema); clearTimeout(hideT); hideT = setTimeout(() => { if (list.contains(document.activeElement)) return; exit.hidden = true; list.classList.remove('on'); }, 3600); };
  sc.on(btn, 'click', () => { if (th.state.cinema) set(false); else th.playFilm().then(() => { btn.setAttribute('aria-pressed', 'true'); showExit(); }); });
  sc.on(exit, 'click', () => set(false));
  sc.on(root, 'pointermove', () => { if (th.state.cinema) showExit(); });
  sc.on(document, 'keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const t = e.target; if (t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
    if ((e.key === 'c' || e.key === 'C')) { e.preventDefault(); set(!th.state.cinema); }
    else if (th.state.cinema && (e.key === 'm' || e.key === 'M')) { e.preventDefault(); th.state.markFull = !th.state.markFull; th.announce(th.state.markFull ? 'Film view: the mark on each man is at full strength.' : 'Film view: the mark on each man is drawn light. It is still on every man. Press M for full strength.'); }
    else if (e.key === 'Escape' && th.state.cinema) { e.preventDefault(); set(false); }
    else if (th.state.cinema && (e.key === ']' || e.key === '[')) { e.preventDefault(); const n = SHOTS.length, to = th.director && th.director.active ? stepChapter(th.director.i, e.key === ']' ? 1 : -1) : (e.key === ']' ? 0 : chapterOf(n - 1)); th.playFilm(Math.max(0, Math.min(n - 1, to))); showList(); }
    else if (th.state.cinema && (e.key === 'p' || e.key === 'P') && th.director && th.director.active) { e.preventDefault(); th.director.pause(); showList(); }
  });
  th.bus.on('film-shot', ({ i, shot }) => { const row = rowOf(shot.row) || (th.epilogueRows || []).find(r => r.id === shot.row) || null; cur = i; framingNote = ''; mark(); shotTitle = shot.title; shotGap = shot.gap || ''; th.announce(`Shot ${i + 1} of ${SHOTS.length}: ${shot.title}.${shot.gap ? ' ' + shot.gap : ''}`); shotNote = `Anchored to timeline row ${shot.row}${row ? ` (${row.tier}, ${row.status || 'status not read'})` : ''}. ${shot.beat ? 'A short beat at the same moment as the shot before it: another way of looking at it, no new event. ' : ''}${FRAMING_NOTE}`; last = ''; paint(); }, sc);
  th.bus.on('film-framing', ({ basis, n, edge }) => { framingNote = (edge ? ' This place lies at or beyond the edge of the loaded ground (no terrain there): the view is held on the edge, looking out toward it.' : '') + (basis === 'clause-near' ? ` Aimed at the ${n} units the row names that the layer places at this spot at this minute (the others it names stand further out).` : basis === 'clause' ? ` Aimed at the ${n} placed units the row names.` : ` Aimed at the ${n} units the layer places near this spot at this minute (their positions carry their own tiers).`); shotNote += framingNote; last = ''; paint(); }, sc);
  th.bus.on('film-pause', ({ on }) => { paused = on; mark(); }, sc);
  th.bus.on('film', ({ on }) => { if (!on) { shotTitle = shotNote = framingNote = shotGap = ''; cur = -1; paused = false; mark(); last = ''; paint(); if (!th.state.cinema) btn.setAttribute('aria-pressed', 'false'); } }, sc);
  th.bus.on('frame', () => { if (th.state.cinema) paint(); }, sc);
  th.bus.on('cinema', on => { btn.setAttribute('aria-pressed', String(on)); if (!on) { exit.hidden = true; list.classList.remove('on'); shotTitle = shotNote = shotGap = ''; } }, sc);
  sc.add(() => clearTimeout(hideT));
}

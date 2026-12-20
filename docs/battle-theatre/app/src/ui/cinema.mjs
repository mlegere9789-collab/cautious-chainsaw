// The cinema view and the film button. Cinema: panels hidden, frame closed in (letterbox 2:1 where the window is taller than that, vignette), a caption with the date, the clock and the
// conditions; the evidence legend and the gap tray stay (the tier marks are never taken away by a view). Film: the director's shots (src/director.mjs), each captioned with the timeline row
// it is anchored to, that row's own status and tier, and the line that the camera is the director's choice.
import { fmtDate, fmtTime } from '../clock.mjs';
import { FRAMING_NOTE } from '../director.mjs';
import { skyWord } from './chrome.mjs';

export function mountCinema(th) {
  const sc = th.scope, root = th.root, $ = s => root.querySelector(s), btn = $('#bt-cinema'), exit = $('#bt-cine-exit'), when = $('#bt-cine-when'), what = $('#bt-cine-what'), tier = $('#bt-cine-tier');
  let hideT = 0, last = '', shotTitle = '', shotNote = '';
  const rowOf = id => (th.timeline || []).find(r => r.id === id) || null;
  const paint = () => {
    const t = th.state.t, w = th.wx, s = th.sample, cond = [s ? (s.band === 0 ? 'Day' : s.band === 1 ? 'Twilight' : 'Night') : '', w && w.record ? skyWord(w.cloud) : 'No weather record'].filter(Boolean).join(' · ');
    const k = Math.floor(t * 60) + '|' + cond + '|' + shotTitle; if (k === last) return; last = k;
    when.textContent = `${fmtDate(t, true)} · ${fmtTime(t, true)} local mean time`; what.textContent = shotTitle || cond; tier.textContent = shotNote || (shotTitle ? '' : cond ? 'Tier marks stay on: Evidence shows what the record supports.' : '');
  };
  const set = on => { th.setCinema(on); btn.setAttribute('aria-pressed', String(on)); if (on) { paint(); showExit(); } };
  const showExit = () => { exit.hidden = !th.state.cinema; clearTimeout(hideT); hideT = setTimeout(() => { exit.hidden = true; }, 2800); };
  sc.on(btn, 'click', () => { if (th.state.cinema) set(false); else th.playFilm().then(() => { btn.setAttribute('aria-pressed', 'true'); showExit(); }); });
  sc.on(exit, 'click', () => set(false));
  sc.on(root, 'pointermove', () => { if (th.state.cinema) showExit(); });
  sc.on(document, 'keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const t = e.target; if (t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
    if ((e.key === 'c' || e.key === 'C')) { e.preventDefault(); set(!th.state.cinema); }
    else if (e.key === 'Escape' && th.state.cinema) { e.preventDefault(); set(false); }
  });
  th.bus.on('film-shot', ({ shot }) => { const row = rowOf(shot.row) || (th.epilogueRows || []).find(r => r.id === shot.row) || null; shotTitle = shot.title; shotNote = `Anchored to timeline row ${shot.row}${row ? ` (${row.tier}, ${row.status || 'status not read'})` : ''}. ${FRAMING_NOTE}`; last = ''; paint(); }, sc);
  th.bus.on('film', ({ on }) => { if (!on) { shotTitle = shotNote = ''; last = ''; paint(); if (!th.state.cinema) btn.setAttribute('aria-pressed', 'false'); } }, sc);
  th.bus.on('frame', () => { if (th.state.cinema) paint(); }, sc);
  th.bus.on('cinema', on => { btn.setAttribute('aria-pressed', String(on)); if (!on) { exit.hidden = true; shotTitle = shotNote = ''; } }, sc);
  sc.add(() => clearTimeout(hideT));
}

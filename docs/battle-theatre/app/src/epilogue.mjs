// The epilogue chapter (PDF B.12, requirement R22): the close of 4 July and the dedication of the Soldiers' National Cemetery, 18 and 19 November 1863.
// Pure functions of data/epilogue.json (rows E-001 to E-014 as printed in B.12.2, the sources of B.12, the gaps of B.12.4 and B.12.5); no DOM, no fetch.
// Nothing here states a speech text, a crowd count or a detail of Lincoln that the plan does not state: what is missing is an open gap that the viewer shows
// with the gap marker and its register link (Law cl. 7), and a row keeps the tier the plan prints with the status of its evidence beside it.
import { isoToMin } from './clock.mjs';

export const CHAPTER_ID = 'epilogue';
const hm = s => { const r = /^(\d\d):(\d\d)$/.exec(s || ''); return r ? (+r[1]) * 60 + (+r[2]) : null; };
const at = (date, clock) => { const d = isoToMin(date), h = hm(clock); return d == null || h == null ? null : d + h; };

// how the time of a row is known: a clock time the plan prints (default), a printed window (no default chosen), or not established (no place on the minute scale)
export function timeState(r) {
  if (r.from && r.to) return 'window';
  if (r.from) return 'clock';
  return 'not-established';
}
export const TIME_NOTE = {
  clock: 'Clock time as printed in the plan (about).',
  window: 'A printed window: the sources give more than one time and no default is chosen. The scrubber moves to the start of the window.',
  'not-established': 'No clock time is established for this row. It is listed in the order of the printed program and is not placed on the minute scale.',
};

// the strength of the sources of a row: every source of B.12 is a lead (an encyclopedia page, a student blog post, a popular compilation) until a non-lead source is read
export function evidenceOf(row, data) {
  const keys = row.sources || [], srcs = keys.map(k => ({ key: k, ...(data.sources[k] || { title: k, strength: 'lead only', why: 'source not described' }) }));
  const leadOnly = srcs.length > 0 && srcs.every(s => s.strength === 'lead only');
  return { sources: srcs, leadOnly, label: leadOnly ? 'Lead only: no non-lead source read' : 'Non-lead source read', single: srcs.length === 1 };
}

// timeline-shaped entries, so the Events list, the filters and the event card treat them like every other row
export function epilogueRows(data) {
  return (data.rows || []).map(r => {
    const state = timeState(r), from = at(r.date, r.from), to = at(r.date, r.to), ev = evidenceOf(r, data);
    const text = [r.what, r.who ? `Who: ${r.who}.` : '', r.place ? `Place: ${r.place}.` : ''].filter(Boolean).join(' ');
    return {
      id: r.id, chapter: CHAPTER_ID, tier: r.tier, tierBasis: r.tier_basis || null, raw: r.when, date: isoToMin(r.date), t: state === 'clock' ? from : null,
      earliest: from, latest: to ?? from, approx: true, phrase: state === 'not-established' ? r.when : null, band: null, parse: 'epilogue', alternatives: [], text: r.what, detail: text,
      notes: r.notes || '', label: r.what.length > 96 ? r.what.slice(0, r.what.lastIndexOf(' ', 96)) + '...' : r.what, page: 117, status: 'seeded_unverified', weak: ev.leadOnly,
      register: (r.register || [])[0] || null, registers: r.register || [], timeState: state, seq: r.seq, epilogue: { place: r.place, who: r.who, sources: ev, values: r.values || [], timeGap: state === 'not-established' },
    };
  });
}
export const gapsOf = data => (data.gaps || []).map(g => ({ ...g, tier: 'open gap' }));
// where the scrubber goes for a row: the printed clock time, else the start of a printed window, else the start of the day of the row
export const jumpTime = e => e.t ?? (e.timeState === 'window' ? e.earliest : e.date);
// the rows that the chapter lists in order: the printed order of B.12.2
export const inChapterOrder = rows => rows.filter(r => r.chapter === CHAPTER_ID).sort((a, b) => a.seq - b.seq);
// the latest row whose placed time is at or before t (rows with no established time are never "latest")
export function latestPlaced(rows, t) {
  let best = null; for (const r of rows) if (r.chapter === CHAPTER_ID && r.timeState !== 'not-established' && r.earliest <= t && (!best || r.earliest >= best.earliest)) best = r; return best;
}
// everything a row's card must show: tier (as printed), unverified or verified, evidence strength, sources, carried values, gaps that bear on it, registers
export function rowMarks(e, data) {
  const gaps = gapsOf(data).filter(g => (g.rows || []).includes(e.id));
  return { tier: e.tier, tierBasis: e.tierBasis, unverified: e.status !== 'verified', evidence: e.epilogue.sources, values: e.epilogue.values, gaps, timeGap: e.epilogue.timeGap, registers: e.registers };
}
// the chapter's rows join the timeline after the last dated row of the battle chapters and before the rows that give no date, in the printed order of B.12.2
export function mergeEpilogue(timeline, rows) {
  const out = timeline.slice(), at = out.findIndex(r => r.t == null && r.date == null);
  out.splice(at < 0 ? out.length : at, 0, ...inChapterOrder(rows)); return out;
}

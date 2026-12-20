// The elements of a timeline row: what each atomic part of the row rests on (DEC-TLV-ELEMENTS, GOVERNANCE/timeline_elements.jsonl).
// Pure functions of a timeline row (data.mjs loadTimeline gives `e.elements`) -> HTML strings; no DOM, no fetch. Unit-tested in node (tests/tl-elements.test.mjs).
// A row is "Source-checked" only when every one of its elements is verified; an element no held source states is shown as a marked gap, never left out (Law cl.7).
import { minOf } from '../clock.mjs';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const ELEMENT_LABEL = {
  verified: 'Verified', secondary_only: 'Secondary source only', inferred: 'Inferred', plausible_procedural: 'Plausible reconstruction', partial: 'Partly stated',
  conflict: 'Sources disagree', contradicted: 'Contradicted by a held source', gap: 'Gap: no held source states it', quote_failed: 'Quotation not found again', unchecked: 'Quotation not re-read',
};
const ORDER = ['verified', 'secondary_only', 'inferred', 'plausible_procedural', 'partial', 'conflict', 'contradicted', 'gap', 'quote_failed', 'unchecked'];
export const GAPS = new Set(['gap', 'conflict', 'contradicted', 'partial']);
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

export const hasElements = e => !!(e && e.elements && Array.isArray(e.elements.elements) && e.elements.elements.length);

// the counts of a row's elements: { total, verified, gaps (gap + conflict + contradicted + partial), other (everything else not verified) }
export function elementCounts(e) {
  if (!hasElements(e)) return null;
  const c = e.elements.counts || {}, total = Object.values(c).reduce((a, b) => a + b, 0);
  const gaps = [...GAPS].reduce((a, k) => a + (c[k] || 0), 0), verified = c.verified || 0;
  return { total, verified, gaps, other: total - verified - gaps };
}

// one pill for the row's header: "3 of 5 parts verified · 2 gaps". Absent when no element result is on file for the row.
// A row whose recorded parts are all verified but which is still open says so ("row still open"): it never reads as a verified row.
export function elementsPill(e) {
  const k = elementCounts(e); if (!k) return '';
  const parts = [`${k.verified} of ${plural(k.total, 'part')} verified`]; if (k.gaps) parts.push(plural(k.gaps, 'gap')); if (k.other) parts.push(`${k.other} not verified otherwise`);
  const open = e.status !== 'verified' && k.verified === k.total; if (open) parts.push('row still open');
  const state = open ? 'open' : k.verified === k.total ? 'verified' : k.gaps ? 'gap' : 'partial';
  return `<span class="pill" data-elements="${state}" title="${esc('Each part of the row is checked on its own. The row is source-checked only when every part is verified and nothing else is left open.')}">${esc(parts.join(' · '))}</span>`;
}

const citeText = c => `${esc(c.source_id || 'source')}${c.report_id ? ' ' + esc(c.report_id) : ''}${c.printed_page ? ', p. ' + esc(c.printed_page) : ''}${c.reread === 'ok' ? '' : ' (' + esc(c.reread === 'lead' ? 'lead, not a source' : c.reread === 'fail' ? 'quotation not found again' : 'not re-read') + ')'}`;

// the block of the card: one line per element with its tier glyph, its status in words, its sources, and for a gap the register entry, search record or scenarios it is filed under.
// deps (optional): { glyph(tier, size) -> svg string, regLink(id, text) -> html }
export function elementsBlock(e, deps = {}) {
  if (!hasElements(e)) return '';
  const r = e.elements, glyph = deps.glyph || (() => ''), reg = deps.regLink || ((id, t) => esc(t || id));
  const scope = r.claim_scope === 'corrected'
    ? 'The held sources support a different claim than the plan row as printed; these are the parts of that checked claim, not of the printed row.'
    : r.source === 'decomposition' ? 'The printed row is cut into its parts; each part is checked on its own.' : 'The parts the record checked, each on its own. The printed row itself has not been cut into parts, so text of the row outside them is not accounted for here.';
  const rows = r.elements.map(x => {
    const gap = GAPS.has(x.status) || x.status === 'quote_failed' || x.status === 'unchecked';
    const src = (x.cites || []).length ? `<br><span class="mini">${x.cites.map(citeText).join('; ')}</span>` : '';
    const why = x.why && x.status !== 'verified' ? `<br><span class="mini">${esc(x.why)}${x.note ? ' · ' + esc(x.note) : ''}</span>` : x.note ? `<br><span class="mini">${esc(x.note)}</span>` : '';
    const search = (x.search || []).map(s => `<br><span class="mini">Searched: ${esc(s.what)}${s.hits != null ? ' · ' + esc(s.hits) + ' hit(s)' : ''}${s.result ? ' · ' + esc(s.result) : ''}</span>`).join('');
    const link = x.register ? `<br>${reg(x.register, 'Open the gap entry ' + x.register)}` : '';
    return `<tr data-element-status="${esc(x.status)}"${gap ? ' data-gap="true"' : ''}><th>${glyph(x.tier, 12)} ${esc(x.facet ? x.facet[0].toUpperCase() + x.facet.slice(1) : 'Part ' + x.n)}<br><span class="mini">${esc(ELEMENT_LABEL[x.status] || x.status)}</span></th><td>${esc(x.claim)}${src}${why}${search}${link}</td></tr>`;
  }).join('');
  const cv = r.record_caveat, cvText = cv && e.status !== 'verified' ? `<p class="mini" data-record-caveat>The record's verdict on the row is ${esc(cv.verdict)}${cv.scenarios ? '; ' + plural(cv.scenarios, 'scenario') + ' carried, none chosen' : ''}.${(cv.remains_unsupported || []).length ? ' Listed as unsupported: ' + esc(cv.remains_unsupported.join('; ')) + '.' : ''}</p>` : '';
  const resid = r.seed_residue && r.seed_residue.length ? `<p class="mini" data-seed-residue>Words of the printed row that no part above accounts for yet: ${esc(r.seed_residue.join(' '))}.</p>` : '';
  return `<h3 style="margin-top:10px">What each part of this row rests on</h3><p class="mini">${esc(scope)} The row is source-checked only when every part is verified.</p><table class="table" data-tl-elements>${rows}</table>${cvText}${resid}`;
}

export const ELEMENT_ORDER = ORDER;

// ---- the tiers of a row's parts (the row's own tier is the plan's; a part can rest on less than the row says)
const TIER_ORDER = ['documented', 'inferred', 'plausible-procedural', 'open gap'];
const TIER_WORD = { documented: 'documented', inferred: 'inferred', 'plausible-procedural': 'plausible-procedural', 'open gap': 'open gap' };
export function partTierCounts(e) {
  if (!hasElements(e)) return null;
  const c = {}; for (const x of e.elements.elements) c[x.tier] = (c[x.tier] || 0) + 1;
  return TIER_ORDER.filter(t => c[t]).map(t => ({ tier: t, n: c[t] })).concat(Object.keys(c).filter(t => !TIER_ORDER.includes(t)).map(t => ({ tier: t, n: c[t] })));
}
// "Plan's tier documented; its parts: 3 inferred, 2 open gap": one pill per tier among the parts, each with the tier's own glyph (deps.glyph) and wording; when the plan's tier for the row is stronger than its weakest part the line says so.
export function partTiersHtml(e, deps = {}) {
  const k = partTierCounts(e); if (!k) return '';
  const glyph = deps.glyph || (() => ''), rank = t => { const i = TIER_ORDER.indexOf(t); return i < 0 ? 9 : i; };
  const weakest = k.reduce((a, b) => (rank(b.tier) > rank(a.tier) ? b : a), k[0]).tier, stronger = rank(e.tier) < rank(weakest);
  const pills = k.map(x => `<span class="pill" data-part-tier="${esc(x.tier)}">${glyph(x.tier, 12)}${x.n} ${esc(TIER_WORD[x.tier] || x.tier)}</span>`).join('');
  return `<div data-part-tiers class="mini" style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:0 0 8px"><span>Tier of the parts of this row:</span>${pills}</div>`
    + (stronger ? `<p class="mini" data-tier-stronger>The plan's tier for the whole row (${esc(TIER_WORD[e.tier] || e.tier)}) is stronger than its weakest part (${esc(TIER_WORD[weakest] || weakest)}); read the parts below, not the row's tier alone.</p>` : '');
}

// ---- how many rows the timeline has and what a row is: plan rows (PDF B.2), not distinct events (register entry EG-0006)
const J1_2000 = minOf(7, 1, 20), J3_0300 = minOf(7, 3, 3);
export const ROW_COUNT_ENTRY = 'EG-0006';
// everything is read from the rows as loaded: the plan rows (no epilogue chapter), the rows the plan itself marks "(carry-over)" (data.mjs `carry`, read from the printed time cell), and the rows of the July 2 table (ids T2-)
// that print a single clock before 20:00 on 1 July or after 03:00 on 3 July, the stretches the plan says another table covers too (B.2.2). Rows with no printed clock are not sorted into the second count.
export function rowCounts(tl) {
  const plan = tl.filter(e => e.chapter !== 'epilogue'), carry = plan.filter(e => e.carry).length;
  const span = plan.filter(e => /^T2-/.test(e.id) && e.parse === 'point' && e.t != null && ((e.t >= minOf(7, 1) && e.t < J1_2000) || (e.t >= J3_0300 && e.t < minOf(7, 4)))).length;
  return { total: tl.length, plan: plan.length, epilogue: tl.length - plan.length, carry, span };
}
export const rowCountPlaceholder = c => `Search ${c.plan} plan rows${c.epilogue ? ` and ${c.epilogue} epilogue rows` : ''}`;
export const rowCountLine = (shown, c) => `${shown} of ${c.total} rows: ${c.plan} are plan rows, not ${c.plan} distinct events${c.epilogue ? `; ${c.epilogue} are rows of the epilogue chapter` : ''}`;
export const rowCountAbout = c => `${c.plan} plan rows, not ${c.plan} distinct events${c.epilogue ? `, plus ${c.epilogue} rows of the epilogue chapter` : ''}. Each row is marked with how well it is supported. A row with no clock time is shown as "time not recorded" and is not placed on the minute scale.`;
export function rowCountNote(c, reg = (id, t) => esc(t || id), tag = 'p', lead = true) {
  return `<${tag} class="mini" data-row-count-note>${lead ? `<b>${c.plan} rows, not ${c.plan} distinct events.</b> ` : ''}The plan's tables overlap: it marks ${c.carry} rows “carry-over”, and says its July 2 table also covers the stretches of the July 1 and July 3 tables before 20:00 on 1 July and after 03:00 on 3 July (${c.span} rows of that table print a single clock inside them). How many rows restate the same event has not been established, so no count of distinct events is given. ${reg(ROW_COUNT_ENTRY, 'Open the register entry ' + ROW_COUNT_ENTRY)}</${tag}>`;
}

// ---- the whole timeline's parts: how many of the parts of all rows are verified, and how many rows are source-checked
export function timelineTotals(tl) {
  let rows = 0, parts = 0, verified = 0, checked = 0, open = 0;
  for (const e of tl) { const k = elementCounts(e); if (!k) continue; rows++; parts += k.total; verified += k.verified; if (e.status === 'verified') checked++; else open++; }
  return { rows, parts, verified, checked, open };
}

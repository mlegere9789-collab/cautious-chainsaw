// The elements of a timeline row: what each atomic part of the row rests on (DEC-TLV-ELEMENTS, GOVERNANCE/timeline_elements.jsonl, built by tools/bt/merge_timeline_verification.py).
// Pure functions of a timeline row (data.mjs loadTimeline gives `e.elements`) -> HTML strings; no DOM, no fetch. Unit-tested in node (tests/tl-elements.test.mjs).
// A row is "Source-checked" only when every one of its elements is verified; an element no held source states is shown as a marked gap, never left out (Law cl.7).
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

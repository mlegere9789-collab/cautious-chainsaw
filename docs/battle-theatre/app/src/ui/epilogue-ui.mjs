// Cards and blocks of the epilogue chapter (PDF B.12). Returns HTML strings; the Events panel mounts them. Every gap is shown with the gap glyph and its register link.
import { glyphSVG } from '../overlay.mjs';
import { TIER_STYLE } from '../config.mjs';
import { esc, pill, regLink } from './util.mjs';
import { rowMarks, gapsOf, TIME_NOTE } from '../epilogue.mjs';
import { isUnverified } from '../timeline-overlay.mjs';

export const gapMarker = g => `<li class="epi-gap" data-gap="${esc(g.id)}" data-tier="open gap"><span class="glyph">${glyphSVG('open gap', 14)}</span><div><b>Open gap: ${esc(g.subject)}.</b> ${esc(g.what)}<br><span class="mini">${esc(g.basis)} · ${esc(TIER_STYLE['open gap'].label)}</span> ${regLink(g.register, 'Register ' + g.register)}</div></li>`;

export const epilogueGapsBlock = data => `<details class="epi-gaps" data-epilogue-gaps><summary><b>Epilogue chapter, 19 November 1863: ${gapsOf(data).length} open gaps</b></summary>
  <p class="mini">What the plan's sources do not establish stays a visible gap. Nothing below is filled in: no speech text, no crowd count, no likeness of Lincoln.</p><ul class="list epi-gap-list">${gapsOf(data).map(gapMarker).join('')}</ul></details>`;

const TIME_TITLE = { clock: 'Time as printed', window: 'Printed window, no default chosen', 'not-established': 'Time not established' };
export function epilogueCard(e, data) {
  const m = rowMarks(e, data), ev = m.evidence, t = e.timeState;
  const status = isUnverified(e) ? '<span class="pill" data-status="seeded_unverified" title="Timeline rows stay unverified until checked against a primary source">Seeded, unverified</span>' : '<span class="pill" data-status="verified" title="Supported by a non-lead source; see the register entry">Source-checked</span>';
  const pills = `${pill(m.tier)}${status}${m.tierBasis ? `<span class="pill" data-tier-basis="${esc(m.tierBasis)}" title="The plan prints the tier as documented (${esc(m.tierBasis)})">${esc(m.tierBasis)}</span>` : ''}
    <span class="pill" data-evidence="${ev.leadOnly ? 'lead-only' : 'non-lead'}" title="${esc(ev.sources.map(s => s.key + ': ' + s.why).join('; '))}">${esc(ev.label)}</span>${ev.single ? '<span class="pill" data-single-source title="One source only">Single source</span>' : ''}
    <span class="pill" data-time-state="${esc(t)}">${esc(TIME_TITLE[t])}</span>`;
  const vals = m.values.length ? `<h3 style="margin-top:10px">Values the sources give, none chosen</h3><table class="table" data-epilogue-values>${m.values.map(v => `<tr><th>${esc(v.topic)}</th><td>${esc(v.value)}<br><span class="mini">${esc(v.source)}</span></td></tr>`).join('')}</table><p class="mini">No default is chosen. ${e.registers.includes('EG-0120') ? 'The register entry EG-0120 carries these values.' : ''}</p>` : '';
  const src = `<table class="table" style="margin-top:8px"><tr><th>Place</th><td>${esc(e.epilogue.place)}</td></tr><tr><th>Who</th><td>${esc(e.epilogue.who)}</td></tr>
    <tr><th>Sources</th><td>${ev.sources.map(s => `<span class="mini"><b>${esc(s.key)}</b> · ${esc(s.title)} · ${esc(s.strength)}</span>`).join('<br>')}</td></tr></table>`;
  const timeNote = `<p class="mini" ${t === 'not-established' ? 'data-time-gap' : ''}>${esc(TIME_NOTE[t])}</p>`;
  const gaps = m.gaps.length ? `<h3 style="margin-top:10px">Open gaps that bear on this row</h3><ul class="list epi-gap-list">${m.gaps.map(gapMarker).join('')}</ul>` : '';
  const regs = `<div class="actions" style="margin-top:8px">${e.registers.map(r => regLink(r, 'Register ' + r)).join('')}</div>`;
  return `<div data-epilogue-card="${esc(e.id)}"><div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0">${pills}</div>${src}${timeNote}${vals}${gaps}${regs}</div>`;
}

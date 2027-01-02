// The HTML of the epilogue scene's panel and of its on-screen notes. Pure: strings from data; no DOM, no theatre (runs under node, tests/epilogue-scene.test.mjs). Every row and every state is shown
// with its tier mark (the same pill as the unit and object cards) and, where it is not documented, with the marker and the register entry.
import { fmtTime } from '../../clock.mjs';
import { regLink as rl } from '../../ui/util.mjs';
import { DAY, KINDS, SWIRL_LABEL, soundRange, ledgerOf } from '../../epilogue-scene.mjs';

export const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = n => Number(n).toLocaleString('en-US');
const regLink = id => (id ? rl(id, id) : '');
const clock = m => fmtTime(m);
// the printed page of a ledger item, short: "pp. 24-25" from "pp. 24-25 (contents: ...)"; a page that was not read from a running head says so
const pageOf = e => { const p = e.printed_page == null ? null : String(e.printed_page), m = p && /^(pp?\.\s*[\d\-–]+)/.exec(p); return m ? m[1] : p ? 'page not read from a running head' : 'no page read'; };
const evList = (S, ids) => ledgerOf(S, ids).map(e => `<span class="mini" title="${esc(e.claim)} (${esc(pageOf(e))})">${esc(e.id)}${/^pp?\./.test(pageOf(e)) ? ' ' + esc(pageOf(e)) : ''}${e.ocr_quality === 'noisy' ? ' OCR' : ''}</span>`).join(' ');

// ---- the selector of one set of scenarios: radio buttons, the tier and strength of each option, the display-start note, the owner-pending note
export function setBlock(S, key, st, tm) {
  const s = S.scenarios[key], cur = st.eff[key].id, chosen = st.chosen[key];
  const opts = s.options.map(o => `<label class="row" style="display:flex;gap:6px;align-items:flex-start;margin:3px 0"><input type="radio" name="epi-${esc(key)}" value="${esc(o.id)}" data-epi-set="${esc(key)}"${cur === o.id ? ' checked' : ''}${o.drawable === false ? ' disabled' : ''}>
    <span><b>${esc(o.label)}</b> ${tm(o.tier)} <span class="mini">${esc(o.strength)}; ${evList(S, o.basis) || esc(o.basis.join(', '))}</span>${o.drawable === false ? ' <span class="mini">(cannot be drawn: ' + esc(o.note) + ')</span>' : o.note ? '<br><span class="mini">' + esc(o.note) + '</span>' : ''}</span></label>`).join('');
  return `<details class="epi-set" data-epi-block="${esc(key)}"${key === 'crowd' || key === 'address' || key === 'start' ? ' open' : ''}><summary><b>${esc(s.label)}</b> <span class="mini">${esc(s.id)} · ${chosen ? 'your choice' : 'display start, not a chosen default'}: ${esc(st.eff[key].label)}</span></summary>${opts}<p class="mini">${esc(s.default_note)}${s.effect ? ' ' + esc(s.effect) + '.' : ''} ${regLink(s.register)}</p></details>`;
}

// one row as a small card (the drawer is narrow: a wide table would squeeze its columns): a head line with the tier mark, the body under it
const card = (attrs, head, tier, body) => `<div class="epi-card" ${attrs} style="border-top:1px solid rgba(255,255,255,.12);padding:6px 0"><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:baseline">${head} ${tier}</div><div class="mini">${body}</div></div>`;

export function crowdTable(S, rows, N, tm, layout) {
  const body = rows.map(r => card(`data-epi-group="${esc(r.id)}"`, `<b>${esc(r.label)}</b> <span>${r.drawn ? num(r.count) + ' figures' : 'not drawn'}</span>`, tm(r.tier), `${esc(r.marker)} ${regLink(r.gap)}${r.image_check_owed ? ' Page-image read owed.' : ''}`)).join('');
  const drawn = rows.reduce((a, r) => a + (r.drawn ? r.count : 0), 0);
  return `<div data-epi-crowd>${body}<p style="margin-top:6px"><b>Total drawn: <span data-epi-total>${num(drawn)}</span></b> <span class="mini">one figure to a person of the chosen figure, ${num(N)}; never capped${layout ? `; the crowd covers about ${num(layout.area_m2)} square metres (the land is 17 acres, 68,796 square metres; its boundary is not drawn)` : ''}</span></p></div>`;
}

export function programTable(S, pw, now, tm) {
  if (!pw.drawable) return `<p class="mini" data-epi-program>The chosen start of the exercises has no hour (${esc(pw.reason)}). Choose another start to place the programme on the clock.</p>`;
  const rows = pw.windows.map(w => card(`data-epi-row="${esc(w.row)}"${now && now.row === w.row ? ' aria-current="true"' : ''}`, `<b>${esc(w.row)}</b> ${esc(w.label)} <span>${clock(w.from)} to ${clock(w.to)}</span>`, tm(w.tier), `${evList(S, w.evidence)}; ${esc(w.shown_as)}${w.skip ? ': ' + esc(w.skip.label) : ''}. Duration: ${esc(w.duration_basis)}`)).join('');
  return `<div data-epi-program>${rows}<p class="mini">Clock times follow the start chosen above; the printed order is documented, the pacing is not.</p></div>`;
}

export function groundTable(S, tm) {
  return `<div data-epi-ground>${S.ground_state.map(g => card(`data-epi-state="${esc(g.id)}"`, `<b>${esc(g.id)}</b> ${esc(g.label)}`, tm(g.tier), `${esc(g.how)} ${evList(S, g.evidence)} ${regLink(g.gap)}`)).join('')}</div>`;
}

export function actorsBlock(S, tm) {
  return `<div data-epi-actors>${S.actors.map(a => card(`data-epi-actor="${esc(a.id)}"`, `<b>${esc(a.name)}</b> <span>${esc(a.role)}</span>`, tm(a.tier), `${esc(a.note)} Appearance: none established. Voice: ${esc(a.voice)}. ${evList(S, a.evidence)} ${regLink(a.appearance_gap)}`)).join('')}</div>`;
}

// the dress of a class: the garments the scene names, and (phase C) the items of the person's own kit manifest, each with its tier, the number of persons who wear it in this crowd, what the figure shows of it, and its register entry.
// `dress` is data/epilogue-dress.json (baked from the kit manifests); absent in the tests that do not load it.
const itemLine = (it, tm) => `<li data-epi-dress-item="${esc(it.id)}"><b>${esc(it.label)}</b> ${it.item_tier ? tm(it.item_tier) : ''} <span class="mini">${num(it.persons)} persons in the largest crowd; ${esc(it.drawn)}${it.stand_in ? ' [stand-in form: ' + esc(it.stand_in) + ']' : ''}; ${esc(it.from_kit)}${it.evidence && it.evidence.length ? '; kit evidence ' + esc(it.evidence.join(', ')) : ''} ${regLink(it.gap)}${it.marker ? ' <i>' + esc(it.marker) + '</i>' : ''}</span></li>`;
// what the figure shows that no garment of the kit says (phase D of R22): procedural parts, drawn the same way for everyone; none of it is documented and none claims a likeness of anyone
export const LOOK = '<p class="mini" data-epi-look>The figure\'s hair, hands, face (eyes, brows, a nose, a mouth, and for some men a moustache or beard), the head bandage of some of the wounded and the ground shadow of every person are procedural parts, drawn the same way for everyone from the person\'s own deterministic variation (hair and skin shades are a spread of natural shades, no statement about any person; no face is a likeness, Lincoln\'s included). A wounded man with a bandage is drawn without his hat. The hand is a mitten-shaped block (no fingers), coloured as the glove of the person\'s dress row or as skin. RECONSTRUCTED, not documented (register EG-1001).</p>';
export function dressTable(S, tm, dress) {
  return `<div data-epi-dress>${S.dress_classes.map(d => {
    const u = dress && dress.units && dress.units[d.kit_unit], kit = u ? (u.drawn ? `<details class="epi-kit" data-epi-kit="${esc(d.kit_unit)}"><summary class="mini">kit unit ${esc(d.kit_unit)}: ${num(u.figures)} persons at the largest figure, each with the dress of the manifest of that person; ${u.items.length} items</summary><ul class="mini">${u.items.map(it => itemLine(it, tm)).join('')}</ul></details>` : `<p class="mini" data-epi-kit="${esc(d.kit_unit)}">kit unit ${esc(d.kit_unit)}: ${esc(u.note)}</p>`) : '';
    return card('data-epi-dress-row', `<b>${esc(d.label)}</b>`, tm(d.tier), `${esc(d.garments.join('; '))}. ${esc(d.marker || d.note)} ${d.tier === 'documented' ? evList(S, d.sources) : regLink(d.gap)}${kit}`);
  }).join('')}${LOOK}${dress ? `<p class="mini" data-epi-dress-note>${esc(dress.marker)}. ${num(dress.rows)} distinct appearances; every figure is the dress of one person (seed ${dress.seed}, ${esc(dress.date)}); table ${esc(dress.digest)}.</p>` : ''}</div>`;
}

export function gapsBlock(S) {
  return `<details class="epi-gaps" data-epi-gaps><summary><b>Failed lookups, recorded (${S.failed_lookups.length}): nothing was filled in</b></summary><ul class="mini">${S.failed_lookups.map(f => `<li><b>${esc(f.id)}</b> ${esc(f.looked_for)}</li>`).join('')}</ul></details>`;
}

export function soundLine(S, d) {
  const r = soundRange(S, d);
  return `Sound from the lectern reaches this point after ${r.ms[0].toFixed(r.ms[0] < 100 ? 1 : 0)} to ${r.ms[1].toFixed(r.ms[1] < 100 ? 1 : 0)} ms (distance ${d.toFixed(1)} m divided by the speed of sound, ${r.c[0].toFixed(0)} to ${r.c[1].toFixed(0)} m/s over the air temperatures ${S.sound.air_temperature_c.min} to ${S.sound.air_temperature_c.max} degrees C; the temperature of the day is not established).`;
}

export function jumpCaptions(S, tm) {
  return `<p class="epi-jump-label" data-epi-jump-label><b>${esc(S.jump.label)}</b> ${tm(S.jump.tier)}</p><p class="mini">${esc(S.jump.device)}, from the ${esc(S.jump.from_ || S.jump.from)} to ${esc(S.jump.to)}. ${esc(S.jump.note)}</p>
    <ul class="mini">${S.jump.states.map(st => `<li data-epi-jump-state="${esc(st.id)}">${esc(st.id)}: ${esc(st.text)} ${tm(st.tier)}</li>`).join('')}</ul>`;
}

// the whole panel
export function panelHTML(v) {
  const { S, st, tm, N, rows, layout, pw, now, api, problems, placed, dist, dress } = v, notes = [];
  if (api !== 'webgl2') notes.push(`<p class="notice" data-epi-api>The crowd, the platform and the figures are drawn on WebGL2 only. This visit uses ${esc(api)}: the scene is NOT drawn; the programme, the sources and the choices below work. Open the theatre with <code>?api=webgl2</code> to see the scene. (Open gap: a WebGPU drawing of the scene.)</p>`);
  if (!placed) notes.push('<p class="notice" data-epi-placed>The cemetery is not inside the ground the theatre has loaded, so the stand is not placed and nothing is drawn.</p>');
  if (problems.length) notes.push(`<p class="notice" data-epi-problems>The scene data breaks its own rules (${problems.length}): ${esc(problems.slice(0, 3).join('; '))}</p>`);
  const sets = Object.keys(S.scenarios).map(k => setBlock(S, k, st, tm)).join('');
  return `<div data-epi-panel>${notes.join('')}
  <p class="mini">${esc(S.label)}</p>
  <p><button class="btn" type="button" data-epi-act="front-row">Front row</button> <button class="btn" type="button" data-epi-act="overview">The stand from above</button> <button class="btn" type="button" data-epi-act="start">Go to the start of the exercises</button> <button class="btn" type="button" data-epi-act="lincoln">Go to the President's remarks</button></p>
  <p class="mini" data-epi-dist>${dist != null ? esc(soundLine(S, dist)) : ''}</p>
  <h3>Sources that conflict: every option stays selectable, none is the chosen default</h3>${sets}
  <h3>The crowd: ${num(N)} figures (a range of estimates, 15,000 to 40,000; ${esc(S.crowd.range.basis_text)})</h3>${crowdTable(S, rows, N, tm, layout)}
  <h3>The programme, E-006 to E-013 (the printed order)</h3>${programTable(S, pw, now, tm)}
  <h3>The President and the platform party</h3>${actorsBlock(S, tm)}
  <h3>Dress classes</h3>${dressTable(S, tm, dress)}
  <h3>The states S-080 to S-088</h3>${groundTable(S, tm)}
  <h3>The swirl</h3>${jumpCaptions(S, tm)}
  ${gapsBlock(S)}
  <p class="mini">Sound: ${esc(S.sound.intelligibility)}. The crowd receives the cascaded shadows; it does not cast them into the shadow maps (a map pass over tens of thousands of figures is not drawn). Every person has a soft ground shadow instead, laid away from the sun and as long as the person over the tangent of the sun's height: a baked blob shadow, a procedural stand-in (RECONSTRUCTED, not documented), which does not fall on the bodies of others.</p></div>`;
}

// the note that stays on the picture while the scene is in view: short; the rest is in the panel
export function hudHTML(v) {
  const { S, st, tm, N, now, sub, skip, dist, addr, early } = v, ds = Object.values(st.displayStart).filter(Boolean).length, r = dist != null ? soundRange(S, dist) : null;
  const lines = [`<b>Epilogue, 19 Nov 1863</b> ${tm('plausible-procedural')} ${esc(S.marker)}: ${num(N)} figures, the platform and the people on it are drawn, not recorded. <span class="mini">${ds} of ${Object.keys(st.displayStart).length} source conflicts show a display start; no default is chosen.</span>`];
  if (early) lines.push(`<span data-epi-early class="mini">Nobody is on the grounds yet: in this reconstruction the crowd walks in from ${clock(DAY + S.crowd_window.from_min)} (procedural). Use "Go to the start of the exercises" in the panel (More, then ${esc('Epilogue scene, 19 Nov 1863')}) or move the clock.</span>`);
  if (now) lines.push(`<span data-epi-now>${esc(now.row)}: ${esc(now.label)} ${tm(now.tier)}</span>`);
  if (skip) lines.push(`<span data-epi-skip class="mini"><b>time-skip</b> ${esc(skip)}</span>`);
  if (sub) lines.push(`<span data-epi-sub class="mini">“${esc(sub.shown.length > 160 ? '… ' + sub.shown.slice(-160) : sub.shown)}” (${esc(addr.version.source)} p. ${esc(addr.version.page)}; delivered wording not established; voice: none)</span>`);
  if (r) lines.push(`<span class="mini" data-epi-sound>Sound delay here ${r.ms[0].toFixed(r.ms[0] < 100 ? 1 : 0)} to ${r.ms[1].toFixed(r.ms[1] < 100 ? 1 : 0)} ms (${r.d.toFixed(1)} m at ${r.c[0].toFixed(0)} to ${r.c[1].toFixed(0)} m/s; air temperature of the day not established).</span>`);
  return lines.join('<br>');
}
export { DAY, KINDS, SWIRL_LABEL };

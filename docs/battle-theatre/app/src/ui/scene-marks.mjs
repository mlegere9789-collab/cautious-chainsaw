// The marks of the classes that are not outlined on the map: weather, effects, animation clips and hospital sites (gate Q23.3). Pure builders over the data files the page loads
// (app/data/fx3d/TIERS.json and GAPS.json, app/data/anim3d/clips.json, structures/hospitals.json) and the live weather state; the About panel mounts the result.
import { URLS } from '../config.mjs';
import { glyphSVG } from '../overlay.mjs';
import { esc } from './util.mjs';
import { tierMark } from './extensions.mjs';

export const tierCounts = list => { const c = {}; for (const x of list) { const t = x && x.tier; if (t) c[t] = (c[t] || 0) + 1; } return c; };
const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: HTTP ${r.status}`); return r.json(); };
let cache = null;
export function loadSceneMarkData() {
  return cache || (cache = Promise.all([get(URLS.data + 'fx3d/TIERS.json').catch(() => null), get(URLS.data + 'fx3d/GAPS.json').catch(() => null), get(URLS.data + 'anim3d/clips.json').catch(() => null), get(URLS.structures + 'hospitals.json').catch(() => null)])
    .then(([fx, fxGaps, clips, hospitals]) => ({ fx, fxGaps, clips, hospitals })));
}
// rows: one per class. A class whose data was not read is a visible open gap (never silently absent).
export function sceneMarks(d, wx) {
  const rows = [];
  rows.push({ id: 'weather', label: 'Weather and sky', tier: wx ? wx.tier || null : null, note: wx ? (wx.tier ? `At this time: ${wx.sky || ''}` : 'The weather record states no tier for this time (tier not stated).') : 'No weather record is loaded for this time (tier not stated).', read: true });
  rows.push(d.fx ? { id: 'effects', label: 'Effects: smoke, flash, dust, fire', counts: tierCounts(Object.values(d.fx.params || {})), gaps: ((d.fxGaps && d.fxGaps.gaps) || []).map(g => ({ id: g.id, title: g.title, tier: g.tier })), note: 'Parameters of the smoke, flash, dust and fire effects by how well each is supported; a look parameter with no source is plausible-procedural.', read: true }
    : { id: 'effects', label: 'Effects: smoke, flash, dust, fire', counts: {}, gaps: [], note: 'The effects tier file was not read.', read: false });
  rows.push(d.clips ? { id: 'clips', label: 'Animation clips', counts: tierCounts(d.clips.clips || []), note: 'Each clip of the motion set carries its tier. What each individual soldier does and how he looks is plausible-procedural wherever the unit is documented (register EG-0001): the triangle on a man in close view.', read: true }
    : { id: 'clips', label: 'Animation clips', counts: {}, note: 'The clip table was not read.', read: false });
  const hs = d.hospitals && d.hospitals.hospitals;
  rows.push(hs ? { id: 'hospitals', label: 'Hospital sites', sites: hs.length, tier: null, note: `${hs.length} sites are transcribed from the plan's table and are seeded, unverified. The table gives no tier for a site: tier not stated (open gap); each site's card says so.`, read: true }
    : { id: 'hospitals', label: 'Hospital sites', sites: 0, tier: null, note: 'The hospital table was not read.', read: false });
  return rows;
}
export function sceneMarksHtml(rows) {
  const body = rows.map(r => {
    const tiers = !r.read ? `<span class="pill" data-tier="open gap">${glyphSVG('open gap', 12)}Open gap: data not read</span>`
      : r.counts ? Object.entries(r.counts).map(([t, n]) => `${tierMark(t)} <span class="mini">${n}</span>`).join(' ') : r.tier ? tierMark(r.tier) : `${tierMark('open gap')} <span class="mini">tier not stated</span>`;
    const gaps = r.gaps && r.gaps.length ? `<br><span class="mini">Open items: ${r.gaps.map(g => `${esc(g.id)} ${esc(g.title)} (${esc(g.tier)})`).join('; ')}</span>` : '';
    return `<dt data-scene="${esc(r.id)}">${esc(r.label)}</dt><dd>${tiers}<br><span class="mini">${esc(r.note)}</span>${gaps}</dd>`;
  }).join('');
  return `<h3>Marks on the scene</h3><dl data-scene-marks>${body}</dl>`;
}

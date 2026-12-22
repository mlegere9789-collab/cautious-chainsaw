// The words of the fire cue when many regiments fire in view (round 10, DEC-CIN10-5). A pure plan, no canvas: which firing regiments get their three lines (nearest first), which get one short line, and which are gathered by place on the screen into a
// count with the tiers of the windows they hold. Nothing is dropped: every firing regiment is in exactly one of the three, and the rays and ring of its window (tier colour and pattern) are drawn by the overlay for every one of them whatever the plan says.
export const CUE_PLAN = Object.freeze({ maxFull: 5, maxShort: 12, fullDist: 900, shortDist: 1500, cell: 130, summaryFrom: 8 });
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const TIER_ORDER = ['documented', 'inferred', 'plausible-procedural', 'gap', 'open gap'];
/** cues: [{ i, x, y, dist, tier }] (screen x, y in px; dist in metres from the eye; tier of the regiment's fire window). Returns { full, short, clusters, total, tiers }. */
export function planCues(cues, o = CUE_PLAN) {
  const list = [...cues].sort((a, b) => a.dist - b.dist || a.i - b.i), full = [], short = [], rest = [], tiers = {};
  for (const c of list) {
    tiers[c.tier] = (tiers[c.tier] || 0) + 1;
    if (full.length < o.maxFull && c.dist < o.fullDist) full.push({ ...c, alpha: 1 - 0.55 * smooth(0.55 * o.fullDist, o.fullDist, c.dist) });
    else if (short.length < o.maxShort && c.dist < o.shortDist) short.push({ ...c, alpha: 0.9 * (1 - 0.6 * smooth(0.55 * o.shortDist, o.shortDist, c.dist)) });
    else rest.push(c);
  }
  const cells = new Map(); for (const c of rest) { const cx = Math.floor(c.x / o.cell), cy = Math.floor(c.y / o.cell), k = cx + ',' + cy; let g = cells.get(k); if (!g) cells.set(k, g = { cx, cy, n: 0, tiers: {}, members: [], sx: 0, sy: 0, dist: Infinity }); g.n++; g.tiers[c.tier] = (g.tiers[c.tier] || 0) + 1; g.members.push(c); g.sx += c.x; g.sy += c.y; g.dist = Math.min(g.dist, c.dist); }
  const clusters = [...cells.values()].map(g => ({ cx: g.cx, cy: g.cy, n: g.n, tiers: g.tiers, members: g.members, x: g.sx / g.n, y: g.sy / g.n, dist: g.dist, alpha: 0.9 })).sort((a, b) => a.dist - b.dist || a.cx - b.cx || a.cy - b.cy);
  return { full, short, clusters, total: list.length, tiers };
}
export function clusterText(g, label = t => t) {
  const parts = TIER_ORDER.filter(t => g.tiers[t]).map(t => `${g.tiers[t]} ${label(t)}`); for (const t of Object.keys(g.tiers)) if (!TIER_ORDER.includes(t)) parts.push(`${g.tiers[t]} ${label(t)}`);
  return `${g.n} regiment${g.n === 1 ? '' : 's'} firing · ${parts.join(', ')}`;
}

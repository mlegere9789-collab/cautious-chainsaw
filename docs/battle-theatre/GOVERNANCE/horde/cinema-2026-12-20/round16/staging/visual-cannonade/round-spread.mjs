// DEC-CIN16-VISUAL-15 (delegated, reversible): how a battery's DOCUMENTED stock of rounds is spread over its fire windows.
//   1. a window whose report prints its own rounds (`rounds_printed`) gets exactly those rounds (tier documented, basis 'printed');
//   2. every other window gets a share of what is left PROPORTIONAL TO ITS LENGTH in minutes (tier inferred, basis 'proportional'; whole rounds, largest remainder, ties to the earlier window);
//   3. the sum never exceeds the documented total: printed figures that together exceed it are taken in time order until it is spent, the rest get 0 and the result carries the flag 'printed_exceeds_total';
//   4. no documented total (null / not a whole number): nothing is allocated (null); the caller keeps its existing cap (no number is invented).
// Staged beside the cannonade patch; the engine hook (crowd/anim.mjs pieceRoundsCap per window instead of per battery) is applied at the freeze, not here.
export const SPREAD_TIER = 'inferred', PRINTED_TIER = 'documented';
export function spreadRounds({ total, windows }) {
  if (!Number.isInteger(total) || total < 0) return null;
  const W = (windows || []).map((w, i) => ({ ...w, i })); for (const w of W) if (!(w.to_min > w.from_min)) throw new Error('window ' + w.id + ' has no length');
  const out = new Map(), flags = []; let left = total;
  for (const w of W.filter(x => Number.isInteger(x.rounds_printed)).sort((a, b) => a.from_min - b.from_min || a.i - b.i)) {
    const r = Math.min(w.rounds_printed, left); if (r < w.rounds_printed) flags.push('printed_exceeds_total'); left -= r; out.set(w.id, { id: w.id, rounds: r, basis: 'printed', tier: PRINTED_TIER });
  }
  const rest = W.filter(x => !out.has(x.id)), len = rest.reduce((a, w) => a + (w.to_min - w.from_min), 0);
  if (rest.length) {
    const raw = rest.map(w => left * (w.to_min - w.from_min) / len), base = raw.map(Math.floor); let give = left - base.reduce((a, b) => a + b, 0);
    const order = rest.map((w, k) => k).sort((a, b) => (raw[b] - base[b]) - (raw[a] - base[a]) || rest[a].from_min - rest[b].from_min);
    for (let k = 0; give > 0; k++, give--) base[order[k]]++;
    rest.forEach((w, k) => out.set(w.id, { id: w.id, rounds: base[k], basis: 'proportional', tier: SPREAD_TIER }));
  }
  const allocations = W.map(w => out.get(w.id)); return { total, allocated: allocations.reduce((a, b) => a + b.rounds, 0), allocations, flags: [...new Set(flags)] };
}
// the rounds one piece may fire in a window: the window's share divided by the pieces that play in it (floor: never above the share)
export const perPiece = (alloc, pieces) => pieces > 0 ? Math.floor(alloc.rounds / pieces) : 0;

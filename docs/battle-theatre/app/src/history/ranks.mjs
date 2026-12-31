// WHO IS THE OFFICER AND WHO THE TRUMPETER OF A CAVALRY UNIT (DEC-RECON-Q20-1, register EG-CAV-09; marked RECONSTRUCTED, not documented).
// The record has no rank structure (PDF B.5: company officers "not sourced"), so every figure was rank private. Two figures of a cavalry unit are now something else, and nothing else changes:
//  * one OFFICER figure, the unit's commander as the kit card prints him (cavalry_units.json `commander_printed`, a weak-source OOB card, tier inferred): the first rank word of the printed text gives the rank
//    ('Col', 'Lt Col', 'Maj' -> 'field officer'; 'Capt' -> 'captain'; 'Lt' -> 'lieutenant'); a card with no printed rank word, or no card, gives NO officer figure (nothing is invented). The number of COMPANY officers has no held
//    source and none is drawn.
//  * one TRUMPETER figure (role 'trumpeter'): cavalry regiments had trumpeters (the kit's own cavalry default carries the bugle and the guidon), the number per regiment is not held: one is drawn, plausible-procedural.
// Where the figures stand is the layer's (not a record): in the front rank, in the files either side of the colour guard (the commander and the trumpeter rode with the colours), by deterministic order, never on a bearer.
import { bearerSlots, bearerCount } from './colours.mjs';

export const OFFICER_RANKS = Object.freeze({ field: 'field officer', captain: 'captain', lieutenant: 'lieutenant' });
// 'Lt Col Smith' and 'Col Davis, wounded' are field officers, 'Lts Carpenter' is not first here; only the first printed rank word counts
export function rankOfPrinted(text) {
  const t = String(text || '').trim();
  if (/^(Lt\.? ?Col|Col|Maj)\b/i.test(t)) return OFFICER_RANKS.field;
  if (/^Capt\b/i.test(t)) return OFFICER_RANKS.captain;
  if (/^(1st |2d |2nd )?Lts?\b/i.test(t)) return OFFICER_RANKS.lieutenant;
  return null;
}
// the front-rank files next to the colour guard, centre outwards, left first: [officer slot, trumpeter slot]
export function staffSlots(side, arm, n) {
  if (n < 4) return [];
  const cols = Math.ceil(n / Math.min(2, n)), bearers = new Set(bearerSlots(n, bearerCount(side, arm))), out = [];
  const mid = Math.floor(cols / 2);
  for (let d = 0; d < cols && out.length < 2; d++) for (const k of (d === 0 ? [mid] : [mid - d, mid + d])) if (k >= 0 && k < cols && !bearers.has(k) && out.length < 2) out.push(k);
  return out;
}
// rank and role of figure k: { rank, role } or null (a rifleman private: the caller keeps the default); printedRank is the rank the card prints for the commander (or null)
export function staffOfFigure(side, arm, n, k, printedRank) {
  if (arm !== 'cavalry') return null;
  const s = staffSlots(side, arm, n);
  if (s[0] === k && printedRank) return { rank: printedRank, role: 'commander' };
  if (s[1] === k) return { rank: 'private', role: 'trumpeter' };
  return null;
}

// WHO CARRIES THE COLOURS (round 11, DEC-CIN11-1). A regiment carried two colours (the national and the regimental, Union) or one (the Confederate battle flag); a cavalry regiment a guidon. The kit's draw of
// the flag_or_instrument field (weights with no historical basis) put one on 28 percent of the privates; since round 11 only the colour guard carries one (manifest.mjs, role 'colour_bearer:<n>'), and this module says which
// figures of a unit those are: the men of the centre files of the front rank (the colour guard stood in the centre of the regiment's line), figure index k = file of rank 0 in sim/formation.mjs's layout of the unit's line
// (cols = ceil(n / 2) for the two-rank line the history layer draws; the index does not change when the unit marches in column or changes its formation: a man is the same man).
// The NUMBERS are the owner's figures of round 11 (two for the Union, one for the Confederate, a guidon a cavalry regiment): tier plausible-procedural (no record read for this project gives a regiment's colour guard; a loss
// of colours printed for a regiment would be a record of a different number and is not carried: register note CIN11-FLAGS). They are constants here, never a draw, so the count is exact.
export const COLOUR_COUNT = Object.freeze({ union: { infantry: 2, cavalry: 1 }, confederate: { infantry: 1, cavalry: 0 } });
export const bearerCount = (side, arm) => (COLOUR_COUNT[side] && COLOUR_COUNT[side][arm === 'cavalry' ? 'cavalry' : arm === 'infantry' ? 'infantry' : 'none']) || 0;
// the figure indices of the colour bearers of a unit of n drawn figures, in the order of the colours: [k of colour 0, k of colour 1, ...]
export function bearerSlots(n, count, ranks = 2) {
  if (count <= 0 || n <= 0) return [];
  const rows = Math.min(ranks, n), cols = Math.ceil(n / rows), c = Math.min(count, cols), first = Math.max(0, Math.floor((cols - c) / 2)), out = [];      // c adjacent files centred on the middle of the line, front rank
  for (let i = 0; i < c; i++) out.push(Math.min(cols - 1, first + i)); return out;
}
// the role string of figure k of a unit ('colour_bearer:<n>' or 'rifleman')
export function roleOfFigure(side, arm, n, k) { const s = bearerSlots(n, bearerCount(side, arm)), i = s.indexOf(k); return i < 0 ? 'rifleman' : 'colour_bearer:' + i; }

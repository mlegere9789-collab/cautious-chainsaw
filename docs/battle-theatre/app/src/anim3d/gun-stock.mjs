// The STOCK of a piece by kind of round (review of 18d9e829: "canister can exceed any plausible chest: no per-round-type stock, only a per-piece total of 448"). Pure data and functions, no clock, no randomness.
//
// Only two things make a per-kind figure here, and nothing else does (Law cl. 4: no invented number):
//   1. a PRINTED EXPENDITURE BY KIND of the battery (the kit evidence lines `ammunition` with by_type, app/data/ordnance-expenditure.json: "canister 52" of 1,290 rounds): the battery fired no more of that kind than the
//      report prints, so a piece's share of it (floor of the figure over the guns) is the most it fires of that kind (documented figure, the split between the pieces is even: plausible-procedural);
//   2. a PRINTED CHEST (Instruction for Field Artillery 1860, Part I "Ammunition carried in each Chest", drill/ordnance_tables.json ORD-CHEST-*): the kinds of round and their numbers to a chest of the piece the product
//      names. The piece's total (the cap: the documented expenditure, else the derived 448) is split in the chest's proportions. The split is ARITHMETIC on a documented chest and a derived total: tier inferred.
// Where neither exists (no chest is printed in the held texts for the 10-pounder Parrott, the 3-inch rifle, the 12-pounder howitzer (the Ordnance Manual's columns are unreadable) or for a battery whose type is open), the
// per-kind stock is a registered GAP (EG-GUN-02): the total cap alone bounds the piece and the plan says so (`stockBasis`). Nothing is substituted.
export const CHESTS = {
  'ORD-CHEST-LT12': { piece: 'light 12-pounder gun (Napoleon)', pieces: ['napoleon_12pdr_m1857'], rounds: { shot: 12, case: 12, shell: 4, canister: 4 }, total: 32, ref: 'Instruction for Field Artillery, Part I, p. 19-20', tier: 'documented' },
  'ORD-CHEST-6': { piece: '6-pounder gun', pieces: ['6pdr_field_gun'], rounds: { shot: 25, case: 20, shell: 0, canister: 5 }, total: 50, ref: 'Instruction for Field Artillery, Part I, p. 19', tier: 'documented' },
};
const CHEST_OF = Object.fromEntries(Object.entries(CHESTS).flatMap(([id, c]) => c.pieces.map(p => [p, id])));
// the kinds a printed expenditure names that are one kind of round of the product (a shell by its maker's name, "shrapnel", is not mapped: the kind of a named fuze is not read)
export const EXPENDED_KIND = { solid_shot: 'shot', spherical_case: 'case', shell: 'shell', canister: 'canister' };
export const KINDS = ['shot', 'case', 'shell', 'canister'];
// the kind of stock a round draws on and how many of the stock it takes (a double charge of canister is two canisters)
export function stockOf(round) {
  if (round === 'double_canister') return { cls: 'canister', n: 2 };
  if (round === 'canister' || round === 'shot' || round === 'case' || round === 'shell') return { cls: round, n: 1 };
  return null;
}
// the per-piece caps by kind. o: { pieceId, total (the piece's total cap), guns (the battery's guns), byType (the printed expenditure by kind of the battery, or null) }.
// -> { caps: { shot, case, shell, canister } | null, tier, basis, gap, chest }. A kind with no cap is absent (undefined): it is bounded by the total only.
export function typeCaps({ pieceId, total, guns, byType }) {
  const chestId = pieceId ? CHEST_OF[pieceId] : null, chest = chestId ? CHESTS[chestId] : null, caps = {}, from = [];
  if (chest && total > 0) { for (const k of KINDS) caps[k] = Math.floor(total * chest.rounds[k] / chest.total); from.push(`${chestId} (${chest.piece}: ${KINDS.map(k => chest.rounds[k] + ' ' + k).join(', ')} to a chest of ${chest.total}): the total ${total} split in the chest's proportions`); }
  let documented = 0;
  if (byType && guns > 0) for (const [name, n] of Object.entries(byType)) { const k = EXPENDED_KIND[name]; if (k && Number.isInteger(n) && n >= 0) { caps[k] = Math.floor(n / guns); documented++; } }
  if (documented) from.push(`the battery's printed expenditure by kind (${Object.entries(byType).filter(([n]) => EXPENDED_KIND[n]).map(([n, v]) => v + ' ' + n).join(', ')} expended) shared over ${guns} guns: nothing is fired of that kind beyond it`);
  if (!Object.keys(caps).length) return { caps: null, gap: true, tier: 'open gap', chest: null, basis: `stock by kind: gap (EG-GUN-02): no chest is printed in the held texts for ${pieceId || 'a piece whose type the record leaves open'} and the battery's expenditure by kind is not printed; the total cap alone bounds the piece` };
  return { caps, gap: false, tier: chest ? 'inferred' : 'documented', chest: chestId, basis: from.join('; ') + (chest && documented < KINDS.length && documented ? '; a kind not printed in the expenditure keeps its chest share' : '') };
}

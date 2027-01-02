// Per-figure kit manifests for the drawn units (contract 1.3, PDF B.6.12). Every drawn figure has a manifest made by manifest.mjs (the bit-identical port of check_kit.manifest_for) from
//  * the kit record of its unit when data/kit-crosswalk.json names one (its own record, or its brigade's), else
//  * the DEFAULT of its army and arm (a synthetic unit that inherits default.<army>.<arm>; the tier of every field is the default's, plausible-procedural where the default says so);
// rank private for every figure (the record has no rank structure: PDF B.5 “10,000+ company officers, not sourced”) and role rifleman, except the colour guard (src/history/colours.mjs: two figures of a Union regiment, one of a Confederate, a guidon of a Union cavalry regiment: role colour_bearer:<n>), seed = the project seed 1863, soldier id = `<history unit id>:<index>`.
// A manifest exists only from the unit's arrival (gate Q04): figureManifest returns null before it. A disputed unit (the 140th NY dress) yields both variants, flagged, none chosen.
// What the renderer can show of a manifest (render/prototype is imported unchanged): see RENDERER_SUPPORT. Everything else is listed on the card as not drawn.
import { Kit, manifestFor, defaultUnitId, soldierSeed, wearLevel } from './manifest.mjs';
import { hash4 } from '../../../sim/rng.mjs';
import { roleOfFigure } from './colours.mjs';
import { staffOfFigure, rankOfPrinted } from './ranks.mjs';
import { OFFICERS } from './manifest.mjs';
import { parts, isoToMin, BATTLE, EPILOGUE } from '../clock.mjs';

export const FIGURE_SEED = 1863;
export const RENDERER_SUPPORT = {
  drawn: [{ category: 'whole_manifest', how: 'every drawn figure is dressed from its own manifest by the figure pass (src/crowd, figures3d models): headgear, coat cut and colour, shirt, trousers, shoes, accoutrements, long arm and bayonet, sidearm or sword, sash, pack state, corps badge, colours or instrument; the wear level fades the cloth, the dye lot tints it. LOD0 within 10 m, LOD1 to 13 m, LOD2 to 75 m, baked far views beyond (every figure, no cap).', tier: 'plausible-procedural' }],
  not_drawn: ['textures of the material maps (cloth weave, skin pores, folds: the procedural maps are not sampled yet)', 'body shape keys (the 12 builds are not applied to the coats)', 'regimental colour patterns (a flag is drawn in the mean colour of its pattern; the Union regimental colour and the guidon are gap flags)', 'horse coat colour (the kit data holds none: PDF gap)', 'the dress of a unit whose dress is disputed in the sources (the 140th New York): drawn in the army\u2019s generic infantry dress, flagged, none of the readings chosen'],
  note: 'Drawn by src/crowd (figures3d models, anim3d poses); the prototype soldier is used only by ?history=stub and ?crowd=off.',
};
const TIER_RANK = { documented: 3, inferred: 2, 'plausible-procedural': 1, gap: 0 };
const iso = tMin => { const p = parts(tMin); return `1863-${String(p.month).padStart(2, '0')}-${String(p.dom).padStart(2, '0')}`; };

export function createFigures({ raw, units, enterOf }) {
  if (!raw.kit || !raw.kitWeapons || !raw.kitCrosswalk) return null;
  const kit = new Kit({ specs: raw.kit, weapons: raw.kitWeapons, artillery: raw.kitArtillery, cavalry: raw.kitCavalry });
  const by = new Map(units.map(u => [u.id, u])), cw = raw.kitCrosswalk.units, memo = new Map();
  // which kit unit a history unit's figures take their manifest from
  function kitUnitOf(id) {
    const u = by.get(id), rec = cw[id], side = u.side, arm = u.arm === 'cavalry' ? 'cavalry' : u.arm === 'artillery' ? 'artillery' : 'infantry';
    if (rec && rec.kit && kit.units[rec.kit]) return { kit_unit: rec.kit, how: rec.how, note: rec.note, default: false };
    return { kit_unit: defaultUnitId(side, arm), how: 'default', note: rec ? rec.note : 'not in the crosswalk', default: true };
  }
  const cards = (raw.kitCavalry && raw.kitCavalry.cards) || {};
  // DEC-RECON-Q20-1 (register EG-CAV-09): the two figures that are not riflemen carry marked reconstruction items; manifest.mjs (the bit-identical port) is not touched.
  //  * a trumpeter carries a bugle (plausible-procedural; captured for a Confederate unit: the Union default's instrument);
  //  * an officer's `weapon` field is the explicit item 'weapon_none_officer_no_long_arm' (inferred, owner 'rule:no long arm', the same rule manifest.mjs applies by leaving the field out, as the bayonet field has 'bayonet_none_not_applicable'):
  //    no carbine is invented for an officer and no record is changed, and the figure still has an item in every field.
  function staffMarks(m, u) {
    if (u.arm !== 'cavalry') return m;
    if (m.role === 'trumpeter') { m.fields.flag_or_instrument = { items: ['bugle'], tier: 'plausible-procedural', source_keys: [], weak_source: null, owner: 'rule:trumpeter figure (DEC-RECON-Q20-1)', assignment_id: null, captured: u.side === 'confederate' ? ['bugle'] : [], pile_ids: [] }; m.tier_map.flag_or_instrument = 'plausible-procedural'; m.flags.push('RECONSTRUCTED_not_documented:trumpeter_figure(EG-CAV-09)'); }
    if (OFFICERS.includes(m.rank)) { m.fields.weapon = { items: ['weapon_none_officer_no_long_arm'], tier: 'inferred', source_keys: [], weak_source: null, owner: 'rule:no long arm', assignment_id: null, captured: [], pile_ids: [] }; m.tier_map.weapon = 'inferred'; m.flags.push('RECONSTRUCTED_not_documented:officer_figure_is_the_printed_commander(EG-CAV-09)'); }
    m.flags = [...new Set(m.flags)].sort(); return m;
  }
  // DRESS BY SCENE DAY (DEC-DRESS-DAY-1). The dates after a unit's first scene day on which the kit changes which of its items are valid: every entry the unit's manifest can draw from (its own record and the chain it inherits,
  // its disputed variants, soldier variants, the army's officer default, the army's default colours) names its window with valid_from / valid_to / only_on; the validity of an entry flips on valid_from, on the day after valid_to,
  // and on only_on and the day after it. Between two such dates the set of valid items is constant, so the dress of the unit is the same on every day in between. Only dates inside the scene ranges (the campaign and
  // the epilogue) are returned, sorted. Nothing is widened and nothing is invented: a date comes only from a date the kit record itself states.
  const nextDay = d => { const t = new Date(d + 'T00:00:00Z'); t.setUTCDate(t.getUTCDate() + 1); return t.toISOString().slice(0, 10); };
  const inScene = d => { const m = isoToMin(d); return m !== null && ((m >= BATTLE.from && m < BATTLE.to) || (m >= EPILOGUE.from && m < EPILOGUE.to)); };
  const dressMemo = new Map();
  function dressDates(unitId) {
    const u = by.get(unitId); if (!u || !u.drawn) return [];
    const ku = kitUnitOf(unitId), ent = kit.units[ku.kit_unit]; if (!ent || ent.variants || ent.presence.status !== 'present_at_gettysburg') return [];
    if (dressMemo.has(ku.kit_unit)) return dressMemo.get(ku.kit_unit);
    const fieldSets = [...kit.chain(ku.kit_unit).map(n => n.fields), ...Object.values(ent.soldier_variants || []).map(v => v.fields), kit.officerDefault(ent.army).fields, (kit.defaults[`default.${ent.army}.${ent.branch === 'cavalry' ? 'cavalry' : 'infantry'}`] || {}).fields];
    const out = new Set(), flips = e => { if (e.valid_from) out.add(e.valid_from); if (e.valid_to) out.add(nextDay(e.valid_to)); if (e.only_on) { out.add(e.only_on); out.add(nextDay(e.only_on)); } };
    for (const fs of fieldSets) for (const sp of Object.values(fs || {})) for (const e of (sp && sp.allowed) || []) flips(e);
    const list = [...out].filter(inScene).sort(); dressMemo.set(ku.kit_unit, list); return list;
  }
  const idOf = (unitId, k) => `${unitId}:${String(k).padStart(4, '0')}`;
  const dateFor = (unitId, tMin, scenario) => iso(tMin != null ? tMin : enterOf(unitId, scenario));
  // one figure's manifest at a time (null: the unit has not arrived, is not drawn, or the kit refuses it). A disputed unit returns { disputed, variants: { name: manifest } }.
  // the rank the kit card prints for the unit's commander (a cavalry unit with a card of its own only; null when no rank word is printed: no officer figure is drawn then)
  const printedRank = id => { const ku = kitUnitOf(id), card = ku.default ? null : cards[ku.kit_unit]; if (!card) return null; const r = rankOfPrinted(card.commander_printed); if (r) return r; const rr = card.commander_rank_reconstructed; return rr && ['lieutenant', 'captain', 'field officer'].includes(rr.rank) ? rr.rank : null; };       // a marked reconstruction card (EG-RECON-Q20-n) carries the rank of a company's commander, no name
  function manifest(unitId, k, tMin, scenario, rank = null, role = null) {
    const u = by.get(unitId); if (!u || !u.drawn) return null;
    const staff = rank === null && role === null ? staffOfFigure(u.side, u.arm, u.strength.drawn, k, printedRank(unitId)) : null;       // DEC-RECON-Q20-1: a cavalry unit's commander and trumpeter (src/history/ranks.mjs)
    if (rank === null) rank = staff ? staff.rank : 'private';
    if (role === null) role = staff ? staff.role : roleOfFigure(u.side, u.arm, u.strength.drawn, k);       // round 11: the colour guard carries the colours; every other man is a rifleman (src/history/colours.mjs)
    const e = enterOf(unitId, scenario); if (e == null || (tMin != null && tMin < e)) return null;       // no manifest before the unit enters the field (Q04); the unit enters at its default arrival in the scenario
    const ku = kitUnitOf(unitId), ent = kit.units[ku.kit_unit], date = dateFor(unitId, tMin ?? e, scenario), key = `${unitId}|${k}|${date}|${rank}|${role}`;
    if (memo.has(key)) return memo.get(key);
    let m;
    if (ent.presence.status !== 'present_at_gettysburg') m = null;
    else if (ent.variants) { const variants = {}; for (const v of Object.keys(ent.variants)) variants[v] = manifestFor(kit, { soldierId: idOf(unitId, k), unitId: ku.kit_unit, seed: FIGURE_SEED, date, rank, role, variant: v }); m = { disputed: true, dispute_ids: ent.dispute_ids || [], variants, flags: ['disputed:' + (ent.dispute_ids || []).join(','), 'no variant chosen'] }; }
    else m = staffMarks(manifestFor(kit, { soldierId: idOf(unitId, k), unitId: ku.kit_unit, seed: FIGURE_SEED, date, rank, role }), u);
    if (memo.size > 4000) memo.clear(); memo.set(key, m); return m;
  }
  // the renderer's variation scalar of a figure: the coat-brightness class from the manifest's wear level. v = (b + kk) / 13.7 gives fract(13.7 v) = b exactly (the shader's coat term), and kk (a draw of the
  // soldier's seed that is not in the manifest) varies the other materials. null for a disputed unit or a unit with no manifest.
  function vari(unitId, k) {
    const u = by.get(unitId); if (!u || !u.drawn || k < 0 || k >= u.strength.drawn || enterOf(unitId) == null) return null;
    const ku = kitUnitOf(unitId), ent = kit.units[ku.kit_unit]; if (ent.variants || ent.presence.status !== 'present_at_gettysburg') return null;       // a disputed or absent unit: no manifest to read
    const sd = soldierSeed(FIGURE_SEED, idOf(unitId, k)), b = Math.min(0.9999, 1 - wearLevel(sd)), nk = b < 0.7 ? 14 : 13, kk = Math.floor((hash4(sd, 97, 0, 0) / 4294967296) * nk);
    return (b + kk) / 13.7;
  }
  // an aggregate of all the unit's figures at a time: per field the items drawn and how many figures have them, the tier mix, the flags
  function summary(unitId, tMin, scenario) {
    const u = by.get(unitId); if (!u || !u.drawn) return null;
    const e = enterOf(unitId, scenario), ku = kitUnitOf(unitId), ent = kit.units[ku.kit_unit], n = u.strength.drawn;
    const base = { unit: unitId, n, kit_unit: ku.kit_unit, kit_name: ent.name, how: ku.how, how_note: ku.note, default: ku.default, date: dateFor(unitId, tMin, scenario), enters: e };
    if (e == null || tMin < e) return { ...base, present: false, note: e == null ? 'the unit has no arrival in this scenario' : 'no manifest exists before the unit enters the field (gate Q04): its first date is ' + iso(e) };
    if (ent.variants) return { ...base, present: true, disputed: true, dispute_ids: ent.dispute_ids || [], variants: Object.keys(ent.variants), note: 'the dress of this unit is disputed in the sources; both variants are carried and none is chosen' };
    const by_field = {}, tiers = {}, flags = {}; let weakest = 'documented';
    for (let k = 0; k < n; k++) {
      const m = manifest(unitId, k, tMin, scenario);
      for (const [f, v] of Object.entries(m.fields)) { const key = v.items.join(' + '), slot = (by_field[f] = by_field[f] || new Map()), r = slot.get(key) || { items: v.items, tier: v.tier, count: 0, weak: v.weak_source }; r.count++; slot.set(key, r); tiers[v.tier] = (tiers[v.tier] || 0) + 1; if ((TIER_RANK[v.tier] ?? 0) < (TIER_RANK[weakest] ?? 0)) weakest = v.tier; }
      for (const f of m.flags) flags[f] = (flags[f] || 0) + 1;
    }
    return { ...base, present: true, disputed: false, by_field: Object.fromEntries(Object.entries(by_field).map(([f, mp]) => [f, [...mp.values()].sort((a, b) => b.count - a.count)])), tiers, flags, weakest_tier: weakest };
  }
  return { kit, kitUnitOf, manifest, staffOf: (unitId, k) => { const u = by.get(unitId); return u ? staffOfFigure(u.side, u.arm, u.strength.drawn, k, printedRank(unitId)) : null; }, roleOf: (unitId, k) => { const u = by.get(unitId); return u ? roleOfFigure(u.side, u.arm, u.strength.drawn, k) : 'rifleman'; }, vari, summary, idOf, dateFor, dressDates, crosswalk: cw, soldierSeed };
}

// The weapons a unit's figure manifests name (card section "Figure manifests"): each one is tied to its row of the kit data (kit/weapons.json for arms, kit/kit_specs.json for the other items),
// and a row that is a gap in that data is marked as one, with the register entry that names it where there is one and an open mark where there is none (Law cl.7, gate Q23.8).
// Pure functions of the kit data the layer holds (L.figures.kit: { weapons, items }) -> HTML strings; no DOM, no fetch. Tested in tests/kit-links.test.mjs.
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const WEAPON_FIELDS = ['weapon', 'bayonet', 'sidearm_sword'];
// EG-0979 names these arms in its description (a row of kit/weapons.json that is a gap, a placeholder or has no specification). The test reads the entry's text and holds this list equal to it.
export const REGISTER_NAMES = {
  'EG-0979': ['3inch_navy_rifle', 'ames_rifled_bronze_napoleon', 'blakely_12pdr', 'colt_36_unconfirmed', 'colt_navy_1851', 'colt_pocket_revolver', 'enfield_musketoon', 'field_finds_any_arm', 'gallager_carbine', 'imported_arms_not_covered', 'kerr_rifle', 'lorenz_m1854', 'merrill_carbine', 'other_revolvers_gap', 'p1856_58_enfield_short', 'revolver_unspecified', 'revolving_and_other_breechloaders_gap', 'richmond_rifle', 'scoped_target_rifle', 'sharps_hankins_carbine', 'sharps_unspecified_pattern', 'smith_carbine', 'smoothbore_69_musket_unspecified', 'springfield_model_unspecified'],
};
// the register entry of a gap row: the row's own `register` key in the data (kit/weapons.json; gate Q23.8 reads that key), else the entry that names it in its description (REGISTER_NAMES). One id, the first.
export const registerOf = (id, row) => registersOf(id, row)[0] || null;
export const registersOf = (id, row) => { const own = row && Array.isArray(row.register) ? row.register.filter(x => typeof x === 'string' && x) : []; return own.length ? own : Object.keys(REGISTER_NAMES).filter(k => REGISTER_NAMES[k].includes(id)); };

// the kit row of an item id and where it lives; null when the kit data holds none (the card then says so)
export function kitRow(kit, id) {
  if (kit && kit.weapons && Object.prototype.hasOwnProperty.call(kit.weapons, id)) return { file: 'kit/weapons.json', path: `weapons.${id}`, row: kit.weapons[id], fileKey: 'weapons' };
  if (kit && kit.items && Object.prototype.hasOwnProperty.call(kit.items, id)) return { file: 'kit/kit_specs.json', path: `items.${id}`, row: kit.items[id], fileKey: 'items' };
  return null;
}
// a weapons row is a gap when it carries a gap id, is a placeholder, or its tier is gap
export const isGapRow = r => !!r && ((r.gap_ids || []).length > 0 || r.placeholder === true || r.tier === 'gap' || r.tier === 'open gap');
const TIER_OF = t => (t === 'gap' ? 'open gap' : t);

// one line under an item of the manifest table: "Kit entry weapons.json › weapons.lorenz_m1854 · Gap G17 · EG-0979" (deps: { glyph(tier, size), regLink(id, text), fileHref(file) })
export function kitLine(kit, id, deps = {}) {
  const glyph = deps.glyph || (() => ''), reg = deps.regLink || ((i, t) => esc(t || i)), href = deps.fileHref || (f => f), k = kitRow(kit, id);
  if (!k) return `<span class="mini" data-kit-entry="none" data-gap="true">${esc(id)}: no row of the kit data holds this item (marked gap)</span>`;
  const gap = isGapRow(k.row), tier = TIER_OF(k.row.tier || (gap ? 'open gap' : null)), rs = gap ? registersOf(id, k.row) : [];
  const link = `<a href="${esc(href(k.file))}" target="_blank" rel="noopener" data-kit-entry="${esc(id)}">${esc(k.file.replace('kit/', ''))} › ${esc(k.path)}</a>`;
  const tierBit = tier ? ` · ${glyph(tier, 11)}${esc(tier)}` : '';
  const gapBit = gap ? ` · <b data-kit-gap="${esc(id)}">Gap ${esc((k.row.gap_ids || []).join(', ') || (k.row.placeholder ? 'placeholder row' : 'row without specification'))}</b> · ${rs.length ? rs.map(r => reg(r, 'Register ' + r)).join(' ') : '<span data-kit-gap-unregistered>no register entry names this gap yet</span>'}` : '';
  // a row that was a gap and is now drawn as a marked class stand-in (DEC-RECON-Q14-1: `reconstruction` {id, rule, tier, class, stand_in}) says so, with its register entry; it is not presented as a documented arm
  const rc = k.row.reconstruction && typeof k.row.reconstruction === 'object' ? k.row.reconstruction : null;
  const reconBit = rc ? ` · <b data-kit-recon="${esc(id)}">Reconstruction${rc.tier ? ' (' + esc(rc.tier) + ')' : ''}${rc.stand_in ? ': drawn as ' + esc(rc.stand_in) : ''}${rc.class ? ', class ' + esc(rc.class) : ''}</b>${rc.id ? ' · ' + reg(rc.id, 'Register ' + rc.id) : ''}` : '';
  return `<span class="mini" data-kit-line="${esc(id)}">Kit entry ${link}${tierBit}${gapBit}${reconBit}</span>`;
}

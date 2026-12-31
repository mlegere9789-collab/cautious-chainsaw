"""DEC-RECON-Q14-1, gate Q14.1: a weapon or piece that the product fires and whose table row is a gap or a placeholder gets a marked, rule-built reconstruction row.

    python3 -I tools/bt/recon_q14_weapons.py [--apply] [--check] [--root DIR]

Rule RQ-WPN (deterministic, no clock, no random number; run AFTER build_kit_data.py and recon_kit_validity.py, like the latter):
  A row whose `gap_ids` is not empty, whose tier is `gap` or whose `placeholder` is true (the three things the gate reads) is given
    reconstruction = {id EG-RECON-Q14-1, rule RQ-WPN, class, stand_in (the nearest row of the same class that the table models), statement}
  - the class and its stand-in come from the table below (the product draws the arm with the parameters of that class; nothing is read as the arm's own);
  - what the row already prints (specs, spec_gaps, sources) is kept untouched;
  - a row with no source key takes the source keys of its stand-in, marked `source_keys_inherited_from` (they support the class parameters, not the arm);
  - `gap_ids` moves to `gap_ids_origin` (the gap stays on the row and in the register: EG-0979 and the G-ids), `placeholder` true moves to `placeholder_origin`;
  - tier `gap` becomes `plausible-procedural`; `inferred` and `plausible-procedural` stay;
  - `reconstruction.statement` begins "RECONSTRUCTED, not documented".
  No row becomes documented. No spec, date, source or quote is added. A row whose id is not in the table is left untouched and listed.
HONEST LIMIT: the stand-in says how the product draws the arm, not what the arm was. The specs of the arm itself (barrel, weight, rate, range) stay owed (the research per arm; register EG-RECON-Q14-1)."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RID = 'EG-RECON-Q14-1'

# id -> (class, stand-in row, why that class). The class is the one the row's own printed text or label names; no row is assigned a class by guess.
CLASS = {
    'kerr_rifle': ('muzzle-loading rifle-musket (a long arm, .442 in)', 'p1853_enfield', 'the row names a rifle of the Enfield-type bore family (.442) and prints no other spec'),
    'lorenz_m1854': ('muzzle-loading rifle-musket', 'p1853_enfield', 'the row prints a rifle-musket bore and length; the product draws it with the Enfield row\'s handling'),
    'richmond_rifle': ('muzzle-loading rifle (M1855 form)', 'm1861_springfield', 'the row says "M1855 form without the Maynard primer or patch box"'),
    'p1856_58_enfield_short': ('muzzle-loading short rifle (Enfield family)', 'p1853_enfield', 'the label names the Enfield pattern of 1856-58'),
    'enfield_musketoon': ('muzzle-loading carbine (Enfield family)', 'p1853_enfield', 'the label names an Enfield musketoon; the row prints no spec'),
    'gallager_carbine': ('breech-loading carbine', 'sharps_carbine', 'the row prints a breech-loading carbine cartridge (brass)'),
    'smith_carbine': ('breech-loading carbine', 'sharps_carbine', 'the row prints a breech-loading carbine cartridge (rubber)'),
    'merrill_carbine': ('breech-loading carbine', 'sharps_carbine', 'the row prints a breech-loading carbine cartridge (paper)'),
    'sharps_hankins_carbine': ('breech-loading carbine', 'sharps_carbine', 'the label names a Sharps-Hankins carbine (rimfire cartridge)'),
    'colt_navy_1851': ('percussion revolver', 'colt_army_1860', 'the label names a Colt percussion revolver'),
    'colt_36_unconfirmed': ('percussion revolver', 'colt_army_1860', 'a placeholder for the "Colt .36" of the cavalry rows, "probably the Navy 1851 but unconfirmed": drawn as the percussion revolver class, no pattern claimed'),
    'colt_pocket_revolver': ('percussion revolver', 'colt_army_1860', 'a placeholder named a Colt pocket revolver'),
    'revolver_unspecified': ('percussion revolver', 'colt_army_1860', 'a placeholder for a revolver a source names without a pattern'),
    'other_revolvers_gap': ('percussion revolver', 'colt_army_1860', 'a gap row for revolvers other than those held; drawn as the class, no pattern claimed'),
    'revolving_and_other_breechloaders_gap': ('breech-loading carbine', 'sharps_carbine', 'a gap row for other breech-loaders; drawn as the class, no pattern claimed'),
    'sharps_unspecified_pattern': ('breech-loading long arm (Sharps)', 'sharps_rifle_m1859', 'the plan says "Sharps" without rifle or carbine; the rifle is drawn, the carbine is the alternative (G1)'),
    'springfield_model_unspecified': ('muzzle-loading rifle-musket (Springfield)', 'm1861_springfield', 'a source says "Springfield" without a pattern year; the 1861 pattern is the stand-in, no pattern year claimed (G1)'),
    'smoothbore_69_musket_unspecified': ('smoothbore musket (.69)', 'm1842_smoothbore', 'a source says a .69 smoothbore musket without a pattern (G1, G2)'),
    'scoped_target_rifle': ('muzzle-loading rifle-musket', 'p1853_enfield', 'a placeholder for a scoped target rifle; drawn as the rifle class, no maker claimed (G13)'),
    'field_finds_any_arm': ('any arm picked up on the field', 'm1861_springfield', 'a placeholder for an arm taken from the field; drawn as the common rifle-musket class, no pattern claimed'),
    'imported_arms_not_covered': ('muzzle-loading rifle-musket (imports)', 'p1853_enfield', 'the row names the imports (Brunswick, Prussian, Belgian, French, Dresden, Tower) "not covered"; drawn as the class, never assigned to a unit (not_assignable stays true)'),
    'blakely_12pdr': ('rifled muzzle-loading 12-pounder', 'napoleon_12pdr_m1857', 'the label names a 12-pounder; the product draws the 12-pounder class (bore and charge of the stand-in row), no Blakely figure claimed'),
    'ames_rifled_bronze_napoleon': ('rifled 12-pounder Napoleon', 'napoleon_12pdr_m1857', 'the label names a rifled bronze Napoleon; drawn with the Napoleon row, rifling effects not modelled'),
    '3inch_navy_rifle': ('rifled muzzle-loading 3-inch gun', '3inch_ordnance_rifle', 'the label names a 3-inch rifle; the bore is the stand-in row\'s (3.0 in), nothing else is claimed'),
}


def statement(k, cls, stand, why):
    return ('RECONSTRUCTED, not documented: the product draws this arm as the class "%s" with the parameters of the table row "%s"; %s. '
            'The arm\'s own specifications stay a marked gap (register %s); nothing here is read as the arm\'s own figure.' % (cls, stand, why, RID))


def one(k, row, pool_ids, pool_rows):
    cls, stand, why = CLASS[k]
    assert stand in pool_ids, (k, stand)
    changed = False
    if row.get('reconstruction', {}).get('rule') == 'RQ-WPN':
        return False
    open_gap = bool(row.get('gap_ids')) or row.get('tier') == 'gap' or bool(row.get('placeholder'))
    if not open_gap:
        return False
    row['reconstruction'] = {'id': RID, 'rule': 'RQ-WPN', 'tier': 'plausible-procedural', 'class': cls, 'stand_in': stand, 'basis': why, 'statement': statement(k, cls, stand, why)}
    if row.get('gap_ids'):
        row['gap_ids_origin'] = list(row['gap_ids'])
        row['gap_ids'] = []
    if row.get('placeholder'):
        row['placeholder_origin'] = True
        row['placeholder'] = False
    if row.get('tier') == 'gap':
        row['tier_origin'] = 'gap'
        row['tier'] = 'plausible-procedural'
        row['tier_basis'] = 'reconstructed by rule RQ-WPN (class stand-in); %s' % (row.get('tier_basis') or '')
    if not (row.get('source_keys') or row.get('table_source_keys')):
        st = pool_rows[stand]
        inh = list(st.get('source_keys') or st.get('table_source_keys') or [])
        row['source_keys'] = inh
        row['source_keys_inherited_from'] = stand
        row['reconstruction']['sources_note'] = 'the source keys of the stand-in row support the class parameters only; none supports this arm'
    row['register'] = sorted(set((row.get('register') or []) + [RID]))
    return True


def run(root, apply_, kit_dir=None):
    path = os.path.join(kit_dir or os.path.join(root, 'docs', 'battle-theatre', 'kit'), 'weapons.json')
    raw = open(path, 'rb').read()
    d = json.loads(raw.decode('utf-8'))
    pools = [d['weapons'], d['artillery']['pieces']]
    ids = set(d['weapons']) | set(d['artillery']['pieces'])
    allrows = dict(d['weapons']); allrows.update(d['artillery']['pieces'])
    done, left = [], []
    for pool in pools:
        for k, row in sorted(pool.items()):
            gap = bool(row.get('gap_ids')) or row.get('tier') == 'gap' or bool(row.get('placeholder'))
            if k in CLASS:
                if one(k, row, ids, allrows):
                    done.append(k)
            elif gap:
                left.append(k)
    new = (json.dumps(d, indent=1, ensure_ascii=False) + '\n').encode('utf-8')
    if new != raw and apply_:
        open(path, 'wb').write(new)
    return new != raw, done, left


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    ch, done, left = run(os.path.abspath(a.root), a.apply and not a.check)
    print(('would change' if not a.apply or a.check else 'changed'), ch, '| reconstructed:', len(done), '| gap rows outside the rule:', left)
    return 1 if (a.check and ch) else 0


if __name__ == '__main__':
    sys.exit(main())

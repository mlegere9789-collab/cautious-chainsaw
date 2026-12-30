#!/usr/bin/env python3
"""Register entry EG-RECON-Q14-1 of DEC-RECON-Q14-1 (idempotent): the marked class-stand-in reconstruction of 24 weapon rows (tools/bt/recon_q14_weapons.py).

    python3 -I tools/bt/register_recon_q14.py     writes register/EG-RECON-Q14-1.md, its search log and its row of register_index.json

The counts of the search log are those of a scripted case-insensitive scan of the held OCR texts (tmp/library, *_djvu.txt) run on 2026-12-30; each is a count of mentions, a lead, not a specification."""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2026-12-30'
SCAN = [('Kerr rifle', 0), ('Lorenz', 264), ('Richmond rifle', 4), ('Gallager', 6), ('Smith carbine', 0), ('Merrill carbine', 2), ('Hankins', 55), ('Enfield musketoon', 0),
        ('Blakely', 184), ('navy rifle', 1), ('Colt navy', 0), ('Navy revolver', 1), ('short Enfield', 0), ('Enfield short', 0)]
ROWS = ('kerr_rifle, lorenz_m1854, richmond_rifle, p1856_58_enfield_short, enfield_musketoon, gallager_carbine, smith_carbine, merrill_carbine, sharps_hankins_carbine, colt_navy_1851, '
        'colt_36_unconfirmed, colt_pocket_revolver, revolver_unspecified, other_revolvers_gap, revolving_and_other_breechloaders_gap, sharps_unspecified_pattern, springfield_model_unspecified, '
        'smoothbore_69_musket_unspecified, scoped_target_rifle, field_finds_any_arm, imported_arms_not_covered, blakely_12pdr, ames_rifled_bronze_napoleon, 3inch_navy_rifle')
E1 = {
    'id': 'EG-RECON-Q14-1', 'title': 'Specifications of 24 weapons the product fires that no held source prints: drawn as a named class with the parameters of a modelled stand-in row',
    'rids': ['R04', 'R12'], 'cat': 'evidence missing (reconstructed)',
    'desc': 'Gate Q14.1 reads a weapon row that is a gap (tier gap, gap id G1/G2/G13/G17) or a placeholder as a failure: the product fires an arm the table cannot source. 24 rows were in that state: %s. Rule RQ-WPN (tools/bt/recon_q14_weapons.py) gives each a reconstruction block: the class the row\'s own label or printed text names, the nearest row of that class that the table models (the stand-in), and a statement beginning "RECONSTRUCTED, not documented". The original gap ids stay on the row (gap_ids_origin), a placeholder stays marked (placeholder_origin).' % ROWS,
    'why': 'No held text prints the specifications of these arms (barrel, weight, rate, range): the scan of the held texts finds mentions of use in unit histories only, which are leads and not specifications. Two further conflicts (CONF-JAMES-MATERIAL, CONF-SPENCER-RATE) are carried with one position each and the held texts hold no second position; they are NOT closed by this entry.',
    'searched': '%s Scripted scan of the held OCR texts (tmp/library) for the arm names: see register/search_logs/EG-RECON-Q14-1.json; nothing that prints a specification was found. Earlier passes: EG-0978, EG-0979.' % DATE,
    'subst': 'The product draws each arm as the class with the parameters of the stand-in row; every row carries reconstruction.id, rule RQ-WPN, class, stand_in, basis and statement; a row with no source key inherits the keys of its stand-in (marked source_keys_inherited_from; they support the class, not the arm).',
    'recon': 'Rule RQ-WPN: class from the row\'s own label or printed text, stand-in = the nearest modelled row of the class. Tier plausible-procedural (a row that was inferred stays inferred). No row becomes documented; no specification, date or quote is added.',
    'tier': 'plausible-procedural', 'competing': '-',
    'marking': 'Weapon row fields reconstruction.statement ("RECONSTRUCTED, not documented ..."), tier, gap_ids_origin, placeholder_origin; the kit card shows the tier of the row.',
    'impact': 'None on the field: the arms were drawn as before; the row now states how.',
    'owner_q': 'Whether a class stand-in may stand for an arm whose own specifications are not held (delegated decision DEC-RECON-Q14-1, reversible: remove the reconstruction blocks by re-running build_kit_data.py).',
    'rec': 'Keep the marked reconstruction until a non-lead source prints the specification of the arm.', 'status': 'open'}
TEMPLATE = open(os.path.join(REG, 'EG-RECON-STR-1.md'), encoding='utf-8').read().split('\n')[2:]


def md(e):
    f = [('ID', e['id']), ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']),
         ('Evidence searched', e['searched']), ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']),
         ('Competing values', e['competing']), ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
         ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']), ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n%s\n' % (e['id'], e['title'], '\n'.join('| %s | %s |' % kv for kv in f))


def main():
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    with open(os.path.join(REG, 'EG-RECON-Q14-1.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(md(E1))
    log = [{'source_id': 'held OCR texts (tmp/library, *_djvu.txt)', 'locator': 'case-insensitive scan for "%s"' % t, 'date_searched': DATE, 'result': ('%d mentions' % n) if n else 'not found',
            'note': 'a mention of use in a unit history or report is a lead, not a specification; none read as a source of the arm\'s specifications'} for t, n in SCAN]
    log.append({'source_id': 'held OCR texts', 'locator': 'a second position for CONF-JAMES-MATERIAL (James rifle material) and CONF-SPENCER-RATE (Spencer rate of fire)', 'date_searched': DATE,
                'result': 'not found', 'note': 'the held texts name the James rifles of the 2nd Connecticut battery only (Bachelder, Story of the Battle) and print no Spencer rate; both conflicts stay with one position'})
    with open(os.path.join(REG, 'search_logs', 'EG-RECON-Q14-1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(log, f, indent=1, ensure_ascii=False)
    p = os.path.join(G, 'register_index.json')
    idx = json.load(open(p, encoding='utf-8'))
    row = {k: E1[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}
    row['source_file'] = 'tools/bt/register_recon_q14.py'
    idx = [x for x in idx if x.get('id') != E1['id']] + [row]
    json.dump(idx, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    print('registered EG-RECON-Q14-1; index', len(idx))


if __name__ == '__main__':
    main()

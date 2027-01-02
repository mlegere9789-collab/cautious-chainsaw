#!/usr/bin/env python3 -I
"""Register entry of DEC-R22-EPILOGUE-KIT-1 (idempotent): the epilogue kit (kit/epilogue_kit.json), phase B of R22.

    python3 -I tools/bt/register_r22_epilogue_kit.py            writes the shard register/proposed/r22-2027b/r22-2027b-eg-01.md, turns it into an entry through tools/bt/register_from_proposed.py (the id
                                                            continues the EG-NNNN series), and appends a dated note to the entries the kit narrows
    python3 -I tools/bt/register_r22_epilogue_kit.py --check    exit 1 when a shard, an entry or a note is not what this tool writes now

Nothing is closed and no tier is promoted."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
SH = os.path.join(REG, 'proposed', 'r22-2027b')
DATE = '2027-01-02'
MARK = '[DEC-R22-EPILOGUE-KIT-1]'
sys.path.insert(0, os.path.dirname(__file__))
OWNER_Q = 'none to keep working; the owner may supply the sources named, or decide the defaults (Law cl. 6)'

NEW = [
    dict(id='r22-2027b-eg-01', title='Epilogue kit: the dress of the people of 19 November 1863 is a reconstruction; 18 November presence of the soldier, wounded and marshal units; windows of the items (evidence missing)', cat='evidence missing',
         desc='The epilogue kit (kit/epilogue_kit.json, eight units, 27 items, tools/bt/build_epilogue_kit.py) dresses the crowd, the widows, the boys, Lincoln\'s stand-in, the marshals, the soldiers and the wounded of the scene. (1) No held text says what any person of the crowd wore (F-12): the civilian garments are dated only by advertisements of Gettysburg shops in the Compiler of 16 November and the Sentinel of 17 November 1863 (a class on sale on that date: EPK-01 to EPK-12, OCR text layers, page not marked, page image not read), never by a statement that a person wore them. (2) Widows\' black, the veil, the boys\' trousers and the aids of the wounded (crutch, sling) have no source: plausible-procedural, their window is the two scene days. (3) The marshals\' dress is the PRESCRIBED dress of the circular of 10 November (EPK-13 to EPK-16): whether each marshal wore it is not stated. (4) The presence of the soldier, wounded and marshal units on 18 November is not stated in any held text (the civilians: EPK-17, EPK-18); the unit records list 18 November as a reconstruction so that the dress table is valid on both scene days of the gate Q03.2. (5) The arms of the soldiers are not assigned (the Sentinel speaks of bayonets, EPK-20, and names no pattern). (6) The existing catalogue items of the army are reused for the soldiers and the wounded; their wear in November 1863 is not documented. (7) The browser does not load kit/epilogue_kit.json: the scene draws by class and not by manifest yet.',
         why='No dated fashion plate, museum catalogue, photograph or diary entry of the crowd\'s dress is held; the text layers of the 1863 newspapers carry no page numbers and garble words; a page image is not held.',
         searched='evidence.json F-11 and F-12 of the R22 ledger; the four 1863 issues (Sentinel 17 and 24 November, Compiler 16 and 23 November) for garments, gloves, bonnets, shawls, mourning, crape, boys\' wear; Bartlett 1874, Everett 1864, the 1865 Indiana volume and NPS Handbook 9 for dress words (no hit other than the marshals\' circular).',
         subst='Period-correct classes built from what the shops advertised, marked inferred where an advertisement dates the class and plausible-procedural where nothing does; every manifest carries the tier of each field; the class of each group is named in the product.',
         recon='Every item carries valid_from, valid_to, validity_tier and validity_basis; an item without a source has the scene days as its window and says so; a quotation that is a line of an OCR text layer is marked noisy.',
         tier='plausible-procedural', competing='-', marking='Every unit record and field says RECONSTRUCTED, not documented where it is; the manifests carry the tier map; the card of a class in the panel shows its kit unit.',
         impact='The dress of every person of the epilogue crowd and platform.', rec='Acquire dated fashion plates or a museum catalogue of 1863 and the page images of the four issues; replace the items and the shares where a held source gives them; decide the arms of the escort.'),
]

UPDATES = {
    'EG-0994': 'Phase B: the dress classes are kit units (kit/epilogue_kit.json: EPI.CIV.MAN, EPI.CIV.WOMAN, EPI.CIV.WIDOW, EPI.CIV.BOY, EPI.CIV.GENERIC, EPI.SOLDIER, EPI.WOUNDED, EPI.MARSHAL) with items, windows and tiers; the garments are dated by shop advertisements of 16 and 17 November 1863 (inferred, OCR), never by a statement of what the crowd wore; the entry stays open (the register entry of the kit is the one named in its note).',
    'EG-0953': 'Phase B: the kit has units of November 1863 now (EPI.SOLDIER, EPI.WOUNDED, EPI.MARSHAL): the soldiers and the wounded reuse the army\'s catalogue items, marked plausible-procedural (their November wear is not documented, the arms are not assigned); the marshals\' dress is the prescription of the circular (inferred). Nothing is closed.',
    'EG-0996': 'Phase B: the kit unit EPI.CIV.GENERIC dresses the five platform figures (Lincoln\'s stand-in among them) in the generic civilian class; every field says Lincoln\'s clothing is not established. Nothing is closed.',
}


def shard(e):
    rows = [('ID', e['id']), ('Requirement IDs', 'R22, R14'), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
            ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']), ('Competing values', e['competing']),
            ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
            ('Owner decision requested', OWNER_Q), ('Agent recommendation', e['rec']), ('Status', 'open'), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)


def note(eid, text):
    return '\n### %s: R22 epilogue kit (decision: applied-narrowed) %s\n\nThe table above is unchanged and remains the entry text of record before this note. Evidence ids EPK-nn are those of kit/epilogue_kit.json (each quotation re-found in its held text by tools/bt/build_epilogue_kit.py --check). Nothing is closed by this note.\n\n- %s\n' % (DATE, MARK, text)


def main():
    check = '--check' in sys.argv; bad = []
    os.makedirs(SH, exist_ok=True)
    for e in NEW:
        p = os.path.join(SH, e['id'] + '.md'); s = shard(e)
        if check:
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: bad.append(p)
        else: open(p, 'w', encoding='utf-8').write(s)
    for eid, text in UPDATES.items():
        p = os.path.join(REG, eid + '.md')
        if not os.path.exists(p): bad.append('missing ' + p); continue
        t = open(p, encoding='utf-8').read(); n = note(eid, text)
        if MARK in t:
            if check and n not in t: bad.append('note differs: ' + eid)
            continue
        if check: bad.append('note missing: ' + eid); continue
        if '\n## History' not in t: n = '\n## History\n' + n
        open(p, 'w', encoding='utf-8').write(t.rstrip('\n') + '\n' + n)
    if check:
        idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
        have = {e.get('proposed_id') for e in idx}
        for e in NEW:
            if e['id'] not in have: bad.append('no entry for ' + e['id'])
        print('check:', 'ok' if not bad else bad); sys.exit(1 if bad else 0)
    import glob as _glob, types, register_from_proposed as R
    # only this lane's shards: other lanes' pending proposals are integrated by their own tools (their ids would otherwise be assigned here and collide at merge)
    R.glob = types.SimpleNamespace(glob=lambda pat, recursive=False: sorted(_glob.glob(os.path.join(SH, '*.md'))))
    R.main()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3 -I
"""Register entry of DEC-R22-EPILOGUE-DRESS-1 (idempotent): the dress of the epilogue crowd drawn from the kit manifests, phase C of R22.

    python3 -I tools/bt/register_r22_epilogue_dress.py            writes the shard register/proposed/r22-2027c/r22-2027c-eg-01.md, turns it into an entry through tools/bt/register_from_proposed.py (the id
                                                            continues the EG-NNNN series), and appends a dated note to the entries the kit narrows
    python3 -I tools/bt/register_r22_epilogue_dress.py --check    exit 1 when a shard, an entry or a note is not what this tool writes now

Nothing is closed and no tier is promoted."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
SH = os.path.join(REG, 'proposed', 'r22-2027c')
DATE = '2027-01-02'
MARK = '[DEC-R22-EPILOGUE-DRESS-1]'
sys.path.insert(0, os.path.dirname(__file__))
OWNER_Q = 'none to keep working; the owner may supply the sources named, or decide the defaults (Law cl. 6)'

NEW = [
    dict(id='r22-2027c-eg-01', title='Epilogue crowd figure: garment forms are stand-ins and every colour is a tuning value; marshals\' scarf and rosette are coded and not seen (method gap)', cat='method gap',
         desc='Phase C draws every person of the epilogue crowd in the dress of the person\'s own kit manifest (data/epilogue-dress.json, baked by app/tools/build-epilogue-dress.mjs through the battle figures\' outfit resolution). What is still a reconstruction: (1) the garment FORMS: a bonnet is the straw hat form, a dress the frock-coat bodice with a long skirt, ladies\' boots and civilian boots the brogan form, a veil is not drawn (figures3d/garments.mjs has no bonnet, dress or veil generator; adding one would change the part catalogue and its exported hashes); the crowd figure itself is a seven-part low-poly stand-in (legs or skirt, coat with arms, head, headwear, a crutch), with no hair, no hands apart from the sleeve end, no face features; (2) every COLOUR is a tuning value (palette.mjs, F-COLOUR-RGB; the lists of alternatives per item are F-COLOUR-SHARE): no dye swatch, fashion plate or museum textile of the civilians is held; (3) the lot of the cloth (a brightness variation from the person\'s seed) is procedural; (4) the scarf and the rosette of a marshal are in the dress table and the shader and NO marshal is drawn (no count in any held source, EG-0998), so that code has not been looked at in a picture; (5) gloves are the colour of the sleeve end, not a hand; (6) the arms of the soldiers are not assigned (EG-0999) and no weapon is drawn.',
         why='The garments of the crowd are in no held text (F-12); the generators exist for the battle\'s dress only; a civilian garment generator is new modelling work that changes the catalogue of parts (EG-FIG series) and is not a substitute for a source.',
         searched='figures3d/garments.mjs (COAT_CUTS, TROUSER_CUTS, HAT_KINDS, buildFootwear), palette.mjs (COLOUR), the epilogue kit (kit/epilogue_kit.json, EG-0999), the scene JSON dress classes (EG-0994, EG-0996).',
         subst='Each kit item has a visual in the same table as the battle\'s items (visuals.mjs EPILOGUE_ITEM_VISUALS), with the tier of its colour (plausible-procedural), the marker and, where its form is a stand-in, the sentence that says so; the panel lists, for every class, each item with its tier, its count of persons, what the figure shows of it and its register entry.',
         recon='A person is drawn in the form and colours the manifest names; the form is the nearest existing generator; the table of distinct appearances is baked and checked by a test against the tool that writes it.',
         tier='plausible-procedural', competing='-', marking='The dress table note and every item in the panel say RECONSTRUCTED, not documented; a stand-in form says which generator stands in.',
         impact='The look of every person of the crowd.', rec='Owner or a later lane: model a bonnet, a dress and a veil as generators (new catalogue parts, new exported hashes), and replace the colour lists where a dated source is acquired (fashion plates, a museum textile catalogue); view the marshals\' scarf and rosette once a count of marshals is sourced.'),
]

UPDATES = {
    'EG-0999': 'Phase C: the browser now draws the dress of each person from the kit: app/data/epilogue-dress.json is baked by app/tools/build-epilogue-dress.mjs from the manifest of every person (kit unit and index, seed 1863, 19 November 1863) through the battle figures\' outfit resolution, and the shader reads that table (point 7 of this entry narrowed: the browser still does not load kit/epilogue_kit.json, it loads what the kit resolves to). Every one of the 27 items has a visual with its tier and marker (figures3d/visuals.mjs). Nothing is closed, no tier is promoted; the arms of the soldiers are still not assigned.',
    'EG-0994': 'Phase C: the dress classes are drawn from their kit units person by person (each of the 40,005 persons at the largest crowd has its own manifest row); the panel shows every kit item of a class with its tier, the number of persons wearing it, what the figure shows of it and the register entry. The forms that stand in for garments the generators lack are listed in the new entry of this phase. Nothing is closed.',
    'EG-0996': 'Phase C: the five platform figures are persons 0 to 4 of the kit unit EPI.CIV.GENERIC (dark frock coat, dark trousers, a round felt hat, black boots), drawn on the deck in the generic civilian dress; clothing is not established for any of them and the commonly cited costume is not used (a test pins the manifest items). Nothing is closed.',
}


def shard(e):
    rows = [('ID', e['id']), ('Requirement IDs', 'R22, R14'), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
            ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']), ('Competing values', e['competing']),
            ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
            ('Owner decision requested', OWNER_Q), ('Agent recommendation', e['rec']), ('Status', 'open'), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)


def note(eid, text):
    return '\n### %s: R22 epilogue dress, phase C (decision: applied-narrowed) %s\n\nThe table above is unchanged and remains the entry text of record before this note. Evidence ids EPK-nn are those of kit/epilogue_kit.json. Nothing is closed by this note.\n\n- %s\n' % (DATE, MARK, text)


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

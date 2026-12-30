"""Per-member procedural statements of the vegetation data (Q02.5): how each plausible-procedural woods and orchard member was made, written from the rule the builder applies.

`add_procedural(doc)` is called by build_vegetation.py on the finished document before it is written, and by tools/bt/recon_veg_procedural.py on the committed file (no geometry
library needed), so both give the same text. It reads only the member itself and the class table the document carries (`woods_classes`, `orchard_classes`); it adds no number.

The rules stated here are those of class_attributes() in build_vegetation.py:
  woods:    species share = class-table share x (0.6 + 0.8 u), u = first 8 bytes of sha256('<unit id>|sp|<species>') over 2**64, shares renormalised to 1 and rounded to 3 places;
            trees per hectare = lo + (hi - lo) u, u from sha256('<unit id>|dens'), rounded to 1 place; understory = the class table's value;
            where a claim placed on the wood (role exact or nearest) gives the species, the understory or the heights, that value replaces the table's (keys species_claim, understory_claim, h_claim).
  orchard:  spacing = lo + (hi - lo) u, u from sha256('<unit id>|sp'); species share as above with the tag 'osp'; a claim may replace the species or the spacing (species_claim, spacing_claim).
"""
RECORDED_BY = 'DEC-STRUCT-WEAK-1'
REGISTER = ['EG-VEG-G06']
PREFIX = 'docs/battle-theatre/app/data/vegetation.json: '


def _woods(uid, w, tbl):
    cls = w['class']
    t = tbl[cls]
    lo, hi = t['per_ha']
    repl = []
    if 'species_claim' in w:
        repl.append('the species shares are those of claim %s, placed on this wood' % w['species_claim'])
    if 'understory_claim' in w:
        repl.append('the understory is that of claim %s' % w['understory_claim'])
    else:
        repl.append('the understory is the class table\'s value (%s)' % t['understory'])
    if 'h_claim' in w:
        repl.append('the tree heights are those of claim %s' % w['h_claim'])
    gen = (PREFIX + 'class table "%s" of woods_classes. ' % cls
           + ('' if 'species_claim' in w else 'Each species share is the table share times (0.6 + 0.8 u), shares renormalised to 1; ')
           + 'trees per hectare is %s + (%s - %s) u; ' % (lo, hi, lo) + '; '.join(repl) + '.')
    return {
        'generator': gen,
        'seed': 'no stored seed and no clock: u is the first 8 bytes of sha256 of the unit id %s, the tag (sp with the species name, dens) joined by "|", over 2^64, so the same on every build' % uid,
        'distribution': 'species share: table share x uniform(0.6, 1.4), renormalised; trees per hectare: uniform over [%s, %s]; understory: fixed by the class' % (lo, hi),
        'documented_context': t['why'],
        'substitute': 'the class-table value stands for the stand no source describes; it is shown with this tier and is not a count of the trees of 1863',
        'recorded_by': RECORDED_BY}


def _orchard(uid, o, tbl):
    cls = o['class']
    t = tbl[cls]
    lo, hi = t['spacing_m']
    repl = []
    if 'species_claim' in o:
        repl.append('the species shares are those of claim %s' % o['species_claim'])
    if 'spacing_claim' in o:
        repl.append('the spacing is the middle of the range of claim %s' % o['spacing_claim'])
    gen = (PREFIX + 'class table "%s" of orchard_classes. ' % cls
           + ('' if 'spacing_claim' in o else 'Spacing is %s + (%s - %s) u metres; ' % (lo, hi, lo))
           + ('' if 'species_claim' in o else 'each species share is the table share times (0.6 + 0.8 u), renormalised to 1; ')
           + ('; '.join(repl) + '.' if repl else 'age is the class table\'s own (age_tier on the member).'))
    return {
        'generator': gen,
        'seed': 'no stored seed and no clock: u is the first 8 bytes of sha256 of the unit id %s and the tag (sp for spacing, osp with the species name for the shares) joined by "|", over 2^64, so the same on every build' % uid,
        'distribution': 'spacing: uniform over [%s, %s] m; species share: table share x uniform(0.6, 1.4), renormalised' % (lo, hi),
        'documented_context': t['why'],
        'substitute': 'the class-table value stands for the orchard no source describes in these terms; it is shown with this tier and is not a planting plan of 1863',
        'recorded_by': RECORDED_BY}


def add_procedural(doc):
    """returns the number of members written"""
    n = 0
    for u in doc['units']:
        for key, fn, tbl in (('woods', _woods, doc['woods_classes']), ('orchard', _orchard, doc['orchard_classes'])):
            m = u.get(key)
            if isinstance(m, dict) and m.get('tier') == 'plausible-procedural':
                m['procedural'] = fn(u['id'], m, tbl)
                m['register'] = list(REGISTER)
                n += 1
    return n

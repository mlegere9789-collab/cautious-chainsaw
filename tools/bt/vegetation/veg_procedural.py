"""Per-member procedural statements of the vegetation data (Q02.5): how each plausible-procedural woods and orchard member was made, written from the rule the builder applies.

`add_procedural(doc)` is called by build_vegetation.py on the finished document before it is written, and by tools/bt/recon_veg_procedural.py on the committed file (no geometry
library needed), so both give the same text. It reads only the member itself and the class table the document carries (`woods_classes`, `orchard_classes`); it adds no number.

The rules stated here are those of class_attributes() in build_vegetation.py:
  woods:    species share = class-table share x (0.6 + 0.8 u), u = first 8 bytes of sha256('<unit id>|sp|<species>') over 2**64, shares renormalised to 1 and rounded to 3 places;
            trees per hectare = lo + (hi - lo) u, u from sha256('<unit id>|dens'), rounded to 1 place; understory = the class table's value;
            where a claim placed on the wood (role exact or nearest) gives the species, the understory or the heights, that value replaces the table's (keys species_claim, understory_claim, h_claim).
  orchard:  spacing = lo + (hi - lo) u, u from sha256('<unit id>|sp'); species share as above with the tag 'osp'; a claim may replace the species or the spacing (species_claim, spacing_claim).
"""
import json  # noqa: E402
import os, sys  # noqa: E402,E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_tables as TB  # noqa: E402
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


# ---------------------------------------------------------------------------------------------------------------- DEC-RECON-Q02Q19-3: the members that are not units
# The calendar, the class and species tables, the district mix, the yard, the scenario options and the gap records are members of the class too (Q02.2, Q02.5). Each statement below is made from the record's
# own fields (its why / basis / what text, its label, its numbers, the claims it names) and from the rule the code applies to it (the vegetation builder and the theatre's vegetation model). No number, tier
# or date is changed, no source is added that the record did not name: a documented member takes as source keys the `src` of the claims it already names (the base id, before any `#` layout suffix).
import re  # noqa: E402

RECORDED_BY_3 = 'DEC-RECON-Q02Q19-3'
CLAIM_RE = re.compile(r'VC-[A-Z0-9]+(?:-[A-Za-z0-9]+)*')
SOURCE_KEYS = ('sources', 'source_keys', 'src', 'source_key', 'sources_keys', 'source')
REASON_KEYS = ('reasoning', 'inference', 'basis', 'why', 'rationale')
UNIT_SEED = ('no stored seed and no clock: the unit takes ripe_off_d, h_scale, color_u, epi_u and cut_u from a hash of its unit id and a tag (ripe, h, col, epi, cut), stored on the unit as p.ripe_off_d, '
             'p.h_scale, p.color_u, p.epi_u and p.cut_u, so the same on every build')
REG_CROP = {'wheat': ['EG-VEG-G03'], 'rye': ['EG-VEG-G03'], 'barley': ['EG-VEG-G03'], 'oats': ['EG-VEG-G03'], 'corn': ['EG-VEG-G03'], 'hay': ['EG-VEG-G04'], 'pasture': ['EG-VEG-G04']}
SUBST_RANGE = 'the range stands for the state or date no source read gives; it is shown with this tier and is not a reading of the field in 1863'


def _txt(m):
    for k in ('why', 'basis', 'what', 'label'):
        if isinstance(m.get(k), str) and m[k].strip():
            return m[k].strip()
    return ''


def _claim_ids(m, claims, extra_text=''):
    """claim ids that this record itself names (a `claims`, `claim` or `by` field, or the text of its why / basis / via) and that exist in the document's claim list"""
    out = []
    for k in ('claims', 'claim', 'by', 'species_claim'):
        v = m.get(k)
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, str) and x in claims and x not in out:
                out.append(x)
    for k in ('why', 'basis', 'via'):
        if isinstance(m.get(k), str):
            for x in CLAIM_RE.findall(m[k]):
                if x in claims and x not in out:
                    out.append(x)
    for x in CLAIM_RE.findall(extra_text or ''):
        if x in claims and x not in out:
            out.append(x)
    return out


def _fmt(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ': '))


def _blk(path, gen, seed, dist, ctx, subst):
    return {'generator': PREFIX + gen, 'seed': seed, 'distribution': dist, 'documented_context': ctx, 'substitute': subst, 'recorded_by': RECORDED_BY_3}


def _pp(path, m, doc, parent):
    """(procedural block, register ids) of a plausible-procedural member that no unit statement covers; None when the path is not one of the known kinds"""
    p = path
    if len(p) == 4 and p[:2] == ('calendar', 'crops') and p[3] == 'harvest':
        crop = p[2]
        return (_blk(p, 'calendar.crops.%s.harvest: the minute a field of %s is cut is earliest_min + (latest_min - earliest_min) x draw, where draw is the unit\'s own cut_u raised to the bias %s, or the end the viewer pinned in scenario CF-VEG-HARVEST (the theatre\'s cut-date rule); earliest %s, latest %s'
                     % (crop, crop, m.get('bias'), m.get('earliest'), m.get('latest')),
                     UNIT_SEED, 'cut date uniform over %s to %s when bias is 1 (cut_u uniform on [0, 1]); bias %s moves the median %s' % (m.get('earliest'), m.get('latest'), m.get('bias'), 'later' if (m.get('bias') or 1) < 1 else 'to the middle' if m.get('bias') == 1 else 'earlier'),
                     _txt(m), SUBST_RANGE), REG_CROP.get(crop, ['EG-VEG-G03']))
    if len(p) == 5 and p[:2] == ('calendar', 'crops') and p[3] == 'keys':
        crop = p[2]
        ctx = _txt(m)
        if ctx.strip().lower() in ('calendar', 'calendar: drier'):
            ctx = 'the record names no source for the state of %s on %s; its own words are "%s", the calendar reading between the neighbouring keyframes of the crop (%s)' % (crop, m.get('d'), _txt(m), parent.get('label', crop) if isinstance(parent, dict) else crop)
        return (_blk(p, 'calendar.crops.%s.keys[%d] (date %s, stage "%s"): a keyframe of the field calendar of %s; between keyframes colour and height are interpolated linearly, each unit takes its colour inside the colour range by its own color_u, its height by h_scale, and its dates shifted by ripe_off_d days (the theatre\'s crop-state rule); colour range %s, height range %s m'
                     % (crop, p[4], m.get('d'), m.get('stage'), crop, _fmt(m.get('color')), _fmt(m.get('h'))),
                     UNIT_SEED, 'ripe_off_d uniform on [-2.5, 2.5] days (0 for the Wheatfield), h_scale uniform on [0.92, 1.08], color_u uniform on [0, 1] (stored on the unit); inside the keyframe the colour and height are the ranges printed', ctx, SUBST_RANGE), REG_CROP.get(crop, ['EG-VEG-G03']))
    if len(p) == 5 and p[:2] == ('calendar', 'orchard_fruit') and p[3] == 'keys':
        fruit = p[2]
        gap = next((g for g in doc.get('gaps', []) if g.get('register') == 'EG-VEG-G05'), {})
        ctx = '%s. Record of the fruit: %s' % (gap.get('what', ''), parent.get('why', '')) if isinstance(parent, dict) else gap.get('what', '')
        return (_blk(p, 'calendar.orchard_fruit.%s.keys[%d] (date %s, stage "%s"): the fruit state of %s trees on that date, read from the calendar table; every orchard unit of this fruit shows this state on the date, nothing is drawn for it' % (fruit, p[4], m.get('d'), m.get('stage'), fruit),
                     'no random draw: a deterministic rule on the record (nothing is drawn per run)', 'fixed stage "%s" from t = %s minutes (the keyframe\'s own value)' % (m.get('stage'), m.get('t')), ctx,
                     'the stage stands for the fruit state no source read gives for this fruit; it is shown with this tier and is not a reading of the orchards in 1863'), ['EG-VEG-G05'])
    if p == ('calendar', 'epilogue'):
        return (_blk(p, 'calendar.epilogue (date %s): on 19 November each field takes one stage of its crop\'s list by a seeded choice, weighted by the stage weights w; colour and height come from the stage by the unit\'s color_u and h_scale (the theatre\'s crop-state rule, epilogue season)' % m.get('date'),
                     'no stored seed and no clock: the choice is the unit\'s own epi_u (p.epi_u), a hash of its unit id and the tag "epi"', 'stage chosen with probability w / sum of w over the crop\'s stage list (weights in the record); colour inside the stage range by color_u, height by h_scale',
                     _txt(m), 'the stage list stands for the fields of 19 November 1863 that no source describes; it is shown with this tier (gap G10)'), ['EG-VEG-G10'])
    if p == ('meta', 'mix'):
        return (_blk(p, 'meta.mix: the share of each crop in the district is the damage-claim acres read for each crop (acres_read, from the claims of the farms named in `farms`) divided by their sum, with pasture raised to its floor, rounded to 4 places (the district mix rule); a field cell no claim names takes its crop from these shares by draw_crop',
                     'no stored seed and no clock: the cell\'s draw is a hash of its unit id and the tag "crop" ("cc" where a claim gives only the crop class)', 'discrete: crop k with probability shares[k]: %s; the alternative mix (alt, for the other reading of the McPherson claim) is %s' % (_fmt(m.get('shares')), _fmt(m.get('alt'))),
                     _txt(m), 'the district shares stand for the crop of every cell that no claim places; they are shown with this tier and are not the crop of that field in 1863'), ['EG-VEG-G01'])
    if p == ('meta', 'yard'):
        return (_blk(p, 'meta.yard: the yard of every farmstead the structures layer places is an ellipse round the farmstead point; its axes a and b, and the worn share of its ground, are drawn inside the ranges a_m %s, b_m %s, wear %s (the yard rule)' % (_fmt(m.get('a_m')), _fmt(m.get('b_m')), _fmt(m.get('wear'))),
                     'no stored seed and no clock: each draw is a hash of the unit id of the yard and a tag, so the same on every build', 'uniform inside each printed range (a_m, b_m metres; wear a share of the ground)', _txt(m),
                     'the ellipse stands for the yard no source outlines; it is shown with this tier (gap G25)'), ['EG-VEG-G25'])
    if len(p) == 2 and p[0] in ('woods_classes', 'orchard_classes'):
        lo, hi = (m.get('per_ha') or m.get('spacing_m') or (None, None))
        what = 'trees per hectare' if p[0] == 'woods_classes' else 'planting spacing in metres'
        return (_blk(p, '%s.%s ("%s"): the class row the builder reads for every unit of this class (the class tables): species shares %s, %s %s to %s%s; the unit statements say how each unit takes its values from this row'
                     % (p[0], p[1], m.get('label'), _fmt(m.get('species')), what, lo, hi, ', understory "%s"' % m.get('understory') if m.get('understory') else ''),
                     'no random draw of its own: the row holds the ranges and the table shares; the draws that use them are those of the unit statements (a hash of each unit id and a tag)',
                     'the printed ranges and shares are the whole distribution: %s from %s to %s, species shares as printed (a unit multiplies each by 0.6 to 1.4 and renormalises)' % (what, lo, hi), _txt(m),
                     'the row stands for the stands no source describes in these terms; it is shown with this tier and is not a count or a planting plan of 1863'), ['EG-VEG-G06'] + (['EG-VEG-G07'] if p[0] == 'woods_classes' else []))
    if len(p) == 2 and p[0] == 'species':
        return (_blk(p, 'species.%s ("%s"): the look parameters of the species (colour range, height h %s m, crown radius r %s m, shape "%s") that the theatre uses when a unit\'s species share draws it' % (p[1], m.get('label'), _fmt(m.get('h')), _fmt(m.get('r')), m.get('shape')),
                     'no random draw of its own: the record holds fixed ranges; a tree takes a point in them by the seeded scatter of its unit (gap G08, tree positions)', 'the ranges printed (colour %s, height %s m, radius %s m)' % (_fmt(m.get('color')), _fmt(m.get('h')), _fmt(m.get('r'))), _txt(m),
                     'the ranges stand for the trees of this species in the stands no source describes; they are shown with this tier and are not a measurement of any tree of 1863'), ['EG-VEG-G06'])
    if len(p) == 4 and p[0] == 'scenarios' and p[2] == 'options':
        sid, opt = p[1], p[3]
        sc = doc['scenarios'][sid]
        reg = {'CF-VEG-HARVEST': ['EG-VEG-G03'], 'CF-VEG-RAIN': ['EG-VEG-G11'], 'CF-VEG-LRT': ['EG-VEG-G09']}.get(sid)
        if reg is None:
            return None
        vals = {k: v for k, v in m.items() if k not in ('label', 'tier', 'by')}
        if sid == 'CF-VEG-HARVEST':
            rule = 'the option fixes the draw of the cut date: u = %s (null: each field keeps its own cut_u^bias); the cut-date rule takes earliest_min + (latest_min - earliest_min) x u' % _fmt(m.get('u'))
            dist = 'fixed u = %s' % _fmt(m.get('u')) if m.get('u') is not None else 'each field\'s own draw cut_u^bias, cut_u uniform on [0, 1]'
            seed = 'no draw of its own when u is fixed; with u null the draw is the unit\'s own cut_u (p.cut_u), a hash of its unit id and the tag "cut", the same on every build'
        elif sid == 'CF-VEG-RAIN':
            rule = 'the option sets the share of a standing crop laid flat by the rain of 3-4 July to lodging = %s; the lodging rule multiplies it by a ramp over the rain window and by (0.6 + 0.8 u01(unit seed, "lodge"))' % _fmt(m.get('lodging'))
            dist = 'lodging %s x ramp(t) x uniform(0.6, 1.4) per unit' % _fmt(m.get('lodging'))
            seed = 'no stored seed and no clock: u01(unit seed, "lodge") is a hash of the unit\'s stored seed, the same on every build'
        else:
            rule = 'the option is carried as a selectable reading of the conflict %s with no claim of the ledger listed under it (by is empty): its parameters are %s' % (sid, _fmt(vals) if vals else 'its label only')
            dist = 'no distribution: the option is a selectable reading, drawn only where the viewer picks it'
            seed = 'no random draw: a deterministic rule on the record (nothing is drawn per run)'
        return (_blk(p, 'scenarios.%s.options.%s ("%s"), an alternative of the selectable conflict "%s": %s' % (sid, opt, m.get('label'), sc.get('title'), rule), seed, dist, sc.get('why') or _txt(m),
                     'the option is carried beside the others as a selectable scenario; no default is chosen here (the default printed on the conflict is the one its record states)'), reg)
    if len(p) == 2 and p[0] == 'gaps':
        reg = m.get('register')
        return (_blk(p, 'gaps[%d] %s "%s": the record states a gap; the rule that stands in for the missing evidence is the one this record\'s "what" field describes' % (p[1], m.get('id'), m.get('title')),
                     'no random draw of its own: the record states a gap; where its text names a seeded draw, that draw is made per unit from the unit id and a tag (the unit\'s own procedural block gives it) and is the same on every build',
                     m.get('what'), '%s (%s)' % (m.get('why'), reg),
                     'the ranges and seeded draws described in "what" stand for the missing evidence; they are shown with this tier in the Vegetation panel and are not a reading of 1863'), (reg if isinstance(reg, list) else [reg]) if reg else None)
    return None


def _walk(o, path=()):
    if isinstance(o, dict):
        if isinstance(o.get('tier'), str):
            yield path, o
        for k, v in o.items():
            yield from _walk(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, path + (i,))


def _at(doc, path):
    n = doc
    for k in path:
        n = n[k]
    return n


def _base(src):
    return str(src).split('#')[0]


def _source_keys(path, m, doc, claims, parent):
    ids = _claim_ids(m, claims, parent.get('why', '') if isinstance(parent, dict) and path[:1] == ('calendar',) and path[-2:-1] == ('keys',) else '')
    keys = []
    for c in ids:
        s = _base(claims[c].get('src') or '')
        if s and s not in keys:
            keys.append(s)
    if not keys and path[:2] == ('meta', 'named') and 'Warren sheet' in (m.get('via') or ''):
        return ['TM-WARREN-1869'], 'the record names a polygon of the land-cover layer, outlined from the Warren survey of 1868-69 (the plate cw0353500 of the library ledger GOVERNANCE/library/acquired.json, TM-WARREN-1869; docs/basemap1863/SOURCES-landcover.md S-WARREN)'
    return keys, ('the claims this record names (%s)' % ', '.join(ids)) if ids else ''


def _reasoning(path, m, doc, claims, parent):
    ids = _claim_ids(m, claims, parent.get('why', '') if isinstance(parent, dict) and path[:1] == ('calendar',) and path[-2:-1] == ('keys',) else '')
    if path[:2] == ('meta', 'named'):
        return 'Inferred, not printed: %s. The name is tied to the polygon by that rule of proximity or placement, not by a label on the source, so the tie is a reading.' % m.get('via'), ids
    if path[:2] == ('calendar', 'orchard_fruit') and path[-2:-1] == ('keys',):
        return ('Inferred: the first key of the fruit calendar (%s, stage "%s") is set before the readings its record cites (%s); the stage precedes the stage those readings give and no passage describes the fruit on %s.'
                % (m.get('d'), m.get('stage'), parent.get('why', '') if isinstance(parent, dict) else '', m.get('d'))), ids
    if len(path) == 4 and path[0] == 'scenarios':
        sc = doc['scenarios'][path[1]]
        return ('Inferred: this option of the selectable conflict "%s" is the reading "%s", drawn from the claims listed under `by` (%s); it is carried beside the other options and none is chosen as the default here.' % (sc.get('title'), m.get('label'), ', '.join(ids) or 'none listed')), ids
    if path[0] == 'units' and path[-1] == 'woods':
        cls = m.get('class')
        t = (doc.get('woods_classes') or {}).get(cls)
        why = t['why'] if t else (TB.WOODS.get(cls) or {}).get('why', '')
        return ('Inferred: the unit\'s woods are the class row "%s" (species shares as printed, trees per hectare drawn inside the class range and scaled by 0.55 on this ground, understory "%s"); the row\'s own reasoning is: %s'
                % (cls, m.get('understory'), why)), [c for c in CLAIM_RE.findall(why) if c in claims]
    return None, ids


def add_member_statements(doc):
    """DEC-RECON-Q02Q19-3: returns the list of the member paths written (or changed). Idempotent: a member that already states what is missing is not touched."""
    claims = {c['id']: c for c in doc.get('claims', [])}
    done, unsolved = [], []
    for path, m in list(_walk(doc)):
        if path and path[0] == 'claims':
            continue
        tier = m['tier']
        parent = _at(doc, path[:-2]) if len(path) >= 2 and path[-2] == 'keys' else (_at(doc, path[:-1]) if len(path) >= 1 else None)
        if parent is not None and len(path) >= 3 and path[-2] == 'keys':
            parent = _at(doc, path[:-2])
        has_src = any(m.get(k) for k in SOURCE_KEYS)
        has_reason = any(isinstance(m.get(k), str) and m[k].strip() for k in REASON_KEYS)
        if tier == 'plausible-procedural' and not has_src and not (isinstance(m.get('procedural'), dict) and m['procedural']):
            r = _pp(path, m, doc, parent)
            if r is None:
                unsolved.append(path)
                continue
            m['procedural'], reg = r
            if reg and not m.get('register'):
                m['register'] = list(reg)
            done.append(path)
        elif tier == 'documented' and not has_src:
            keys, basis = _source_keys(path, m, doc, claims, parent)
            if not keys:
                unsolved.append(path)
                continue
            m['source_keys'] = keys
            m['source_keys_from'] = basis
            done.append(path)
        elif tier == 'inferred' and not has_src and not has_reason:
            text, ids = _reasoning(path, m, doc, claims, parent)
            if not text:
                unsolved.append(path)
                continue
            m['reasoning'] = text
            done.append(path)
    return done, unsolved

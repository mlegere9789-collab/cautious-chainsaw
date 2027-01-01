#!/usr/bin/env python3
"""DEC-RECON-Q02Q19-2 (idempotent): the second pass over the Q02 / Q19 residuals that can be closed from the records' own text, without a new source and without a gate edit.

    python3 -I tools/bt/recon_q02q19_b.py --apply     writes the statements into the data files and EG-RECON-Q02Q19-3, EG-RECON-Q19-1 into the register
    python3 -I tools/bt/recon_q02q19_b.py --check     exit 1 if a file differs from what --apply would write

What it does (Law cl. 3, 4, 7; nothing is invented, no tier is raised, no source is added that the record did not already name):
  1. A `procedural` block and register id on the existence rows (S-113..S-133) and records (RX-BOROUGH, RX-PLATE, RX-LINE, RX-RECORD) and on the six generic road records, copied from the rule text of
     tools/bt/recon_existence_data.py and from the record's own tier_reason / tier_note.
  2. `reasoning` on the engagement clauses and on the ephemeris (the record's own fields, said again as reasoning); `source_keys` on the documented casualty behaviours of the hospital file, read from
     the record's own `basis` string (the keys it already names).
  3. A `register` link on the inferred members of the small data classes whose register entry (EG-RECON-Q19-1) names where a second source would come from (Q19.4).
  4. A member that rests on a lead (Wikipedia and the like) source alone: `weak_source` true (Q02.8, Q19.5); where it was printed `documented` it is lowered to `inferred` (Law cl. 4: nothing is documented
     on a lead source), the printed tier kept in `tier_printed_before`.
Not done here, and why, is in DEC-RECON-Q02Q19-2 of the decision log. If a builder rewrites one of the files, run --apply again.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recon_q02q19 as base  # noqa: E402
import recon_existence_data as RXD  # noqa: E402

BT, G, REG, ROOT = base.BT, base.G, base.REG, base.ROOT
load, dump, fmt_of, TEMPLATE = base.load, base.dump, base.fmt_of, base.TEMPLATE
DEC = 'DEC-RECON-Q02Q19-2'
R3, Q19, Q19B = 'EG-RECON-Q02Q19-3', 'EG-RECON-Q19-1', 'EG-RECON-Q19-2'
NO_DRAW = 'no random draw: a deterministic rule on the records (nothing is drawn per run)'

ENTRIES = {
    R3: dict(
        id=R3, title='Generic surface of the six road records of B.8.4 (turnpikes, Baltimore Pike, Taneytown Road, Wheatfield Road, Chambersburg Pike, avenues): the product draws a generic surface, marked plausible-procedural',
        rids=['R06', 'R13'], source_file='tools/bt/recon_q02q19_b.py', tier='plausible-procedural',
        desc='The six road records RD-turnpikes, RD-baltimore-pike, RD-taneytown-road, RD-wheatfield-road, RD-chambersburg-pike and RD-avenues of structures/structures.json state no 1863 surface, width or grade (their own gap_printed); '
             'the plan prints no tier column for roads and tags the rendered surface plausible-procedural until a source is found (B.8.4 footer, the record\'s tier_note).',
        why='No held text prints the 1863 surface, width or grade of these roads; the plan\'s own footer says the surface is generic until a source is found.',
        searched='2026-12-30 No new source search. The record\'s own gap text ("Surface, width, grade" / "1863 surface not stated") and its tier_note are the search record; the earlier searches are those of the road and surface entries of the register (EG-RX-05 for the unnamed roads of the 1868-69 sheet).',
        subst='A generic surface of the 1863 vector layer, drawn by the product, marked plausible-procedural; the road line itself is the 1863 vector layer.',
        recon='The record\'s own words only: the road exists (preexisting, exists_in_1863 as printed), its surface is generic. No surface, width or grade is claimed.',
        marking='The tier pill of the road record and its tier_note; the road\'s surface is shown as plausible-procedural (Q23.2).',
        owner_q='none (work continues); a printed 1863 surface or width for any of these roads lifts it from this entry.'),
    Q19: dict(
        id=Q19, title='Second source owed for inferred members that name none or one: where each would come from (the call Taps, the woods mask, the army casualty totals, two works, three work begin times, the ephemeris)',
        rids=['R03', 'R17'], source_file='tools/bt/recon_q02q19_b.py', tier='inferred',
        desc='Members tier inferred of: the bugle call Taps (data/audio3d/calls.json other_calls[0]); the woods mask derived from the 1863 woods layer (data/audio3d/woods-mask.json); the Union and Confederate army casualty totals '
             '(data/casualty-sources.json); the earthworks X-E01 (Stevens\' Knoll battery, DD-04) and X-E03 (Round Top stone walls, DD-05) of works3d.json; the begin times of the works E-02, E-12, E-14 (structures/works_stages.json); '
             'the per-minute ephemeris (environment/ephemeris_1863.json). None has two independent non-lead sources recorded; Q19.4 asks that the flag be shown and that an open entry name where the second source would come from.',
        why='Independence of two sources is "not recorded" for every Source Manifest entry (EG-0984), and for these members no second source is held at all.',
        searched='2026-12-30 No new source search for these members; each record\'s own note is the search record: Taps "general knowledge, to be sourced" (audio/PLAN.md 3.3); the casualty totals name the one primary cell read once with the "second witness not done" (library/or27_claim_checks.json s1, n1); the two works carry '
                 'no source id ("no source id and no ledger claim is cited for the structure itself"); the three begin times carry the printed words only; the ephemeris is a computation checked against a second implementation of its own (A against B).',
        subst='The members stay inferred with their reasoning; the tier pill is the single-source flag; nothing is raised.',
        recon='Where the second source would come from: Taps, a printed source for the call\'s origin and notation (the record names Butterfield, July 1862); woods mask, a second dated map or text of the woodland of July 1863 independent of the 1868-69 sheet it follows; '
              'casualty totals, a second reading of the OR27-1 Return of Casualties grand-total cell and of Letterman\'s statement (OR27-1-R016), which the record names as read once; X-E01 and X-E03, a printed account of the work (none cited); '
              'the begin times, a printed clock time for the start of each work; the ephemeris, a published almanac table for 1863 (none held; the record carries two own computations that agree).',
        marking='The tier pill of the member (inferred) and the single-source flag; the reasoning text of the record.',
        owner_q='none (work continues); a printed second source for any member lifts it from this entry.'),
    Q19B: dict(
        id=Q19B, title='Second source owed for the inferred objects of the 3D structures layer (footprints, points, crossings, roads, fences): where it would come from',
        rids=['R06', 'R17'], source_file='app/tools/build-structures3d.mjs', tier='inferred',
        desc='The inferred objects of data/structures3d.json (building footprints traced from the present roof outline or the basemap, building and crossing points, roads, lanes and fence lines whose record is inferred) rest on one basemap layer or one article each and carry '
             'the confidence "Estimated" or lower; none has two independent non-lead sources recorded (independence is not recorded for any Source Manifest entry, EG-0984).',
        why='The position or form of these objects is read from one map layer (the 1868-69 plate, the Bachelder map, the NPS inventory or the present outline of a surviving building); no second dated source of 1863 is held for them.',
        searched='2026-12-30 No new source search for these objects; the source keys each record carries (srcTable of structures3d.json) and its confidence field are the search record, and the earlier searches are those of the structures entries (EG-RX-01 to EG-RX-08).',
        subst='The objects stay inferred, drawn where the one source puts them, with the error radius the record prints; the card shows the tier and this entry.',
        recon='Where the second source would come from: a period map, drawing or photograph of 1863 to 1869 that shows the object, or a dated text (a report, a claim file, a diary) that places it, independent of the layer the record names.',
        marking='The tier pill of the object and its card; the register link of the record.',
        owner_q='none (work continues); a second dated source for any object lifts it from this entry.'),
}


def blk(generator, seed, distribution, ctx, substitute):
    return {'generator': generator, 'seed': seed, 'distribution': distribution, 'documented_context': ctx, 'substitute': substitute, 'recorded_by': DEC}


def rx_block(rel, rule, ctx, substitute):
    r = RXD.RULES[rule]
    return blk('docs/battle-theatre/%s: rule %s of DEC-RECON-EXISTENCE-1 (%s), text in tools/bt/recon_existence_data.py; applied to the records, not generated' % (rel, rule, r['title']), NO_DRAW,
               'none applies: a yes or no per object (stood on 1 July 1863 or not); the rule\'s own uncertainty is "%s"' % r['uncertainty'], ctx, substitute)


def patches():
    out = []

    # ---- 1. existence rows and records
    def schedule(d):
        for row in d['rows']:
            if row.get('tier') == 'plausible-procedural' and not row.get('procedural') and row.get('register'):
                m = re.search(r'\b(RX-[A-Z]+)\b', row.get('tier_reason') or '')
                if not m or m.group(1) not in RXD.RULES or 'Deterministic rule' not in (row.get('notes') or ''):
                    continue
                row['procedural'] = rx_block('structures/state_schedule.json', m.group(1), row['tier_reason'],
                                             'the object is drawn standing from 1 July 1863 and flagged "%s"; the row\'s own to_state: %s' % (row.get('flag') or 'reconstructed by rule: not documented', row['to_state']))
            if row.get('id') == 'S-085' and row.get('tier') == 'inferred' and not row.get('reasoning'):
                row['reasoning'] = ('The record\'s own entry: the state printed for Nov 19, 1863 is "%s"; %s The printed column header (%s) is the only basis; no source id and no ledger claim is cited, so no premise is a ledger claim.'
                                    % (row['to_state'], row['gap_printed'], row['time']['printed']))
    out.append(('structures/state_schedule.json', schedule))

    def structures(d):
        for r in d['structures']:
            rule = (r.get('recon_existence') or {}).get('rule')
            if r.get('tier') == 'plausible-procedural' and not r.get('procedural'):
                if rule in RXD.RULES:
                    r['procedural'] = rx_block('structures/structures.json', rule, r.get('tier_reason') or r.get('tier_note') or r['description'], 'the object is drawn standing from 1 July 1863 and flagged reconstructed by rule: not documented (the record\'s tier_printed)')
                elif r['id'].startswith('RD-'):
                    r['procedural'] = blk('docs/battle-theatre/structures/structures.json: the generic road surface of the 1863 vector layer, drawn by the product (B.8.4 footer, as the record\'s tier_note says)',
                                          'no random draw: one fixed generic surface per road', 'none applies: one generic surface per road; no width or grade is claimed',
                                          '%s; gap printed: %s' % (r['description'], r['gap_printed']), 'a generic surface, marked plausible-procedural until a source is found (the record\'s tier_note)')
                    r['register'] = [R3]
            re_ = r.get('recon_existence')
            if isinstance(re_, dict) and re_.get('tier') == 'plausible-procedural' and not re_.get('procedural') and rule in RXD.RULES:
                re_['procedural'] = rx_block('structures/structures.json', rule, 'the rule\'s own uncertainty: ' + RXD.RULES[rule]['uncertainty'], 'the object stands from 1 July 1863 by rule, flagged reconstructed: not documented')
                re_['register'] = list(r.get('register') or [])
            elif isinstance(re_, dict) and re_.get('tier') == 'inferred' and not re_.get('reasoning') and r.get('tier_reason'):
                re_['reasoning'] = 'The record\'s own tier_reason (evidence ids %s): %s' % (', '.join(r.get('evidence_ids') or []) or 'none', r['tier_reason'])
    out.append(('structures/structures.json', structures))

    # ---- 2. reasoning and source keys from the record's own fields
    def engagements(d):
        c = d['conventions']
        if str(c.get('tier', '')).startswith('inferred') and not c.get('reasoning'):
            c['reasoning'] = 'The record\'s own convention: %s; the windows are %s (time unit: %s).' % (c['tier'], ' or '.join(c['window_basis']), c['time_unit'])
        for k in d['clauses']:
            if k.get('tier') == 'inferred' and not k.get('reasoning'):
                a = k.get('or27_audit') or {}
                k['reasoning'] = ('The record\'s own fields: the clause rests on timeline row %s (printed tier %s, status %s); its window "%s" (%s) is the row\'s window, no clock is added; '
                                  'the Official Records audit of the row says %s%s%s. The clause is therefore inferred, never documented; no premise is a ledger claim.'
                                  % (k['row'], k['row_tier'], k['row_status'], k['window'].get('raw'), k['window'].get('basis'), a.get('verdict') or 'no audit record',
                                     ' (differs from the row: %s)' % a['differs_from_row'] if a.get('differs_from_row') else '', ' (OCR uncertain)' if a.get('ocr_uncertain') else ''))
    out.append(('app/data/engagements.json', engagements))

    def hospitals(d):
        for c in d['casualty_behaviours']:
            if c.get('tier') == 'documented' and not c.get('source_keys') and isinstance(c.get('basis'), str):
                keys = [x.strip() for x in c['basis'].split(';') if x.strip()]
                if keys:
                    c['source_keys'] = keys
        for r in d['letterman_roles']:
            if r.get('tier') == 'documented' and r.get('src') == 'Wiki-Amb':          # a documented row on a Wikipedia article alone (Law cl. 4)
                r['tier_printed_before'] = 'documented'
                r['tier'] = 'inferred'
                r['weak_source'] = True
                r['tier_reason'] = 'lowered from documented: the only source key is a Wikipedia article (a lead, not documentation, Law cl. 4); DEC-RECON-Q02Q19-2'
    out.append(('structures/hospitals.json', hospitals))

    # ---- 3. register links (Q19.4) on the small inferred classes
    def link(rec):
        if rec.get('tier') == 'inferred' and Q19 not in (rec.get('register') or []):
            rec['register'] = list(rec.get('register') or []) + [Q19]

    out.append(('app/data/audio3d/calls.json', lambda d: link(d['other_calls'][0])))
    out.append(('app/data/audio3d/woods-mask.json', lambda d: link(d)))
    out.append(('app/data/casualty-sources.json', lambda d: [link(a) for a in d['armies'].values()]))
    out.append(('app/data/works3d.json', lambda d: [link(d['works'][k]['structure']) for k in ('X-E01', 'X-E03')]))
    out.append(('structures/works_stages.json', lambda d: [link(d['works'][k]['begin']) for k in ('E-02', 'E-12', 'E-14')]))

    # ---- 4. lead-only support is flagged weak; a documented member on a lead source alone is lowered
    def lower(r, why):
        if r.get('tier') == 'documented':
            r['tier_printed_before'] = 'documented'
            r['tier'] = 'inferred'
            r['tier_reason'] = why
        r['weak_source'] = True

    LOW = 'lowered from documented: every source key is a lead or weak source (Law cl. 4: nothing is documented on a lead source); DEC-RECON-Q02Q19-2'

    def fires(d):
        for s in d['sources']:
            if s['id'] in ('fx-fire-rock-creek-trestle', 'fx-fire-rail-cars-station'):
                lower(s, LOW)
    out.append(('app/data/fx3d/fires.json', fires))

    def weapons(d):
        w = d['weapons']
        for k in ('colt_36_unconfirmed', 'imported_arms_not_covered', 'other_revolvers_gap', 'scoped_target_rifle', 'smoothbore_69_musket_unspecified', 'bowie_knife'):
            w[k]['weak_source'] = True
        d['artillery']['crew']['organization']['weak_source'] = True
        lower(d['artillery']['pieces']['10pdr_parrott']['extra_detail'], LOW)
        d['artillery']['pieces']['ames_rifled_bronze_napoleon']['weak_source'] = True
    out.append(('kit/weapons.json', weapons))
    return out


def apply_kit_weapons(kit_dir):
    """The weak-source flags and the lowering of item 4 on kit/weapons.json, applied to the weapons.json that tools/bt/build_kit_data.py has just written into kit_dir (idempotent; the builder calls it last, so that
    regenerating the kit tables gives the committed file). Returns True if the file changed."""
    p = os.path.join(kit_dir, 'weapons.json')
    fn = dict(patches())['kit/weapons.json']
    d, fmt = load(p), fmt_of(p)
    before = json.dumps(d, sort_keys=True)
    fn(d)
    if json.dumps(d, sort_keys=True) == before:
        return False
    dump(p, d, fmt)
    return True


def ephemeris_text(raw):
    """environment/ephemeris_1863.json is one compact line of 750 kB (its builder tools/bt/ephemeris.py): the two keys are inserted after `tier` as text so that nothing else moves."""
    d = json.loads(raw)
    if 'reasoning' in d:
        return raw
    reasoning = ('The record\'s own tier statement: %s. The premises are the site position, the date, the delta-T polynomial and the two implementations the record names (astropy builtin ephemeris, own Meeus), which agree to the numbers of agreement.per_minute_A_minus_B; '
                 'none of them is a ledger claim, so no premise claim is cited.' % d['tier'])
    ins = ',"reasoning":%s,"register":%s' % (json.dumps(reasoning, ensure_ascii=False), json.dumps([Q19]))
    key = '"tier":' + json.dumps(d['tier'], ensure_ascii=False)
    assert raw.count(key) == 1
    out = raw.replace(key, key + ins, 1)
    json.loads(out)
    return out


def register_files():
    idx_path = os.path.join(G, 'register_index.json')
    idx = load(idx_path)
    for eid, e in ENTRIES.items():
        e = dict(e)
        text = TEMPLATE.format(**{**e, 'rids': ', '.join(e['rids'])}).replace('| Confidence tier | plausible-procedural |', '| Confidence tier | %s |' % e['tier'])
        yield os.path.join(REG, eid + '.md'), text
        row = {'id': eid, 'title': e['title'], 'rids': e['rids'], 'cat': 'evidence missing (reconstructed)', 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'], 'tier': e['tier'],
               'competing': '-', 'marking': e['marking'], 'impact': 'none: the values drawn are unchanged; only the statement of how each was made is added to the record.', 'owner_q': e['owner_q'],
               'rec': 'Keep the marked reconstruction until a printed source for the value is read; never read it as history.', 'status': 'open', 'source_file': e['source_file']}
        for i, x in enumerate(idx):
            if x['id'] == eid:
                idx[i] = row
                break
        else:
            idx.append(row)
    yield idx_path, idx


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    changed = []
    for rel, fn in patches():
        p = os.path.join(BT, *rel.split('/'))
        d = load(p)
        raw = open(p, encoding='utf-8', newline='').read()
        compact = json.dumps(d, separators=(',', ':'), ensure_ascii=False) == raw      # a compact one-line file (woods-mask.json)
        fmt = None if compact else fmt_of(p)
        before = json.dumps(d, sort_keys=True)
        fn(d)
        if json.dumps(d, sort_keys=True) != before:
            changed.append(rel)
            if not check:
                if compact:
                    with open(p, 'w', encoding='utf-8', newline='') as f:
                        f.write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
                else:
                    dump(p, d, fmt)
    p = os.path.join(BT, 'environment', 'ephemeris_1863.json')
    raw = open(p, encoding='utf-8', newline='').read()
    new = ephemeris_text(raw)
    if new != raw:
        changed.append('environment/ephemeris_1863.json')
        if not check:
            with open(p, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
    for p, content in register_files():
        if isinstance(content, str):
            cur = open(p, encoding='utf-8').read() if os.path.isfile(p) else None
            if cur != content:
                changed.append(os.path.relpath(p, ROOT))
                if not check:
                    with open(p, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(content)
        else:
            cur = load(p)
            if cur != content:
                changed.append(os.path.relpath(p, ROOT))
                if not check:
                    dump(p, content)
    print(('stale: ' if check else 'written: ') + (', '.join(changed) if changed else 'nothing (up to date)'))
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

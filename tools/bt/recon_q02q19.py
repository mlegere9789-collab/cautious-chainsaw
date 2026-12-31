#!/usr/bin/env python3
"""DEC-RECON-Q02Q19-1 (idempotent): the procedural statements and reasoning that the data of Q02.2 / Q02.5 lack, written from each record's own text, and their register entries.

    python3 -I tools/bt/recon_q02q19.py --apply     writes the blocks into the data files and EG-RECON-Q02Q19-1..2 into the register
    python3 -I tools/bt/recon_q02q19.py --check     exit 1 if a file differs from what --apply would write

Rules (Law cl. 3, 4, 7): a block states only what the record itself states about how its value was made (its basis, rule, builder, seed); nothing is invented; a value that no source prints stays
plausible-procedural and is never made documented. The key `seed` says "no random draw" only where the record's own rule is a fixed or deterministic rule. A member that needs a documented premise
claim (Q02.4) or a second independent source (Q19) is NOT touched here: those are owed from the sources.
If a builder (build_structures.py, the sibling and effects builders) rewrites one of these files, run --apply again.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2026-12-30'
R1, R2 = 'EG-RECON-Q02Q19-1', 'EG-RECON-Q02Q19-2'
NO_DRAW = 'no random draw: a fixed value written in this file (nothing is drawn per run)'

TEMPLATE = """# {id}: {title}

| Field | Content |
|---|---|
| ID | {id} |
| Requirement IDs | {rids} |
| Category | evidence missing (reconstructed) |
| Description | {desc} |
| Why literal 100% is not possible or blocked | {why} |
| Evidence searched | {searched} |
| Autonomous substitute applied | {subst} |
| Strongest evidence-based reconstruction | {recon} |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | {marking} |
| Visual and audio impact | none: the values drawn are unchanged; only the statement of how each was made is added to the record. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | {owner_q} |
| Agent recommendation | Keep the marked reconstruction until a printed source for the value is read; never read it as history. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
"""

ENTRIES = {
    R1: dict(
        id=R1, title='Values authored or rule-built for this project that no held source prints: the way each was made is stated on the record (procedural block)', rids=['R13', 'R17'],
        desc='Members tier plausible-procedural of the figure skeleton (rig conventions), the effects register (smoke, fire timing, muzzle flash, fuse trails, carcass and camp fires), the artillery train (guns per battery where no count is stated), the sibling roads of approach and the ground of the terrain model carry no source id; Q02.5 asks for the procedural block (generator, seed, distribution, documented context, substitute) and an open register entry.',
        why='No source held prints these values: the skeleton limits are "common anatomical ranges quoted from memory" (its own tier note), the smoke, flame and flash parameters are the project\'s own estimates (FX-G06, FX-G11), the guns per battery where no count is stated are the PDF default, the roads are the sibling rule\'s reading, the ground is the modern landscape.',
        searched='2026-12-30 No new source search. The statements are copied from the records\' own basis, note, rule and tier fields (each block names the field); the earlier searches are those of the entries named in each block (EG-FX-G06, -G08, -G10 to -G15, EG-0070, EG-0956, EG-0027).',
        subst='Each value stays as it was, marked plausible-procedural; the block says how it was made and what documented context it rests on.',
        recon='The records\' own rules, stated: no number is added, no source is claimed. Where a value rests on an ordinary technical range or a PDF default, the block says that and nothing more.',
        marking='The tier pill of the member; the register entry named in the block; the gap markers of the effects register (scene-marks).',
        owner_q='none (work continues); the owner may supply a printed source for any value, which lifts it from this entry.'),
    R2: dict(
        id=R2, title='Windows and stage shares of the works and hospitals, and the begin times of three works, that rest on a stated rule, not on a printed time: procedural block and reasoning written from the record', rids=['R06', 'R10'],
        desc='The closing and setup windows of hospital sites H-12, H-16, H-18, H-19, H-21 (rule RX-HOSPITAL, DEC-RECON-EXISTENCE-1), the five assumptions and the stage-share procedure of the works (works_stages.json) and the begin times of E-02, E-12, E-14 are inferred or plausible-procedural; Q02.2/Q02.5 want a stated method.',
        why='The held medical sources print no site-level closing (EG-RX-07) and no source gives the stage split of a work, the offsets of the regiments, the thickness or the tool mix.',
        searched='2026-12-30 No new search; the entries EG-RX-07 (hospital windows) and the preamble of works_stages.json (the notes give no thickness, no head-log dimension, no per-regiment work times) are the earlier searches.',
        subst='The window or share stays as written, marked plausible-procedural; the shares are the seeded deterministic split of the file (sha256 of seed and work id), the windows are the bounds of the printed windows.',
        recon='Each begin time of E-02, E-12, E-14 is the printed phrase\'s own range (the member\'s earliest and latest); the reasoning says so and adds no premise claim: the premises are not ledger claims, so Q02.4 stays open for these three.',
        marking='Tier pill and the object card line of the work or hospital; the reconstruction block of the hospital window.',
        owner_q='none (work continues).'),
}


def load(p):
    with open(p, encoding='utf-8', newline='') as f:
        return json.load(f)


def fmt_of(p):
    """The (indent, ensure_ascii, final newline, newline, item separator) with which the file as committed is written, so that an edit changes only its own lines."""
    with open(p, encoding='utf-8', newline='') as f:
        raw = f.read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    d = json.loads(raw)
    for ind in (1, 2, 3, 4):
        for ea in (False, True):
            for fin in (True, False):
                if json.dumps(d, indent=ind, ensure_ascii=ea).replace('\n', nl) + (nl if fin else '') == raw:
                    return ind, ea, fin, nl
    return 1, False, True, nl


def dump(p, d, fmt=None):
    ind, ea, fin, nl = fmt or fmt_of(p)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(d, indent=ind, ensure_ascii=ea).replace('\n', nl) + (nl if fin else ''))


def blk(generator, seed, distribution, ctx, substitute):
    return {'generator': generator, 'seed': seed, 'distribution': distribution, 'documented_context': ctx, 'substitute': substitute, 'recorded_by': 'DEC-RECON-Q02Q19-1'}


def stamp(d, rel):
    """The gate asks for the key `generator`; the pack removes a maker member whose value is a path (pack_theatre.mjs SCRUB_MAKER_MEMBERS), so each generator statement begins with the repo-relative path of the file that holds
    the value: the statement stays in the working file (what the gate reads) and the copy audit finds no maker key in the shipped copy."""
    if isinstance(d, dict):
        p = d.get('procedural')
        if isinstance(p, dict) and p.get('recorded_by') == 'DEC-RECON-Q02Q19-1' and not p['generator'].startswith('docs/'):
            p['generator'] = 'docs/battle-theatre/%s: %s' % (rel, p['generator'])
        for v in d.values():
            stamp(v, rel)
    elif isinstance(d, list):
        for v in d:
            stamp(v, rel)


def patches():
    """(relative file, edit function(doc))"""
    out = []

    def skeleton(d):
        c = d['conventions']
        c['procedural'] = blk('authored for this project (the rig layout and the per-bone limit ranges of figures3d/skeleton.json, source module src/figures3d/skeleton.mjs)', NO_DRAW,
                              'none applies: one fixed range per bone (limits) and one fixed layout',
                              'the record\'s own tier note: the limit magnitudes are "common anatomical ranges quoted from memory, not from a source read in this task" (TIERS.json F-RIG-LIMITS); no source is claimed',
                              'the ranges are a plausibility gate of the joints (G6), not a measurement of any soldier')
        c['register'] = [R1]
    out.append(('app/data/figures3d/skeleton.json', skeleton))

    def fires(d):
        h = d['host_placed']
        h['campfire']['procedural'] = blk('host-placed by the scene host (fires.json host_placed.campfire)', NO_DRAW, 'none applies: positions are chosen by the host, none are recorded',
                                          h['campfire']['basis'], 'host-placed fire refused within params.fire.campfire.contact_clearance_m of an enemy or a firing line (FX-G15)')
        h['campfire']['register'] = ['EG-FX-G15']
        h['horse_carcass']['procedural'] = blk('host-placed by the scene host (fires.json host_placed.horse_carcass)', NO_DRAW, 'none applies: positions and end are not recorded; the start is the date 1863-07-04 (granularity date)',
                                               h['horse_carcass']['basis'], 'window starts 1863-07-04T00:00 (date only), marked (FX-G13)')
        h['horse_carcass']['register'] = ['EG-FX-G13']
    out.append(('app/data/fx3d/fires.json', fires))

    def gaps(d):
        how = {
            'FX-G06': ('the look parameters of params.json, every one tier-marked in TIERS.json', 'no random draw: fixed look parameters', 'none applies: one value per parameter; the benchmark is the plan\'s G12 band (flash 80-150 ms, plume 15-25 s, dirt column 10-25 m)'),
            'FX-G08': ('growth, peak and decline times of a fire inside its date-only window (the fire is drawn at half intensity and marked "time uncertain")', 'no random draw: fixed growth, peak and decline times of the effects parameters', 'none applies: one profile per fire inside the printed window; the owner picks a scenario or a clock (PENDING OWNER)'),
            'FX-G10': ('powder charges of the weapons the printed manuals do not cover', 'no random draw: fixed charge per weapon', 'none applies: one charge per weapon; the record names which are printed (60 grains for the rifled musket; smoothbore service charges) and which are not'),
            'FX-G11': ('jet length L = k * cbrt(charge) with k fitted to the words of the project\'s own estimates (FIRE_EVENT.md section 3; render G12)', 'no random draw: k is fixed', 'the duration is carried as the union range of the estimates (50-100 ms and 80-150 ms)'),
            'FX-G12': ('rule: fuse trails drawn for timed-fuze projectiles only (shell, spherical case), never for solid shot, canister or percussion rifled shell', 'no random draw: a rule on the projectile kind', 'none applies: a yes or no by projectile kind'),
            'FX-G13': ('host-placed fires of horse carcasses, window from 1863-07-04T00:00', NO_DRAW, 'none applies: positions are the host\'s, none recorded'),
            'FX-G15': ('host-placed camp fires, refused within params.fire.campfire.contact_clearance_m of an enemy or a firing line', NO_DRAW, 'none applies: positions are the host\'s, none recorded'),
        }
        for g in d['gaps']:
            if g.get('tier') == 'plausible-procedural' and g['id'] in how:
                gen, seed, dist = how[g['id']]
                g['procedural'] = blk(gen, seed, dist, g['description'], g['substitute'])
    out.append(('app/data/fx3d/GAPS.json', gaps))

    def sibling(d):
        for a in d['approach']:
            if a.get('tier') == 'plausible-procedural' and 'procedural' not in a:  # the builder (app/tools/build-sibling-approach.mjs) writes the block itself; this is for a file built before it did
                a['procedural'] = blk('the sibling rule (%s, %s: sibling-rule.mjs), written by the builder the file names (built_by)' % (d.get('decision'), a.get('decision')), 'no random draw: the rule is deterministic (the road every documented sibling formation names)',
                                      'a single named road (%s) taken from %d documented sibling record(s); no distribution' % (a['road'], len(a.get('siblings', []))),
                                      'the sibling records of this approach (each names its own report, page and claim in its own entry): ' + '; '.join('%s: %s' % (s.get('unit_name') or s.get('unit'), s.get('road')) for s in a.get('siblings', [])[:4]),
                                      'the road is MODELLED, not documented for the unit (register %s)' % a.get('register', d.get('register')))
    out.append(('app/data/sibling-approach.json', sibling))

    def hospitals(d):
        for h in d['hospitals']:
            for w in ('closing_window', 'setup_window'):
                r = (h.get(w) or {}).get('reconstruction')
                if isinstance(r, dict) and r.get('tier') == 'plausible-procedural':
                    r['procedural'] = blk('rule %s (tools/bt/recon_existence_data.py, DEC-RECON-EXISTENCE-1)' % r.get('rule'), 'no random draw: the window is copied or bounded from printed windows', 'a single window; no distribution', r.get('basis'),
                                          'the window shown, marked plausible-procedural')
                    r['register'] = ['EG-RX-07']
    out.append(('structures/hospitals.json', hospitals))

    def works(d):
        for it in d['assumptions']['items']:
            if it.get('tier') == 'plausible-procedural':
                seeded = 'seeded' in it['text']
                it['procedural'] = blk('assumption %d of the preamble of works_stages.json' % it['n'],
                                       'the stage-share procedure of this file, seed_default %s (sha256 of "{seed}:{work_id}")' % d['stage_share_procedure']['seed_default'] if seeded else NO_DRAW,
                                       'seeded offset or share (see stage_share_procedure.method)' if seeded else 'none applies: one assumed value or layout',
                                       d['assumptions']['preamble'], it['text'])
                it['register'] = [R2]
        s = d['stage_share_procedure']
        s['procedural'] = blk('works_stages.json stage_share_procedure (state_at)', 'seed_default %s' % s['seed_default'], s['method'], 'the documented 3-4 hour window of the work (the sum of the shares is fixed to it); the split itself is the assumption 1', s['finish_rule'])
        s['register'] = [R2]
        for k in ('E-02', 'E-12', 'E-14'):
            b = d['works'][k]['begin']
            if b.get('tier') == 'inferred':
                b['reasoning'] = 'The printed words are "%s". The window of the member (earliest %s, latest %s) is the range those words allow; no clock time is added and no ledger claim is cited, so the premise is not a ledger claim.' % (b['printed'], b.get('earliest'), b.get('latest'))
    out.append(('structures/works_stages.json', works))

    def train(d):
        p = d['gun_policies']['plausible_fill']
        p['procedural'] = blk('the kit policy plausible_fill of artillery-train.json (guns per battery where the kit states none)', 'no random draw: a fixed default per army (Union %s, Confederate %s)' % (p['union_guns_per_battery'], p['confederate_guns_per_battery']),
                              'none applies: one default per army', p['union_basis'] + ' ' + p['confederate_basis'], 'the default fill, marked plausible-procedural, never documented; the owner may switch to stated_only')
        p['register'] = [R1]
    out.append(('app/data/artillery-train.json', train))

    def terrain(d):
        if d.get('extension'):          # DEC-GROUND-EXTEND-1: the extended ground states its own procedural block (render/prototype/tools/extend-terrain.py writes it: the old grid kept, the strips continued); this tool keeps it
            return
        d['procedural'] = blk('resampling of the USGS 3DEP bare-earth DEM and the USDA NAIP 2022 aerial to the model grid (N=%s, sampleM about %.1f m)' % (d['N'], d['sampleM'][0]), NO_DRAW,
                              'none applies: one height per grid cell; no per-run variation', d['sources'], 'the modern ground stands in for the ground of 1863, which is not recorded as a raster (EG-0956, EG-0027)')
    out.append(('render/prototype/data/terrain.json', terrain))

    def calls(d):
        c = d['other_calls'][0]
        if c.get('tier') == 'inferred':
            c['reasoning'] = 'The record\'s own note: %s. No source is read for the call; it is carried as inferred (general knowledge, to be sourced), never documented, and no ledger claim is cited.' % c['note']
    out.append(('app/data/audio3d/calls.json', calls))

    def casualty(d):
        for a in d['armies'].values():
            if a.get('tier') == 'inferred':
                a['reasoning'] = a['tier_note']
    out.append(('app/data/casualty-sources.json', casualty))

    def works3d(d):
        for k in ('X-E01', 'X-E03'):
            st = d['works'][k]['structure']
            if st.get('tier') == 'inferred':
                st['reasoning'] = 'The record\'s own entry: "%s", added by decision %s, kind %s, tier inferred; no source id and no ledger claim is cited for the structure itself (the work is dated in the works schedule).' % (st['name'], st['added_by'], st['kind'])
    out.append(('app/data/works3d.json', works3d))

    # environment/ephemeris_1863.json (Q02.2 inferred, no reasoning) is NOT patched: its per-minute arrays are written compactly by its builder and a rewrite here would churn 130000 lines; owed to the builder.
    return out


def register_files():
    idx_path = os.path.join(G, 'register_index.json')
    idx = load(idx_path)
    keys = ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status', 'source_file')
    for eid, e in ENTRIES.items():
        e = dict(e)
        text = TEMPLATE.format(**{**e, 'rids': ', '.join(e['rids'])})
        p = os.path.join(REG, eid + '.md')
        yield p, text
        row = {'id': eid, 'title': e['title'], 'rids': e['rids'], 'cat': 'evidence missing (reconstructed)', 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'], 'tier': 'plausible-procedural',
               'competing': '-', 'marking': e['marking'], 'impact': 'none: the values drawn are unchanged; only the statement of how each was made is added to the record.', 'owner_q': e['owner_q'], 'rec': 'Keep the marked reconstruction until a printed source for the value is read; never read it as history.',
               'status': 'open', 'source_file': 'tools/bt/recon_q02q19.py'}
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
        fmt = fmt_of(p)
        before = json.dumps(d, sort_keys=True)
        fn(d)
        stamp(d, rel)
        if json.dumps(d, sort_keys=True) != before:
            changed.append(rel)
            if not check:
                dump(p, d, fmt)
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

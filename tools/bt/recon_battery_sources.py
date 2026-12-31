#!/usr/bin/env python3
"""DEC-RECON-Q02Q19-3 (idempotent): the artillery batteries of kit/artillery_batteries.json that are printed `documented` on Stone Sentinels or Wikipedia keys alone (Q02.8, Q19.5, Law cl. 4).

    python3 -I tools/bt/recon_battery_sources.py --apply     writes the second source keys and the lowered tiers
    python3 -I tools/bt/recon_battery_sources.py --check     exit 1 if a file differs from what --apply would write

A battery record is `documented` only if a non-lead source supports exactly what the record states. The held verified table (kit/verified_batteries.json, lines that cite an Official Records report id)
is read for each record that is documented on weak keys alone (every key a Stone Sentinels `SS-` page, a Wikipedia page, or a table entry marked weak or of a blog, forum or wiki class):
  * guns_status "stated" and a documented, non-shared gun line of the verified table whose total equals the record's own gun total (sum of its `guns` counts): the record takes the report id of that
    line as a source key (`source_keys`), and `second_source` says which statement it supports (the stated gun count), at which date, and by which evidence ids. Only an `OR27-` report id is taken.
  * every other record (no gun count stated, or the held lines give a different, inferred or shared figure): the record is LOWERED to `inferred` (never raised), the printed tier kept in
    `tier_printed_before`, the reason in `tier_reason`, and `weak_source` is set true. The reason names what the held Official Records lines do support (the designation and place of the battery
    in the army's organization, its commander) so that a later second reading can lift the record; they are not copied in as keys because they do not support the record's own wording of its parent or its guns.
The same rule is applied to the formations of kit/cavalry_units.json that are printed `documented` on weak keys alone: a formation takes the OR27- report ids of the held verified order of battle (kit/verified_oob.json) only
where the unit it names (an explicit table below) has a documented presence line and a documented commander line whose surname is in the formation's own name and whose parent is the unit the formation's parent names;
those keys support the designation, the commander and the parent formation, not the record's `note` text (`second_source.not_covered` says so). The other formations are lowered.
No tier is raised, no value is changed, no key is added that does not support the stated count. The source table of artillery_batteries.json gains an entry for each report id taken (the kit's Source
Manifest copy follows by recon_kit_sources_union.py). If build_kit_data.py rewrites the file, run --apply again, then recon_kit_sources_union.py --apply."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recon_q02q19 import load, dump, fmt_of  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
KIT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit')
DEC = 'DEC-RECON-Q02Q19-3'
WEAK_CLASSES = {'wikipedia', 'forum', 'blog', 'auction', 'wiki_other', 'reenactor'}


def is_weak(key, tables):
    if key.startswith(('SS-', 'Wiki-')):
        return True
    for t in tables:
        s = (t or {}).get(key)
        if s:
            return bool(s.get('weak')) or s.get('class') in WEAK_CLASSES
    return False


def weak_only(rec, tables):
    ks = rec.get('source_keys') or []
    return rec.get('tier') == 'documented' and bool(ks) and all(is_weak(k, tables) for k in ks)


def report_label(r):
    return 'Official Records, Series I, vol. 27, part %d, report %s: %s (printed pages %s to %s)' % (r['part'], r['report_no'], r.get('body_title') or r.get('toc_text'), r.get('start_page'), r.get('end_page'))


def _readers(kit_dir):
    kit = kit_dir or KIT
    vb = load(os.path.join(kit, 'verified_batteries.json'))['batteries']
    vo = load(os.path.join(kit, 'verified_oob.json'))['units']
    idx = {r['id']: r for r in load(os.path.join(os.path.dirname(kit), 'library', 'or27_index.json'))['records']}
    return vb, vo, idx


def apply_batteries(ab, ks_sources, vb, vo, idx):
    """in place on the loaded table `ab`; returns (taken, lowered)"""
    tables = (ab.get('sources'), ks_sources)
    by_kit = {}
    for vid, x in vb.items():
        for k in x.get('kit_ids', []):
            by_kit.setdefault(k, []).append(x)
    oob_by_kit = {}
    for uid, u in vo.items():
        for k in u.get('kit_ids', []):
            oob_by_kit.setdefault(k, []).append(u)
    taken, lowered = [], []

    def held_presence(kid):
        out = []
        for u in oob_by_kit.get(kid, []):
            p = u.get('presence') or {}
            if p.get('tier') == 'documented':
                for c in p.get('cite') or []:
                    if str(c.get('report_id') or '').startswith('OR27-'):
                        out.append('%s (printed p. %s)' % (c['report_id'], c.get('printed_page')))
            for c in u.get('commanders') or []:
                if c.get('tier') == 'documented' and str((c.get('cite') or {}).get('report_id') or '').startswith('OR27-'):
                    out.append('commander %s: %s' % (c['name'], c['cite']['report_id']))
        return sorted(set(out))

    for kid, b in ab['batteries'].items():
        if not weak_only(b, tables):
            continue
        lines = []
        if b.get('guns_status') == 'stated' and b.get('guns'):
            tot = sum(g['count'] for g in b['guns'])
            for x in by_kit.get(kid, []):
                for g in x.get('guns', []):
                    rid = str((g.get('cite') or {}).get('report_id') or '')
                    if g.get('tier') == 'documented' and g.get('total') == tot and not g.get('shared_with') and rid.startswith('OR27-') and rid in idx:
                        lines.append((rid, g.get('as_of'), (g.get('evidence_ids') or [None])[0]))
        if lines:
            rids = []
            for rid, _a, _e in lines:
                if rid not in rids:
                    rids.append(rid)
            b['source_keys'] = list(b['source_keys']) + [r for r in rids if r not in b['source_keys']]
            b['second_source'] = {'keys': rids, 'supports': 'the stated gun count (%d guns), as the report prints it' % tot,
                                  'lines': ['%s, as of %s, evidence %s' % l for l in sorted(set(lines))],
                                  'basis': 'a documented, non-shared gun line of kit/verified_batteries.json whose total equals this record\'s own gun total; the keys support that count only, not the wording of the parent', 'recorded_by': DEC}
            for rid in rids:
                ab.setdefault('sources', {})[rid] = {'label': report_label(idx[rid]), 'url': None, 'class': 'primary_report', 'weak': False,
                                                     'origin': 'kit/verified_batteries.json: the report id of a documented gun line (%s)' % DEC, 'claim_support_verified': False}
            taken.append(kid)
        else:
            held = held_presence(kid)
            why = ('lowered from documented: every source key is a Stone Sentinels or Wikipedia page, which the product treats as weak or lead (Law cl. 4: nothing is documented on a lead or weak source); %s; %s; %s'
                   % ('the record states %s guns' % sum(g['count'] for g in b['guns']) if b.get('guns_status') == 'stated' and b.get('guns') else 'the record states no gun count (guns_status %s)' % b.get('guns_status'),
                      'no documented, non-shared gun line of the held verified table equals it' if b.get('guns_status') == 'stated' else 'no held Official Records line supports the record\'s wording of its parent',
                      ('the held Official Records lines support only the battery\'s designation, place in the organization and commander: ' + '; '.join(held)) if held else 'no documented Official Records line for the battery\'s presence is held in the verified order of battle')
                   + '; ' + DEC)
            b['tier_printed_before'] = 'documented'
            b['tier'] = 'inferred'
            b['tier_reason'] = why
            b['weak_source'] = True
            lowered.append(kid)
    # the one presence member of units that rests on a weak key alone
    for uid, u in ab['units'].items():
        p = u.get('presence')
        if isinstance(p, dict) and weak_only(p, tables):
            p['tier_printed_before'] = 'documented'
            p['tier'] = 'inferred'
            p['tier_reason'] = 'lowered from documented: its only source key is a Stone Sentinels page, which the product treats as weak (Law cl. 4); no Official Records line for this battery\'s absence from the field is held in the verified table; ' + DEC
            p['weak_source'] = True
            lowered.append(uid + '.presence')
    return taken, lowered


def run(kit_dir=None):
    kit = kit_dir or KIT
    ab_p = os.path.join(kit, 'artillery_batteries.json')
    ab = load(ab_p)
    ks = load(os.path.join(kit, 'kit_specs.json'))
    vb, vo, idx = _readers(kit_dir)
    taken, lowered = apply_batteries(ab, ks.get('sources'), vb, vo, idx)
    return ab_p, ab, taken, lowered


CAV_MAP = {'CAVDIV.1': 'us-cav-1d', 'CAVBDE.1.1': 'us-cav-1d-gamble', 'CAVBDE.1.2': 'us-cav-1d-devin', 'CAVBDE.1.R': 'us-cav-1d-merritt', 'CAVDIV.2': 'us-cav-2d', 'CAVBDE.2.1': 'us-cav-2d-mcintosh',
           'CAVBDE.2.2': 'us-cav-2d-huey', 'CAVBDE.2.3': 'us-cav-2d-gregg', 'CAVDIV.3': 'us-cav-3d', 'CAVBDE.3.1': 'us-cav-3d-farnsworth', 'CAVBDE.3.M': 'us-cav-3d-custer', 'CSCAV.STUART': 'cs-cav-div'}


def apply_cavalry(cu, ks_sources, vo, idx):
    """in place on the loaded table `cu`; returns (taken, lowered)"""
    tables = (cu.get('sources'), ks_sources)
    taken, lowered = [], []
    for f in cu['formations']:
        if not weak_only(f, tables):
            continue
        uid = CAV_MAP.get(f['id'])
        u = vo.get(uid) if uid else None
        why_not = None
        keys = []
        if not u:
            why_not = 'no unit of the held verified order of battle is the same formation (a battery or a group of batteries)'
        else:
            pres = u.get('presence') or {}
            cmd = (u.get('commanders') or [{}])[0]
            prid = [str(c.get('report_id') or '') for c in (pres.get('cite') or [])]
            crid = str((cmd.get('cite') or {}).get('report_id') or '')
            sur = (cmd.get('name') or '').replace(',', ' ').split()[-1:] or ['']
            par_ok = True
            if f.get('parent'):
                par_ok = vo.get(CAV_MAP.get(f['parent'], ''), None) is not None and u.get('parent') == CAV_MAP.get(f['parent'])
            if pres.get('tier') != 'documented' or not prid or not all(r.startswith('OR27-') and r in idx for r in prid):
                why_not = 'the held order of battle has no documented Official Records presence line for it'
            elif cmd.get('tier') != 'documented' or not (crid.startswith('OR27-') and crid in idx):
                why_not = 'the held order of battle has no documented Official Records commander line for it'
            elif sur[0].lower() not in f['name'].lower():
                why_not = 'the documented commander (%s) is not the commander the record names' % cmd.get('name')
            elif not par_ok:
                why_not = 'the parent formation of the record is not the parent of the unit in the held order of battle'
            else:
                keys = []
                for r in prid + [crid]:
                    if r not in keys:
                        keys.append(r)
        if keys:
            f['source_keys'] = list(f['source_keys']) + [k for k in keys if k not in f['source_keys']]
            f['second_source'] = {'keys': keys, 'supports': 'the formation\'s designation, its commander (%s) and its parent formation, as the army\'s organization prints them' % (u['commanders'][0]['name']),
                                  'unit': uid, 'not_covered': 'the record\'s `note` text and any date of assignment in it rest on the earlier keys only',
                                  'basis': 'a documented presence line and a documented commander line of kit/verified_oob.json with an OR27- report id; the surname of the commander is in the record\'s own name', 'recorded_by': DEC}
            for r in keys:
                cu.setdefault('sources', {})[r] = {'label': report_label(idx[r]), 'url': None, 'class': 'primary_report', 'weak': False,
                                                   'origin': 'kit/verified_oob.json: the report id of a documented presence or commander line (%s)' % DEC, 'claim_support_verified': False}
            taken.append(f['id'])
        else:
            f['tier_printed_before'] = 'documented'
            f['tier'] = 'inferred'
            f['tier_reason'] = ('lowered from documented: every source key is a Wikipedia, Stone Sentinels or similar page that the product treats as weak or lead (Law cl. 4: nothing is documented on a lead or weak source); %s; %s'
                                % (why_not, DEC))
            f['weak_source'] = True
            lowered.append(f['id'])
    return taken, lowered


def run_cavalry(kit_dir=None):
    kit = kit_dir or KIT
    cu_p = os.path.join(kit, 'cavalry_units.json')
    cu = load(cu_p)
    ks = load(os.path.join(kit, 'kit_specs.json'))
    _vb, vo, idx = _readers(kit_dir)
    taken, lowered = apply_cavalry(cu, ks.get('sources'), vo, idx)
    return cu_p, cu, taken, lowered


def apply_to_built(artillery, cavalry, ks_sources, kit_dir=None):
    """for build_kit_data.build_tables: the same rule on the freshly built tables (a build then equals the committed files)"""
    vb, vo, idx = _readers(kit_dir)
    apply_batteries(artillery, ks_sources, vb, vo, idx)
    apply_cavalry(cavalry, ks_sources, vo, idx)


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    stale, msgs = False, []
    for fn, what in ((run, 'batteries'), (run_cavalry, 'cavalry formations')):
        p, d, taken, lowered = fn()
        cur = load(p)
        if json.dumps(cur, sort_keys=True) == json.dumps(d, sort_keys=True):
            continue
        stale = True
        if not check:
            dump(p, d, fmt_of(p))
        msgs.append('%s: %d take a second key, %d lowered to inferred' % (what, len(taken), len(lowered)))
    if not stale:
        print('nothing (up to date)')
        return 0
    print(('stale: ' if check else 'written: ') + '; '.join(msgs))
    return 1 if check else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Re-stamps the gap searches of the kit evidence for the kit records that became units of the roster (DEC-RECON-ROSTER-1).

    python3 -I tools/bt/roster_restamp_gaps.py [--check]

A `not_found` gap line carries `scope.sig` (and `scope.precision.sig`), hashes of the unit ids, the field terms and the engine that searched; the record of the searches
(GOVERNANCE/horde/ws-kit/gap-search-record.json.gz) holds the same sigs and the passages read, keyed by unit id. `tools/bt/roster_rekey_evidence.py` changed the unit id of 70 such lines from a
kit id (CS.ART.Morris) to the roster id of the same unit. The SEARCH is not run again: it ran over the names of the unit, and this tool refuses to re-stamp a gap whose term list (`unit_terms`, the
names the search used) is not exactly the term list of the units as they stand now (the roster unit carries the name of the kit record, so the terms are the same). What changes is only the id in the
hashes, in the keys of the passages and in their `unit_id`; no verdict, offset, count or source of the record changes. A gap whose terms differ stays as it is and is reported (exit 1): it needs the
search run again (tools/bt/kit_gap_search.py, kit_gap_search2.py). Idempotent. `--check` exits 1 when a stamp is not the one of the gap as it stands.
"""
import glob, gzip, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import roster_rekey_evidence as RK  # noqa: E402
import kit_evidence_lib as K  # noqa: E402
import kit_gap_search as G1  # noqa: E402
import kit_gap_search2 as G2  # noqa: E402

REC = os.path.join(K.BT, 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')


def main(argv):
    to = RK.mapping()
    back = {}
    for k, v in to.items():
        back.setdefault(v, k)
    check = '--check' in argv
    rec = json.load(gzip.open(REC, 'rt', encoding='utf-8'))
    units = G1.all_units()
    changed_lines, bad, stale = 0, [], 0
    for fn in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        if fn.endswith('examples.jsonl'):
            continue
        out, dirty = [], False
        for line in open(fn, encoding='utf-8'):
            new = line
            if '"scope"' in line:
                o = json.loads(line)
                ids = G1.gap_units(o)
                if o.get('type') == 'gap' and o.get('result') == 'not_found' and any(i in back for i in ids):
                    sc = o['scope']
                    terms = sorted({t for u in ids for t in G1.unit_term_list(units.get(u) or {}, units)})
                    if sorted(sc.get('unit_terms') or []) != terms:
                        bad.append('%s: unit_terms differ from the names of the units now (%s)' % (o['id'], [t for t in terms if t not in (sc.get('unit_terms') or [])][:3]))
                        out.append(line)
                        continue
                    want = G1.gap_sig(o)
                    pv = sc.get('precision')
                    want2 = G2.gap_sig2(o, pv['index']) if isinstance(pv, dict) else None
                    if sc.get('sig') != want or (pv and pv.get('sig') != want2):
                        stale += 1
                        if not check:
                            sc['sig'] = want
                            if isinstance(pv, dict):
                                pv['sig'] = want2
                            new = json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n'
                            json.loads(new)
                            dirty = True
                            changed_lines += 1
                        # the record
                        r = rec['gaps'].get(o['id'])
                        if r is not None and not check:
                            r['sig'] = want
                        if isinstance(pv, dict) and not check:
                            pg = rec['precision']['gaps'].get(o['id'])
                            if pg is not None:
                                pg['sig'] = want2
            out.append(new)
        if dirty:
            with open(fn, 'w', encoding='utf-8', newline='\n') as f:
                f.writelines(out)
    # the keys and unit ids of the passages of the record
    n = 0
    for gid, v in rec['gaps'].items():
        for p in v.get('passages') or []:
            if p.get('unit_id') in to:
                n += 1
                if not check:
                    p['unit_id'] = to[p['unit_id']]
    pp = rec['precision']['passages']
    newp = {}
    for ck, v in pp.items():
        uid, _, h = ck.partition('|')
        if uid in to:
            n += 1
            ck = '%s|%s' % (to[uid], h) if not check else ck
            if v.get('unit_id') in to and not check:
                v = dict(v, unit_id=to[v['unit_id']])
        newp[ck] = v
    if not check:
        rec['precision']['passages'] = newp
        for gid, v in rec['precision']['gaps'].items():
            v['passages'] = [('%s|%s' % (to[c.partition('|')[0]], c.partition('|')[2]) if c.partition('|')[0] in to else c) for c in v.get('passages') or []]
        with gzip.GzipFile(REC, 'wb', mtime=0) as fb:
            fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))
    for b in bad:
        sys.stderr.write(b + '\n')
    print('roster_restamp_gaps: %d gap line(s) %s, %d passage entries re-keyed, %d gap(s) with other terms' % (stale, 'stale' if check else 're-stamped', n, len(bad)))
    return 1 if (bad or (check and stale)) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

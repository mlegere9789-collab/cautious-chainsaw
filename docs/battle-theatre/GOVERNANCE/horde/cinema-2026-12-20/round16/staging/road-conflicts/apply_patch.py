#!/usr/bin/env python3
"""Applies the road-conflict data of Phase B (DEC-CIN16-ENGINE-1; DEC-CIN16-ROADS-1, -2, -3) to the KEYED files of a tree. The engine that reads it is in the source (placement.mjs, real.mjs, scenario-defaults.mjs, data.mjs,
build-claim-placement.mjs, sibling-rule.mjs, q456_lib.mjs); this script writes only data:

    python3 -I apply_patch.py [--root DIR]            DRY RUN (default): what would be appended / merged; writes nothing
    python3 -I apply_patch.py [--root DIR] --apply    1. history/positions/positions_D.jsonl: appends the four ledger rows (Pendleton OR27-2-R428 p. 349 and Brown OR27-2-R468 p. 456, one per reserve battalion;
                                                         read on the held OCR and then on the scan (ledger-scan-read.jsonl): Pendleton passed_full_read, Brown corrected (page 456, not 456-458), with the words of the read in fidelity_note)
                                                      2. app/data/claim-curation.json: adds the key `road_conflicts` (CF-ROAD-2C-RESERVE, CF-ROAD-2C-JONES; indent 1, CRLF, final CRLF) and the two Pendleton claims to `approach_exclude`
                                                      3. app/data/approach-review.json: removes the `for_owner` row of PD-2c-early-jones-05 (Jones' battalion is no open gap: its road is CF-ROAD-2C-JONES)
                                                      4. app/data/sibling-review.json: adds the keys `own_route_formations` (us-cav-3d, us-cav-art: the rule never draws them from a sibling road) and
                                                         `nearest_formation_corroborated` (us-cav-1d: the one division whose single documented sub-formation record is corroborated by the division's own reports)
Every step is idempotent (a second run says ALREADY) and refuses to write a file that does not serialise back to itself byte for byte (so no other line is rewritten). The derived files (placement-claims.json,
claim-dispositions.json, sibling-approach.json, reconstructions.json, the audits, the notes) are rebuilt by the derived builders of freeze_apply.py step 7, not here."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
LEDGER = os.path.join(BT, 'history', 'positions', 'positions_D.jsonl')
CURATION = os.path.join(BT, 'app', 'data', 'claim-curation.json')
REVIEW = os.path.join(BT, 'app', 'data', 'sibling-review.json')
APPROACH_REVIEW = os.path.join(BT, 'app', 'data', 'approach-review.json')
FOR_OWNER_DONE = ['PD-2c-early-jones-05']          # a question for the owner that the road conflict now carries as a scenario (DEC-CIN16-ROADS-2): the claim is in CF-ROAD-2C-JONES with its page and words


def load(name):
    return json.load(open(os.path.join(HERE, name), encoding='utf-8'))


def ledger():
    raw = open(LEDGER, 'rb').read().decode('utf-8')
    have = {json.loads(l)['claim_id']: json.loads(l) for l in raw.split('\n') if l.strip()}
    new = [json.loads(l) for l in open(os.path.join(HERE, 'positions_D.rows.jsonl'), encoding='utf-8').read().split('\n') if l.strip()]
    todo = []
    for r in new:
        if r['claim_id'] in have:
            if have[r['claim_id']] != r:
                print('PROBLEM  %s exists in positions_D.jsonl and differs' % r['claim_id'])
                return None, 1
            print('ALREADY  ledger row %s' % r['claim_id'])
        else:
            todo.append(r)
            print('APPEND   ledger row %s (%s)' % (r['claim_id'], r['unit_id']))
    if not todo:
        return None, 0
    if raw and not raw.endswith('\n'):
        print('PROBLEM  positions_D.jsonl does not end with a newline')
        return None, 1
    return raw + ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in todo), 0


def keyed(path, key, value, crlf_final):
    raw = open(path, 'rb').read().decode('utf-8')
    doc = json.loads(raw)
    form = json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + ('\r\n' if crlf_final else '')
    if form != raw:
        print('PROBLEM  %s does not serialise back to itself (indent 1, CRLF%s): the script would rewrite other lines' % (os.path.basename(path), ', final CRLF' if crlf_final else ''))
        return None, 1
    if key in doc:
        if doc[key] == value:
            print('ALREADY  %s key %s' % (os.path.basename(path), key))
            return None, 0
        print('PROBLEM  %s key %s exists and differs' % (os.path.basename(path), key))
        return None, 1
    doc[key] = value
    print('ADD      %s key %s' % (os.path.basename(path), key))
    return json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + ('\r\n' if crlf_final else ''), 0


def main():
    jobs, rc = [], 0
    for path, (text, r) in [(LEDGER, ledger()),
                            (CURATION, keyed(CURATION, 'road_conflicts', load('curation.road_conflicts.json'), True))]:
        rc = rc or r
        if text is not None:
            jobs.append((path, text))
    # the two Pendleton claims name a road in their printed words and sit on an open line: each needs its reason in approach_exclude (the audit refuses a claim that names a road and has none)
    raw = open(CURATION, 'rb').read().decode('utf-8')
    cdoc = json.loads(raw)
    add = {k: v for k, v in load('curation.approach_exclude.json').items() if k not in cdoc['approach_exclude']}
    for k, v in load('curation.approach_exclude.json').items():
        if k in cdoc['approach_exclude'] and cdoc['approach_exclude'][k] != v:
            print('PROBLEM  claim-curation.json approach_exclude %s exists and differs' % k)
            rc = 1
        elif k in cdoc['approach_exclude']:
            print('ALREADY  claim-curation.json approach_exclude %s' % k)
    if add and not rc:
        for p_, t_ in list(jobs):
            if p_ == CURATION:                                # the road_conflicts job above wrote the same file: merge into its text
                cdoc = json.loads(t_)
                jobs.remove((p_, t_))
        cdoc['approach_exclude'].update(add)
        for k in add:
            print('ADD      claim-curation.json approach_exclude %s' % k)
        jobs.append((CURATION, json.dumps(cdoc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + '\r\n'))
    # approach-review.json for_owner lists the claims that came closest and wait for an owner decision about an open gap (tests/claims.test.mjs: each names a unit with open leaves under it); Jones' battalion is no open gap now
    raw = open(APPROACH_REVIEW, 'rb').read().decode('utf-8')
    adoc = json.loads(raw)
    if json.dumps(adoc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + '\r\n' != raw:
        print('PROBLEM  approach-review.json does not serialise back to itself (indent 1, CRLF, final CRLF)')
        rc = 1
    else:
        gone = [o for o in adoc['for_owner'] if o['claim'] in FOR_OWNER_DONE]
        if gone and not rc:
            adoc['for_owner'] = [o for o in adoc['for_owner'] if o['claim'] not in FOR_OWNER_DONE]
            jobs.append((APPROACH_REVIEW, json.dumps(adoc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + '\r\n'))
            print('REMOVE   approach-review.json for_owner %s' % ', '.join(o['claim'] for o in gone))
        elif not gone:
            print('ALREADY  approach-review.json for_owner has none of %s' % ', '.join(FOR_OWNER_DONE))
    keys = load('sibling-review.keys.json')                  # two keys of one file: the second reads what the first would write
    raw = open(REVIEW, 'rb').read().decode('utf-8')
    doc = json.loads(raw)
    form = json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n')
    if form != raw:
        print('PROBLEM  sibling-review.json does not serialise back to itself (indent 1, CRLF): the script would rewrite other lines')
        rc = 1
    else:
        changed = False
        for k, v in keys.items():
            if k in doc:
                if doc[k] == v:
                    print('ALREADY  sibling-review.json key %s' % k)
                else:
                    print('PROBLEM  sibling-review.json key %s exists and differs' % k)
                    rc = 1
            else:
                doc[k] = v
                changed = True
                print('ADD      sibling-review.json key %s' % k)
        if changed and not rc:
            jobs.append((REVIEW, json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n')))
    if rc:
        print('NOT written')
        return 1
    if not APPLY:
        print('DRY RUN (use --apply)')
        return 0
    for path, text in jobs:
        open(path, 'w', encoding='utf-8', newline='').write(text)
        print('written: %s' % os.path.relpath(path, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())

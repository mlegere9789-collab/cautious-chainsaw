#!/usr/bin/env python3
"""Applies the R16-6 route bundle that is data plus a rule (DEC-CIN16-ROUTES-1, -3; DEC-CIN16-ROADS-1) to the KEYED files. Written in the freeze rehearsal (round16/FREEZE-REHEARSAL.md):
the bundle had a README and no script. Run it only in the coordinator's frozen commit.

    python3 -I apply_patch.py                    DRY RUN (default): what would be merged / patched; writes nothing
    python3 -I apply_patch.py --apply            1. merges the five rows of sibling-review-patch.json into app/data/sibling-review.json "claims" (the file's own form: indent 1, CRLF, no final newline); four are new,
                                                    POS-E-US-CAV-1D-003 REPLACES the row 'unplaceable' (earlier march) and its reason in app/data/claim-curation.json approach_exclude is rewritten to match
                                                 2. git apply sibling-rule-nearest-formation.patch (app/tools/sibling-rule.mjs) and approach-audit-text.patch (app/tools/approach-audit.mjs: its hand-written
                                                    paragraphs said Johnson's division stays open and counted the drawn units by two corps; written in the rehearsal)
    python3 -I apply_patch.py --apply --rebuild  also runs the sibling builders IN THIS ORDER: build-sibling-approach.mjs (the three Johnson records are AP-52 to AP-54), build-reconstructions.mjs (it numbers its own
                                                 records after the highest sibling id: Pickett's move from AP-52..54 to AP-55..57; nothing else cites those ids), approach-audit.mjs (APPROACH-AUDIT.md), history-notes.mjs (HISTORY-LAYER-NOTES.md).
                                                 freeze_apply.py does NOT use --rebuild: it runs ALL derived builders once, after every data edit (build-gazetteer.mjs and build-claim-placement.mjs must run first)
    python3 -I apply_patch.py --verify           reads app/data/sibling-approach.json and checks the decisions (see below); exit 1 on a failure
    python3 -I apply_patch.py --root DIR ...     use DIR as the repository root (to rehearse on a copy)

--verify codifies the review of the rule patch against DEC-CIN16-ROADS-1: the nine cavalry units (us-cav-3d-farnsworth-5ny/-18pa/-1vt/-1wv, us-cav-3d-custer-1mi/-5mi/-6mi/-7mi, us-cav-art) must NOT be
'drawn' by a corps sibling road, the 17 units of Johnson's division (DEC-CIN16-ROUTES-1) must be, and no approach record id may repeat across sibling-approach.json and reconstructions.json.
Not done here (not data a script may write): the draft ledger and curation rows of eleventh-corps-horner.json and first-cavalry-division.json (they need HOWARD-1907 / BACH-STORY-1904 registered as ledger sources
and the phrase checkers of build-claim-placement.mjs; see FREEZE-REHEARSAL.md), the register entries, the decision text."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY, REBUILD, VERIFY = '--apply' in sys.argv, '--rebuild' in sys.argv, '--verify' in sys.argv
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
REVIEW = os.path.join(BT, 'app', 'data', 'sibling-review.json')
CAVALRY_NOT_DRAWN = ['us-cav-3d-farnsworth-5ny', 'us-cav-3d-farnsworth-18pa', 'us-cav-3d-farnsworth-1vt', 'us-cav-3d-farnsworth-1wv',
                     'us-cav-3d-custer-1mi', 'us-cav-3d-custer-5mi', 'us-cav-3d-custer-6mi', 'us-cav-3d-custer-7mi', 'us-cav-art']
PATCHES = ['sibling-rule-nearest-formation.patch', 'approach-audit-text.patch']
CURATION = os.path.join(BT, 'app', 'data', 'claim-curation.json')
# rows of the patch that REPLACE an existing row (DEC-CIN16-ROUTES-3: Hunt's Boonsboro and Fairfield route is the march of 29 June, an earlier march, not "unplaceable"): key -> the class the file must hold now.
# A merge that finds a different row under any other key is an error (found in the rehearsal: the bundle treated every key as new and stopped on this one).
REPLACES = {'POS-E-US-CAV-1D-003': 'unplaceable'}
CURATION_KEY = 'POS-E-US-CAV-1D-003'
CURATION_OLD = 'the roads printed are the Boonsboro and Fairfield route up the Cumberland valley (Hunt, BL3)'     # start of the text now in approach_exclude


def git_apply(name, check_only):
    p = os.path.join(HERE, name)
    fwd = subprocess.run(['git', 'apply', '--check', '-p1', p], cwd=ROOT, capture_output=True, text=True)
    if fwd.returncode == 0:
        if not check_only:
            r = subprocess.run(['git', 'apply', '-p1', p], cwd=ROOT, capture_output=True, text=True)
            return 'APPLIED' if r.returncode == 0 else 'ERROR ' + r.stderr[:200]
        return 'APPLY'
    rev = subprocess.run(['git', 'apply', '--check', '-R', '-p1', p], cwd=ROOT, capture_output=True, text=True)
    return 'ALREADY' if rev.returncode == 0 else 'ERROR ' + fwd.stderr[:200].replace('\n', ' ')


def merge_review():
    raw = open(REVIEW, 'rb').read().decode('utf-8')
    doc = json.loads(raw)
    crlf = '\r\n' in raw
    form = json.dumps(doc, indent=1, ensure_ascii=False)
    form = form.replace('\n', '\r\n') if crlf else form
    if form != raw:
        print('PROBLEM  sibling-review.json does not serialise back to itself: the script would rewrite other lines')
        return None, 1
    patch = json.load(open(os.path.join(HERE, 'sibling-review-patch.json'), encoding='utf-8'))['claims']
    add, same, bad = [], 0, 0
    for k, v in patch.items():
        if k in doc['claims']:
            if doc['claims'][k] == v:
                same += 1
                print('ALREADY  %s' % k)
            elif REPLACES.get(k) == doc['claims'][k].get('class'):
                add.append(k)
                print('REPLACE  %s (%s -> %s)' % (k, doc['claims'][k].get('class'), v.get('class')))
            else:
                bad += 1
                print('PROBLEM  %s exists and differs' % k)
        else:
            add.append(k)
            print('MERGE    %s (%s)' % (k, v.get('class')))
    if bad:
        return None, 1
    for k in add:
        doc['claims'][k] = patch[k]
    out = json.dumps(doc, indent=1, ensure_ascii=False)
    return (out.replace('\n', '\r\n') if crlf else out), 0


def curation_text(patch_note):
    """The reason of POS-E-US-CAV-1D-003 in claim-curation.json approach_exclude, rewritten from "siblings disagree" to "an earlier march" (first-cavalry-division.json application.claims_to_reclassify_in_sibling_review):
    the first sentence of the review note, which carries the sources (Hunt BL3 p. 272; OR27-1 R007 p. 144, R337 p. 926, R339 p. 938)."""
    return 'an earlier march (29 June), not a second road of approach: ' + patch_note.split('Read in full (round 16, R16-6): ', 1)[1]


def merge_curation(patch_note):
    raw = open(CURATION, 'rb').read().decode('utf-8')
    doc = json.loads(raw)
    if json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + '\r\n' != raw:
        print('PROBLEM  claim-curation.json does not serialise back to itself (indent 1, CRLF, final CRLF)')
        return None, 1
    cur, new = doc['approach_exclude'].get(CURATION_KEY), curation_text(patch_note)
    if cur == new:
        print('ALREADY  claim-curation.json approach_exclude %s' % CURATION_KEY)
        return None, 0
    if not (cur or '').startswith(CURATION_OLD):
        print('PROBLEM  approach_exclude %s holds text the patch does not know: %s' % (CURATION_KEY, (cur or '')[:80]))
        return None, 1
    print('REWRITE  claim-curation.json approach_exclude %s' % CURATION_KEY)
    doc['approach_exclude'][CURATION_KEY] = new
    return json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', '\r\n') + '\r\n', 0


def verify():
    sa = json.load(open(os.path.join(BT, 'app', 'data', 'sibling-approach.json'), encoding='utf-8'))
    rec = json.load(open(os.path.join(BT, 'app', 'data', 'reconstructions.json'), encoding='utf-8'))
    bad = 0
    for u in CAVALRY_NOT_DRAWN:
        v = sa['leaves'].get(u)
        ok = v is not None and v['status'] != 'drawn'
        bad += 0 if ok else 1
        print('%-4s %-28s %s' % ('ok' if ok else 'FAIL', u, (v or {}).get('code', 'MISSING')))
    jo = [u for u in sa['leaves'] if u.startswith('cs-2c-johnson-') and sa['leaves'][u]['status'] == 'drawn']
    print('Johnson division leaves drawn: %d (DEC-CIN16-ROUTES-1 expects 17)' % len(jo))
    bad += 0 if len(jo) == 17 else 1
    ids = [a['id'] for a in sa['approach']]
    rids = [a['id'] for a in rec.get('approach', [])]
    clash = set(ids) & set(rids)
    print('sibling record ids %s; reconstructions.json %s; clash: %s' % (','.join(ids), ','.join(rids), ','.join(sorted(clash)) or 'none'))
    bad += 1 if clash or len(ids) != len(set(ids)) or len(rids) != len(set(rids)) else 0
    return 1 if bad else 0


def main():
    if VERIFY:
        return verify()
    text, rc = merge_review()
    ctext, crc = merge_curation(json.load(open(os.path.join(HERE, 'sibling-review-patch.json'), encoding='utf-8'))['claims'][CURATION_KEY]['note'])
    rc = rc or crc
    for n in PATCHES:
        st = git_apply(n, True)
        print('%-8s %s' % (st.split()[0], n))
        rc = rc or (1 if st.startswith('ERROR') else 0)
    if rc:
        print('NOT written')
        return 1
    if not APPLY:
        print('DRY RUN (use --apply)')
        return 0
    open(REVIEW, 'w', encoding='utf-8', newline='').write(text)
    print('written: app/data/sibling-review.json')
    if ctext:
        open(CURATION, 'w', encoding='utf-8', newline='').write(ctext)
        print('written: app/data/claim-curation.json (one reason rewritten)')
    for n in PATCHES:
        st = git_apply(n, False)
        print('%-8s %s' % (st.split()[0], n))
        if st.startswith('ERROR'):
            return 1
    if REBUILD:
        for cmd in (['app/tools/build-sibling-approach.mjs'], ['app/tools/build-reconstructions.mjs'], ['app/tools/approach-audit.mjs'], ['app/tools/history-notes.mjs']):
            r = subprocess.run(['node', os.path.join(BT, cmd[0])], cwd=ROOT, capture_output=True, text=True)
            print('node %-38s exit %d  %s' % (cmd[0], r.returncode, (r.stdout + r.stderr).strip()[-160:].replace('\n', ' ')))
            if r.returncode:
                return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

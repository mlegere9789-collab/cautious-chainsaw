#!/usr/bin/env python3
"""Enter the confirmed lines of staged_proposals.json (DEC-SOURCES-5) into the kit evidence files.

    python3 -I docs/battle-theatre/GOVERNANCE/horde/src-2027-01-02/enter_lines.py [--dry]

Every quote is located in its text layer by the checker's own locator (kit_evidence_lib.Source.locate), so the offsets are the tool's; pages are the scan pages read by the reader
(PA vol. II 1914 leaves 529, 541, 542, 638 = printed 1049, 1061, 1062, 1158; Confederate Veteran XXXI leaves 264-266 = printed 258-260 and leaf 415 = printed 409).
Idempotent: a line id that is already in the file is not written twice. Nothing else in the kit is touched.
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K

EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
CV31_PATH = 'tmp/src-new2/confederateveter31cunn_djvu.txt'
CV31_SHA = 'dfbdc7527d58983a2373d6a0c5c0fd66ac9e06e6ed027da8d6d2c4206fb36949'
CV31_TITLE = 'Confederate Veteran, vol. XXXI (1923), Broadfoot reprint scan (archive.org confederateveter31cunn; volume year read on the title leaves)'


def decl(sid, path, sha, title, cls):
    return {'type': 'source', 'id': sid, 'title': title, 'class': cls, 'local_path': path, 'sha256': sha, 'url': 'https://archive.org/details/confederateveter31cunn',
            'page_model': 'none', 'lead': False,
            'note': 'Text layer of the scan tmp/src-new2/confederateveter31cunn (DEC-ACQUIRE-CORS-1 route, 2 January 2027, hash in horde/src-2027-01-02/acquired_2027-01-02.json); the pages quoted were read on the scan (PDF leaves 264 to 266 and 415; printed pages 258 to 260 and 409). Printed pages are the page heads of the scan.'}


def find(src, q):
    h = src.locate(q)
    if len(h) != 1:
        raise SystemExit('quote %r: %d hits' % (q[:60], len(h)))
    return h[0]['start']


def line_ids(path):
    ids = set()
    with open(path, encoding='utf-8') as f:
        for ln in f:
            ln = ln.strip()
            if ln.startswith('{'):
                ids.add(json.loads(ln)['id'])
    return ids


def append(group, objs, dry):
    path = os.path.join(EV, group + '.jsonl')
    have = line_ids(path)
    out = [o for o in objs if o['id'] not in have]
    if dry or not out:
        return len(out)
    with open(path, 'a', encoding='utf-8', newline='') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    return len(out)


def main(dry):
    # ---------------------------------------------------------------- PA E (us-art-corps)
    pa = K.get_source('PA-GB-1914-v2')
    a_1888 = 'the following statement of the effective strength of Battery "E,"'
    q_1888 = 'Pennsylvania Artillery at the battle of Gettysburg, compiled from the best information afforded by the records of this office, viz: 4 officers and 135 men.'
    a_1890 = "relative to Battery E (Knap's) Pennsylvania Light Artillery, viz:"
    q_1890 = 'Strength at Gettysburg. Four (4) officers and 135 men. Loss at Gettysburg: Three (3) men wounded.'
    a_mon = "BATTERY E Knap's Penna. Light Artillery"
    q_mon = 'Present at Gettysburg 4 officers and 135 men'
    base = {'type': 'evidence', 'unit_id': 'us-12c-art-pae', 'field': 'strength', 'as_of': '1863-07-01/1863-07-03', 'source_id': 'PA-GB-1914-v2', 'report_id': 'PA2-S036'}
    pae = [
        dict(base, id='us-art-corps:0372', value={'low': 139, 'high': 139, 'men': 'officers_and_men', 'officers': 4, 'enlisted': 135, 'scope': 'battery'}, basis='effective_total', tier='documented',
             printed_page=1062, offset=find(pa, q_1888), quote=q_1888,
             note="Adjutant General's Office, War Department, 26 June 1888 (R. C. Drum, Adjutant-General) to Colonel John P. Nicholson, printed in Pennsylvania at Gettysburg vol. II (1914): 'the following statement of the effective strength of Battery \"E,\" Pennsylvania Artillery at the battle of Gettysburg, compiled from the best information afforded by the records of this office, viz: 4 officers and 135 men.' The sentence begins at the foot of p. 1061 and ends on p. 1062 (the quote starts after the running head, on p. 1062; the anchor is the opening words on p. 1061). A compilation of the Adjutant General's Office from its records 25 years after the battle, not a report of July 1863: the same class of letter as the lines us-12c:0182 and 0183 for the 28th and 147th Pennsylvania. The letter names no day; Battery E (Knap's) was engaged on 2 and 3 July. The page was read on the scan (PDF leaves 541 and 542 of the 1914 volume).",
             waive_numbers='139 is the sum of the printed 4 officers and 135 men',
             anchor=[{'text': a_1888, 'offset': find(pa, a_1888)}]),
        dict(base, id='us-art-corps:0373', value={'low': 139, 'high': 139, 'men': 'officers_and_men', 'officers': 4, 'enlisted': 135, 'scope': 'battery, present at Gettysburg (monument inscription)', 'text_figure': 'Present at Gettysburg 4 officers and 135 men'},
             basis='aggregate_present', tier='documented', printed_page=1049, offset=find(pa, q_mon), quote=q_mon,
             note="The inscription of the monument of Battery E (Knap's) Pennsylvania Light Artillery, printed on p. 1049 of Pennsylvania at Gettysburg vol. II (1914) under the heading 'BATTERY E Knap's Penna. Light Artillery': 'Present at Gettysburg 4 officers and 135 men. Wounded 3 men'. The same figure as the Adjutant General's letter of 1888 (us-art-corps:0372), taken from the same records, so not an independent count. Read on the scan (PDF leaf 529).",
             waive_numbers='139 is the sum of the printed 4 officers and 135 men',
             anchor=[{'text': a_mon, 'offset': find(pa, a_mon)}]),
        dict(base, id='us-art-corps:0374', value={'low': 139, 'high': 139, 'men': 'officers_and_men', 'officers': 4, 'enlisted': 135, 'scope': 'battery, strength at Gettysburg (the kind of count is not stated)', 'text_figure': 'Four (4) officers and 135 men'},
             basis='aggregate_present', tier='inferred', printed_page=1158, offset=find(pa, q_1890), quote=q_1890,
             note="Adjutant General's Office, War Department, 28 January 1890 (J. C. Kelton, Adjutant-General) to Colonel John P. Nicholson, 'relative to Battery E (Knap's) Pennsylvania Light Artillery', printed on p. 1158 of Pennsylvania at Gettysburg vol. II (1914): 'Strength at Gettysburg. Four (4) officers and 135 men. Loss at Gettysburg: Three (3) men wounded.' The letter does not say whether the count is present for duty, effective or aggregate, so the basis is the nearest kind (aggregate_present) at tier inferred. The same records as the letter of 1888 (us-art-corps:0372). Read on the scan (PDF leaf 638).",
             anchor=[{'text': a_1890, 'offset': find(pa, a_1890)}]),
    ]
    n = append('us-art-corps', pae, dry)
    print('us-art-corps: %d line(s)' % n)

    # ---------------------------------------------------------------- 11th MS (cs-heth)
    cv = {'cs-heth:0210': decl('cs-heth:0210', CV31_PATH, CV31_SHA, CV31_TITLE, 'period_or_later_history')}
    src = K.get_source('cs-heth:0210', cv)
    q_agg = 'The ten companies had in battle an aggregate of 350; killed, 103; wounded, 166; captured unwounded, 41; total company casualties, 310; escaped unwounded, 40; besides field officers.'
    q_fo = 'Col. F. M. Green and Maj. R. 0. Reynolds, the only field officers present, were wounded.'
    m11 = [
        cv['cs-heth:0210'],
        {'type': 'evidence', 'id': 'cs-heth:0211', 'unit_id': 'cs-3c-heth-davis-11ms', 'field': 'strength',
         'value': {'low': 350, 'high': 352, 'men': 'not_stated', 'scope': 'ten companies in the charge of 3 July, besides the field officers', 'text_figure': 'an aggregate of 350 in battle, besides field officers'},
         'basis': 'taken_into_action', 'tier': 'inferred', 'as_of': '1863-07-03', 'source_id': 'cs-heth:0210', 'report_id': None, 'printed_page': 260, 'offset': find(src, q_agg), 'quote': q_agg,
         'note': "Baxter McFarland (Company H, 11th Mississippi, promoted and transferred before Gettysburg), 'Losses of the Eleventh Mississippi Regiment at Gettysburg', Confederate Veteran vol. XXXI (1923) pp. 258-260, on the company lists he gathered from participants ('the unfortunate absence of the usual official statements', p. 259): companies C to K and A with B print 29, 55, 37, 34, 24, 37, 45, 39 and 50 'in battle', 350 in all, 'besides field officers'; the anchor on p. 259 names the two field officers present, Colonel F. M. Green and Major R. O. Reynolds, so the high end 352 adds them (arithmetic of the two passages, not a printed figure). The regiment was left at Cashtown with the division wagons and did not rejoin until the night of 2 July (p. 258), so the figure is for 3 July only. A compilation of 1923 from participants' information, not a return: tier inferred. Whether the company aggregates count company officers is not stated (the lists name captains and lieutenants among the casualties): men not_stated. Read on the scan (PDF leaves 264 to 266).",
         'anchor': [{'text': 'LOSSES OF THE ELEVENTH MISSISSIPPI REGIMENT AT GETTYSBURG', 'offset': None}, {'text': q_fo, 'offset': find(src, q_fo)}]},
    ]
    t = 'LOSSES OF THE ELEVENTH MISSISSIPPI REGIMENT AT GETTYSBURG'
    hits = src.locate(t)
    if not hits:
        t = 'LOSSES OF THE ELEVENTH MISSISSIPPI REGI'
        hits = src.locate(t)
    m11[1]['anchor'][0] = {'text': t, 'offset': hits[0]['start']} if hits else None
    if not hits:
        m11[1]['anchor'] = m11[1]['anchor'][1:]
    n = append('cs-heth', m11, dry)
    print('cs-heth: %d line(s)' % n)

    # ---------------------------------------------------------------- 14th VA Cav (cs-cav)
    cv2 = {'cs-cav:0302': decl('cs-cav:0302', CV31_PATH, CV31_SHA, CV31_TITLE, 'participant_account')}
    s2 = K.get_source('cs-cav:0302', cv2)
    q_arms = 'Besides our pistols and sabers, each man carried a short Enfield rifle.'
    a_title = 'FIRST BLOOD SHED IN PENNSYLVANIA.'
    a_wilson = 'the captain, J. A. Wilson, saw what the result would be if he let them'
    note_src = "George W. Wilson, Raphine, Va., 'First Blood Shed in Pennsylvania', Confederate Veteran vol. XXXI (1923) p. 409 (read on the scan, PDF leaf 415). "
    cav = [
        cv2['cs-cav:0302'],
        # cs-cav:0304 (the 1,100 of May 1863, staged SRC4-003) is confirmed on the scan (p. 409) but NOT entered: DEC-SOURCES-5 (it would be compared by gate Q01.3 with the layer figure whatever its date: a new FAIL).
        {'type': 'evidence', 'id': 'cs-cav:0305', 'unit_id': 'cs-cav-jenkins-14va', 'field': 'arms', 'kit_field': 'weapon',
         'value': {'weapons': [{'printed': 'a short Enfield rifle', 'weapon_id': None, 'share': None, 'companies': "Capt. J. A. Wilson's company", 'note': "each man of the detail of twenty or thirty men (Churchville Cavalry) at Greencastle; the pattern is not stated"}],
                   'note': "One company's detail, not the regiment; the quote says 'each man carried' for the men of the detail."},
         'basis': 'regimental_history', 'tier': 'inferred', 'as_of': '1863-06-22', 'source_id': 'cs-cav:0302', 'report_id': None, 'printed_page': 409, 'offset': find(s2, q_arms), 'quote': q_arms,
         'note': note_src + "The account of the skirmish at Greencastle, Pa., on 22 June 1863 (the article quotes the monument 'June 22nd, 1863'): a detail of twenty or thirty men of the Churchville Cavalry (Captain J. A. Wilson's company of the 14th Virginia Cavalry) dismounted and fought; 'Besides our pistols and sabers, each man carried a short Enfield rifle.' The quote says 'our' and 'each man' of the detail; the company and the day come from the passage around it (anchors). Inferred: one company's detail, recalled in 1923. Not a statement for the other companies.",
         'anchor': [{'text': a_title, 'offset': find(s2, a_title)}, {'text': a_wilson, 'offset': find(s2, a_wilson)}]},
        {'type': 'evidence', 'id': 'cs-cav:0306', 'unit_id': 'cs-cav-jenkins-14va', 'field': 'arms', 'kit_field': 'sidearm_sword',
         'value': {'weapons': [{'printed': 'pistols', 'weapon_id': None, 'share': None, 'companies': "Capt. J. A. Wilson's company", 'note': 'the pattern is not stated'},
                               {'printed': 'sabers', 'weapon_id': None, 'share': None, 'companies': "Capt. J. A. Wilson's company", 'note': 'the pattern is not stated'}],
                   'note': "One company's detail, not the regiment."},
         'basis': 'regimental_history', 'tier': 'inferred', 'as_of': '1863-06-22', 'source_id': 'cs-cav:0302', 'report_id': None, 'printed_page': 409, 'offset': find(s2, q_arms), 'quote': q_arms,
         'note': note_src + "The same sentence as cs-cav:0305: 'Besides our pistols and sabers, each man carried a short Enfield rifle.' The pistols and sabers of the detail (twenty or thirty men of Captain J. A. Wilson's company) at Greencastle on 22 June 1863. Inferred: one company's detail, recalled in 1923.",
         'anchor': [{'text': a_title, 'offset': find(s2, a_title)}, {'text': a_wilson, 'offset': find(s2, a_wilson)}]},
    ]
    n = append('cs-cav', cav, dry)
    print('cs-cav: %d line(s)' % n)


if __name__ == '__main__':
    main('--dry' in sys.argv)

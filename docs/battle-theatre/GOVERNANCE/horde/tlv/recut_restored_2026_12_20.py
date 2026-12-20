"""Correction records for the ten timeline rows whose page texts were missing after the container of 2026-12-20 was replaced (T1-049, T1-083, T1-092, T1-114, T1-162, T1-168, T1-188,
T1-190, T1-195, T1-219 and T2-018; what could and could not be fetched again is in GOVERNANCE/library/restore_2026-12-20.json).

Writes GOVERNANCE/timeline_decomposition_corrections/tlv-restore-2026-12-20.jsonl (the decomposition files of the lanes are NOT rewritten; tools/bt/merge_timeline_verification.py applies the
corrections on top of them). Only elements whose own page text was in question are touched, and only their note, citations and searches; no tier and no support is changed:
  * Conewago (T1-114) and the Wood County Reporter of 23 Jul 1863 (T1-190, T1-195, T1-219): the text is back with the recorded hash, the quotations are cut again with tools/bt/tl_cite_text.py
    from the raw text (same offsets as before; the quotation now carries the raw apostrophe), the stale 'not held' notes are replaced;
  * the National Park Service pages that changed upstream (T1-083, T1-162, T1-168), the page that answers HTTP 500 (T1-188, T2-018) and the survey record whose text could not be rebuilt
    (T1-049, T1-092): the notes say exactly what could and could not be read again; no quotation is re-cut from a page that is not the recorded one.
    python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/recut_restored_2026_12_20.py          (run under: flock /tmp/tlv.lock)"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import tl_cite_text as T

OUT = os.path.join(G, 'timeline_decomposition_corrections', 'tlv-restore-2026-12-20.jsonl')
DATE = '2026-12-20'


def decomps():
    d = {}
    for p in sorted(glob.glob(os.path.join(G, 'timeline_decomposition', '*.jsonl'))):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                d[r['id']] = (os.path.basename(p), r)
    return d


def recut(r, key):
    """the citation `key` of the record, cut again from the raw text at raw offsets; refuses a cut that moves the offsets or the hash."""
    c = next(x for x in r['citations'] if x['key'] == key)
    n = T.cite_text(os.path.join(ROOT, c['source_file']), c['quote'].split(' ... '), c['key'], c['source_id'], c['work'], c['printed_page'], c['page_basis'])
    for k in ('text_offset', 'text_offset_end', 'sha256', 'source_file'):
        if n[k] != c[k]:
            raise SystemExit('%s %s: the cut moved (%s: %r -> %r); not written' % (r['id'], key, k, c[k], n[k]))
    out = dict(c)
    out['quote'] = n['quote']
    out['recut'] = '%s: cut again from the raw text with tl_cite_text; offsets and file hash unchanged' % DATE
    return out


NPS_CHANGED = ('the saved copy of 13 Nov 2026 is not available: the page as served on 20 Dec 2026 differs from the recorded hash (same length, different bytes) and the sentence stands at a '
               'different offset in its text (%s against %s), so the stored quotation is not re-read at its offsets; the sentence reads the same in the later version, which is not cited')
HABS_NOTE = ('the saved text of the survey record that carried the stored offsets is not available (the record page of the Library of Congress answers with a challenge page, HTTP 403); '
             'the two-page data sheet itself (HABS PA-359, 1966) is available with the recorded hash and its text layer reads "Cupola used as post of observation by Union Generals Buford and Reynolds, '
             'July 1, 1863" (a park historian of 1966, not a text of 1863), but that quotation is not re-read at its stored offsets')
GATEWAY_NOTE = 'the article page (Restoring a Gateway to Gettysburg) answers HTTP 500, a temporary server error, on 20 Dec 2026 and its text is not available, so its quotations are not re-read'


def build():
    D = decomps()
    recs = []

    def rec(i, reason, **kw):
        recs.append(dict({'id': i, 'correction_v': 1, 'date': DATE, 'corrects': D[i][0], 'reason': reason}, **kw))

    rec('T1-114', 'the text of the Conewago volume is available again with the hash recorded for its quotations; both quotations are cut again from the raw text (same offsets)',
        citations=[recut(D['T1-114'][1], 'x3_reily'), recut(D['T1-114'][1], 'x3_ack')])
    moon = ' (a newspaper narrative, the Wood County Reporter of 23 Jul 1863 page 2: the page text is available with the recorded hash and the quotation reads at its stored offsets)'
    rec('T1-190', 'the page text of the Wood County Reporter of 23 Jul 1863 is available again with the recorded hash; the quotation is cut again from the raw text (same offsets)',
        citations=[recut(D['T1-190'][1], 'moon_news')],
        element_updates=[{'n': 5, 'note': 'the cloud hid the moon (the plan) against thin clouds (Everett) and the clear light of the full moon' + moon}])
    rec('T1-195', 'as T1-190: the page text of the Wood County Reporter of 23 Jul 1863 is available again',
        citations=[recut(D['T1-195'][1], 'moon_news')],
        element_updates=[{'n': 3, 'note': 'a newspaper narrative (the clear light of the full moon): the Wood County Reporter of 23 Jul 1863 page 2; the page text is available with the recorded hash and the quotation reads at its stored offsets'}])
    rec('T1-219', 'as T1-190: the page text of the Wood County Reporter of 23 Jul 1863 is available again',
        citations=[recut(D['T1-219'][1], 'moon_news')],
        element_updates=[{'n': 3, 'note': 'the page of the newspaper narrative (the Wood County Reporter of 23 Jul 1863 page 2) is available with the recorded hash and the quotation reads at its stored offsets'}])
    rec('T1-083', 'the National Park Service Wisler House page changed after 13 Nov 2026; its stored quotation does not read at the stored offsets in the page as served',
        element_updates=[{'n': 1, 'note': 'the Wisler House page of the National Park Service: ' + NPS_CHANGED % (1327, 1294)}])
    rec('T1-162', 'the National Park Service civilians page changed after 13 Nov 2026; its stored quotation does not read at the stored offsets in the page as served',
        element_updates=[{'n': 7, 'note': 'cellars and outbuildings are stated (the National Park Service page on civilians); ' + NPS_CHANGED % (2286, 2259) + '; fenced backyards are not stated'}])
    rec('T1-168', 'as T1-162: the civilians page of the National Park Service changed after 13 Nov 2026',
        element_updates=[{'n': 5, 'note': 'the seeking of food and of Union soldiers is not itemised in the passages; the National Park Service page on the civilians is not read again (see T1-162 element 7: the page changed after 13 Nov 2026)'}])
    rec('T1-188', 'the National Park Service gateway article answers HTTP 500 on 20 Dec 2026; its text is not available',
        element_updates=[{'n': 1, 'note': GATEWAY_NOTE},
                         {'n': 3, 'note': 'the 1840s (National Park Service) against 1833 (the Stone Sentinels page named in the seed); ' + GATEWAY_NOTE},
                         {'n': 4, 'note': 'the NPS article says morning; ' + GATEWAY_NOTE + '; the NPS landscape report says the association followed the Union retreat from Seminary Ridge on Jul 1; the seed says evening (Stone Sentinels, a lead); the only evening place in the sources is the small house north of the town'}])
    rec('T2-018', 'the National Park Service gateway article answers HTTP 500 on 20 Dec 2026; its text is not available',
        element_updates=[{'n': 1, 'note': 'a single Tier 3 witness; an NPS article gives the morning; ' + GATEWAY_NOTE}])
    rec('T1-049', 'the saved text of the survey record could not be rebuilt (its record page is behind a challenge page); the data sheet is available with the recorded hash',
        element_updates=[{'n': 4, 'note': HABS_NOTE}])
    ladder = {'what': 'a ladder from the attic to the cupola in 1863', 'where': 'the two-page data sheet of the survey record HABS PA-359 (text layer of the scan, recorded hash 174a49fb...)',
              'pattern': 'ladder|stair|attic', 'hits': 0, 'result': 'no hit: the data sheet names the cupola only as "Cupola used as post of observation by Union Generals Buford and Reynolds, July 1, 1863"; the notes page of the record at the Library of Congress could not be read'}
    n_search = len(D['T1-092'][1].get('searched') or [])
    rec('T1-092', 'the data sheet of the survey record is available with the recorded hash; its text layer is searched for the ladder; the saved text that carried the stored offsets could not be rebuilt',
        searched_append=[ladder],
        element_updates=[{'n': 2, 'note': HABS_NOTE},
                         {'n': 7, 'note': 'the data sheet of the survey record (HABS PA-359) does not mention a ladder; the notes page of the record at the Library of Congress could not be read', 'search': [0] + [n_search]}])
    return recs


if __name__ == '__main__':
    recs = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('wrote', os.path.relpath(OUT, ROOT), len(recs), 'records')

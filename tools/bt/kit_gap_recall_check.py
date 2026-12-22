"""The recall a not_found gap declares (checker side of tools/bt/kit_gap_recall.py: no heavy imports).

A gap 'not found' is only as strong as the recall of the search that found nothing. GOVERNANCE/horde/ws-kit/gap-search-recall.json holds the declared test (its seed, population, definition of found), the recall
of the search per field with its 95% interval, and the declared limits (classes of statements that the search cannot reach, and why). Every not_found gap carries, in scope.recall and in its note, the recall of
the search for its field; the checker (GAP_SCOPE_DECLARED when it is missing, GAP_SEARCH_ALL_SOURCES when it is not the declared one) reads this file.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

def _g1():
    import kit_gap_search as G1          # imported late: it reads groups.json and the lead lists
    return G1

# ------------------------------------------------------------------------------------------------------------------------------
# the declared recall: what every not_found gap says of the search that found nothing
RECALL_FILE = os.environ.get('KIT_GAP_RECALL') or os.path.join(K.BT, 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-recall.json')
MARK = 'Recall of the search'
_RECALL = {}


def load_recall(path=None):
    p = os.path.abspath(path or RECALL_FILE)
    try:
        st = (os.path.getmtime(p), os.path.getsize(p))
    except OSError:
        return None
    hit = _RECALL.get(p)
    if hit is None or hit[0] != st:
        try:
            with open(p, encoding='utf-8') as f:
                hit = _RECALL[p] = (st, json.load(f))
        except (OSError, ValueError):
            return None
    return hit[1]


def gap_strata(gap):
    """The strata (fields of the recall test) a gap asks for: its fields, the colors and instruments of the dress field apart (flags)."""
    out = []
    kf = gap.get('kit_field')
    for f in _g1().gap_fields(gap):
        st = 'flags' if f == 'dress' and kf == 'flag_or_instrument' else f
        if st not in out:
            out.append(st)
    return out


def _pct(x):
    return '%.1f' % (100 * x)


def stratum_text(st, d):
    return '%s %s%% (95%% interval %s%% to %s%%; %d of %d statements known to exist in the held texts were reached)' % (st, _pct(d['recall']), _pct(d['interval'][0]), _pct(d['interval'][1]), d['found'], d['n'])


def recall_sentence(gap, rec):
    """The sentence every not_found gap carries in its note: the recall of the search for the field of the gap, its interval, and what a gap therefore means; the declared limits of that field."""
    parts, lims = [], []
    for st in gap_strata(gap):
        d = rec['declared'].get(st)
        if d is None:
            continue
        parts.append(stratum_text(st, d))
        for lid in d.get('limits', []):
            if lid not in lims:
                lims.append(lid)
    txt = '%s (test %s): %s. The gap says: not found by a search of this recall, not absent from the held texts.' % (MARK, rec['test']['id'], '; '.join(parts))
    unnamed = set(rec.get('unnamed_units') or ())
    units = set(_g1().gap_units(gap))
    if units & unnamed:
        txt += ' The bodies of this gap named by their function (support troops, army defaults) or of corps or army level are searched by their phrases and corps: %s' % rec['limits']['L6']['short']
    if lims:
        txt += ' Declared limits of the search for the field: %s' % ' '.join('(%d) %s' % (i + 1, rec['limits'][l]['short']) for i, l in enumerate(lims))
    return txt


def scope_recall(gap, rec):
    by = {}
    lims = []
    for st in gap_strata(gap):
        d = rec['declared'].get(st)
        if d is None:
            continue
        by[st] = [round(100 * d['recall'], 1), round(100 * d['interval'][0], 1), round(100 * d['interval'][1], 1), d['found'], d['n']]
        lims += [l for l in d.get('limits', []) if l not in lims]
    return {'test': rec['test']['id'], 'by_field': by, 'limits': lims}


def stamp(gap, rec=None):
    """Give a not_found gap the recall of the search in its scope and its note (idempotent; the sentence of an earlier test is replaced). Returns True when the gap changed."""
    rec = rec or load_recall()
    if not rec or gap.get('type') != 'gap' or gap.get('result') != 'not_found' or not isinstance(gap.get('scope'), dict):
        return False
    new_scope = scope_recall(gap, rec)
    sent = recall_sentence(gap, rec)
    note = gap.get('note') or ''
    i = note.find(MARK)
    new_note = (note[:i].rstrip() + ' ' + sent).strip() if i >= 0 else (note.rstrip() + ' ' + sent).strip()
    changed = gap['scope'].get('recall') != new_scope or note != new_note
    gap['scope']['recall'] = new_scope
    gap['note'] = new_note
    return changed


def recall_findings(gap, rec=None):
    """[(code, message)]: a not_found gap states the recall of its search in its scope and its note, as the declared test gives it (GAP_SCOPE_DECLARED when it is missing, GAP_SEARCH_ALL_SOURCES when it is not the
    recorded one)."""
    if gap.get('type') != 'gap' or gap.get('result') != 'not_found' or not isinstance(gap.get('scope'), dict):
        return []
    rec = rec or load_recall()
    if not rec:
        return []
    sc = gap['scope'].get('recall')
    if not isinstance(sc, dict):
        return [('GAP_SCOPE_DECLARED', 'a not_found gap says what recall its search has for the field: scope.recall {"test", "by_field", "limits"} and the sentence "%s ..." in the note (python3 -I tools/bt/kit_gap_recall.py stamp writes both from gap-search-recall.json)' % MARK)]
    want = scope_recall(gap, rec)
    out = []
    missing = [st for st in gap_strata(gap) if st not in rec['declared']]
    if missing:
        out.append('no recall is declared for the field %s' % ', '.join(missing))
    if sc != want:
        out.append('scope.recall is not the declared recall of the test %s for the field of the gap (%s)' % (rec['test']['id'], '; '.join('%s %s%%' % (k, v[0]) for k, v in want['by_field'].items())))
    sent = recall_sentence(gap, rec)
    if sent not in (gap.get('note') or ''):
        out.append('the note does not carry the recall sentence of the declared test (the recall of the search for the field, its 95%% interval and the declared limits)')
    return [('GAP_SEARCH_ALL_SOURCES', '; '.join(out))] if out else []



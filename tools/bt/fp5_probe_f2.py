"""FP5 probe family F2: a note or waiver that says a scan or a volume 'is not held' where the library holds it.
Three tests (candidates only; every hit is read on the volume):
  a) the sentence is about the line's own source (declared by the group or in the registry) and the PDF of that source is held under tmp/digits2/pdf or tmp/kit-plan/or27-pdf (the rule WAIVER_SCAN_HELD covers the registry sources);
  b) the sentence names a volume of the table HELD_VOLUMES of kit_evidence_fp5p.py (Ford's Fifteenth Massachusetts, Clark's volumes 2 to 4 ...);
  c) the survey: every sentence with a 'not held' wording, with the source of its line and whether that source is held (the 69 sentences of 62 lines were read one by one).
    python -I tools/bt/fp5_probe_f2.py [--survey]"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import kit_evidence_lib as K

SURVEY_RX = re.compile(r"(?:not held|is not held|are not held|no scan|scan (?:of [^.]{0,60})?(?:is |was )?not (?:held|available|obtained)|no PDF|held as (?:a )?text(?: layer)? only|text layer only|no narrative on disk|not in the volumes)", re.I)


def held_pdf_names():
    names = set()
    for root in ('tmp/digits2/pdf', 'tmp/kit-plan/or27-pdf', 'tmp/library'):
        for r, _d, fs in os.walk(os.path.join(K.ROOT, root)):
            names |= {f[:-4] for f in fs if f.lower().endswith('.pdf')}
    return names


def archive_id(rec):
    m = re.search(r'archive\.org/details/([^/?#]+)', rec.get('url') or '')
    stem = re.sub(r'_djvu\.txt$|\.txt$', '', os.path.basename(rec.get('local_path') or '')).split('__')[-1]
    return {x for x in (m.group(1) if m else None, stem) if x}


def survey():
    held = held_pdf_names()
    reg = K.registry()
    out = []
    for g, ln, o in C.lines(None):
        for w, t in C.texts(o):
            for s in re.split(r'(?<=[.;])\s+', t):
                if SURVEY_RX.search(s):
                    rec = reg.get(o.get('source_id')) or C.declared().get(o.get('source_id')) or {}
                    out.append({'id': o['id'], 'where': w, 'source_id': o.get('source_id'), 'own_source_held': bool(archive_id(rec) & held), 'sentence': s[:300]})
    return out


if __name__ == '__main__':
    import kit_evidence_fp5p as Q
    sv = survey()
    print(len(sv), 'sentences;', sum(1 for x in sv if x['own_source_held']), 'of a source whose PDF is held')
    for x in sv:
        if x['own_source_held'] or '--survey' in sys.argv:
            print(x['id'], x['where'], x['source_id'], 'HELD' if x['own_source_held'] else '-', '|', x['sentence'][:200])
    n = 0
    for g, ln, o in C.lines(None):
        for c, m in Q._not_held_findings(o):
            n += 1
            print(o['id'], c, m[:140])
    print(n, 'hits of the volume table')

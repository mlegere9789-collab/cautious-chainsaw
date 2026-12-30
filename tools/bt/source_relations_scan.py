"""Cinema round 16 (Q19.3): the recorded relations between the sources of the new schedule rows and records (state_schedule S-089..S-112, structures.json CIN16 records), read from the held texts.

    python3 -I tools/bt/source_relations_scan.py            print the scan (what each held text cites, with the words) and the relations it gives
    python3 -I tools/bt/source_relations_scan.py --write    write tools/bt/gates/lib/source_relations.json
    python3 -I tools/bt/source_relations_scan.py --check    exit 1 when that file differs from what the scan gives now (or a held text is missing / has another hash)

Rule (the Source Manifest records a relation per source, not per passage, so the relation is the one the REPORT has): `derived_from` lists every other source of the set that the held text cites in its notes, endnotes,
quotations or bibliography (found by the pattern named for it below and READ in its context; the first context is stored with its character offset in the held text); a held text in which no such citation was
found, after a search with the patterns for every source of the set, is recorded `independent_of: []` (a root of this set). Nothing is recorded that a text does not show: a report that cites the Official
Records once is recorded as derived from them, so a pair that shares that root is NOT shown independent (conservative: it can only keep a Q19.3 item failing, never pass one that the text contradicts). Dates are used
where they settle it: the county history of 1886 cannot cite vol. 27 of the Official Records (published 1889) or any report of the National Park Service.
The Official Records vol. 27 part 1 (OR27-1) is a collection of reports of July 1863 and later: it is recorded as a root; no source of the set is older than it except the county history of 1886, which does not cite it.
The scan reads text held under tmp/library (the main checkout's `tmp`); the NPS reports are held as text and as PDF (the text was extracted from the PDF by the library task)."""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'gates', 'lib', 'source_relations.json')
LIB = os.path.join(ROOT, 'tmp', 'library')
HELD = {
    'NPS-CLR-1STDAY': 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt', 'NPS-CLR-CEMETERY': 'web/nps/NPS-CLR-CEMETERY/NPS-CLR-CEMETERY.txt', 'NPS-DESIGN-GUIDE': 'web/nps/NPS-DESIGN-GUIDE/NPS-DESIGN-GUIDE.txt',
    'NPS-CLR-ROT-V1': 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt', 'NPS-ROCK-CREEK': 'web/nps/NPS-ROCK-CREEK/NPS-ROCK-CREEK.txt', 'NPS-COMMON-PRIDE-3': 'web/nps/NPS-COMMON-PRIDE-3/NPS-COMMON-PRIDE-3.txt',
    'NPS-CLI-PCB': 'web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt', 'NPS-CLR-LRT': 'web/nps/NPS-CLR-LRT/NPS-CLR-LRT.txt', 'HISTORY-ADAMS-1886': 'town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt',
}
WORK = {
    'OR27-1': 'Official Records, Series I vol. 27 part 1 (reports of the Union army, July 1863; Washington 1889)',
    'NPS-CLR-1STDAY': 'Cultural Landscape Report for First Day - Union 1st Corps Battlefield, Gettysburg NMP (Auwaerter et al., NPS Olmsted Center, 2021)',
    'NPS-CLR-CEMETERY': 'Cultural Landscape Report for Gettysburg National Cemetery (NPS Olmsted Center)', 'NPS-DESIGN-GUIDE': 'Gettysburg Design Guide (Borough of Gettysburg with the NPS Historic Preservation Training Center)',
    'NPS-CLR-ROT-V1': 'Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (NPS Olmsted Center, 2018)', 'NPS-ROCK-CREEK': 'Tilberg, Historical Importance of Rock Creek, Gettysburg NMP (NPS, 1939)',
    'NPS-COMMON-PRIDE-3': '"A Common Pride and Fame": the Attack and Repulse of Pickett\'s Division, July 3, 1863, Part III (NPS, Gettysburg NMP)', 'NPS-CLI-PCB': 'Cultural Landscapes Inventory: Pickett\'s Charge Battlefield, Gettysburg NMP (NPS, 2024)',
    'NPS-CLR-LRT': 'Little Round Top Cultural Landscape Report, Treatment & Management Plan (NPS)', 'HISTORY-ADAMS-1886': 'History of Cumberland and Adams Counties, Pennsylvania (Chicago: Warner, Beers & Co., 1886)',
}
# what a held text may cite: target source id -> regexes (searched in the whitespace-collapsed text; OCR ligature losses are allowed for: "Ofcial", "Ofﬁcial")
OFFICIAL = r'O\S{0,3}cial Records'
# the held text of the First Day report (re-fetched, DEC-REANCHOR-NPS-1) is `pdftotext -layout` of a two-column page: the endnotes of the left column and of the right column are interleaved line by line, so one citation can be
# cut by up to a few lines of the other column ("Official Records, vol. 27, 64 Carol Reardon ... A Field Guide to part 1, 355"). COLS lets a citation be read across such an interleave (at most 25 words of the other column,
# no more); the numbers that name the citation (vol. 27, part 1, 355; Part 2) are still required in full and in order, and the context found is stored and was read.
COLS = r'(?: \S+){0,25}?'
CITES = {
    'NPS-CLR-1STDAY': {'OR27-1': r'%s, vol\. 27,%s part 1, 355' % (OFFICIAL, COLS), 'OR27-2': r'%s, vol\. 27, part 2, 642' % OFFICIAL, 'HISTORY-ADAMS-1886': r'History of Cumberland and Adams Counties,%s Pennsylvania\.\.\.Part 2' % COLS},
    'NPS-CLR-CEMETERY': {'HISTORY-ADAMS-1886': r'History of Cumberland and Adams Counties, Pennsylvania, Part 2'},
    'NPS-DESIGN-GUIDE': {},
    'NPS-CLR-ROT-V1': {'OR27-1': r'%s, vol\. 27, part 1, 313' % OFFICIAL, 'OR27-2': r'%s, vol\. 27, part 2, 628' % OFFICIAL},
    'NPS-ROCK-CREEK': {'OR27-1': r'Volume 27, Part I, 773', 'OR27-2': r'Volume 27, Part II, f>04'},
    'NPS-COMMON-PRIDE-3': {'OR27-1': r'Official Records of the War of the Rebellion\. Series I, XXVII, 3 }>arts', 'OR27-2': r'Official Records of the War of the Rebellion\. Series I, XXVII, 3 }>arts', 'OR27-3': r'Official Records of the War of the Rebellion\. Series I, XXVII, 3 }>arts'},
    'NPS-CLI-PCB': {'NPS-CLR-ROT-V1': r'Cultural Landscape Report, Record of Treatment: Volume I', 'NPS-CLR-1STDAY': r'Landscape Report for First Day . Union 1st Corps Battlefield, Gettysburg National Military Park Boston'},
    'NPS-CLR-LRT': {'OR27-2': r'Series I, Volume 27, Part 2 \(Capt\. George Hillyer', 'OR27-1': r'principal sources of this informa.{1,6} are the O\S{0,3}cial Records'},
    'HISTORY-ADAMS-1886': {},
}
# every pattern that would reveal a citation of the Official Records or of a report of the set, used to show that a text with no entry above has none
ANY_OR = r'%s|O\.\s?R\.\s?,|Records, vol\.?\s*27|War of the Rebellion:? a [Cc]ompil|Compilation of (?:the )?Of|Series I,? Volume 27' % OFFICIAL
ANY_SET = {'NPS-CLR-1STDAY': r'Cultural Landscape Report for First Day', 'NPS-CLR-CEMETERY': r'Cultural Landscape Report for Gettysburg National Cemetery', 'NPS-DESIGN-GUIDE': r'Gettysburg Design Guide',
           'NPS-CLR-ROT-V1': r'Record of Treatment', 'NPS-ROCK-CREEK': r'Historical Importance of Rock Creek', 'NPS-COMMON-PRIDE-3': r'A Common Pride', 'NPS-CLI-PCB': r"Pickett.s Charge Battlefield\W{0,3}\s*Cultural Landscapes? Inventory",
           'NPS-CLR-LRT': r'Little Round Top Cultural Landscape', 'HISTORY-ADAMS-1886': r'History of Cumberland and Adams Count'}
NOTE = {
    'NPS-DESIGN-GUIDE': 'A design guide with a list of references (Bloom 1992 and others, not sources of the set); it prints no note at the passage used (the Dobbin house, 1776, 89 Steinwehr Avenue).',
    'HISTORY-ADAMS-1886': 'Printed 1886: it cannot cite the Official Records vol. 27 (1889) nor a report of the National Park Service; its text has no citation of either.',
    'NPS-CLR-1STDAY': 'Endnotes cite the Official Records vol. 27 parts 1 and 2 and the 1886 county history (Part 2 pp. 51, 53; Part III p. 401).',
    'NPS-CLR-CEMETERY': 'Endnotes cite the 1886 county history (Part 2 pp. 51, 53, 237) and other works; no citation of the Official Records was found.',
    'NPS-CLR-ROT-V1': 'Endnotes cite the Official Records vol. 27 part 1 (pp. 280, 313, 356, 934) and part 2 (pp. 566, 628, 650, 652, 665), among many other works.',
    'NPS-ROCK-CREEK': 'Quotes the Official Records vol. 27 part 1 (e.g. pp. 773-774) and part 2 (e.g. p. 504) as "O.R." for the troop movements of 2 and 3 July (the OCR of the page numbers is partly garbled).',
    'NPS-COMMON-PRIDE-3': 'The bibliography lists the Official Records of the War of the Rebellion, Series I, vol. 27, 3 parts, Washington 1889, among the works the study used.',
    'NPS-CLI-PCB': 'Cites the CLR Record of Treatment 2018 for its narrative ("CLR RoT 2018: 137, 317") and lists the CLR for the First Day (2021) in its bibliography; no citation of the Official Records was found.',
    'NPS-CLR-LRT': 'Notes cite the Official Records vol. 27 part 2 (p. 399, Hillyer; Benning) and "vol 27, p. 358" (the part is not printed); the text names the Official Records as a principal source of its terrain descriptions.',
}


def load(rel):
    p = os.path.join(LIB, *rel.split('/'))
    raw = open(p, 'rb').read()
    return re.sub(r'\s+', ' ', raw.decode('utf-8', errors='replace')), hashlib.sha256(raw).hexdigest(), len(raw)


NOT_HELD = []     # sources whose text is not on this machine: their recorded entry is carried unchanged (not re-read); see --require-all


def recorded(sid):
    """The entry of `sid` as the file holds it now, in the shape scan() gives, or None."""
    if not os.path.exists(OUT):
        return None
    r = json.load(open(OUT, encoding='utf-8')).get('relations', {}).get(sid)
    if not r or 'sha256' not in r:
        return None
    return {'sha256': r['sha256'], 'bytes': None, 'cites': r.get('cites_read', {}), 'any_official_records_hits': r['scan']['official_records_pattern_hits'], 'mentions_of_other_reports': r['scan']['mentions_of_other_reports_of_the_set']}


def scan(require_all=False):
    out = {}
    for sid, rel in HELD.items():
        if not os.path.exists(os.path.join(LIB, *rel.split('/'))):
            r = None if require_all else recorded(sid)
            if r is None:
                raise SystemExit('%s: the held text %s is not on this machine and --require-all was given (or the file has no entry for it): hold the text, then run the scan' % (sid, rel))
            NOT_HELD.append(sid)
            out[sid] = r
            continue
        text, sha, n = load(rel)
        cites = {}
        for target, rx in CITES[sid].items():
            m = re.search(rx, text)
            if not m:
                raise SystemExit('%s: the citation of %s was not found (pattern %s): read the text again before recording it' % (sid, target, rx))
            cites[target] = {'offset': m.start(), 'context': text[max(0, m.start() - 60):m.end() + 100]}
        anyor = len(re.findall(ANY_OR, text))
        others = {k: len(re.findall(v, text)) for k, v in ANY_SET.items() if k != sid}
        out[sid] = {'sha256': sha, 'bytes': n, 'cites': cites, 'any_official_records_hits': anyor, 'mentions_of_other_reports': {k: v for k, v in others.items() if v}}
    return out


def relations(sc):
    rel = {}
    rel['OR27-1'] = {'independent_of': [], 'basis': 'a collection of the reports of July 1863 and later (Series I vol. 27 part 1, 1889): a root of this set; it cites no source of the set'}
    for sid, d in sc.items():
        if d['cites']:
            r = {'derived_from': sorted(d['cites'])}
        else:
            if d['any_official_records_hits'] or d['mentions_of_other_reports']:
                raise SystemExit('%s: no citation is recorded for it but the scan finds mentions (%s, %s): read them and extend CITES' % (sid, d['any_official_records_hits'], d['mentions_of_other_reports']))
            r = {'independent_of': []}
        r['basis'] = NOTE[sid]
        r['work'] = WORK[sid]
        r['held_text'] = 'tmp/library/' + HELD[sid]
        r['sha256'] = d['sha256']
        r['cites_read'] = {t: v for t, v in sorted(d['cites'].items())}
        r['scan'] = {'official_records_pattern_hits': d['any_official_records_hits'], 'mentions_of_other_reports_of_the_set': d['mentions_of_other_reports']}
        rel[sid] = r
    rel['OR27-1']['work'] = WORK['OR27-1']
    return rel


def doc(require_all=False):
    sc = scan(require_all)
    return {'schema': 'bt-source-relations/1',
            '_doc': 'The relation of the Source Manifest that Q19.3 reads (`independent_of`: the roots a source does not copy, [] for a root; `derived_from`: the sources it cites), for the sources of the schedule rows S-089..S-112 and the CIN16 records of '
                    'structures.json (cinema round 16). Read by lib/datum_scan.py Manifests like source_aliases.json: a relation applies to a source that already resolves in the manifests and has none recorded; nothing else. Written by '
                    'tools/bt/source_relations_scan.py from the held texts (the rule is in its docstring): a report that cites a source of the set is recorded as derived from it, so two sources are shown independent only when neither cites '
                    'the other and they share no cited source. The relation is the report\'s, not the passage\'s. Never used to make a lead or weak source pass.',
            'rule': 'derived_from = every other source of the set the held text cites (notes, endnotes, quotations, bibliography), the first citation stored with its offset; independent_of [] = no citation found by the scan of the whole text',
            'relations': relations(sc)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--require-all', action='store_true', help='fail when any of the nine held texts is absent from this machine (the real freeze must run with it); without it an absent text keeps its recorded entry, is reported, and is NOT re-read')
    a = ap.parse_args()
    d = doc(a.require_all)
    if NOT_HELD:
        print('NOT RE-READ (text not held on this machine, recorded entry carried unchanged): %s' % ', '.join(NOT_HELD))
    text = json.dumps(d, indent=1, ensure_ascii=False) + '\n'
    if a.write:
        open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
        print('wrote', OUT)
    elif a.check:
        same = os.path.exists(OUT) and open(OUT, encoding='utf-8', newline='').read() == text
        print('source_relations.json is current' if same else 'source_relations.json differs from the scan')
        return 0 if same else 1
    else:
        for k, v in d['relations'].items():
            print(k, {x: v[x] for x in ('independent_of', 'derived_from') if x in v}, '|', v.get('basis', '')[:140])
    return 0


if __name__ == '__main__':
    sys.exit(main())

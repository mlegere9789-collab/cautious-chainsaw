"""Writes the dated search logs (GATE-SPEC 1.4, register/search_logs/<id>.json) of the Q14 register entries from REAL searches of the pinned manual texts, run now.

    python3 -I tools/bt/q14_search_logs.py [--check]

A log row records a search that was made: this tool makes it (case-insensitive regular expressions over the whitespace-normalised OCR text of the source, the text's sha256 checked against the one the drill
tables pin) and writes the counts it found. Rows state counts and a quoted extract of at most 14 words; no passage is interpreted here beyond saying whether the pattern was found. The sources are the manuals
read for this project; the Official Records, state volumes and battery histories are NOT searched here. A text that is not on this machine, or whose hash differs, gives a row with result `unreachable`.
Entries: EG-ANIM-01 (the rate of fire of a muzzle-loading long arm), q14-per-elevation-tables, q14-weapons-documented-tier-unsupported, q14-weapons-conflict-one-position, q14-weapons-gap-rows (the ids of the
integrated entries are read from register_index.json). Deterministic apart from the date, which is fixed by DATE below; `--check` exits 1 when a log differs from what the search gives now."""
import hashlib, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
GOV = os.path.join(BT, 'GOVERNANCE')
LOGS = os.path.join(GOV, 'register', 'search_logs')
DATE = '2026-12-04'
# source id -> (file name, sha256 pinned by the drill tables)
SRC = {
    'HARDEE-1861a': ('hardeesrifleligh01hard_djvu.txt', '80ad465e3728752415ce'), 'HARDEE-1861b': ('riflelightinfant121hard_djvu.txt', '1bc521fe61ba9412d081'),
    'CASEY-1862-1': ('infantrytacticsf01brig_djvu.txt', '6c2b898c02cfc9eabb62'), 'CASEY-1862-2': ('infantrytacticsf02case_djvu.txt', '8155e5e59d3c3fcf16ac'),
    'GIBBON-1860': ('bub_gb_8FEkwTZd9FMC_djvu.txt', 'da0b459001a0a3d0a525'), 'ORDNANCE-1861': ('ordnancemanualfo00unit_djvu.txt', '254660f502523478726b'), 'FIELDART-1863': ('cu31924030759330_djvu.txt', '0972bf8d2012529f3434'),
}
DIRS = ('tmp/library/misc', 'tmp/bt-gates/library-misc')
RATE = (r'\b(rounds?|shots?|discharges?|fire[sd]?)\b[^.]{0,40}\b(in|a|per|each)\s+(a\s+)?minute\b|\bminute\b[^.]{0,30}\b(rounds?|shots?|discharges?)\b', 'a rate of fire per minute: (rounds|shots|discharges|fire) within 40 characters before "in|a|per|each (a) minute", or "minute" within 30 characters before (rounds|shots|discharges)')
PIECES = (r'\bparrott|\bparrot\b|\bjames\b|\bordnance\s+rifle|\b3-?inch\s+(rifle|gun)|\b(10|20)-?(pdr|pounder)s?\.?\s+(rifle|parrott)', 'a rifled piece of the plan\'s gap list: Parrott, James, ordnance rifle, 3-inch rifle or gun, 10- or 20-pounder rifle or Parrott')
ARMS = (r'\b(sharps|sharp.s|spencer|whitworth|merrill|gallager|kerr|burnside|musketoon|lorenz)\b|\bcolt\b|\b(springfield|enfield|richmond)\s+(rifle|musket|carbine|arsenal|armory)|\brevolvers?\b', 'a weapon of the Q14.1 list by name: Sharps, Spencer, Whitworth, Merrill, Gallager, Kerr, Burnside, musketoon, Lorenz, Colt, revolver, or Springfield/Enfield/Richmond followed by rifle, musket, carbine, arsenal or armory')
JAMES = (r'\bjames\b', 'the name James (the James rifle)')
SPENCER = (r'spencer', 'the name Spencer (the Spencer repeater)')


def text_of(sid):
    fn, sha = SRC[sid]
    for d in DIRS:
        p = os.path.join(ROOT, d, fn)
        if os.path.isfile(p):
            raw = open(p, 'rb').read()
            if hashlib.sha256(raw).hexdigest()[:len(sha)] != sha:
                return None, 'sha256 differs from the pinned acquisition (%s)' % d + '/' + fn
            return re.sub(r'\s+', ' ', raw.decode('utf-8', 'replace')), d + '/' + fn
    return None, 'text not on this machine'


def snippet(t, m, words=14):
    w = t[m.start():m.end() + 80].split()
    return ' '.join(w[:words])


def rows(sources, pat, what):
    out = []
    rx = re.compile(pat, re.I)
    for sid in sources:
        t, loc = text_of(sid)
        if t is None:
            out.append({'source_id': sid, 'locator': loc, 'date_searched': DATE, 'result': 'unreachable', 'note': 'the text could not be searched here: ' + loc})
            continue
        ms = list(rx.finditer(t))
        locator = 'local OCR text %s (sha256 prefix checked against the drill tables), whitespace-normalised, case-insensitive regex /%s/ for %s' % (loc, pat, what)
        if ms:
            first = '; '.join('"%s"' % snippet(t, m) for m in ms[:2])
            out.append({'source_id': sid, 'locator': locator, 'date_searched': DATE, 'result': 'found', 'note': '%d hit(s); first extract(s): %s. The hits are not interpreted here: whether a passage supports the claim of the entry was not read for this log.' % (len(ms), first)})
        else:
            out.append({'source_id': sid, 'locator': locator, 'date_searched': DATE, 'result': 'negative', 'note': '0 hits'})
    return out


def logs(ids):
    """{entry id: rows}; ids maps a proposed id to the id it became."""
    allsrc = list(SRC)
    out = {'EG-ANIM-01': rows(allsrc, RATE[0], RATE[1])}
    if ids.get('q14-per-elevation-tables'):
        out[ids['q14-per-elevation-tables']] = rows(['GIBBON-1860', 'ORDNANCE-1861', 'FIELDART-1863'], PIECES[0], PIECES[1])
    if ids.get('q14-weapons-documented-tier-unsupported'):
        out[ids['q14-weapons-documented-tier-unsupported']] = rows(allsrc, ARMS[0], ARMS[1])
    if ids.get('q14-weapons-gap-rows'):
        out[ids['q14-weapons-gap-rows']] = rows(allsrc, ARMS[0], ARMS[1])
    if ids.get('q14-weapons-conflict-one-position'):
        out[ids['q14-weapons-conflict-one-position']] = rows(['GIBBON-1860', 'ORDNANCE-1861', 'FIELDART-1863'], JAMES[0], JAMES[1]) + rows(allsrc, SPENCER[0], SPENCER[1])
    return out


def proposed_ids():
    idx = json.load(open(os.path.join(GOV, 'register_index.json'), encoding='utf-8'))
    return {e['proposed_id']: e['id'] for e in idx if e.get('proposed_id', '').startswith('q14-')}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    L = logs(proposed_ids())
    bad = 0
    for eid, rs in sorted(L.items()):
        p = os.path.join(LOGS, eid + '.json')
        text = json.dumps(rs, indent=1, ensure_ascii=False) + '\n'
        if '--check' in argv:
            cur = open(p, encoding='utf-8', newline='').read() if os.path.isfile(p) else None
            if cur != text:
                bad += 1
                print('stale or missing:', p)
            continue
        os.makedirs(LOGS, exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print('%s: %d rows (%s)' % (eid, len(rs), ', '.join('%s %s' % (r['source_id'], r['result']) for r in rs)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

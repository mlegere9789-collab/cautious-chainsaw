"""Scripted search of the held texts for printed strengths of the leaf units whose strength is a recorded gap in the verified table.

    python -I tools/bt/kit_strength_search.py [--out FILE] [--check] [--levels regiment,battalion] [--window 200]

For each unit of kit/verified_oob.json whose strength field is `gap` (and whose name is a numbered regiment or battalion), builds a regex of the unit's designation
(ordinal, state written out or abbreviated) and lists every place, in every held text (tmp/src-txt, tmp/library, tmp/src-new, tmp/kit-*), where the designation stands
within WINDOW characters of a figure of men (`N men`, `N muskets`, `N officers and men`, `N rifles`, `N in ranks`, ...) and a strength word (went into action, carried, present for duty, numbered, ...).
A hit is a candidate to read, never evidence: nothing is entered without a quote that the kit checker re-matches. The output (JSON) is deterministic (sorted, no clock).
--check: re-run and compare with FILE; exit 1 on a difference."""
import argparse, glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TABLE = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'verified_oob.json')
DEFAULT_OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', 'strength_search_candidates.json')

STATES = {
    'WI': 'Wis(?:consin)?', 'NY': 'N(?:ew)?\\.?\\s?York|N\\.\\s?Y', 'CT': 'Conn(?:ecticut)?', 'IN': 'Ind(?:iana)?', 'WV': 'W(?:est)?\\.?\\s?Va|West\\s+Virginia', 'DE': 'Del(?:aware)?',
    'MA': 'Mass(?:achusetts)?', 'PA': 'Pa|Penn(?:sylvania)?', 'ME': 'Maine|Me', 'MI': 'Mich(?:igan)?', 'NJ': 'N(?:ew)?\\.?\\s?Jersey|N\\.\\s?J', 'OH': 'Ohio|O', 'NH': 'N(?:ew)?\\.?\\s?Hamp(?:shire)?|N\\.\\s?H',
    'VT': 'Vermont|Vt', 'MN': 'Minn(?:esota)?', 'RI': 'R(?:hode)?\\.?\\s?I(?:sland)?', 'MD': 'Md|Maryland', 'IL': 'Ill(?:inois)?', 'KY': 'Ky|Kentucky', 'SC': 'S(?:outh)?\\.?\\s?C(?:arolina)?',
    'GA': 'Ga|Georgia', 'NC': 'N(?:orth)?\\.?\\s?C(?:arolina)?', 'VA': 'Va|Virginia', 'MS': 'Miss(?:issippi)?', 'AL': 'Ala(?:bama)?', 'TX': 'Tex(?:as)?', 'AR': 'Ark(?:ansas)?',
    'LA': 'La|Louisiana', 'FL': 'Fla|Florida', 'TN': 'Tenn(?:essee)?', 'DC': 'D\\.?\\s?C', 'US': 'U\\.?\\s?S',
}
ORD = re.compile(r'^(\d{1,3})(?:st|nd|rd|th|d)?\s+(.+)$')
FIG = re.compile(r'\b(\d{1,2},\d{3}|\d{2,4})\s+(?:officers\s+and\s+(?:men|enlisted)|men|muskets|rifles|effectives?|present|rank\s+and\s+file|enlisted|in\s+ranks|in\s+line|guns|carbines|sabres|sabers|horses)\b|\b(?:with|of|numbered|carrying|carried|mustered|took)\s+(\d{1,2},\d{3}|\d{2,4})\b')
WORD = re.compile(r'(?:went\s+into|carried\s+into|took\s+into|taken\s+into|entered\s+the\s+(?:fight|action|battle)|present\s+for\s+duty|for\s+duty|numbered|strength|effective|engaged|in\s+action|muskets|rifles|in\s+ranks|rank\s+and\s+file|mustered|carried)', re.I)


def designation_regex(name):
    m = ORD.match(name.strip())
    if not m:
        return None
    num, rest = m.group(1), m.group(2).strip()
    sm = re.match(r'^([A-Z]{2})\b', rest)
    if not sm or sm.group(1) not in STATES or rest.strip() != sm.group(1):
        return None
    st = STATES[sm.group(1)]
    return re.compile(r'\b%s(?:st|nd|rd|th|d|\.)?[\s,.]{1,4}(?:%s)\b' % (num, st), re.I)


def norm(t):
    t = re.sub(r'-\s*\n\s*', '', t)
    return re.sub(r'\s+', ' ', t)


def held_texts():
    pats = ['tmp/src-txt/*.txt', 'tmp/src-new/*.txt', 'tmp/library/**/*.txt', 'tmp/kit-*/lib/*.txt', 'tmp/kit-*/**/*_djvu.txt']
    seen = {}
    for p in pats:
        for f in glob.glob(os.path.join(ROOT, p), recursive=True):
            if os.path.isfile(f) and os.path.getsize(f) > 50000:
                seen[os.path.realpath(f)] = os.path.relpath(f, ROOT).replace('\\', '/')
    by_base = {}
    for real, rel in sorted(seen.items(), key=lambda kv: kv[1]):
        by_base.setdefault((os.path.basename(rel).replace('_djvu', ''), os.path.getsize(real)), rel)
    return sorted(by_base.values())


def run(levels, window):
    units = json.load(open(TABLE, encoding='utf-8'))['units']
    targets = {}
    for uid, u in units.items():
        if u['fields'].get('strength') == 'gap' and u['level'] in levels:
            rx = designation_regex(u['name'])
            if rx:
                targets[uid] = (u, rx)
    out = {}
    files = held_texts()
    for rel in files:
        txt = norm(open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace', newline='').read())
        for uid, (u, rx) in targets.items():
            army = u['army']
            for m in rx.finditer(txt):
                a, b = max(0, m.start() - window), min(len(txt), m.end() + window)
                ctx = txt[a:b]
                if FIG.search(txt[m.end():b]) and WORD.search(ctx):
                    out.setdefault(uid, []).append({'file': rel, 'at': m.start(), 'ctx': txt[max(0, m.start() - 60):min(len(txt), m.end() + 200)]})
    return {'units_searched': sorted(targets), 'files_searched': files, 'window': window, 'hits': {k: out[k] for k in sorted(out)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--levels', default='regiment,battalion')
    ap.add_argument('--window', type=int, default=200)
    a = ap.parse_args()
    res = run(set(a.levels.split(',')), a.window)
    s = json.dumps(res, indent=1, sort_keys=True) + '\n'
    if a.check:
        cur = open(a.out, encoding='utf-8').read() if os.path.exists(a.out) else ''
        print('strength search: %s' % ('same' if cur == s else 'DIFFERENT'))
        return 0 if cur == s else 1
    open(a.out, 'w', encoding='utf-8').write(s)
    print('units searched %d, files %d, units with hits %d, hits %d' % (len(res['units_searched']), len(res['files_searched']), len(res['hits']), sum(len(v) for v in res['hits'].values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())

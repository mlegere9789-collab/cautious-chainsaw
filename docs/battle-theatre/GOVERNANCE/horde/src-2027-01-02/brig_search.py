"""Brigade-level strength search (no network). usage: python3 -I brig_search.py <out.json> <dir...>
For each table-gap brigade (kit/verified_oob.json level brigade, strength gap) builds the regex "<Surname>'s brigade" (each surname of a name such as 'Weed (k)/Garrard'; 'J. I. Gregg' -> Gregg) and lists places where it stands within 350 characters of a figure of men + a strength word and 'Gettysburg' or 'July 1-3' within 1500 characters. Candidates only."""
import sys, os, re, json, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
units = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'verified_oob.json'), encoding='utf-8'))['units']
FIG = re.compile(r'\b(\d{1,2},\d{3}|\d{3,4})\s+(?:officers\s+and\s+(?:men|enlisted)|men\b|muskets|rifles|effectives?|rank\s+and\s+file|enlisted|sabres|sabers|carbines|guns)|\b(?:numbered|carried|carrying|took\s+into|taken\s+into|went\s+into|present\s+for\s+duty|strength|effective)\b[^.]{0,60}?\b(\d{1,2},\d{3}|\d{3,4})\b', re.I)
WORD = re.compile(r'(?:went\s+into|carried\s+into|took\s+into|taken\s+into|present\s+for\s+duty|numbered|strength|effective|engaged|in\s+action|rank\s+and\s+file|muskets|rifles|sabres|sabers)', re.I)
T = []
for uid, u in units.items():
    if u['fields'].get('strength') == 'gap' and u['level'] == 'brigade':
        for part in re.split(r'/', u['name']):
            sn = re.sub(r'\(.*?\)', '', part).strip().split()[-1] if part.strip() else ''
            if sn and sn[0].isalpha():
                T.append((uid, u['name'], sn, re.compile(r"\b%s(?:['\u2019]s?)?\s+(?:[A-Z][a-z]+\s+){0,2}[Bb]rigade" % re.escape(sn))))
def norm(t):
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t))
def main(out, dirs):
    seen = {}
    for d in dirs:
        for f in glob.glob(os.path.join(d, '**', '*.txt'), recursive=True):
            if os.path.isfile(f) and os.path.getsize(f) > 50000: seen.setdefault((os.path.basename(f).replace('_djvu', ''), os.path.getsize(f)), f)
    res = {'files': [], 'hits': {}}
    for f in sorted(seen.values()):
        rel = os.path.relpath(f, ROOT); res['files'].append(rel)
        txt = norm(open(f, encoding='utf-8', errors='replace', newline='').read())
        for uid, nm, sn, rx in T:
            for m in rx.finditer(txt):
                a, b = max(0, m.start()-350), min(len(txt), m.end()+350)
                if FIG.search(txt[a:b]) and WORD.search(txt[a:b]) and re.search(r'Gettysburg|July\s+[123]\b', txt[max(0, m.start()-1500): m.end()+1500]):
                    res['hits'].setdefault(uid, []).append({'name': nm, 'file': rel, 'at': m.start(), 'ctx': txt[max(0, m.start()-200): m.end()+350]})
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
    print('files', len(res['files']), 'brigades with hits', len(res['hits']), 'hits', sum(len(v) for v in res['hits'].values()))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])

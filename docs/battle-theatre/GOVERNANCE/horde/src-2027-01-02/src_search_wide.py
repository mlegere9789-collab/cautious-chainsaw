"""WIDE variant of src_search2 (window 700 chars, requires the word Gettysburg or July 1-3 inside the window; figure patterns widened by "aggregate of N", "N in the ranks", "N strong"). Second scripted search (no network): designations in WORDS and numerals for numbered regiments/battalions, and Union batteries (ordinal + state + battery letter), over held and new texts.
usage: python3 -I src_search2.py <out.json> <glob-root-list...>   (texts = every *.txt > 50 kB under the given dirs, de-duplicated by size+basename)
Hits are CANDIDATES (a figure of men + a strength word within the window), never evidence."""
import sys, os, re, json, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
units = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'verified_oob.json'), encoding='utf-8'))['units']
ST = {'WI':'Wisconsin|Wis','NY':'New York|N\\.\\s?Y','CT':'Connecticut|Conn','IN':'Indiana|Ind','WV':'West Virginia|W\\.?\\s?Va','DE':'Delaware|Del','MA':'Massachusetts|Mass','PA':'Pennsylvania|Penna|Pa','ME':'Maine','MI':'Michigan|Mich','NJ':'New Jersey|N\\.\\s?J','OH':'Ohio','NH':'New Hampshire|N\\.\\s?H','VT':'Vermont|Vt','MN':'Minnesota|Minn','RI':'Rhode Island|R\\.\\s?I','MD':'Maryland|Md','IL':'Illinois|Ill','KY':'Kentucky|Ky','SC':'South Carolina|S\\.\\s?C','GA':'Georgia|Ga','NC':'North Carolina|N\\.\\s?C','VA':'Virginia|Va','MS':'Mississippi|Miss','AL':'Alabama|Ala','TX':'Texas|Tex','AR':'Arkansas|Ark','LA':'Louisiana|La','FL':'Florida|Fla','TN':'Tennessee|Tenn','US':'U\\.\\s?S\\.?|United States'}
O1 = ['', 'first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','thirteenth','fourteenth','fifteenth','sixteenth','seventeenth','eighteenth','nineteenth']
T = ['', '', 'twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
TT = {20:'twentieth',30:'thirtieth',40:'fortieth',50:'fiftieth',60:'sixtieth',70:'seventieth',80:'eightieth',90:'ninetieth'}
def words(n):
    if n < 20: return O1[n]
    if n < 100: return TT[n] if n % 10 == 0 else T[n//10] + '[\\s-]+' + O1[n%10]
    if n == 100: return 'hundredth'
    return 'one\\s+hundred(?:\\s+and)?[\\s-]+' + words(n-100)
def suffix(n):
    return 'th' if 10 <= n % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(n % 10, 'th')
def desig(n, stabbr):
    st = ST[stabbr]
    return r'(?<![\w-])(?:%d(?:st|nd|rd|th|d|\.)?|(?<![a-z])%s)[\s,.]{1,4}(?:%s)\b' % (n, words(n), st)
FIG = re.compile(r'\b(\d{1,2},\d{3}|\d{2,4})\s+(?:officers\s+and\s+(?:men|enlisted)|men\b|muskets|rifles|effectives?|rank\s+and\s+file|enlisted|in\s+ranks|in\s+line|guns|carbines|sabres|sabers)|\b(?:officers\s+and|and)\s+(\d{2,4})\s+(?:men|enlisted)|\b(?:numbered|carried|carrying|took\s+into|taken\s+into|went\s+into|entered\s+(?:the\s+)?(?:battle|action|fight)\s+with|present\s+for\s+duty|strength)\b[^.]{0,60}?\b(\d{1,2},\d{3}|\d{2,4})\b', re.I)
WORD = re.compile(r'(?:went\s+into|carried\s+into|took\s+into|taken\s+into|entered\s+(?:the\s+)?(?:fight|action|battle)|present\s+for\s+duty|for\s+duty|numbered|strength|effective|engaged|in\s+action|in\s+ranks|rank\s+and\s+file|mustered|carried|present\s+at\s+Gettysburg|present\s+at)', re.I)
FIG2 = re.compile(r'\b(\d{1,2},\d{3}|\d{2,4})\s+(?:officers\s+and\s+(?:men|enlisted)|men\b|muskets|rifles|effectives?|rank\s+and\s+file|enlisted|in\s+the\s+ranks|in\s+ranks|strong|guns|carbines|sabres|sabers)|\b(?:numbered|aggregate\s+of|strength\s+of|strength|carried|took\s+into|went\s+into|present\s+for\s+duty)\b[^.]{0,50}?\b(\d{1,2},\d{3}|\d{2,4})\b', re.I)
targets = []
for uid, u in units.items():
    if u['fields'].get('strength') != 'gap': continue
    nm = u['name'].strip()
    if u['level'] in ('regiment', 'battalion'):
        m = re.match(r'^(\d{1,3})(?:st|nd|rd|th|d)?\s+([A-Z]{2})$', nm)
        if m and m.group(2) in ST and m.group(2) != 'US':
            targets.append((uid, nm, 'unit', re.compile(desig(int(m.group(1)), m.group(2)), re.I), None))
    elif u['level'] == 'battery' and u['army'] == 'US':
        m = re.match(r'^(\d{1,2})(?:st|nd|rd|th|d)?\s+([A-Z]{2})(?:\s+([A-Z])(?:\s*&\s*([A-Z]))?)?$', nm)
        if m and m.group(2) in ST:
            let = m.group(3)
            lrx = re.compile(r'\bBatter(?:y|ies)\s+%s\b|\b%s\s*,?\s*(?:Light\s+)?Battery\b|\bBattery,?\s+"?%s\b' % (let, let, let)) if let else None
            targets.append((uid, nm, 'battery', re.compile(desig(int(m.group(1)), m.group(2)), re.I), lrx))
def norm(t):
    t = re.sub(r'-\s*\n\s*', '', t); return re.sub(r'\s+', ' ', t)
def texts(dirs):
    seen = {}
    for d in dirs:
        for f in glob.glob(os.path.join(d, '**', '*.txt'), recursive=True):
            if os.path.isfile(f) and os.path.getsize(f) > 50000:
                seen.setdefault((os.path.basename(f).replace('_djvu', ''), os.path.getsize(f)), f)
    return sorted(seen.values())
def main(out, dirs):
    res = {'units_searched': len(targets), 'files': [], 'hits': {}}
    for f in texts(dirs):
        rel = os.path.relpath(f, ROOT)
        res['files'].append(rel)
        txt = norm(open(f, encoding='utf-8', errors='replace', newline='').read())
        for uid, nm, kind, rx, lrx in targets:
            for m in rx.finditer(txt):
                if kind == 'battery':
                    near = txt[max(0, m.start()-90): m.end()+90]
                    if not lrx or not lrx.search(near): continue
                    w = 500
                else: w = 700
                a, b = max(0, m.start()-w), min(len(txt), m.end()+w)
                ctx = txt[a:b]
                if FIG2.search(txt[a:b]) and re.search(r'Gettysburg|July\s+[123]\b', ctx):
                    res['hits'].setdefault(uid, []).append({'name': nm, 'file': rel, 'at': m.start(), 'gettysburg_within_1500': bool(re.search(r'Gettysburg|July\s+[123]\b', txt[max(0, m.start()-1500): m.end()+1500])), 'ctx': txt[max(0, m.start()-100): min(len(txt), m.end()+320)]})
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
    print('units', res['units_searched'], 'files', len(res['files']), 'units with hits', len(res['hits']), 'hits', sum(len(v) for v in res['hits'].values()))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])

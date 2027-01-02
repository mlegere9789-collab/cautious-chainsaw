"""Strength search over NEW texts acquired on the DEC-ACQUIRE-CORS-1 route (no network).
usage: python3 -I src_search.py <textdir> <out.json>
For every *.txt in <textdir>: (a) designation hits: any table-gap numbered regiment/battalion designation (tools/bt/kit_strength_search.designation_regex) within 200 chars of a figure of men and a strength word;
(b) Gettysburg passages: every place where a figure-of-men + strength-word pattern stands within 1500 chars after the word 'Gettysburg' (a regimental history names its own regiment as 'the regiment', so (a) cannot find it).
Output is a list of CANDIDATES to read, never evidence. Page = count of form feeds before the hit (+1) when the text has them, else null."""
import sys, os, re, json, hashlib, importlib.util
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
spec = importlib.util.spec_from_file_location('kss', os.path.join(ROOT, 'tools', 'bt', 'kit_strength_search.py'))
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
units = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'verified_oob.json'), encoding='utf-8'))['units']
targets = {}
for uid, u in units.items():
    if u['fields'].get('strength') == 'gap' and u['level'] in ('regiment', 'battalion'):
        rx = k.designation_regex(u['name'])
        if rx: targets[uid] = (u['name'], rx)
FIG2 = re.compile(r'\b(\d{1,2},\d{3}|\d{2,4})\s+(?:officers\s+and\s+(?:men|enlisted)|men\b|muskets|rifles|effectives?|rank\s+and\s+file|enlisted|in\s+ranks|in\s+line|guns|carbines|sabres|sabers|horses)|\b(?:numbered|carried|carrying|took\s+into|taken\s+into|went\s+into|present\s+for\s+duty|effective\s+strength|strength\s+of)\b[^.]{0,80}?\b(\d{1,2},\d{3}|\d{2,4})\b', re.I)
def main(d, out):
    res = {'dir': d, 'files': {}}
    for f in sorted(os.listdir(d)):
        if not f.endswith('.txt'): continue
        raw = open(os.path.join(d, f), encoding='utf-8', errors='replace', newline='').read()
        sha = hashlib.sha256(raw.encode('utf-8', 'replace')).hexdigest()
        ff = [i for i, c in enumerate(raw) if c == '\x0c']
        import bisect
        txt = re.sub(r'-\s*\n\s*', '', raw); txt = re.sub(r'\s+', ' ', txt)  # offsets differ from raw; page from ratio when ff exist
        def page(pos):
            return None if not ff else 1 + int(len(ff) * pos / max(1, len(txt)))
        a_hits, g_hits = [], []
        for uid, (name, rx) in targets.items():
            for m in rx.finditer(txt):
                ctx = txt[max(0, m.start()-200): m.end()+200]
                if k.FIG.search(txt[m.end():m.end()+200]) and k.WORD.search(ctx):
                    a_hits.append({'unit': uid, 'name': name, 'page_est': page(m.start()), 'ctx': txt[max(0, m.start()-80): m.end()+220]})
        last = -10**9
        for m in re.finditer(r'Gettysburg', txt):
            if m.start() - last < 1500: continue
            seg = txt[m.start(): m.start()+1500]
            for fm in FIG2.finditer(seg):
                if k.WORD.search(txt[max(0, m.start()+fm.start()-150): m.start()+fm.end()+150]):
                    g_hits.append({'page_est': page(m.start()+fm.start()), 'ctx': txt[max(0, m.start()+fm.start()-200): m.start()+fm.end()+200]}); last = m.start(); break
        res['files'][f] = {'sha256': sha, 'chars': len(txt), 'form_feeds': len(ff), 'designation_hits': a_hits, 'gettysburg_passages': g_hits}
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
    for f, r in res['files'].items(): print(f, len(r['designation_hits']), len(r['gettysburg_passages']))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])

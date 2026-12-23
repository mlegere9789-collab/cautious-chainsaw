"""FP5 probe lane: a normalized corpus of every held text (tmp/library, tmp/kit-*/lib, the sources of the registry) for the quotation probes (F3, F4).
Normal form: lower case, every run of characters that is not a letter or a digit becomes one space, a hyphen at a line end is joined ('Fif- teenth' -> 'fifteenth' is tried as a second form)."""
import glob, os, pickle, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

FOLD = str.maketrans({'\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u2014': '-', '\u2013': '-', '\u00a0': ' ', 'ſ': 's'})
NONALNUM = re.compile(r'[^a-z0-9]+')


def norm(s):
    return NONALNUM.sub(' ', s.translate(FOLD).lower()).strip()


def norm_joined(s):
    """the hyphen at a line end joined: 'fif- teenth' -> 'fifteenth'"""
    return norm(re.sub(r'-\s*\n\s*|-\s+(?=[a-z])', '', s.translate(FOLD)))


def files():
    out = []
    for pat in ('tmp/library/**/*.txt', 'tmp/kit-*/lib/**/*.txt', 'tmp/kit-*/lib/*.txt', 'tmp/digits2/**/*.txt'):
        out += glob.glob(os.path.join(K.ROOT, pat), recursive=True)
    for sid, rec in K.registry().items():
        p = os.path.join(K.ROOT, rec['local_path'])
        if os.path.exists(p):
            out.append(p)
    seen, res = set(), []
    for f in out:
        r = os.path.realpath(f)
        if r not in seen and os.path.getsize(r) > 2000:
            seen.add(r)
            res.append(r)
    return sorted(res)


def build(cache):
    """{path: normalized text}"""
    if os.path.exists(cache):
        with open(cache, 'rb') as f:
            return pickle.load(f)
    corp = {}
    for p in files():
        try:
            with open(p, encoding='utf-8', errors='replace', newline='') as f:
                t = f.read()
        except OSError:
            continue
        corp[p] = (norm(t), norm_joined(t))
    tmp = cache + '.%d.tmp' % os.getpid()
    with open(tmp, 'wb') as f:
        pickle.dump(corp, f, protocol=4)
    os.replace(tmp, cache)
    return corp


def write_normalized(outdir, corpus=None):
    """write the corpus as one normalized line per text (NNNN.n.txt, and NNNN.j.txt with the line-end hyphens joined) and index.json: the input of fp5_probe_f4.py (ripgrep)"""
    import json
    os.makedirs(outdir, exist_ok=True)
    idx = {}
    for i, p in enumerate(files()):
        try:
            with open(p, encoding='utf-8', errors='replace', newline='') as f:
                t = f.read()
        except OSError:
            continue
        a, b = norm(t), norm_joined(t)
        with open(os.path.join(outdir, '%04d.n.txt' % i), 'w') as f:
            f.write(a + '\n')
        if b != a:
            with open(os.path.join(outdir, '%04d.j.txt' % i), 'w') as f:
                f.write(b + '\n')
        idx[i] = p
    with open(os.path.join(outdir, 'index.json'), 'w') as f:
        json.dump(idx, f)
    return len(idx)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--write':
        print(write_normalized(sys.argv[2]), 'texts written')

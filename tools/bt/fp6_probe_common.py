"""FP6 probe lane: shared helpers of the family scripts tools/bt/fp6_probe_<family>.py (G1 to G6). Builds on fp5_probe_common (every line of the 26 groups, the texts of notes and waivers, the source loader).

    vocabulary(cache)  {token: frequency} over every held text of the registry and of the sources declared by the 26 groups (alphanumeric tokens, lower case)
    neighbours(tok, vocab_index)  frequent tokens at edit distance 1 or 2
"""
import os, pickle, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fp5_probe_common as C
import kit_evidence_lib as K

TOK = re.compile(r"[A-Za-z0-9]+")
FOLD = str.maketrans({'\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u2014': '-', '\u2013': '-', '\u00a0': ' '})


def toks(s):
    return TOK.findall(s)


def held_paths():
    out = {}
    for rec in list(K.registry().values()) + list(C.declared().values()):
        p = os.path.join(K.ROOT, rec['local_path'])
        if os.path.exists(p):
            out[os.path.realpath(p)] = 1
    return sorted(out)


def vocabulary(cache):
    """{token (lower case): count} of the held texts; pickled at `cache`"""
    if os.path.exists(cache):
        with open(cache, 'rb') as f:
            return pickle.load(f)
    import collections
    cnt = collections.Counter()
    for p in held_paths():
        with open(p, encoding='utf-8', errors='replace') as f:
            t = f.read()
        cnt.update(w.lower() for w in TOK.findall(t))
    tmp = cache + '.%d.tmp' % os.getpid()
    with open(tmp, 'wb') as f:
        pickle.dump(dict(cnt), f, protocol=4)
    os.replace(tmp, cache)
    return dict(cnt)


def lev(a, b, cap=3):
    """Levenshtein distance (Damerau transposition counted as one), cut at cap"""
    if abs(len(a) - len(b)) >= cap:
        return cap
    prev2, prev = None, list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        lo = cap
        for j, cb in enumerate(b, 1):
            c = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            if prev2 is not None and i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                c = min(c, prev2[j - 2] + 1)
            cur[j] = c
            lo = min(lo, c)
        if lo >= cap:
            return cap
        prev2, prev = prev, cur
    return min(prev[-1], cap)


def deletes(w, k=2):
    out = {w}
    frontier = {w}
    for _ in range(k):
        nxt = set()
        for x in frontier:
            for i in range(len(x)):
                nxt.add(x[:i] + x[i + 1:])
        out |= nxt
        frontier = nxt
    return out


class Index:
    """symmetric-delete index of the frequent tokens: neighbours(tok) -> [(token, count, distance)] with distance 1 or 2"""

    def __init__(self, vocab, min_count=40, min_len=3):
        self.vocab = vocab
        self.idx = {}
        for w, c in vocab.items():
            if c >= min_count and len(w) >= min_len:
                for d in deletes(w):
                    self.idx.setdefault(d, []).append(w)

    def neighbours(self, tok):
        seen = set()
        out = []
        for d in deletes(tok):
            for w in self.idx.get(d, ()):
                if w != tok and w not in seen:
                    seen.add(w)
                    dist = lev(tok, w)
                    if dist <= 2:
                        out.append((w, self.vocab[w], dist))
        return sorted(out, key=lambda x: (x[2], -x[1]))

"""FP6 probe family G1b (the exact part of G1): a token of the quote that is a damaged copy of a token that the line itself states (value names, designation, unit, rank words, place) while the text of the line
does not name it: the quote keeps the layer's misprint of a name or word that decides the claim ('Lysandbr' for the value's Lysander, 'Thohas H. Nbill' for Thomas H. Neill) and the note is silent.
A quote token T is a hit when it is not itself among the value's tokens, is not an English word or a frequent corpus token (fp6_probe_g1), and a value or unit-name token V with the same initial letter or length (+-2) has
difflib ratio >= 0.6 to T; the line's text must not name T (a sentence with misprint talk: OCR, layer, scan, prints, reads, misprint ...) and the line must not be an image_row line whose quote is the whole label of the row
(convention) unless the token is a name of the value.
    python -I tools/bt/fp6_probe_g1b.py [--json OUT]
"""
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp6_probe_common as PC
import fp6_probe_g1 as G1
import fp5_probe_common as C


def value_tokens(o):
    v = o.get('value')
    s = json.dumps(v, ensure_ascii=False) if v is not None else ''
    s = re.sub(r'"(?:order|from|to|date|period|row_columns|row|scope|kind|label_read|basis|state)":\s*(?:"[^"]*"|\[[^\]]*\]|[^,}]*)', ' ', s)
    toks = {t for t in PC.toks(s) if len(t) >= 4 and not t.isdigit()}
    for k in ('unit_id', 'parent_unit_id'):
        pass
    return toks


def probe(vocab=None, index=None):
    if vocab is None:
        vocab = PC.vocabulary(G1.CACHE)
    eng = G1.english()
    hits = []
    for g, ln, o in C.lines():
        q = o.get('quote')
        if not isinstance(q, str):
            continue
        vt = value_tokens(o)
        if not vt:
            continue
        vlow = {t.lower() for t in vt}
        named = G1.named_tokens(o)
        for raw in PC.toks(q.translate(PC.FOLD)):
            t = raw.lower()
            if len(t) < 4 or t in vlow or t in eng or t.isdigit() or t in named:
                continue
            c = vocab.get(t, 0)
            best = None
            for v in vt:
                vl = v.lower()
                if abs(len(vl) - len(t)) > 2 or (vl[0] != t[0] and abs(len(vl) - len(t)) > 1):
                    continue
                r = difflib.SequenceMatcher(None, t, vl).ratio()
                if r >= 0.6 and (best is None or r > best[0]):
                    best = (r, v)
            if best:
                hits.append({'id': o['id'], 'quote_mode': o.get('quote_mode'), 'token': raw, 'value_token': best[1], 'ratio': round(best[0], 2), 'count': c, 'quote': q[:90]})
    return hits


if __name__ == '__main__':
    h = probe()
    print(len(h), 'hits on', len({x['id'] for x in h}), 'lines')
    for x in h:
        print(x['id'], x['quote_mode'], '|', x['token'], '->', x['value_token'], x['ratio'], 'count', x['count'], '|', x['quote'][:60])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)

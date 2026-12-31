"""Re-find, in the held texts, every phrase of the report words that app/data/reconstructions.json carries (round 17, DEC-RECON-ARRIVALS-2).

    python3 -I tools/bt/verify_recon_words.py [--require] [--json] [--staged]

--staged checks the words of horde/q20b/staged-three-companies.json instead (the place, road and words read for three companies that are not yet in the roster: DEC-RECON-Q20-2).

What is checked: the `words` of every reconstructed road (`roads`), of every reading of a road conflict that rests on words (`road_conflicts`), of every place a
report names in words (`places` with `named`) and every basis item of kind `report_words` of a reconstructed stop and the `words` of every reconstructed strength (the label of the row of a return). Each phrase (at most 15 words) must be found, exactly
and case-sensitively on the whitespace-collapsed, hyphen-joined text, in the held text of the source it names, and the record and printed page that the finder
prints for it must be the ones the words name:
  OR27-<part>-R<nnn> / OR27-3-D<nnnn>   tools/bt/or27_find.py --verify   (record id and printed page of the hit)
  MI-S011, PA2-S029, NY3-S024          tools/bt/statevol_find.py --verify  (section id and printed page of the hit)
  HOWARD-1907                           the held text tmp/library/conflicts/C-039/howard-1907_djvu.txt (whitespace-collapsed substring)
The source texts live under tmp/ (not in git). Without them every phrase is SKIPPED and the exit code is 0, unless --require is given (then 1): a phrase that cannot be
re-found is a failed lookup, never a pass. Nothing is fetched."""
import json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
DATA = os.path.join(BT, 'app', 'data', 'reconstructions.json')
STAGED = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'q20b', 'staged-three-companies.json')
HOWARD = os.path.join(ROOT, 'tmp', 'library', 'conflicts', 'C-039', 'howard-1907_djvu.txt')
BL3_TEXT = os.path.join(ROOT, 'tmp', 'src-txt', 'battlesleadersof03cent.txt')      # Battles and Leaders of the Civil War vol. 3 (1888), the held OCR text; the section id (BL3-S030) is the index's, the page is not re-derived here
HERE = os.path.dirname(os.path.abspath(__file__))


def items(doc):
    out = []
    for r in doc.get('roads', []):
        for w in r.get('words', []): out.append((r['id'], w))
    for c in doc.get('road_conflicts', []):
        for rd in c.get('readings', []):
            for w in rd.get('words', []): out.append((c['id'] + '/' + rd['key'], w))
    for p in doc.get('places', []):
        if p.get('named'):
            for w in p.get('words', []): out.append((p['id'], w))
    for st in doc.get('strengths', []):                                    # DEC-RECON-Q20-2: the row label (or the words) a reconstructed strength rests on
        for w in st.get('words', []): out.append((st['unit'] + '/strength', w))
    for e in doc.get('positions', []):
        for b in e.get('basis', []):
            if b.get('kind') == 'report_words': out.append((e['id'], b))
    return out


def items_staged(doc):
    return [(u['unit'] + '/staged', w) for u in doc.get('units', []) for w in u.get('words', [])]


def nums(p): return re.findall(r'\d+', str(p))


def page_ok(want, got):
    a, b = nums(want), nums(got)
    return bool(a) and bool(b) and (a[0] == b[0] or (len(a) > 1 and a[-1] == b[0]) or (len(b) > 1 and b[0] in a))


def check(w):
    rep, ph = w['report'], w['phrase']
    if rep.startswith('OR27-'):
        p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'or27_find.py'), '--verify', ph], capture_output=True, text=True, cwd=ROOT)
        if p.returncode != 0: return 'NOT FOUND', p.stdout.strip()[:120] or p.stderr.strip()[-160:]
        m = re.search(r'\[OR Ser\.I vol\.27 pt\.\d, (OR27-\S+) .*?, p\. ([^\]]+)\]', p.stdout)
        if not m: return 'ERROR', p.stdout.strip()[:160]
        return ('OK' if m.group(1) == rep and page_ok(w['page'], m.group(2)) else 'MISMATCH'), f'found in {m.group(1)} p. {m.group(2)}'
    if re.match(r'(MI|PA2|NY3)-S\d+$', rep):
        vol = rep.split('-')[0]
        p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'statevol_find.py'), '--verify', ph, '--vol', vol], capture_output=True, text=True, cwd=ROOT)
        if p.returncode != 0: return 'NOT FOUND', p.stdout.strip()[:120] or p.stderr.strip()[-160:]
        m = re.search(r'FOUND \S+ (\S+) page=(\S+)', p.stdout)
        if not m: return 'ERROR', p.stdout.strip()[:160]
        return ('OK' if m.group(1) == rep and page_ok(w['page'], m.group(2)) else 'MISMATCH'), f'found in {m.group(1)} p. {m.group(2)}'
    if rep == 'HOWARD-1907':
        if not os.path.exists(HOWARD): return 'SKIP', 'held text absent'
        t = re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', open(HOWARD, encoding='utf-8', errors='replace').read()))
        return ('OK' if re.sub(r'\s+', ' ', ph) in t else 'NOT FOUND'), 'Howard 1907 held text'
    if re.match(r'BL3-S\d+$', rep):
        if not os.path.exists(BL3_TEXT): return 'SKIP', 'held text absent'
        t = re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', open(BL3_TEXT, encoding='utf-8', errors='replace').read()))
        return ('OK' if re.sub(r'\s+', ' ', ph) in t else 'NOT FOUND'), 'Battles and Leaders vol. 3 held text (page not re-derived)'
    return 'ERROR', f'unknown source {rep}'


def main():
    ap = sys.argv[1:]
    staged = '--staged' in ap
    doc = json.load(open(STAGED if staged else DATA, encoding='utf-8'))
    have_tmp = os.path.isdir(os.path.join(ROOT, 'tmp', 'library', 'or27'))
    rows = []
    for where, w in (items_staged(doc) if staged else items(doc)):
        if not have_tmp and not w['report'].startswith(('HOWARD', 'BL3')): rows.append((where, w['report'], w['page'], 'SKIP', 'the held texts (tmp/library) are absent')); continue
        st, note = check(w); rows.append((where, w['report'], w['page'], st, note))
    bad = [r for r in rows if r[3] in ('NOT FOUND', 'MISMATCH', 'ERROR') or (r[3] == 'SKIP' and '--require' in ap)]
    if '--json' in ap: print(json.dumps([dict(zip(('where', 'report', 'page', 'status', 'note'), r)) for r in rows], indent=1))
    else:
        for r in rows:
            if r[3] != 'OK': print(' | '.join(map(str, r)))
        print(f'{len(rows)} phrases: ' + ', '.join(f'{k} {sum(1 for r in rows if r[3] == k)}' for k in sorted({r[3] for r in rows})))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

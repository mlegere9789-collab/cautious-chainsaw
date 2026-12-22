#!/usr/bin/env python3
"""Applies the closing of the context-card reading to the evidence files of us-art-corps and us-cav and to the gap-search record:
the new evidence lines, the gap notes rewritten with the reconciled read counts (gap_counts.json), the units that left a gap, the record entry of the changed gaps.
It works on scratch copies, runs both checkers on each file (--coverage --require-complete and --strict), re-reads the hash of every file it replaces and replaces it atomically.
    python3 apply_closing.py [--dry]"""
import collections, gzip, hashlib, json, os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 7)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, HERE)
import kit_gap_search as G1
import kit_gap_search2 as G2
import kit_gap_precision as GP
import newlines as NL
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
REC = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')
CID = '6772fbdf3452'
counts = json.load(open(os.path.join(HERE, 'gap_counts.json')))['gaps']
quality = json.load(open(os.path.join(HERE, 'quality_result.json')))


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def pct(x):
    return '%.1f%%' % (100 * x)


def block(gid, paren, N, c):
    Q = c['cards']
    r0 = N - Q
    one, two, three, closing_only = c['read_by_1_lane'], c['read_by_2_lanes'], c['read_by_3_lanes'], c['read_by_0_lanes_closing_only']
    v = c['verdicts']
    lane = c['by_lane']
    parts = []
    parts.append("The context sections of the held texts (%s) surfaced %d passages for this gap. %d of them were read in the first reading (all of the sections and reports of the unit, and a seeded sample of the others); "
                 "the other %d were kept as context cards (the list of context cards kept with the record) and every one of those %d cards was then read in the text around its hit: %d by one of the three readings of the queue "
                 "(the first third, the second third and the last third, whose groupings overlap), %d by two of them and %d by all three" % (paren, N, r0, Q, Q, one, two, three))
    if closing_only:
        parts[-1] += ", and %d that none of the three reading files covers (found by matching every card of the queue to the verdict rows by its text, unit and gap; ctx-read/closing/uncovered.json) in the closing reading" % closing_only
    parts[-1] += ". So %d of %d passages are read and 0 are not read; no rule that sets passages aside is used for the context cards." % (N, N)
    parts.append("Cards read per reading (a card read by two is in both numbers): first third %d, second third %d, last third %d, closing reading %d." % (lane['first'], lane['second'], lane['third'], lane['closing']))
    cls = []
    cls.append('%d state the field for a unit (entered as lines or named in this note)' % v.get('S', 0))
    cls.append('%d are not a statement' % v.get('N', 0))
    cls.append('%d name another man, body or regiment' % v.get('U', 0))
    cls.append('%d belong to another campaign or year' % v.get('P', 0))
    cls.append('%d state another field' % v.get('F', 0))
    if v.get('L'):
        cls.append('%d come from a source that is only a lead' % v['L'])
    if v.get('differ'):
        cls.append('%d were put in different classes of no statement by two readings (none of them as a statement)' % v['differ'])
    parts.append("Each card counted once: " + ', '.join(cls[:-1]) + (' and ' if len(cls) > 1 else '') + cls[-1] + "; the verdicts are kept in ctx-read/first/, ctx-read/second/, ctx-read/third/ and ctx-read/closing/, and these counts replace the sums of the readings, which counted a card twice where two of them read it.")
    parts.append("Limits: a card was read in the text around its hits (170 characters either side of each of up to five hits, and wider where a statement was possible or a number was in doubt); a statement more than 170 characters from every hit on a card that was not opened wider could have been missed. "
                 "The context search itself surfaced about two thirds of the statements known beforehand (recall 66.3%% of 300, 95%% interval 60.7%% to 71.7%%; provisional, to be replaced by the figure of the recall measurement now under way), so a statement the search did not surface as a card is not excluded by this reading. "
                 "A seeded check of 200 'no statement' verdicts of each reading, re-read in wider windows, found %d missed in the first third, %d in the second third and %d in the last third (95%% upper bounds %s, %s and %s)." % (
                     quality['first']['misses'], quality['second']['misses'], quality['third']['misses'], pct(quality['first']['upper']), pct(quality['second']['upper']), pct(quality['third']['upper'])))
    return ' '.join(parts)


EXTRA = {
    'us-art-corps:0312': " The 40 mentions of the battery that a rule on the scope of a mention would have set aside were read in full, since the field asks for a name and not a figure: none states its commander at Gettysburg.",
    'us-art-corps:0313': " One passage states the cap of the battery: the line us-art-corps:0367 (orders of 16 April 1863 to sew the red diamond on the crown of the caps); it is of the spring before the Chancellorsville campaign, and no statement of the headgear of the battery for 1 to 3 July 1863 was found, so the gap stands.",
    'us-art-corps:0311': " A statement of the guns of the Third New York Battery in the spring before the Chancellorsville campaign (six rifled guns, 3 May 1863) is entered as a line (us-art-corps:%(artid)s); it is of that spring and not of 1 to 3 July 1863, so the battery stays in this gap.",
    'us-cav:0214': " Captain Tewksbury's squadron of the First Massachusetts (Companies E and G), 'not numbering over eighty men' at Stevensburg on 9 June 1863, is a figure of a squadron, not of the regiment: not entered.",
    'us-cav:0216': " Captain Flint's detachment of the First Vermont 'opened fire upon them with carbines' at Miskell's Farm on the morning after 31 March 1863; the passage lies in a part of the scan of New York at Gettysburg, vol. 2, whose running head reads 'The Campaign of Chancellorsville' and which no source of this file declares, and the statement is of a detachment: not entered.",
    'us-cav:0218': " Sidearm statements were found in the closing reading of the context cards and entered as lines for the Second United States Cavalry (Beverly Ford, 9 June 1863: 'we rode pell-mell, with sabres in hand', sabre-blows and pistol-shots in the melee; us-cav:%(c0)s) and for the Eighth New York Cavalry (the order to draw sabres at the ford and the squadron that 'rushed upon the rebels with drawn sabres', from the history of the Eighth Illinois; us-cav:%(c1)s): both units left this gap. The First Pennsylvania (the sabre at Brandy Station, 9 June; us-cav:%(c2)s) and the Eighteenth Pennsylvania (hand-to-hand contests with the sabre at Hanover, 30 June; us-cav:%(c3)s) have lines for the days named. Seen and not entered: the Eighth New York's leveled pistols of 9 October 1863 (a prisoner's memoir) and the Tenth New York's charge with the saber near Auburn on 14 October 1863 (its own report), both after the campaign.",
}


def rebuild(gap, N, c, extra_fmt):
    note = gap['note']
    i = note.find('The context sections of the held texts')
    j = note.find('Held texts searched in full')
    assert i >= 0 and j > i, gap['id']
    m = re.match(r"The context sections of the held texts \((.*?)\) surfaced (\d+) passages for this gap", note[i:])
    paren = m.group(1)
    assert int(m.group(2)) == N, (gap['id'], m.group(2), N)
    extra = EXTRA.get(gap['id'], '') % extra_fmt
    if extra and extra.strip()[:60] in note[:i]:
        extra = ''                                          # a sentence another reading of the gap has already moved before the context sentence stays where it is
    new = block(gap['id'], paren, N, c) + extra
    return note[:i] + new + ' ' + note[j:]


def surfaced(note):
    return int(re.search(r'surfaced (\d+) passages for this gap', note).group(1))


def build(read_state):
    cav_raw, art_raw, rec = read_state
    cav = [json.loads(x) for x in cav_raw]
    art = [json.loads(x) for x in art_raw]
    cmx = max(int(o['id'][-4:]) for o in cav if o['type'] == 'evidence')
    amx = max(int(o['id'][-4:]) for o in art if o['type'] == 'evidence')
    src = {o['id']: o for o in cav if o['type'] == 'source'}
    newcav = NL.lines_cav(cmx + 1, src)
    newart = NL.line_art(amx + 1)
    fmt = {'artid': newart[0]['id'].split(':')[1], 'c0': newcav[0]['id'].split(':')[1], 'c1': newcav[1]['id'].split(':')[1], 'c2': newcav[2]['id'].split(':')[1], 'c3': newcav[3]['id'].split(':')[1]}
    changed = {'us-cav': set(), 'us-art-corps': set()}
    P = rec['precision']
    for grp, lines in (('us-cav', cav), ('us-art-corps', art)):
        for g in lines:
            if g.get('type') != 'gap' or g['id'] not in counts:
                continue
            c = counts[g['id']]
            N = surfaced(g['note'])
            g['note'] = rebuild(g, N, c, fmt)
            changed[grp].add(g['id'])
    # the units that have a line leave the gap (0218: the Second United States and the Eighth New York)
    g218 = next(o for o in cav if o.get('id') == 'us-cav:0218')
    leave = {'us-cav-1d-merritt-2us', 'us-cav-1d-gamble-8ny'}
    keep = [u for u in g218['unit_ids'] if u not in leave]
    assert len(keep) == len(g218['unit_ids']) - 2
    g218['unit_ids'] = keep
    units = G1.all_units()
    g218['scope']['unit_terms'] = sorted({t for u in keep for t in G1.unit_term_list(units.get(u) or {}, units)})
    g218['scope']['sig'] = G1.gap_sig(g218)
    g218['scope']['precision']['sig'] = G2.gap_sig2(g218, CID)
    pe = P['gaps']['us-cav:0218']
    pe['sig'] = g218['scope']['precision']['sig']
    pe['units_with_a_line'] = sorted(set(pe.get('units_with_a_line', [])) | leave)
    # the record: the closing reading
    cs = P['context_search']
    cs['closing_reading'] = json.load(open(os.path.join(HERE, 'closing_summary.json')))
    out = {}
    out['us-cav'] = [json.dumps(o, ensure_ascii=False, separators=(',', ':')) if (o.get('type') == 'gap' and o['id'] in changed['us-cav']) else raw for o, raw in zip(cav, cav_raw)] + [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in newcav]
    out['us-art-corps'] = [json.dumps(o, ensure_ascii=False, separators=(',', ':')) if (o.get('type') == 'gap' and o['id'] in changed['us-art-corps']) else raw for o, raw in zip(art, art_raw)] + [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in newart]
    return out, rec


def check(scratch_files, rec_scratch):
    ok = True
    env = dict(os.environ, KIT_GAP_RECORD=rec_scratch)
    for grp, path in scratch_files.items():
        for extra in (['--coverage', '--require-complete'], ['--strict']):
            r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'kit_evidence_check.py'), grp, '--file', path] + extra, env=env, capture_output=True, text=True)
            print(grp, extra, 'exit', r.returncode)
            if r.returncode != 0:
                print(r.stdout[-2500:], r.stderr[-800:])
                ok = False
    return ok


def main():
    dry = '--dry' in sys.argv
    for attempt in range(4):
        paths = {'us-cav': os.path.join(EV, 'us-cav.jsonl'), 'us-art-corps': os.path.join(EV, 'us-art-corps.jsonl')}
        hashes = {k: sha(p) for k, p in paths.items()}
        hashes['rec'] = sha(REC)
        cav_raw = [x.rstrip('\n') for x in open(paths['us-cav'], encoding='utf-8') if x.strip()]
        art_raw = [x.rstrip('\n') for x in open(paths['us-art-corps'], encoding='utf-8') if x.strip()]
        with gzip.open(REC, 'rt', encoding='utf-8') as f:
            rec = json.load(f)
        out, rec = build((cav_raw, art_raw, rec))
        d = tempfile.mkdtemp()
        scratch = {}
        for k, lines in out.items():
            scratch[k] = os.path.join(d, k + '.jsonl')
            with open(scratch[k], 'wb') as f:
                f.write(''.join(x + '\n' for x in lines).encode('utf-8'))
        rec_scratch = os.path.join(d, 'record.json.gz')
        with gzip.GzipFile(rec_scratch, 'wb', mtime=0) as fb:
            fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))
        if not check(scratch, rec_scratch):
            return 1
        if dry:
            print('dry run only; scratch in', d)
            return 0
        # the files other lanes edit: re-read every hash immediately before the replace; if one changed, start again from the file as it now stands
        if any(sha(paths[k]) != hashes[k] for k in paths) or sha(REC) != hashes['rec']:
            print('a file changed meanwhile; applying again on the new content')
            continue
        for k in paths:
            tmp = paths[k] + '.tmp-closing'
            with open(scratch[k], 'rb') as f, open(tmp, 'wb') as g:
                g.write(f.read())
            os.replace(tmp, paths[k])
        tmp = REC + '.tmp-closing'
        with open(rec_scratch, 'rb') as f, open(tmp, 'wb') as g:
            g.write(f.read())
        os.replace(tmp, REC)
        print('applied')
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())

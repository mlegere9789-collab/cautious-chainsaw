#!/usr/bin/env python3
"""Round 16, R16-8: use windows (setup and closing) of the hospital sites whose Q03.3 'hospital-no-use-window' item fails.

    python3 -I build_patch.py build             write hospitals.patch.json from evidence.py and sites.py (cuts every quote from the held text)
    python3 -I build_patch.py verify            re-read every quote of evidence.py against a fresh load of the held text (exit 1 on any miss)
    python3 -I build_patch.py check             apply hospitals.patch.json IN MEMORY to a copy of structures/hospitals.json and run the Q03.3 hospital test
                                                (the test of tools/bt/gates/q03_structures.py l.336-353, copied) on the 23 records; prints PASS/FAIL per site
    python3 -I build_patch.py searches [--out DIR]   re-run the logged searches over the held texts and print the counts (slow: loads about 2,000 texts)

structures/hospitals.json is a KEYED file (it changes the behaviour-cache key): this tool never writes it. hospitals.patch.json is the staged change for the coordinator.
Reads only (tmp/library, structures/hospitals.json, the patch)."""
import os, re, sys, json, subprocess, hashlib, importlib.util, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
LIB = os.path.join(ROOT, 'tmp', 'library')
HOSP = os.path.join(ROOT, 'docs', 'battle-theatre', 'structures', 'hospitals.json')
PATCH = os.path.join(HERE, 'hospitals.patch.json')
spec = importlib.util.spec_from_file_location('evidence', os.path.join(HERE, 'evidence.py'))
EVM = importlib.util.module_from_spec(spec); spec.loader.exec_module(EVM)
E = EVM.E


def norm(t):
    t = re.sub(r'-\s*\n\s*', '', t)
    return re.sub(r'\s+', ' ', t)


_cache = {}
def load(rel, kind='txt'):
    k = (rel, kind)
    if k not in _cache:
        p = os.path.join(LIB, rel)
        if kind == 'pdf':
            t = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout
        else:
            t = open(p, errors='replace').read()
        _cache[k] = norm(t)
    return _cache[k]


def cut(e):
    t = load(e['file'], e['kind'])
    i = t.find(e['start'])
    if i < 0:
        raise SystemExit('start anchor not found: %s' % e['id'])
    j = t.find(e['end'], i)
    if j < 0:
        raise SystemExit('end anchor not found: %s' % e['id'])
    return t[i:j + len(e['end'])], i


def cmd_verify():
    patch = json.load(open(PATCH))
    bad = 0
    for eid, rec in patch['evidence'].items():
        t = load(rec['file'], rec['kind'])
        n = t.count(rec['quote'])
        fresh, off = cut(E[eid])
        ok = n >= 1 and fresh == rec['quote']
        print('%-18s %s  (%d occurrence(s), offset %d, %d chars)' % (eid, 'OK  ' if ok else 'FAIL', n, off, len(rec['quote'])))
        bad += (not ok)
    # every evidence id used by a site exists
    used = set()
    for s in patch['sites'].values():
        used |= set(s.get('evidence_used', []))
    missing = used - set(patch['evidence'])
    print('evidence ids used but not defined:', sorted(missing))
    print('verify: %d quotes, %d failed' % (len(patch['evidence']), bad + len(missing)))
    sys.exit(1 if bad or missing else 0)


def hospital_item(h):
    """The test of tools/bt/gates/q03_structures.py l.336-353 (the hospital sites), on one record."""
    sw = ((h.get('setup_window') or {}).get('window')) or None
    cw = ((h.get('closing_window') or {}).get('window')) or None
    reasons = []
    if not sw or not (sw[0] or sw[1]):
        reasons.append('no setup window')
    if not cw or not (cw[0] or cw[1]):
        reasons.append('no closing window')
    if sw and cw:
        a, b = (sw[1] or sw[0]), (cw[0] or cw[1])
        if a and b and a > b:
            reasons.append('the closing window (%s) begins before the setup window ends (%s)' % (b, a))
    return reasons


def cmd_check():
    patch = json.load(open(PATCH))
    hosp = json.load(open(HOSP))
    before = {h['id']: hospital_item(h) for h in hosp['hospitals']}
    for h in hosp['hospitals']:
        s = patch['sites'].get(h['id'])
        if not s:
            continue
        for k in ('setup_window', 'closing_window'):
            p = s.get(k)
            if p and p.get('apply'):
                h[k] = json.loads(json.dumps(p['set']))
    after = {h['id']: hospital_item(h) for h in hosp['hospitals']}
    npass = sum(1 for v in after.values() if not v); nb = sum(1 for v in before.values() if not v)
    for hid in sorted(after):
        print('%s  before %-4s  after %-4s  %s' % (hid, 'PASS' if not before[hid] else 'FAIL', 'PASS' if not after[hid] else 'FAIL', '; '.join(after[hid])))
    print('hospital items passing: %d of %d before, %d of %d after' % (nb, len(after), npass, len(after)))
    # the patch must not widen a window it does not own: setup/closing already present are not overwritten
    for hid, s in patch['sites'].items():
        h = next(x for x in json.load(open(HOSP))['hospitals'] if x['id'] == hid)
        for k in ('setup_window', 'closing_window'):
            p = s.get(k)
            if p and p.get('apply') and h.get(k) and (h[k].get('window') or [None, None])[:2] != [None, None]:
                print('WARNING: %s %s already holds a window %s; the patch would replace it' % (hid, k, h[k]['window']))


# ----------------------------------------------------------------------------------------------------------------------------------
# the logged searches (search_logs/EG-0957.json); the reading of the hits is mine and is stated in each entry
def groups_of(rel):
    a = rel.split('/')
    if a[0] in ('or27', 'law2', 'law3'):
        return 'Official Records vol. 27 and the law texts (tmp/library/or27, law2, law3)'
    if a[0] == 'ws9':
        return 'ws9 newspapers (Adams Sentinel, Gettysburg Compiler 1863)' if re.search(r'ADAMS-SENTINEL|GBG-COMPILER', a[-1]) else 'ws9 books (state volumes, histories)'
    if a[0] == 'web':
        return {'nps': 'National Park Service texts (web/nps)', 'ca': 'Chronicling America newspaper pages (web/ca)'}.get(a[1], 'web/' + a[1])
    return {'medical': 'medical texts (tmp/library/medical)', 'town': 'town and Christian/Sanitary Commission books (tmp/library/town)',
            'conflicts': 'conflict-set books (tmp/library/conflicts)', 'misc': 'state volumes and other books (tmp/library/misc)'}.get(a[0], a[0])


def all_texts():
    out = {}
    for r, _, fs in os.walk(LIB):
        if '/rosters' in r:
            continue
        for f in fs:
            if f.endswith('.txt') and 'mismatch' not in f and not f.endswith('.layout.txt'):
                p = os.path.join(r, f)
                out[os.path.relpath(p, LIB)] = norm(open(p, errors='replace').read())
    for rel in ('medical/NPS-SEM13-ESSAY5/essay5.original.pdf', 'medical/LETTERMAN-1866-PDF/medicalrecollect00lettuoft.pdf'):
        out[rel] = load(rel, 'pdf')
    return out


SEARCHES = [
 # id, sites, pattern, near [(regex, window)], supporting evidence files, what was read
 ('S01', ['H-02'], r"St\.? Francis Xavier|Roman Catholic church|Catholic church|Catholic chapel", [(r'hospital|wounded', 500)],
  'the Catholic church of Gettysburg as a hospital: every hit read (Barton, Reily/Conewago, USCC 1863, Smith 1869, Duncan, Moore, Moss, the Presbyterian 175th book, the war-claims list, the NPS pages); two print a date of use (Reily: opened before noon of 1 July, used "several weeks"; Smith: in use on the Sabbath after the battle); none prints the day the church was cleared'),
 ('S02', ['H-04'], r"White Church|White.s Church|Peter Conover|Jonathan Young", [(r'hospital', 350)],
  'the I Corps hospital east of Rock Creek: hits read; Douglas (site), Brockett (5 July), Medical and Surgical History Case 937 (11-12 July), Duncan, USCC, the NPS tablet text; no closing day'),
 ('S03', ['H-04'], r"(First|1st) (Army )?Corps[’']?s? (field |division |general )?hospitals?|hospital of the First Corps",
  [(r'removed|broken up|closed|moved|General Hospital|until|weeks|July 2[0-9]|August|remained', 350), (r'Gettysburg', 2500)],
  'First Corps hospitals after the battle: hits read; the Atkinson essay (Norris: order 22 July, move 23 July or letter of 26 July) and two Medical and Surgical History cases that put a First Corps field hospital in use for nearly two weeks and for two months (kept as conflicting scenarios)'),
 ('S04', ['H-05', 'H-20'], r"McPherson['’]?s? (farm|barn|house|buildings)|McPherson (farm|barn)", [(r'hospital|aid station|surgeon', 500)],
  'the McPherson farm as a hospital: hits read; the NPS Historic Structures Report (wounded in the barn until the ambulances came, narrative of Sunday 5 July), the NPS Cultural Landscape and Inventory texts (field hospital; no date); the Official Records hits are unit movements'),
 ('S05', ['H-12'], r"Hummerb|Hummelb|Humelb|Hummelba|Hummel['’]?s? (house|farm)|Hummelbaugh", [(r'hospital|Barksdale|wounded|surgeon', 500)],
  'the Hummelbaugh house as a hospital (spellings Hummerbach, Hummelbaugh): Duncan prints that Barksdale was taken there, late on 2 July, "a hospital of the Second Corps"; the NPS texts say hospital use without a day; nothing prints when it ceased'),
 ('S06', ['H-13'], r"Trostle|Trostel|Trossel|Frastle|Trosle", [(r'hospital', 400)],
  'the Trostle farm(s) as hospitals: hits read; the NPS Cultural Landscapes Inventory (house used as a hospital after the Confederate army left on 5 July, and "at the close of the battle"), Duncan and Douglas (the VI Corps hospital at the house of John Trostle east of Rock Creek: a different farm), the NPS tablet text'),
 ('S07', ['H-14'], r"(Sixth|6th|VI\.?) (Army )?Corps[’']?s? (field |division )?hospital|hospital of the (Sixth|6th)", [(r'Gettysburg|July [1-9]|August', 400)],
  'the VI Corps hospital: hits read; Medical and Surgical History Case 657 (admitted on the 4th, transferred on the 26th) and Case 3 (received soon after the wound of 3 July); the other hits are the Wilderness and Petersburg'),
 ('S08', ['H-15', 'H-21'], r"(Twelfth|12th|XII\.?) (Army )?Corps[’']?s? (field |division )?hospital|hospital of the (Twelfth|12th)", [(r'Gettysburg', 2500)],
  'the XII Corps hospital at the Bushman house: hits read; Medical and Surgical History cases 37, 970, 1901 and 847, Douglas, Bragdon (Maine at Gettysburg), Souder (27 July), Atkinson'),
 ('S09', ['H-15', 'H-21'], r"Bushman", [(r'hospital|wounded|surgeon', 400)],
  'the Bushman farm: hits read; Douglas, Duncan, Maine at Gettysburg, the History of Adams County sketches; Duncan names Louis Bushman\'s house for Colonel Willard'),
 ('S10', ['H-16'], r"Leister", [(r'hospital|wounded|surgeon', 400)],
  'the Leister house and barn: hits read; the NPS Cultural Landscape (hospital after the fighting ceased on 3 July) and the Historic Structures Report (temporary hospital); nothing about when it ceased; the one Medical and Surgical History hit is the surname Heister'),
 ('S11', ['H-17'], r"hospitals?[^.]{0,160}(closed|broken up|abandoned|discontinued|consolidated|no more|entirely removed)|(closed|broken up|abandoned|discontinued|consolidated|no more|entirely removed)[^.]{0,160}hospitals?",
  [(r"Rock Creek|White Run|White.s Creek|Bushman|Schwartz|Schwietzel|Conover|Lightner|corps hospitals|Twelfth Corps|Fifth Corps|Third Corps|Second Corps|Eleventh Corps", 500), (r'Gettysburg', 1500), (r'July|August|1863', 600)],
  'the corps hospitals on Rock Creek and White Run: all hits read; Duncan (Second Corps hospital closed 7 August), the Atkinson essay quoting Souder (27 July), Brockett and Moore (broken up, undated)'),
 ('S12', ['H-18'], r"Hankey|Poor ?house|Almshouse|alms-house|Alms House|Wolf['’]?s? (field|farm|house)|Daniel Lady", [(r'hospital|wounded', 300)],
  'Hankey, the Poorhouse (Almshouse), Wolf and Lady as hospitals: all hits read; no text prints a Hankey, Wolf or Lady hospital; the Almshouse held wounded on 1 July (Wilkeson) and a Dr. Goodman served there (Atkinson), without a window'),
 ('S13', ['H-19'], r"Daniel Lady|Lady['’]?s? (farm|barn|house)|Lady farm", [],
  'the Daniel Lady farm: all hits read; one NPS seminar essay places Lee or Ewell there on 1-2 July (O\'Neal); the others are the word lady; no hospital use is printed'),
 ('S14', ['H-20'], r"(Confederate|rebel)[^.]{0,150}(hospital|wounded)", [(r"Seminary|Schmucker|Pennsylvania College", 300), (r'Gettysburg', 1500), (r'July 4|4th of July|fourth of July|came under our control|under our control|August|weeks', 500)],
  'Confederate wounded at the Seminary and the College: hits read; Wentz (over 400 Confederate wounded at once after the retreat; Court House and College church patients added on 9-10 August), the Atkinson essay (about 200 still at the Seminary in the first week of August), Buehler, the Service Magazine; Letterman p. 198 is found by the verified search of the Official Records text'),
 ('S15', ['H-21'], r"Rose['’]?s? (farm|barn)|George Rose|Slyder|Bushman['’]?s? barn", [(r'hospital|wounded|surgeon', 400)],
  'the Rose and Slyder farms as hospitals: all hits read; none says hospital use (they are the Union line of 2 July, a burial, maps, a ruin); only the barn of the XII Corps hospital at Bushman\'s is printed full of Confederate wounded (Bragdon)'),
 ('S16', ['H-22'], r"(court.?house|churches|Express Office|School House|school-house)[^.]{0,200}hospital|hospital[^.]{0,200}(court.?house|churches|Express Office)",
  [(r'August|Aug\.|vacated|cleared|removed|consolidated|until|weeks', 300), (r'Gettysburg', 1500)],
  'the town hospitals: all hits read; Wentz (9-10 August, Court House and Christ church patients added to the Seminary), Atkinson (Express Office and School House hospitals in the first week of August), Douglas (the Sanitary Commission school-house, not a hospital)'),
]
SEARCH_DATE = '2026-12-23'


def cmd_searches(out=None):
    texts = all_texts()
    patch = json.load(open(PATCH))
    log = []
    for sid, sites, pat, near, reading in SEARCHES:
        rx = re.compile(pat, re.I); nl = [(re.compile(a, re.I), w) for a, w in near]
        per = collections.defaultdict(lambda: collections.defaultdict(list))
        nfiles = collections.Counter()
        for rel, t in texts.items():
            nfiles[groups_of(rel)] += 1
            for m in rx.finditer(t):
                if any(not r.search(t[max(0, m.start() - w):m.end() + w]) for r, w in nl):
                    continue
                per[groups_of(rel)][rel].append(m.start())
        # a group is 'found' only if a hit lies within 800 characters of a quote that this search is meant to find (evidence of the sites searched)
        spans = []
        for s_ in sites:
            for eid in patch['sites'][s_].get('evidence_used', []):
                ev = patch['evidence'][eid]
                spans.append((ev['file'], ev['offset_in_normalised_text'] - 800, ev['offset_in_normalised_text'] + ev['quote_chars'] + 800))
        applied = any((patch['sites'][s_].get(k) or {}).get('apply') for s_ in sites for k in ('setup_window', 'closing_window'))
        loc_common = 'local texts of tmp/library (whitespace-collapsed, end-of-line hyphenation joined, case-insensitive), regex /%s/' % pat + (' with all of: ' + '; '.join('/%s/ within %d characters' % (a, w) for a, w in near) if near else '') + ' (tools: build_patch.py searches, round16/staging/hospitals), for ' + ', '.join(sites)
        total = 0
        for g in sorted(nfiles):
            files = per.get(g, {})
            n = sum(len(v) for v in files.values()); total += n
            if not n:
                continue
            found = any(f == sf and a <= o <= b for f, v in files.items() for o in v for sf, a, b in spans)
            top = sorted(files.items(), key=lambda x: -len(x[1]))[:8]
            log.append(dict(source_id='%s: %s' % (sid, g), locator=loc_common, date_searched=SEARCH_DATE, result='found' if found else 'negative',
                            note='%d hit(s) in %d file(s): %s. %s' % (n, len(files), ', '.join('%s (%d)' % (os.path.basename(f), len(c)) for f, c in top),
                                                                       (('Read: the hit(s) next to a quote of hospitals.patch.json (evidence of ' + ', '.join(sites) + ') support a window; the others print no use window for the site.') if applied else
                                                                        ('Read: the hit(s) next to a quote of hospitals.patch.json (evidence of ' + ', '.join(sites) + ') are a lead or a corroboration of a window the record already holds; no window is written from them; the others print no use window for the site.')) if found else
                                                                       'Read: none of these hits prints a setup or closing time for the site.')))
        quiet = [g for g in sorted(nfiles) if not per.get(g)]
        log.append(dict(source_id='%s: groups with no hit' % sid, locator=loc_common, date_searched=SEARCH_DATE, result='negative',
                        note='0 hits in %d file(s) of: %s. Reading of the hits found in the other groups: %s' % (sum(nfiles[g] for g in quiet), '; '.join(quiet), reading)))
        print(sid, sites, 'total hits', total, flush=True)
    path = out or os.path.join(HERE, 'EG-0957.search-log.json')
    json.dump(log, open(path, 'w'), indent=1, ensure_ascii=False)
    print('wrote', path, len(log), 'entries')


# ----------------------------------------------------------------------------------------------------------------------------------
def cmd_build():
    """Writes hospitals.patch.json from evidence.py and sites.py (the readings are in sites.py)."""
    sspec = importlib.util.spec_from_file_location('sites', os.path.join(HERE, 'sites.py'))
    SM = importlib.util.module_from_spec(sspec); sspec.loader.exec_module(SM)
    hosp = json.load(open(HOSP))
    byid = {h['id']: h for h in hosp['hospitals']}
    evid = {}
    for eid, e in E.items():
        q, off = cut(e)
        evid[eid] = dict(file='tmp/library/' + e['file'] if False else e['file'], kind=e['kind'], class_=e['klass'], work=e['work'], locator=e['locator'], page=e['page'],
                         quote=q, quote_chars=len(q), quote_sha256=hashlib.sha256(q.encode('utf-8')).hexdigest()[:16], offset_in_normalised_text=off, note=e['note'])
        evid[eid]['class'] = evid[eid].pop('class_')
    sites = {}
    for hid, s in SM.SITES.items():
        rec = byid[hid]
        out = dict(id=hid, hospital=rec['hospital'], corps_or_side=rec['corps_or_side'], status=s['status'], source_keys_in_record=rec['source_keys'], weak_source_in_record=rec['weak_source'],
                   record_before=dict(setup_window=rec.get('setup_window'), closing_window=rec.get('closing_window')), evidence_used=s['evidence_used'])
        for k, key in (('setup', 'setup_window'), ('closing', 'closing_window')):
            if k in s:
                p = s[k]
                out[key] = dict(apply=p['apply'], set=p['set'], tier=p['tier'], open_end=p['open_end'], bounds=p['bounds'], basis=p['basis'], scenarios=p['scenarios'])
        for k in ('gap', 'leads', 'conflicts', 'notes', 'corroboration'):
            if k in s:
                out['leads_not_applied' if k == 'leads' else k] = s[k]
        sites[hid] = out
    patch = dict(
        _doc='Round 16 R16-8 staged patch for docs/battle-theatre/structures/hospitals.json (KEYED: not edited here). For each of the 14 sites whose Q03.3 hospital item fails (H-02, H-04, H-05, H-12, H-13, H-14, H-15, H-16, H-17, H-18, H-19, H-20, H-21, H-22): the window(s) the held texts support, with tier, basis and the evidence ids of the table below, or the gap that stays. '
             'To apply: for every site with a setup_window or closing_window whose apply is true, replace the record\'s setup_window / closing_window by the object under `set` (the schema of the file); nothing else in the record changes. `python3 -I build_patch.py check` shows the effect in memory.',
        date='2026-12-23', round=16, item='R16-8', sources_dir='tmp/library (held texts); no archive.org data host was used',
        window_semantics='[earliest, latest, default] as in structures/hospitals.json meta.time_convention (naive local mean time as printed). A day printed without an hour is 00:00 to 23:59 of that day (granularity date). A closing window with only an earliest bound means: the site was in use on that day, the end is not printed (open_end true). app/src/structures/model.mjs hospitalState reads a closing window as phase "closing" from its earliest bound and "closed" only after its latest bound ends: an open end therefore shows the site as closing (uncertain) from that day on and never as closed.',
        tier_rule='documented: an official report, the Medical and Surgical History (compiled from the surgeons\' reports) or a participant\'s account of 1863-1870 prints the day; inferred: a reading is needed (a duration, a relative day, an elided noun, a patient\'s transfer), or the only source is a later book, article or Park Service text (precedent EG-0462); plausible-procedural: not used. The tier of a window is the weakest tier of its bounds.',
        conflict_rule='Where held sources disagree about an end, the window holds only the bound on which they agree and each statement is a scenario beside it; no default is chosen (Law cl. 6; DEC-CIN16-HOSP-2).',
        checks=dict(gate='tools/bt/gates/q03_structures.py l.336-353 (copied in build_patch.py check): a setup bound, a closing bound, setup end not after closing start'),
        sites=sites, evidence=evid,
        not_changed_but_noticed=[
            'H-11 (II Corps) prints "Medical work ended Jul 7" (Letterman p. 197, the medical officers) as the closing; Duncan prints the Second Corps hospital "closed on August Seventh" and Souder (27 July) has it still being moved: a different thing from the work of the officers; H-11 is not part of this item and is not changed.',
            'H-03 (Seminary, College, Court House, churches) closing "about Jul 29" (one tablet text for Pennsylvania Hall): Wentz prints Court House and College church patients still in town on 9-10 August; not changed.',
            'H-13 location note joins two Trostle farms (Plum Run and east of Rock Creek); see sites.H-13.conflicts.'])
    json.dump(patch, open(PATCH, 'w'), indent=1, ensure_ascii=False)
    print('wrote', PATCH, len(sites), 'sites,', len(evid), 'quotes')


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'verify':
        cmd_verify()
    elif c == 'build':
        cmd_build()
    elif c == 'check':
        cmd_check()
    elif c == 'searches':
        cmd_searches(sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None)
    else:
        print(__doc__)

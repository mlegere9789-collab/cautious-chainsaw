#!/usr/bin/env python3
"""Register entries EG-ANIM-14 .. EG-ANIM-25 (idempotent): the animation gaps G-ANIM-14..25 that clips and the animation notes carry and the register lacked.

    python3 -I tools/bt/register_anim_14_25.py           writes register/EG-ANIM-14..25.md, the search logs that have lookups, and their rows of register_index.json
    python3 -I tools/bt/register_anim_14_25.py --check   exits 1 if any of those files differs from what the tool writes (writes nothing)

Structure is that of EG-ANIM-01..13 (tools/bt/seed_register_visual.py). Text of each entry comes from the gap's own record (app/data/anim3d/drill-timing.json `gaps`, the
same text as drill-tables.mjs GAPS); the clip count and the tier split come from app/data/anim3d/clips.json (read only; that keyed file is not changed). Tier of an entry =
the weakest of the gap record's tier and the tiers of the clips that carry the gap (documented > inferred > plausible-procedural): an entry never claims more than a clip does.
Lookups: the counts in SCAN are those of a scripted case-insensitive scan of the held texts (tmp/library, *_djvu.txt and the other .txt under it, 150 files, whitespace
normalised, hyphenation joined) run on 2026-12-30; each is a count of mentions, a lead, and is not read as a source. No lookup was run for the entries not in SCAN."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
APP = os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'anim3d')
DATE = '2026-12-30'
IDS = ['G-ANIM-%02d' % i for i in range(14, 26)]
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}
RIDS = {'G-ANIM-16': ['R04', 'R05', 'R17'], 'G-ANIM-18': ['R04', 'R16', 'R17'], 'G-ANIM-19': ['R04', 'R16', 'R17']}
# (gap id, term, mentions, files) of the scripted scan of the held texts; leads only
SCAN = [('G-ANIM-14', 'behind a stone wall', 81, 29), ('G-ANIM-14', 'behind the wall', 24, 16), ('G-ANIM-14', 'behind a tree', 20, 15), ('G-ANIM-14', 'behind trees', 35, 21),
        ('G-ANIM-16', 'stretcher', 245, 40), ('G-ANIM-16', 'ambulance corps', 263, 27), ('G-ANIM-16', 'litter', 322, 60),
        ('G-ANIM-17', 'prolonge', 277, 61), ('G-ANIM-17', 'handspike', 47, 20),
        ('G-ANIM-18', 'horse artillery', 328, 49), ('G-ANIM-18', 'flying artillery', 20, 13), ('G-ANIM-18', 'mounted cannoneer', 0, 0),
        ('G-ANIM-19', 'sabre duel', 0, 0), ('G-ANIM-19', 'hand to hand with sabres', 0, 0), ('G-ANIM-19', 'crossed sabres', 3, 3),
        ('G-ANIM-20', 'skirmishers rush', 0, 0), ('G-ANIM-20', 'lie down', 171, 40)]
SUBST = {
    'G-ANIM-14': 'Poses authored from the documented kneeling, lying and sitting postures (HAR-S33, HAR-S34, HAR-K05, HAR-L02); the use of a wall or tree is the authored part',
    'G-ANIM-15': 'Steps of the men between pivot and flank taken in proportion to their distance from the pivot (geometry of a rank turning about the pivot), between the printed pivot and flank steps',
    'G-ANIM-16': 'Authored two-bearer and four-bearer carries, ambulance loading and a supported limping man, from the description in the plan (render/PLAN.md G9); extends EG-ANIM-11',
    'G-ANIM-17': 'The printed ORDER of the actions (ART-FA-70, 71, 73, 74, 90, 93) is kept; body mechanics and the time each takes are authored',
    'G-ANIM-18': 'Crew size and mounted cannoneers as printed (ART-GB-30); riding, mounting, dismounting and the driver seat authored',
    'G-ANIM-19': 'Two matched authored clips whose blades meet at the same point at the same instants; not a record of any fight',
    'G-ANIM-20': 'The printed dash of 10-12 paces and the calls are kept (HAR-K04, HAR-L02); the crouched run, the drop and the spring up are authored on the run gait',
    'G-ANIM-21': 'Spring frequency, damping and relative mass per gear bone as set by the rig author in skeleton.json; pendulum lengths authored in springs.mjs',
    'G-ANIM-22': 'The foot-planting measurements run on the application heightfield (modern bare earth); the planter accepts any ground function, so the 1863 surface can replace it',
    'G-ANIM-23': 'Six seeded variants of each of the 38 crowd states (variants.mjs, ranges plausible-procedural); the other states keep 2 to 16 hand-authored variants',
    'G-ANIM-24': 'Foot-planter step-up, lean, slope classes and speed factor (terrain.mjs SLOPE): fixed rule values, no random draw, no acquired text for a marching limit on a slope',
    'G-ANIM-25': 'The lying load is performed in the prone chest frame with the piece clamped above the ground plane; the documented load on the back (INF-LYING-02, INF-LYING-03) is not authored',
}
IMPACT = {'G-ANIM-14': 'Skirmishers and troops at walls and trees', 'G-ANIM-15': 'Wheeling companies', 'G-ANIM-16': 'Carrying the wounded', 'G-ANIM-17': 'Limbering and unlimbering of batteries',
          'G-ANIM-18': 'Horse artillery crews', 'G-ANIM-19': 'Sabre fights', 'G-ANIM-20': 'Skirmish line advance', 'G-ANIM-21': 'Secondary motion of equipment on every drawn man',
          'G-ANIM-22': 'Where the figure feet are tested on slopes', 'G-ANIM-23': 'Sameness of neighbouring men', 'G-ANIM-24': 'Men on steep ground (Little Round Top, Culp\'s Hill)',
          'G-ANIM-25': 'The lying soldier who loads'}


def load():
    gaps = {g['id']: g for g in json.load(open(os.path.join(APP, 'drill-timing.json'), encoding='utf-8'))['gaps']}
    clips = json.load(open(os.path.join(APP, 'clips.json'), encoding='utf-8'))['clips']
    return gaps, clips


def entries():
    gaps, clips = load()
    out = []
    for gid in IDS:
        g = gaps[gid]
        cl = [c for c in clips if c.get('gap') == gid]
        split = {}
        for c in cl:
            split[c['tier']] = split.get(c['tier'], 0) + 1
        tier = max([g['tier']] + list(split), key=lambda t: RANK[t])
        n = gid[-2:]
        eid = 'EG-ANIM-' + n
        if cl:
            carried = '%d clips in data/anim3d/clips.json carry %s (%s)' % (len(cl), gid, ', '.join('%d %s' % (v, k) for k, v in sorted(split.items())))
        else:
            carried = 'no clip in data/anim3d/clips.json carries %s in its gap field (it is named in docs ANIM3D-NOTES.md and drill-timing.json)' % gid
        scans = [s for s in SCAN if s[0] == gid]
        if scans:
            searched = ('drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, kit/weapons.json, the plan Section M and G9 (render/PLAN.md); scripted scan of the held texts '
                        'on %s, see register/search_logs/%s.json (mentions in unit histories and reports are leads, none was read as a source).' % (DATE, eid))
        else:
            searched = ('drill/DRILL-NOTES.md, drill/DRILL-HARDEE-NOTES.md, drill/drill_*.json, the plan Section M and G9 (render/PLAN.md), app/src/anim3d. No lookup of an outside text was run for this entry; '
                        'none is claimed.')
        out.append({
            'id': eid, 'gap': gid, 'title': g['title'], 'rids': RIDS.get(gid, ['R04', 'R17']), 'cat': 'evidence-gap (animation)',
            'desc': g['text'] + ' ' + carried[0].upper() + carried[1:] + '.',
            'why': 'The acquired primary texts (Hardee 1861, Casey 1862, Gibbon 1860, Light Artillery Board 1863, Ordnance Manual 1861) do not state it; no footage or motion capture exists for 1863.',
            'searched': searched, 'subst': SUBST[gid], 'recon': 'See docs ANIM3D-NOTES.md, section "Gaps"', 'tier': tier,
            'competing': 'Ranges are carried, no default is chosen against a source; see drill-tables.mjs',
            'marking': 'Clips carry their tier in data/anim3d/clips.json; the card of a drawn unit shows the tier of its animation basis',
            'impact': IMPACT[gid], 'owner_q': "none; a default view is the owner's (Law 6)", 'rec': 'keep the range; narrow it only from a source', 'status': 'open',
            'id_label': '%s (animation gap %s)' % (eid, gid)})
    return out


def md(e):
    f = [('ID', e['id_label']), ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']),
         ('Evidence searched', e['searched']), ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']),
         ('Competing values', e['competing']), ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
         ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']), ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n%s\n' % (e['id'], e['title'], '\n'.join('| %s | %s |' % kv for kv in f))


def logs():
    res = {}
    for gid, term, n, nf in SCAN:
        res.setdefault('EG-ANIM-' + gid[-2:], []).append({
            'source_id': 'held texts (tmp/library, 150 .txt files)', 'locator': 'case-insensitive plain-text scan for "%s", whitespace normalised, hyphenation joined' % term,
            'date_searched': DATE, 'result': ('%d mentions in %d files' % (n, nf)) if n else 'not found',
            'note': 'a mention in a unit history, report or manual is a lead, not a source of the gap\'s motion or practice; none was read for this log' if n else 'no mention in the held texts'})
    return res


def jtext(o):
    return json.dumps(o, indent=1, ensure_ascii=False)


def index_rows():
    keys = ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')
    rows = []
    for e in entries():
        r = {k: e[k] for k in keys}
        r['id_label'] = e['id_label']
        r['source_file'] = 'tools/bt/register_anim_14_25.py'
        rows.append(r)
    return rows


def main():
    check = '--check' in sys.argv
    want = {}
    for e in entries():
        want[os.path.join(REG, e['id'] + '.md')] = md(e)
    for k, v in logs().items():
        want[os.path.join(REG, 'search_logs', k + '.json')] = jtext(v)
    p = os.path.join(G, 'register_index.json')
    idx = json.load(open(p, encoding='utf-8'))
    rows = index_rows()
    ids = {r['id'] for r in rows}
    # keep every other row where it is; our rows go after EG-ANIM-13 so the file order is stable
    rest = [x for x in idx if x.get('id') not in ids]
    pos = max([i for i, x in enumerate(rest) if x.get('id') == 'EG-ANIM-13'] or [len(rest) - 1]) + 1
    new_idx = rest[:pos] + rows + rest[pos:]
    want[p] = jtext(new_idx)
    bad = []
    for path, text in want.items():
        cur = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if path == p and cur is not None:
            same = json.loads(cur) == new_idx
        else:
            same = cur == text or (cur is not None and path.endswith('.md') and cur == text)
        if not same:
            bad.append(os.path.relpath(path, ROOT))
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
    if check:
        print('differs: %s' % bad if bad else 'ok')
        sys.exit(1 if bad else 0)
    print('wrote %d files; index %d rows' % (len(bad), len(new_idx)))


if __name__ == '__main__':
    main()

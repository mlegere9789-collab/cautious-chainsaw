"""Builds the staged patch of Cinema round 16 R16-9 (first half): items/<ID>.json (46), index.json, registry_patch_proposal.json, rot_fence_installations.json.
    python3 -I build_patch.py            (run from any directory; reads the held texts through the tmp/ symlink and the basemap1863 registry; writes only into this folder)
Nothing keyed is edited: docs/basemap1863 and structures/structures.json are READ here. The registry patch is a proposal for the coordinator's frozen commit."""
import collections, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, 'tools', 'bt')):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, HERE)
import existence_data as D

LIB = os.path.join(ROOT, 'tmp', 'library')
RRW = os.path.join(ROOT, 'docs', 'basemap1863', 'features', 'roads-rail-water')
DATE = '2026-12-23'

FENCE_IDS = ['FN-0014', 'FN-0018', 'FN-0043', 'FN-0046', 'FN-0127', 'FN-0159', 'FN-0161', 'FN-0170', 'FN-0180', 'FN-0182', 'FN-0184', 'FN-0185', 'FN-0193', 'FN-0198', 'FN-0199', 'FN-0200', 'FN-0202', 'FN-0203', 'FN-0205', 'FN-0215', 'FN-0239', 'FN-0267', 'FN-0268', 'FN-0272', 'FN-0275', 'FN-0276', 'FN-0329']
ROAD_IDS = ['LN-001e', 'LN-001w', 'LN-004', 'LN-010'] + ['RD-%03d' % n for n in (4, 5, 8, 9, 10, 11, 12, 13, 18, 19, 24, 29, 30, 31, 32)]
FILE_OF = {'FN': 'fences.geojson', 'LN': 'lanes.geojson', 'RD': 'roads.geojson'}

# ---------------------------------------------------------------- registry rows
def load_registry():
    reg = {}
    for fn in ('roads', 'lanes', 'fences'):
        d = json.load(open(os.path.join(RRW, fn + '.geojson'), encoding='utf-8'))
        for f in d['features']:
            reg[f['properties']['id']] = (fn, f)
    return reg

def gate_module():
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import q03_structures as Q
    return Q

def flat(c):
    if isinstance(c[0], (int, float)):
        return [c]
    r = []
    for x in c:
        r += flat(x)
    return r

# ---------------------------------------------------------------- ROT fence installations (held text)
def parse_rot():
    rows = []
    for tag, rel in (('V1', 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt'), ('V2', 'web/nps/NPS-CLR-ROT-V2/NPS-CLR-ROT-V2.txt')):
        L = open(os.path.join(LIB, rel), encoding='utf-8').read().split('\n')
        page = None
        heads = []
        for i, l in enumerate(L):
            m = re.match(r'=== PAGE (\d+) ===', l)
            if m:
                page = int(m.group(1))
            s = l.strip()
            if re.search(r'(Fence|Wall)( Installation)?$', s) and i + 1 < len(L) and L[i + 1].strip().startswith('[GIS ID'):
                heads.append((i, page, s, L[i + 1].strip()))
        for k, (i, pg, s, g) in enumerate(heads):
            end = min(heads[k + 1][0] if k + 1 < len(heads) else i + 80, i + 80)
            body = ' '.join(x.strip() for x in L[i + 1:end])
            sents = re.findall(r'[^.]*\b[\d,]+ feet[^.]*\.', body)
            feet = []
            for sn in sents:
                m = re.search(r'(?:completed the installation of|installed|replaced in kind) ([\d,]+) feet', sn)
                if m:
                    feet.append(int(m.group(1).replace(',', '')))
            doc = re.findall(r'[^.]*\bdocumented (?:as|in)[^.]*\.', body)
            rows.append(dict(vol=tag, pdf_page=pg, file_line=i + 1, title=s, gis=g, feet_installed=feet, documented_sentences=[x.strip()[:420] for x in doc[:2]]))
    return rows

def ftype(title):
    t = title.lower()
    if 'modern' in t or 'picket' in t:
        return 'modern/picket (not 1863 type)'
    for k, v in (('stacked rail', 'stacked rail'), ('stone and rider', 'stone and rider'), ('stone and rail', 'stone and rail'), ('post and board', 'post and board'), ('post and slab', 'post and slab'), ('post and rail', 'post and rail'), ('worm', 'worm')):
        if k in t:
            return v
    return 'other'

FARM_KEYS = {'David McMillan': ['McMillan'], 'William Bliss': ['Bliss'], 'Nicholas Codori': ['Codori'], 'Henry Spangler': ['Henry Spangler'], 'Daniel Klingel': ['Klingel'], 'Peter Rogers': ['Rogers'],
             'Abraham (Catherine) Trostle': ['Trostle'], 'George Weikert': ['Wigert', 'Weikert'], 'John Weikert': ['John Weikert'], 'Michael Bushman': ['Bushman'], 'John Slyder': ['Slyder'], 'Joseph Sherfy': ['Sherfy', 'Wentz and Sherfy'],
             'Jacob Hummelbaugh': ['Hummelbaugh'], 'Abraham Brien (Bryan)': ['Brian'], 'John Rose': ['Rose']}

def farm_context():
    st = json.load(open(os.path.join(ROOT, 'docs', 'basemap1863', 'features', 'structures', 'structures.geojson'), encoding='utf-8'))
    farms = collections.defaultdict(list)
    for f in st['features']:
        p, g = f['properties'], f['geometry']
        if not g:
            continue
        fm = p.get('farm_name') or p.get('farm')
        if not fm:
            continue
        cs = flat(g['coordinates'])
        farms[fm.split(' farmstead')[0]].append((sum(c[1] for c in cs) / len(cs), sum(c[0] for c in cs) / len(cs)))
    fn = json.load(open(os.path.join(RRW, 'fences.geojson'), encoding='utf-8'))
    out = {}
    for f in fn['features']:
        i = f['properties']['id']
        if i not in FENCE_IDS:
            continue
        cs = f['geometry']['coordinates']
        res = sorted((round(min(math.hypot((c[1] - a) * 111000, (c[0] - b) * 85000) for c in cs for a, b in pts)), fm) for fm, pts in farms.items())
        out[i] = dict(length_m=f['properties']['length_m'], length_ft=round(f['properties']['length_m'] * 3.2808), osm_way=f['properties'].get('osm_way_id'), subtype=f['properties']['subtype'], near=res[:3])
    return out

# ---------------------------------------------------------------- fence results
FENCE193 = dict(
  records=[
    D.rec('NPS-CLR-ROT-V1', 'pdf p. 357 (Henry Spangler Fields 2 and 3 Worm Fence Installation [GIS IDs 974, 975, 979])', 'This fencing type created an obstacle to Confederate forces and is documented as a wooden fence in the 1863 Bachelder Map and as a worm fence in the 1868 Warren Map and 1872 topographical survey map', 'the fence of these fields at the time of the battle (General Alexander\'s account of 3 July 1863 is quoted in the same section)', 'the south and west boundary fences of Henry Spangler Fields 2 and 3 were a wooden (worm) fence documented on the 1863 Bachelder map', tier='documented', page=D.TXT()),
    D.rec('NPS-CLR-ROT-V1', 'pdf p. 357', 'In 2006, volunteers completed the installation of 1,476 feet of worm fence along the south and west boundaries of Henry Spangler Fields 2 and 3', 'NPS reconstruction 2006', 'the rebuilt line is 1,476 ft (449.9 m) of worm fence on those boundaries', tier='documented', page=D.TXT()),
  ],
  inference='Line assignment is inferred, not printed: FN-0193 (OSM way 776469222, 448 m = 1,470 ft) lies 98 m from the Henry Spangler farm buildings and its length agrees with the 1,476 ft of the rebuilt worm fence on the south and west boundaries of Henry Spangler Fields 2 and 3 to 0.4 %. The ROT identifies installations by GIS ID and field name, never by OSM way, and the other Henry Spangler installations (610 ft post and rail, 1,209 ft worm) do not match. A coincidence of length cannot be excluded; if the owner or coordinator does not accept a length-and-proximity assignment this item reverts to negative.')

NEG_FENCE_NOT_READ = ('The OSM way to NPS GIS ID table is not held (the GIS files are not in the library); the ROT drawings 1A-25A/1B-25B (vector pages, pdf p. 438-471+ of NPS-CLR-ROT-V1, pdf of NPS-CLR-ROT-V2) show the rebuilt-fence symbology but were not georeferenced to the OSM lines in this pass (recorded as not read, not as searched); '
                      'the Bachelder 1863 and Warren 1868-69 map scans were not re-read for fence types (the registry already says the sheet does not give the type); NPS-TREAT-2004 p. 69 (the registry\'s source) is not held.')

def fence_item(fid, ctx, rot, reg_props):
    near = ctx['near']
    cands = []
    for dist, farm in near:
        if dist > 450:
            continue
        keys = FARM_KEYS.get(farm, [farm.split()[-1]])
        for r in rot:
            if any(r['title'].startswith(k) for k in keys) and ftype(r['title']).startswith('modern') is False:
                tot = sum(r['feet_installed']) if r['feet_installed'] else None
                cands.append(dict(farm=farm, farm_distance_m=dist, title=r['title'], gis=r['gis'], vol=r['vol'], pdf_page=r['pdf_page'], type=ftype(r['title']), feet_installed=r['feet_installed'],
                                  length_diff_pct=(round(abs(tot - ctx['length_ft']) / ctx['length_ft'] * 100, 1) if tot else None), documented=r['documented_sentences'][:1]))
    seen = set()
    uniq = []
    for c in cands:
        k = (c['title'], c['gis'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(c)
    uniq.sort(key=lambda c: (c['farm_distance_m'], c['length_diff_pct'] if c['length_diff_pct'] is not None else 999))
    types = sorted({c['type'] for c in uniq})
    allfeet = []
    for r in rot:
        if ftype(r['title']).startswith('modern') or not r['feet_installed']:
            continue
        allfeet.append((r['title'], r['gis'], sum(r['feet_installed'])))
        allfeet.extend((r['title'], r['gis'], v) for v in r['feet_installed'] if len(r['feet_installed']) > 1)
    def n_within(p):
        return len({(t, g) for t, g, v in allfeet if abs(v - ctx['length_ft']) / ctx['length_ft'] <= p})
    len_counts = dict(within_1pct=n_within(0.01), within_3pct=n_within(0.03), installations_with_a_stated_length=len({(t, g) for t, g, v in allfeet}))
    item = dict(id=fid, klass='fence', register_entry='EG-0961', gate_item='Q03/Q03.3/object/' + fid, name='Fence line ' + fid, osm_way=ctx['osm_way'], length_m=ctx['length_m'], length_ft=ctx['length_ft'], registry_subtype=ctx['subtype'],
                nearest_farmsteads=[dict(farm=f, distance_m=d) for d, f in near], rot_candidates_same_farm=uniq[:8], farm_level_types=types, length_agreement_all_farms=len_counts)
    if fid == 'FN-0193':
        item.update(result='inferred', summary='Type and source printed for the Henry Spangler Fields 2 and 3 south and west boundary fences (worm, wooden fence on the 1863 Bachelder map); the assignment of this OSM line to that installation rests on farm and length (0.4 %).', records=FENCE193['records'], inference=FENCE193['inference'] + ' Over all farms, %d of the %d ROT installations with a stated length agree with this line to 1 %% and %d to 3 %%.' % (len_counts['within_1pct'], len_counts['installations_with_a_stated_length'], len_counts['within_3pct']),
                    proposed_marking='Period fence type: worm (Virginia worm fence); tier inferred (line assignment). Existence in July 1863: the installation\'s fence is documented as a wooden fence on the 1863 Bachelder map (NPS-CLR-ROT-V1 pdf p. 357).')
    else:
        farms = ', '.join('%s %d m' % (f, d) for d, f in near)
        item.update(result='negative', records=[],
                    negative=dict(date_searched=DATE,
                                  searched='NPS-CLR-ROT-V1 and V2 (%d fence/wall installation headings parsed with GIS IDs, pdf pages and the sentences that name the 1863 documentation), NPS-CLI-ERR, NPS-CLI-PCB, NPS-CLR-1STDAY, NPS-TPG-COMMEM; OR27 and the state volumes for fences at the nearby farms' % len(rot),
                                  found=('Nearest farmsteads: %s. The ROT documents the 1863 fence types of the fields of those farms (types among nearby installations: %s) but names installations by GIS ID and field, not by OSM way, so no passage can be tied to this line. The nearby installations are listed in rot_candidates_same_farm with their length difference; none is a unique match: of the %d installations with a stated length, %d agree with this line to 3 %% and %d to 1 %% over all farms, so length alone does not identify a line.' % (farms, ', '.join(types) if types else 'none held', len_counts['installations_with_a_stated_length'], len_counts['within_3pct'], len_counts['within_1pct'])),
                                  not_read=NEG_FENCE_NOT_READ),
                    scope_note='Stays open: the period fence type of this line is not determinable from the held sources.')
    item['gate_check_before'] = None
    return item

# ---------------------------------------------------------------- main
def main():
    reg = load_registry()
    Q = gate_module()
    rot = parse_rot()
    json.dump(rot, open(os.path.join(HERE, 'rot_fence_installations.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    ctx = farm_context()
    out = {}
    patches = []
    for iid in ROAD_IDS + FENCE_IDS:
        fam, feat = reg[iid]
        props = feat['properties']
        before_basis, before_probs = Q.start_basis({}, None, props, None)
        if iid in D.ITEMS:
            it = dict(D.ITEMS[iid])
            it.update(id=iid, klass='lane' if iid.startswith('LN') else 'road', register_entry='EG-0964', gate_item='Q03/Q03.3/object/' + iid, name=props.get('name'))
        else:
            it = fence_item(iid, ctx[iid], rot, props)
        it['registry_file'] = 'docs/basemap1863/features/roads-rail-water/' + FILE_OF[iid[:2]] if iid[:2] in FILE_OF else None
        it['gate_check_before'] = dict(basis=before_basis, problems=before_probs)
        for r in it.get('records', []):
            r['source'] = D.SRC.get(r['source_id'], {}).get('title')
            r['source_kind'] = D.SRC.get(r['source_id'], {}).get('kind')
        kinds = [r.get('source_kind') or '' for r in it.get('records', []) if r.get('tier') == 'documented' and r.get('weight') not in ('supporting only', 'supporting')]
        if it['result'] == 'documented' and kinds:
            it['evidence_class'] = ('primary report or dispatch (Official Records)' if any(k.startswith('primary') for k in kinds) else
                                    ('published narrative of a participant or a state commission' if any(('narrative' in k or 'recollection' in k or 'state commission' in k or 'dedication' in k) for k in kinds) else 'NPS secondary report only (cites sources that are not held)'))
        # registry patch proposal (documented items only; inferred and negative items are never given a clearing text, Law cl. 8)
        if it['result'] == 'documented' and it.get('patch_period_note'):
            new = dict(props)
            old_note = props.get('period_note') or ''
            base_note = it['period_note_prefix'] if it.get('period_note_prefix') else old_note.rstrip()
            new_note = (base_note + ' ' + it['patch_period_note']).strip()
            if it.get('built'):
                new['built'] = it['built']
            new['period_note'] = new_note
            if it.get('geometry_note_move'):
                gn = props.get('notes') or ''
                new['geometry_note'] = gn
                new['notes'] = re.sub(r'the woodlot section .*? is read along the edge of the wood and is uncertain', '', gn).strip()
            after_basis, after_probs = Q.start_basis({}, None, new, None)
            it['gate_check_after'] = dict(basis=after_basis, problems=after_probs, simulated_with='tools/bt/gates/q03_structures.py start_basis on the patched properties (the schedule check is separate and stays false until R16-3)')
            patches.append(dict(feature_id=iid, file=it['registry_file'], keyed=True,
                                set={k: new[k] for k in ('built', 'period_note', 'geometry_note', 'notes') if k in new and new.get(k) != props.get(k)},
                                existence_1863=dict(tier='documented', sources=[dict(source_id=r['source_id'], locator=r['locator'], quote=r['quote']) for r in it['records'] if r.get('weight') != 'supporting only'], scope_note=it.get('scope_note')),
                                gate_start_check_after=dict(basis=after_basis, problems=after_probs)))
        elif it['result'] == 'inferred':
            it['gate_check_after'] = None
            it['patch_note'] = 'No clearing text proposed: the evidence is tier inferred (Law cl. 8: the gate asks for a dated statement; whether an inferred, marked statement suffices is the coordinator\'s or owner\'s decision). Suggested product marking is in proposed_marking or inference.'
        for r in it.get('records', []):
            r.pop('verify', None) if False else None
        out[iid] = it
        json.dump(it, open(os.path.join(HERE, 'items', iid + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    idx = collections.OrderedDict()
    counts = collections.Counter(v['result'] for v in out.values())
    for iid, it in out.items():
        idx[iid] = dict(klass=it['klass'], result=it['result'], evidence_class=it.get('evidence_class'), register_entry=it['register_entry'], summary=it.get('summary'), gate_start_check_after=(it.get('gate_check_after') or {}).get('problems') if it.get('gate_check_after') else None)
    json.dump(dict(date=DATE, counts=counts, items=idx), open(os.path.join(HERE, 'index.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(dict(date=DATE, note='Proposal only. Every target file is KEYED (docs/basemap1863 registry): apply in the one frozen commit. Only items whose existence is documented carry a patch; inferred and negative items carry none.', patches=patches), open(os.path.join(HERE, 'registry_patch_proposal.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(dict(counts), 'patches', len(patches))
    for p in patches:
        print(p['feature_id'], 'after:', p['gate_start_check_after'])

if __name__ == '__main__':
    main()

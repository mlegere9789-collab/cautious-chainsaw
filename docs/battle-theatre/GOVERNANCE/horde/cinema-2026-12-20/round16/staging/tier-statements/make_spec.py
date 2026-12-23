#!/usr/bin/env python3
"""Writes patches/tier-statements.patch.json (DEC-CIN16-TIER-1). Every sentence of the patch is written once here, so the data, the builder and the registry say the same thing.
Run: python3 -I make_spec.py   (no arguments; it reads nothing and writes patches/tier-statements.patch.json next to this file)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEC = 'DEC-CIN16-TIER-1'

# ---- the tier statements (each names one of the four tiers first: the product reads that word with tierName and shows the whole statement beside the mark)
EPH_OLD = 'computed (not measured); the clock is a project convention (no standard time existed in 1863)'
EPH_NEW = ('inferred (computed: derived by a stated formula from documented inputs, not measured; astropy builtin ephemeris, checked against an own Meeus implementation, '
           'for the site position and the date with the Espenak and Meeus delta-T polynomial; the clock is a project convention, no standard time existed in 1863)')
WX_OLD = 'estimates (Nese and Harding, Harrisburg observers 35 miles away)'
WX_NEW = ("inferred (estimates: inferred with a stated method; Nese and Harding's heat indices are estimates from Harrisburg observers 35 miles away, "
          'not measurements at Gettysburg)')
TERRAIN_NEW = ('plausible-procedural (the ground is the modern landscape: the USGS 3DEP bare-earth DEM and the USDA NAIP 2022 aerial stand in for the ground of 1863, '
               'which is not recorded as a raster; no ground audit yet; register entries EG-0956 and EG-0027)')
CONTESTED_REASON = ("printed tier 'contested' is a conflict flag, not a tier: read as inferred; sources conflict and every reading is selectable as a scenario of the row "
                    '(' + DEC + ')')

# ---- the glossary (one place, read by the gate with the registry)
GLOSSARY = {
    '_doc': (DEC + ' (2026-12-23, under DEC-DELEG-K; reversible). The product has four tiers: documented, inferred, plausible-procedural, open gap. A tier statement may carry a word after its tier name. '
             'The words below are NOT tiers and the gate never reads them as tiers: the statement always names one of the four tiers first (the product reads that word with tierName and shows the whole '
             'statement beside the mark) and the word says how that tier came about. This table is the one place that defines them; `used_by` lists the classes whose statements use the word.'),
    'computed': {'tier': 'inferred', 'means': 'derived by a stated formula from documented inputs; nothing of it was observed, and no source states the value, so it is never read as documented', 'used_by': ['env.ephemeris']},
    'estimates': {'tier': 'inferred', 'means': 'inferred with a stated method (the statement names the method or the observers it rests on); not a measurement at the place and time', 'used_by': ['env.weather']},
    'contested': {'tier': 'inferred', 'means': ('sources conflict and every reading is carried as a selectable scenario; none is made the default (Law cl.6). The member keeps the tier of its own reading; '
                                                 'the conflict stays visible beside it (tier_printed, the conflict flag, the scenarios)'), 'used_by': ['structures.state_schedule']},
}

EXEMPT_BOOKMARKS = ("navigation data, not battle claims (528 members: 16 tour stops and 512 monument places): each is a place name, a label and a map and camera position that the site's own Virtual "
                    "Walkthrough and Monuments sections give; none states a time, number, strength, movement or event of 1-3 July 1863, and the day label of a tour stop is the site's own section for the stop. "
                    'The product says so where the class is shown (shown_in). ' + DEC)
EXEMPT_TOUR = ("navigation data, not battle claims (16 members): the stops of the site's Virtual Walkthrough as camera positions (name, label, day label, map position, viewpoint, heading); the narration, "
               "video and street-level image of a stop are not in the file, and no member states a time, number, strength, movement or event of 1-3 July 1863; the day beside a stop is the day the site "
               'gives it and moves the camera only, never the clock. The product says so where the class is shown (shown_in). ' + DEC)
PANELS = 'docs/battle-theatre/app/src/ui/panels.mjs'
PLACES = 'docs/battle-theatre/app/src/ext/site-places.mjs'

MEM_TIER_BASIS = ('Tier of every member of monuments[] and stars[] (' + DEC + '): inferred, the tier the product gives the layer (app/src/ext/site-places.mjs LAYER.tier). A member states the name, '
                  'the honouree, the place and the position of a LATER memorial as the site lists them. It states nothing about 1-3 July 1863; that the memorials are later than the battle rests on '
                  'Bachelder 1889, pp. 21-22 (BACH-WHATTOSEE-1889). 503 of the 512 monuments carry no source of their own; the 9 monuments and the 9 stars that cite one (Stone Sentinels, HMDB, Wikipedia) '
                  'cite it for a position, and none is read here for exactly that claim, so none is raised above the layer tier (Law cl.4). The year each was put up is not in this file: it is documented '
                  'for 74 and inferred for 1 of the 75 members of site-memorial-years.json (National Park Service reports) and an open gap for every other memorial (proposed EG-MON-01).')


def raw(eid, group, file, find, replace, why):
    return {'id': eid, 'group': group, 'kind': 'raw', 'file': file, 'find': find, 'replace': replace, 'why': why}


def cls(cid):
    return {'class': cid}


edits = [
    # ------------------------------------------------------------------ group A: nothing keyed (not read by Q04/Q05/Q06, not under app/src)
    {'id': 'A1-registry', 'group': 'A', 'kind': 'json', 'file': 'tools/bt/gates/datum_classes.json', 'format': {'indent': 1, 'trailing_newline': True},
     'why': 'the glossary of the tier statements; the two navigation classes declared exempt with reason, count and where the product says it; site_memorials reads its tier from the file',
     'ops': [
         {'op': 'set', 'path': ['tier_statements'], 'value': GLOSSARY, 'after': '_doc'},
         {'op': 'set', 'path': [cls('data.site_bookmarks'), 'exempt'], 'value': EXEMPT_BOOKMARKS},
         {'op': 'set', 'path': [cls('data.site_bookmarks'), 'exempt_members'], 'value': {'total': 528, 'tour[]': 16, 'monuments[]': 512}},
         {'op': 'set', 'path': [cls('data.site_bookmarks'), 'shown_in'], 'value': [
             {'file': PANELS, 'text': 'used here only as places to fly to'}, {'file': PANELS, 'text': 'They are used only as camera positions'}]},
         {'op': 'set', 'path': [cls('data.site_tour_stops'), 'exempt'], 'value': EXEMPT_TOUR},
         {'op': 'set', 'path': [cls('data.site_tour_stops'), 'exempt_members'], 'value': {'total': 16, 'tour[]': 16}},
         {'op': 'set', 'path': [cls('data.site_tour_stops'), 'shown_in'], 'value': [
             {'file': PLACES, 'text': 'a stop is not an 1863 feature'}, {'file': PLACES, 'text': 'choosing a stop moves the camera only, never the clock'}]},
         {'op': 'set', 'path': [cls('data.site_memorials'), 'source', 'inherit'], 'value': {'tier': 'layer_tier'}},
         {'op': 'set', 'path': [cls('data.site_memorials'), 'tier_from'], 'value': 'docs/battle-theatre/app/data/site-memorials.json: layer_tier and layer_tier_basis (' + DEC + ')'},
         {'op': 'set', 'path': [cls('env.ephemeris'), 'tier_statement_words'], 'value': ['computed']},
         {'op': 'set', 'path': [cls('env.weather'), 'tier_statement_words'], 'value': ['estimates']},
         {'op': 'set', 'path': [cls('structures.state_schedule'), 'tier_statement_words'], 'value': ['contested']},
     ]},
    raw('A2-ephemeris-data', 'A', 'docs/battle-theatre/environment/ephemeris_1863.json', '"tier":"' + EPH_OLD + '"', '"tier":"' + EPH_NEW + '"', 'env.ephemeris: the statement names a tier the product reads'),
    raw('A3-ephemeris-builder', 'A', 'tools/bt/ephemeris.py', 'tier="' + EPH_OLD + '",', 'tier="' + EPH_NEW + '",', 'the builder writes what the data now says'),
    raw('A4-state-schedule-data', 'A', 'docs/battle-theatre/structures/state_schedule.json',
        '   "tier": "contested",\n   "tier_printed": "contested",\n   "tier_mixed": false,\n   "weak_source": false,\n   "weak_keys": [],\n   "tier_reason": "printed tier kept",',
        '   "tier": "inferred",\n   "tier_printed": "contested",\n   "tier_mixed": false,\n   "weak_source": false,\n   "weak_keys": [],\n   "tier_reason": ' + json.dumps(CONTESTED_REASON) + ',',
        'S-003: tier is a tier; tier_printed and the row flag keep the printed word and the conflict'),
    raw('A5-state-schedule-builder', 'A', 'tools/bt/structures_common.py', "    tier, reason = prim, 'printed tier kept'\n",
        '(set below)',
        'the builder writes what the data now says (check_structures recomputes the tier with this function)'),
    # ------------------------------------------------------------------ group B: keyed (weather_timeline.json and terrain.json are inputs of Q04/Q05/Q06 by measurement; site-memorials.json by the plan's app/data rule)
    raw('B1-weather-data', 'B', 'docs/battle-theatre/environment/weather_timeline.json', '"tier": "' + WX_OLD + '"', '"tier": "' + WX_NEW + '"', 'env.weather: the statement names a tier the product reads'),
    raw('B2-weather-builder', 'B', 'tools/bt/build_weather_timeline.py', 'tier="' + WX_OLD + '",', 'tier="' + WX_NEW + '",', 'the builder writes what the data now says'),
    raw('B3-terrain-data', 'B', 'docs/battle-theatre/render/prototype/data/terrain.json', '\n "sources": "USGS 3DEP bare-earth DEM',
        '\n "tier": ' + json.dumps(TERRAIN_NEW) + ',\n "register": ["EG-0956", "EG-0027"],\n "sources": "USGS 3DEP bare-earth DEM', 'terrain.ground: the tier of the register entry EG-0956, stated in the file'),
    {'id': 'B4-memorials-data', 'group': 'B', 'kind': 'json', 'file': 'docs/battle-theatre/app/data/site-memorials.json', 'format': {'compact': True, 'trailing_newline': True},
     'why': 'site_memorials: the tier of the layer, stated once for the 521 members (the hashes of the file cover monuments and stars only: copy.monumentsSha256, copy.starsSha256)',
     'ops': [{'op': 'set', 'path': ['layer_tier'], 'value': 'inferred', 'after': 'copy'}, {'op': 'set', 'path': ['layer_tier_basis'], 'value': MEM_TIER_BASIS, 'after': 'layer_tier'}]},
    # the file is a build product (tests/ext-site-source.mjs buildCopies; test 'the copies are reproducible' compares the bytes): the builder says what the data says
    raw('B5-memorials-builder', 'B', 'docs/battle-theatre/app/tests/ext-site-source.mjs',
        "    copy: { monumentsSha256: sha256(canon(monuments)), starsSha256: sha256(canon(stars)) },\n    monuments, stars,\n",
        "    copy: { monumentsSha256: sha256(canon(monuments)), starsSha256: sha256(canon(stars)) },\n    layer_tier: 'inferred', layer_tier_basis: " + json.dumps(MEM_TIER_BASIS) + ",\n    monuments, stars,\n",
        'the builder writes what the data now says (layer_tier and layer_tier_basis, after copy, before monuments)'),
]
# the python literal in A5 must be a valid python string: use repr
for e in edits:
    if e['id'] == 'A5-state-schedule-builder':
        e['replace'] = "    tier, reason = prim, 'printed tier kept'\n    if prim == 'contested':\n        tier, reason = 'inferred', " + repr(CONTESTED_REASON) + "\n"

spec = {'schema': 'bt-staged-patch/1', 'id': DEC, 'basis': 'DEC-DELEG-K (reversible); Law cl.3, 4, 6, 7', 'groups': {
    'A': 'not keyed: none of these files is an input of the behaviour cache key (measured: absent from the input lists of Q04, Q05, Q06 in rounds 13 and 15) and none is under app/src; may be applied at any time',
    'B': 'keyed: weather_timeline.json and terrain.json are inputs of Q04/Q05/Q06 by measurement; site-memorials.json is under app/data (keyed by the plan\'s rule, not by measurement); apply only inside the one frozen commit'},
    'edits': edits}
with open(os.path.join(HERE, 'patches', 'tier-statements.patch.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('wrote patches/tier-statements.patch.json: %d edits' % len(edits))

#!/usr/bin/env python3 -I
"""The epilogue kit (R22 phase B, DEC-R22-EPILOGUE-KIT-1): kit units, catalogue items, sources and evidence for the people of 18 and 19 November 1863.

    python3 -I tools/bt/build_epilogue_kit.py            writes docs/battle-theatre/kit/epilogue_kit.json (deterministic, no clock, no network)
    python3 -I tools/bt/build_epilogue_kit.py --check    exit 1 when the committed file is not what this tool writes now, or a quotation is not found in its held text

Why a file of its own (and not kit_specs.json): the units are not order-of-battle formations. The evidence plan (kit_evidence_plan.py), the verified tables, the figures3d visuals table (192 items, one visual each) and
the kit-specs builder all read kit_specs.json and would need a record of the battle for every one of them. tools/bt/check_kit.py (class Kit) and app/src/history/manifest.mjs (class Kit) load this file beside
artillery_batteries.json and cavalry_units.json, so that manifest_for / validate_manifest / the gate Q03.2 see the units.

What the units are (one per dress class of app/data/epilogue-scene.json, `kit_unit` field of each class):
  EPI.CIV.MAN, EPI.CIV.WOMAN, EPI.CIV.WIDOW, EPI.CIV.BOY, EPI.CIV.GENERIC (Lincoln's marked stand-in), EPI.MARSHAL (the prescribed dress of the State marshals), EPI.SOLDIER, EPI.WOUNDED.
  army 'civilian' and branch 'civilian' for the first six; 'union' for the last two (the escort, the cordon, the bands and the wounded of the York Hospital wore the army's dress).
  scope 'epilogue'; presence status 'present_at_dedication_1863_11' with the days it lists (18 and 19 November 1863) and, per day, the tier and the evidence of that day.

What is sourced and what is not (Law cl. 3, 4, 7):
  * An item is dated by what the held 1863 newspapers print: an advertisement of a Gettysburg shop in the Gettysburg Compiler of 16 November or the Adams Sentinel of 17 November 1863 shows the class of garment on sale in
    the town on that date. valid_from is that issue date (the first day the held text shows it; nothing earlier is claimed), valid_to 'open' (no held source ends it). validity_tier 'inferred': a line of an OCR text layer,
    page image read 2027-01-02 (DEC-R22-EPILOGUE-PAGEREAD-1), page number: the papers print none (the leaf of the scan is in the record). Nothing is 'documented' by it: that a person of the crowd wore the garment is not stated by any source.
  * The marshals' dress is the PRESCRIBED dress of the circular of 10 November (Sentinel of 17 November): tier inferred (a prescription, text layer noisy, whether each marshal wore it is not stated).
  * An item with no source (widows' black, the crape veil, the boys' trousers, the injured men's aids) is plausible-procedural 'RECONSTRUCTED, not documented', its window is the two scene days themselves (a window
    of the scene, not a measurement of the item) and the register entry is named on it.
  * Every weight is a tuning parameter with no historical basis (the kit rule). No composition of the crowd is stated by the kit: the shares of the crowd are the scene's own (EG-0994).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'epilogue_kit.json')
TMP = os.path.join(ROOT, 'tmp')
SCENE_DAYS = ['1863-11-18', '1863-11-19']
SHARE_WEIGHT = {'all': 1.0, 'most': 6.0, 'majority': 6.0, 'minority': 2.0, 'some': 2.0, 'few': 1.0, 'rare': 0.5}
PAGE_READS = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'r22-2027-01-02', 'page-image-reads.json')
NO_PAGE = 'page not marked in the text layer of the issue (a four-page newspaper, OCR of the scan); page-image read owed (EG-0998)'

SOURCES = {
    'EPK-SENT-1863-11-17': dict(label='The Adams Sentinel and General Advertiser (Gettysburg), 17 November 1863 (issue OCR)', file='library/ws9/ADAMS-SENTINEL-1863-11-17__adams-sentinel-1863-11-17_djvu.txt', cls='contemporary_newspaper', date='1863-11-17'),
    'EPK-SENT-1863-11-24': dict(label='The Adams Sentinel and General Advertiser (Gettysburg), 24 November 1863 (issue OCR)', file='library/ws9/ADAMS-SENTINEL-1863-11-24__adams-sentinel-1863-11-24_djvu.txt', cls='contemporary_newspaper', date='1863-11-24'),
    'EPK-COMP-1863-11-16': dict(label='The Gettysburg Compiler, 16 November 1863 (issue OCR)', file='library/ws9/GBG-COMPILER-1863-11-16__gettysburg-compiler-1863-11-16_djvu.txt', cls='contemporary_newspaper', date='1863-11-16'),
    'EPK-BART-1874': dict(label='John Russell Bartlett, The Soldiers\' National Cemetery at Gettysburg (proceedings of the consecration)', file='src-txt/soldiersnational00bart.txt', cls='published_book', date=None),
    'EPK-HB9-1962': dict(label='National Park Service Historical Handbook No. 9, Gettysburg National Military Park (1962), section Lincoln and Gettysburg', file='library/web/nps/NPS-HB9-1962/NPS-HB9-1962.txt', cls='institutional', date=None),
}

# id: (source, quote, issue date or None, printed page or None, ocr quality, what it shows and what it does not)
EVIDENCE = {
    'EPK-01': ('EPK-COMP-1863-11-16', 'FROCK COAT3 AND BUSINESS COATS', 'noisy', 'an advertisement of a clothing store (Picking\'s Clothing Store, Baltimore Street): frock coats and business coats on sale in Gettysburg on 16 November 1863 (the page prints COATS: the 3 is the text layer\'s misreading of S)'),
    'EPK-02': ('EPK-COMP-1863-11-16', 'OVERCOATS AND', 'noisy', 'the same advertisement: overcoats on sale on 16 November 1863'),
    'EPK-03': ('EPK-COMP-1863-11-16', 'Pants, Pantaloons, Vests.', 'noisy', 'a dry-goods advertisement: pants and pantaloons on sale on 16 November 1863 (page read: the advertisement is George Arnold\'s, it lists over coats, dress coats, business coats, military blouses and pants, pantaloons and vests, and is dated Sept. 28, 1863 on the page: a standing advertisement)'),
    'EPK-04': ('EPK-SENT-1863-11-17', 'Hats, Caps, Boots and Shoes.', 'noisy', 'a shop advertisement: hats, caps, boots and shoes on sale on 17 November 1863 (page read: the advertisement of John Culp and Alex. Cobean, Big Boot, Chambersburg street; it speaks of spring and summer hats, is dated June 10 in the Sentinel and June 9, 1862 in the Compiler: a STANDING advertisement, not a sign of the stock of November 1863)'),
    'EPK-05': ('EPK-SENT-1863-11-17', 'Balmoral Boots, Gaiters', 'noisy', 'a shop advertisement (the page prints Morocco where the text layer reads Moroeco): ladies\' Morocco Balmoral boots and gaiters on sale on 17 November 1863 (page read: the advertisement is R. F. McIlheny\'s and is dated April 14: a standing advertisement)'),
    'EPK-06': ('EPK-SENT-1863-11-17', 'Kid Gloves. Thread Gloves, Comforters', 'noisy', 'an advertisement (a clothing store whose refrain is "Go to Picking"): kid and thread gloves and comforters on sale on 17 November 1863 (page read: the stock list also has buckskin and cassimere gloves, shirts and suspenders)'),
    'EPK-07': ('EPK-SENT-1863-11-17', "Also, Shawls. Cloaking Clo'hs. Globes and Hosiery, Bonnets", 'noisy', 'a dry-goods advertisement (page read: the text layer\'s Globes is Gloves, its Clo\'hs is Cloths, the letters of the last being damaged in the print): shawls and bonnets on sale on 17 November 1863'),
    'EPK-08': ('EPK-SENT-1863-11-17', 'fine Cloaks and furs', 'noisy', 'a Philadelphia house\'s advertisement in the Gettysburg paper: cloaks and furs on sale on 17 November 1863'),
    'EPK-09': ('EPK-COMP-1863-11-16', "LADIES' DRESS GOODS", 'noisy', 'a dry-goods advertisement: cloth for ladies\' dresses on sale on 16 November 1863 (the cloth, not the made dress; page read: A. Scott & Son\'s Spring Goods advertisement, dated May 18, 1863 on the page: a standing advertisement)'),
    'EPK-10': ('EPK-SENT-1863-11-17', 'though hoop? are plenty there', 'noisy', 'a newspaper paragraph, Yankee-tism of Petticoat, about the ladies of Memphis (page read): hoops are "plenty there" but the ladies have agreed among themselves not to wear them, as a sign of Union feeling; it shows hooped skirts as a known fashion that can be bought, it does not show them worn, and it does not speak of Gettysburg'),
    'EPK-11': ('EPK-SENT-1863-11-17', "Boy's and Men's Usits and Caps ol every description", 'noisy', 'a shop advertisement (page read: the text layer\'s Usits is Hats and its ol is of; the same standing Culp and Cobean advertisement as EPK-04): boys\' and men\'s hats and caps on sale on 17 November 1863'),
    'EPK-12': ('EPK-COMP-1863-11-16', 'For Men’s and Boys’ w ear', 'noisy', 'a dry-goods advertisement: cloth for men\'s and boys\' wear on sale on 16 November 1863 (page read: the same Scott & Son advertisement as EPK-09, dated May 18, 1863)'),
    'EPK-13': ('EPK-SENT-1863-11-17', "preferable,) black hat, a ;'d white gloves.", 'noisy', 'the Chief Marshal\'s circular of 10 November, printed on 17 November: the prescribed dress of the State marshals (a plain black suit, a frock coat preferable, a black hat and white gloves; the text layer garbles the words between)'),
    'EPK-14': ('EPK-SENT-1863-11-17', 'five inches wide', 'noisy', 'the same circular: the white satin scarf, five inches wide, worn over the right shoulder (the words white satin sc are garbled in the text layer)'),
    'EPK-15': ('EPK-SENT-1863-11-17', 'upon the left breast a national rosette of', 'noisy', 'the same circular: each State marshal wears a national rosette of red, white and blue ribbon on the left breast'),
    'EPK-16': ('EPK-SENT-1863-11-17', 'a uniform dress and badge to be worn by them upon the occasion of the inauguration of the National Cemetery, at Gettysburg, on the 19th instant', 'noisy', 'the same circular: it PROPOSES a uniform dress and badge to the marshals appointed by the Governors as a guide, with the hope that it will be complied with as nearly as possible: a prescription, not a record of what each man wore'),
    'EPK-17': ('EPK-SENT-1863-11-24', 'influx of strangers commenced', 'noisy', 'the Sentinel of 24 November: strangers flowed into the town from the Monday; trains arrived every few hours on Wednesday (18 November), Wednesday night and Thursday morning: civilians of the crowd were in the town on 18 November'),
    'EPK-18': ('EPK-HB9-1962', 'Throngs filled the town on the evening of November 18.', 'clean', 'NPS Handbook 9: throngs were in the town on the evening of 18 November'),
    'EPK-19': ('EPK-BART-1874', 'a delegation of about fifty wounded soldiers of the Army of the Potomac, from the York Hospital', 'clean', 'Bartlett: about fifty wounded soldiers of the Army of the Potomac from the York Hospital were in the procession (dress and aids not stated)'),
    'EPK-20': ('EPK-SENT-1863-11-24', 'the glit- tering bayonets of the troops, their flags and banners draped in mourning', 'noisy', 'the Sentinel of 24 November: troops with bayonets stood round the stand on 19 November (their dress and arms are not stated)'),
    'EPK-21': ('EPK-SENT-1863-11-24', 'A cordon of soldiers', 'noisy', 'the Sentinel of 24 November: a cordon of soldiers surrounded the crowd at the stand'),
}
EVIDENCE_PAGES = {'EPK-18': 'pp. 39-40 (running head "Dedication of the Cemetery 39")'}

GAP = {'civ': 'EG-0994', 'soldier': 'EG-0953', 'lincoln': 'EG-0996', 'kit': 'EG-0999'}     # EG-0999: the register entry of this change (r22-2027b-eg-01); renumbered at merge if the id is taken


def item(iid, kind, army, label, tags, ev=(), basis='', gap=None):
    """A catalogue item. With evidence: valid_from is the earliest issue date of its evidence (inferred); without: the window is the two scene days (plausible-procedural)."""
    dates = sorted({SOURCES[EVIDENCE[e][0]]['date'] for e in ev if SOURCES[EVIDENCE[e][0]]['date']})
    d = {'kind': kind, 'army': army, 'label': label, 'tags': sorted(tags), 'epilogue': True}
    if dates and dates[0] <= SCENE_DAYS[0]:
        d.update(valid_from=dates[0], valid_to='open', validity_rule='RX-EPI', validity_tier='inferred',
                 validity_basis='first day the held 1863 newspapers print the class on sale in the town (%s); nothing earlier is claimed; valid_to open: no held source ends it inside the scene; the text layer is OCR and its page image was read (DEC-R22-EPILOGUE-PAGEREAD-1) and the advertisement\'s own printed insertion date, where the page has one, is on the evidence line and does not move valid_from (%s)' % (dates[0], ', '.join(ev)))
    else:
        d.update(valid_from=SCENE_DAYS[0], valid_to=SCENE_DAYS[1], validity_rule='RX-EPI', validity_tier='plausible-procedural',
                 validity_basis='no held source dates the item: the window is the two scene days themselves, a window of the scene and not a measurement of the item (%s)' % (basis or gap or EG_KIT))
    d['evidence'] = list(ev)
    d['gap'] = gap or (None if dates and dates[0] <= SCENE_DAYS[0] else EG_KIT)
    return d


EG_KIT = GAP['kit']
ITEMS = {}


def add(iid, *a, **k):
    assert iid not in ITEMS, iid
    ITEMS[iid] = item(iid, *a, **k)


# ---- civilian men
add('civ_frock_coat_dark', 'coat', 'civilian', 'Civilian frock coat: dark cloth, knee-length skirt, single or double breasted', ['civilian_dress', 'frock'], ev=['EPK-01'])
add('civ_business_coat_dark', 'coat', 'civilian', 'Civilian business (sack) coat: dark cloth, short, loose', ['civilian_dress', 'sack'], ev=['EPK-01'])
add('civ_trousers_dark_cloth', 'trousers', 'civilian', 'Civilian trousers (pantaloons): dark woollen cloth, straight', ['civilian_dress'], ev=['EPK-03'])
add('civ_hat_felt_black', 'headgear', 'civilian', 'Civilian felt hat: black, soft or stiff, round crown', ['civilian_dress'], ev=['EPK-04'])
add('civ_boots_leather', 'shoes', 'civilian', 'Civilian leather boots or shoes: black', ['civilian_dress'], ev=['EPK-04'])
add('civ_overcoat_dark', 'accoutrement', 'civilian', 'Civilian overcoat: dark heavy cloth, worn over the coat in the cold', ['civilian_dress', 'outer_garment'], ev=['EPK-02'])
add('civ_gloves_kid', 'accoutrement', 'civilian', 'Civilian gloves: kid or thread', ['civilian_dress', 'gloves'], ev=['EPK-06'])
# ---- civilian women
add('civ_bonnet_woman', 'headgear', 'civilian', 'Woman\'s bonnet: straw or cloth, ribbons under the chin', ['civilian_dress'], ev=['EPK-07'])
add('civ_dress_long_skirt', 'coat', 'civilian', 'Woman\'s dress: fitted bodice and a long full, hooped skirt (one garment in the field `coat`: the field names are the kit\'s)', ['civilian_dress', 'dress'], ev=['EPK-09', 'EPK-10'])
add('civ_shawl_wool', 'accoutrement', 'civilian', 'Woman\'s shawl: wool, over the shoulders', ['civilian_dress', 'outer_garment'], ev=['EPK-07'])
add('civ_cloak_woman', 'accoutrement', 'civilian', 'Woman\'s cloak: cloth, to the knee', ['civilian_dress', 'outer_garment'], ev=['EPK-08'])
add('civ_boots_balmoral_ladies', 'shoes', 'civilian', 'Ladies\' Balmoral boots: laced, black', ['civilian_dress'], ev=['EPK-05'])
# ---- widows (no source: plausible-procedural)
add('civ_bonnet_black_veil', 'headgear', 'civilian', 'Widow\'s black bonnet with a veil', ['civilian_dress', 'mourning'], basis='no held text describes widows\' dress (F-12)', gap=EG_KIT)
add('civ_dress_mourning_black', 'coat', 'civilian', 'Widow\'s black dress (mourning), long full skirt', ['civilian_dress', 'dress', 'mourning'], basis='no held text describes widows\' dress (F-12)', gap=EG_KIT)
add('civ_shawl_black', 'accoutrement', 'civilian', 'Widow\'s black shawl', ['civilian_dress', 'outer_garment', 'mourning'], basis='no held text describes widows\' dress (F-12)', gap=EG_KIT)
# ---- boys
add('civ_cap_boys', 'headgear', 'civilian', 'Boy\'s cap: cloth, with a small peak', ['civilian_dress'], ev=['EPK-11'])
add('civ_jacket_boys', 'coat', 'civilian', 'Boy\'s short jacket: cloth', ['civilian_dress', 'sack'], ev=['EPK-12'])
add('civ_trousers_boys', 'trousers', 'civilian', 'Boy\'s trousers: cloth, straight, to the ankle', ['civilian_dress'], ev=['EPK-12'])
# ---- marshals (prescribed dress)
add('civ_frock_coat_black_marshal', 'coat', 'civilian', 'State marshal\'s prescribed dress: plain black frock coat (the circular prefers the frock coat)', ['civilian_dress', 'frock', 'marshal'], ev=['EPK-13'])
add('civ_suit_black_plain_marshal', 'coat', 'civilian', 'State marshal\'s prescribed dress: plain black coat (the alternative to the frock coat)', ['civilian_dress', 'sack', 'marshal'], ev=['EPK-13'])
add('civ_trousers_black_marshal', 'trousers', 'civilian', 'State marshal\'s prescribed dress: black trousers (the circular says a plain black suit)', ['civilian_dress', 'marshal'], ev=['EPK-13'])
add('civ_hat_black_marshal', 'headgear', 'civilian', 'State marshal\'s prescribed dress: black hat', ['civilian_dress', 'marshal'], ev=['EPK-13'])
add('civ_gloves_white_marshal', 'accoutrement', 'civilian', 'State marshal\'s prescribed dress: white gloves', ['civilian_dress', 'gloves', 'marshal'], ev=['EPK-13'])
add('civ_scarf_white_satin_marshal', 'accoutrement', 'civilian', 'State marshal\'s scarf: white satin, five inches wide, over the right shoulder and across the breast to the left hip, fastened with a rosette, ends fringed to the knee', ['civilian_dress', 'marshal', 'marshal_scarf'], ev=['EPK-14'])
add('civ_rosette_national_marshal', 'accoutrement', 'civilian', 'State marshal\'s national rosette: red, white and blue ribbon, on the left breast, with the initials of the State', ['civilian_dress', 'marshal'], ev=['EPK-15'])
# ---- the men who were wounded (aids: no source)
add('crutch_wooden_hospital', 'accoutrement', 'union', 'Wooden crutch (a wounded man of the York Hospital delegation)', ['hospital_aid'], basis='the delegation is documented (EPK-19); what aids its men used is not stated', gap=EG_KIT)
add('arm_sling_linen', 'accoutrement', 'union', 'Linen sling for an arm (a wounded man of the York Hospital delegation)', ['hospital_aid'], basis='the delegation is documented (EPK-19); what aids its men used is not stated', gap=EG_KIT)


def A(iid, share, detail=None, tier=None):
    e = {'item': iid, 'share': share, 'weight': {'value': SHARE_WEIGHT[share], 'kind': 'tuning_parameter', 'historical_basis': False}, 'detail': detail}
    it = ITEMS.get(iid)
    if it is not None and it.get('epilogue'):
        e['valid_from'] = it['valid_from']
        if it['valid_to'] != 'open':
            e['valid_to'] = it['valid_to']
        e['tier'] = tier or it['validity_tier']
        e['evidence'] = list(it['evidence'])
    else:
        e['tier'] = tier or 'plausible-procedural'
        e['evidence'] = []
        e['detail'] = detail or 'catalogue item of the battle; its wear by this group on 18 and 19 November 1863 is not documented (EG-0953)'
    return e


TR = {'documented': 3, 'inferred': 2, 'plausible-procedural': 1}


def field(entries, note, declared='plausible-procedural', keys=(), gap=None):
    """Field tier = the weakest of the declared tier and the entry tiers (the kit's rule, kit_core.finish_field_tier)."""
    tier = min([declared] + [e['tier'] for e in entries], key=lambda t: TR[t])
    f = {'allowed': entries, 'tier_printed': declared, 'tier': tier, 'weak_source': False, 'source_keys': sorted(set(keys)), 'source_basis': 'epilogue_evidence' if keys else 'none',
         'tier_declared': declared, 'note': note}
    if gap:
        f['gap'] = gap
    return f


SENT17, SENT24, COMP16 = 'EPK-SENT-1863-11-17', 'EPK-SENT-1863-11-24', 'EPK-COMP-1863-11-16'


def keys_of(entries):
    return sorted({SOURCES_OF[e][0] for en in entries for e in en['evidence']})


SOURCES_OF = EVIDENCE


def F(entries, note, gap, declared='plausible-procedural'):
    return field(entries, note, declared, keys=keys_of(entries), gap=gap)


DAYS = lambda a, b, ev18=(), ev19=(): {'dates': list(SCENE_DAYS), 'tier_by_date': {SCENE_DAYS[0]: a, SCENE_DAYS[1]: b}, 'evidence_by_date': {SCENE_DAYS[0]: list(ev18), SCENE_DAYS[1]: list(ev19)}}


def unit(uid, name, army, branch, group, fields, presence, note, gap, printed):
    # the generator gives the bayonet-not-applicable item by rule to every branch without a long arm and to every officer rank; the validator then wants a spec for the field (the battle's units inherit it from the infantry default)
    fields = dict(fields, bayonet=F([dict(A('bayonet_none_not_applicable', 'all'), detail='rule: no long arm' if branch == 'civilian' else 'no arm is assigned to this group: the Sentinel speaks of bayonets (EPK-20) but names no pattern, an open gap (EG-0953); officers carry none by rule')], 'rule: no long arm / arms not assigned', None, declared='inferred'))
    p = {'status': 'present_at_dedication_1863_11', 'arrival': None, 'arrival_note': 'an epilogue unit: present on the days it lists (PDF B.12); no arrival ledger row (B.2.4 is the battle\'s)', 'note': note}
    p.update(presence)
    return {'id': uid, 'name': name, 'army': army, 'scope': 'epilogue', 'branch': branch, 'group': group, 'hierarchy_printed': None, 'corps': None, 'division': None, 'brigade': None, 'state': None,
            'presence': p, 'inherits': None, 'fields': fields, 'zouave_policy': 'none', 'forbidden_tags': [], 'allowed_tags': [], 'open': [], 'dispute_ids': [], 'parse_status': 'epilogue', 'weapon_assignment_ids': [],
            'printed': printed, 'gap': gap, 'marker': 'RECONSTRUCTED, not documented' if gap else None}


CIV_PRES = DAYS('inferred', 'plausible-procedural', ev18=['EPK-17', 'EPK-18'])
CIV_NOTE = ('the crowd of 19 November (about 15,000 to 40,000: estimates, EV-11 and EV-12 of the R22 ledger); civilians were in the town on 18 November (EPK-17, EPK-18: inferred, OCR); the people of the crowd on the grounds are the scene\'s, '
            'nobody before 09:00 on 19 November; the 19 November day of this unit is the scene\'s own and carries no evidence of its own in the kit (the presence of a crowd is the scene\'s S-087)')

UNITS = {}


def reg(u):
    assert u['id'] not in UNITS, u['id']
    UNITS[u['id']] = u


reg(unit('EPI.CIV.MAN', 'Civilian men of the crowd (and the Odd Fellows of Gettysburg and Hanover)', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_hat_felt_black', 'all')], 'RECONSTRUCTED, not documented: the class of hat is on sale in the town; what the men of the crowd wore is not stated (F-12)', EG_KIT),
    'coat': F([A('civ_business_coat_dark', 'most'), A('civ_frock_coat_dark', 'minority')], 'RECONSTRUCTED, not documented: frock and business coats are on sale in the town; the mix is the kit\'s tuning parameter', EG_KIT),
    'trousers': F([A('civ_trousers_dark_cloth', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'shoes': F([A('civ_boots_leather', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'accoutrements': F([A('civ_overcoat_dark', 'some'), A('civ_gloves_kid', 'some')], 'RECONSTRUCTED, not documented: a cold November day; the share of overcoats and gloves is a tuning parameter', EG_KIT),
}, CIV_PRES, CIV_NOTE, EG_KIT, {'documented': 'the crowd\'s estimates only', 'open': 'dress of the crowd', 'default': 'period-correct civilian men\'s dress of a class on sale in the town', 'tier': 'plausible-procedural', 'register': [EG_KIT, 'EG-0994']}))

reg(unit('EPI.CIV.WOMAN', 'Civilian women of the crowd', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_bonnet_woman', 'all')], 'RECONSTRUCTED, not documented: bonnets are on sale in the town', EG_KIT),
    'coat': F([A('civ_dress_long_skirt', 'all')], 'RECONSTRUCTED, not documented: cloth for ladies\' dresses is on sale and hooped skirts are in fashion in the paper of 17 November (about Memphis)', EG_KIT),
    'shoes': F([A('civ_boots_balmoral_ladies', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'accoutrements': F([A('civ_shawl_wool', 'most'), A('civ_cloak_woman', 'some'), A('civ_gloves_kid', 'some')], 'RECONSTRUCTED, not documented', EG_KIT),
}, CIV_PRES, CIV_NOTE, EG_KIT, {'documented': 'none', 'open': 'dress of the crowd', 'default': 'period-correct civilian women\'s dress of a class on sale in the town', 'tier': 'plausible-procedural', 'register': [EG_KIT, 'EG-0994']}))

reg(unit('EPI.CIV.WIDOW', 'Widows in black (the plan names widows: a lead; no count)', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_bonnet_black_veil', 'all')], 'RECONSTRUCTED, not documented: no held text describes widows\' dress (F-12)', EG_KIT),
    'coat': F([A('civ_dress_mourning_black', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'shoes': F([A('civ_boots_balmoral_ladies', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'accoutrements': F([A('civ_shawl_black', 'most'), A('civ_gloves_kid', 'some')], 'RECONSTRUCTED, not documented', EG_KIT),
}, CIV_PRES, CIV_NOTE, EG_KIT, {'documented': 'none', 'open': 'dress of widows', 'default': 'black dress, bonnet and veil', 'tier': 'plausible-procedural', 'register': [EG_KIT, 'EG-0994']}))

reg(unit('EPI.CIV.BOY', 'Boys of the crowd (the plan: boys at the edge, a photograph)', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_cap_boys', 'all')], 'RECONSTRUCTED, not documented: boys\' hats and caps are on sale in the town', EG_KIT),
    'coat': F([A('civ_jacket_boys', 'all')], 'RECONSTRUCTED, not documented: cloth for boys\' wear is on sale in the town', EG_KIT),
    'trousers': F([A('civ_trousers_boys', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
    'shoes': F([A('civ_boots_leather', 'all')], 'RECONSTRUCTED, not documented', EG_KIT),
}, CIV_PRES, CIV_NOTE, EG_KIT, {'documented': 'none', 'open': 'dress of boys', 'default': 'cap, short jacket, trousers', 'tier': 'plausible-procedural', 'register': [EG_KIT, 'EG-0994']}))

reg(unit('EPI.CIV.GENERIC', 'Generic period civilian (the marked stand-in for a person whose dress is not established, used for Lincoln)', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_hat_felt_black', 'all')], 'RECONSTRUCTED, not documented: Lincoln\'s clothing is NOT ESTABLISHED in any held source (F-02); the commonly cited costume is not used', GAP['lincoln']),
    'coat': F([A('civ_frock_coat_dark', 'all')], 'RECONSTRUCTED, not documented: a dark frock coat is a class of the period, not a statement of what he wore', GAP['lincoln']),
    'trousers': F([A('civ_trousers_dark_cloth', 'all')], 'RECONSTRUCTED, not documented', GAP['lincoln']),
    'shoes': F([A('civ_boots_leather', 'all')], 'RECONSTRUCTED, not documented', GAP['lincoln']),
}, CIV_PRES, 'the stand-in of the scene for a person whose dress no held source gives (Lincoln, EG-0996); the class is the same as a man of the crowd, picked without weights', GAP['lincoln'],
    {'documented': 'none', 'open': 'the person\'s clothing', 'default': 'dark coat, trousers, plain hat', 'tier': 'plausible-procedural', 'register': [GAP['lincoln'], EG_KIT]}))

reg(unit('EPI.MARSHAL', 'Marshals of the States (the civic procession)', 'civilian', 'civilian', 'epilogue_civilians', {
    'headgear': F([A('civ_hat_black_marshal', 'all')], 'the PRESCRIBED dress of the circular of 10 November (EPK-13); whether each marshal wore it is not stated', None, declared='inferred'),
    'coat': F([A('civ_frock_coat_black_marshal', 'most'), A('civ_suit_black_plain_marshal', 'minority')], 'the PRESCRIBED dress (EPK-13): a plain black suit, the frock coat preferable; the mix is a tuning parameter', None, declared='inferred'),
    'trousers': F([A('civ_trousers_black_marshal', 'all')], 'the PRESCRIBED dress (EPK-13)', None, declared='inferred'),
    'shoes': F([A('civ_boots_leather', 'all')], 'RECONSTRUCTED, not documented: the circular names no footwear', EG_KIT),
    'accoutrements': F([A('civ_gloves_white_marshal', 'all'), A('civ_scarf_white_satin_marshal', 'all'), A('civ_rosette_national_marshal', 'all')], 'the PRESCRIBED dress (EPK-13, EPK-14, EPK-15)', None, declared='inferred'),
}, DAYS('plausible-procedural', 'inferred', ev19=['EPK-16']),
    'the marshals of the civic procession of 19 November (Lamon, Chief Marshal); the circular of 10 November proposes their dress (EPK-16); where they were on 18 November is not stated: that day is listed as a reconstruction so that the dress table is valid on both scene days (EG-0999)',
    None, {'documented': 'the prescription of the circular (text layer noisy; page not marked)', 'open': 'what each marshal wore; footwear', 'default': 'the circular\'s dress', 'tier': 'inferred', 'register': [EG_KIT, 'EG-0953']}))

SOLDIER_KEYS = []
reg(unit('EPI.SOLDIER', 'Soldiers of November 1863 (the cordon, the escort and the bands: no July unit)', 'union', 'infantry', 'epilogue_soldiers', {
    'headgear': F([A('kepi_m1858', 'most'), A('hardee_hat_m1858', 'some')], 'RECONSTRUCTED, not documented: catalogue items of the army; what the escort wore in November is not stated (EG-0953)', GAP['soldier']),
    'coat': F([A('sack_coat_union', 'most'), A('frock_coat_union', 'minority')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'trousers': F([A('trousers_sky_blue_kersey', 'all')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'shoes': F([A('brogan_jefferson', 'all')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'accoutrements': F([A('belt_black_oval_us', 'all'), A('cartridge_box_union_40rd', 'all'), A('overcoat_sky_blue_caped', 'some')], 'RECONSTRUCTED, not documented (EG-0953); the arms are not stated (the paper speaks of bayonets, EPK-20) and no arm is assigned: an open gap', GAP['soldier']),
}, DAYS('plausible-procedural', 'inferred', ev19=['EPK-20', 'EPK-21']),
    'the soldiers of the cordon and of the escort (EPK-20, EPK-21); the units named by the Sentinel are garrison and escort units of November, not July units; presence on 18 November is not stated and is listed as a reconstruction (EG-0999)',
    GAP['soldier'], {'documented': 'the cordon and the troops at the stand (text layer)', 'open': 'dress and arms of the escort', 'default': 'the army\'s dress', 'tier': 'plausible-procedural', 'register': [GAP['soldier'], EG_KIT]}))

reg(unit('EPI.WOUNDED', 'Wounded soldiers of the Army of the Potomac from the York Hospital (about fifty)', 'union', 'infantry', 'epilogue_soldiers', {
    'headgear': F([A('kepi_m1858', 'most'), A('hardee_hat_m1858', 'some')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'coat': F([A('sack_coat_union', 'all')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'trousers': F([A('trousers_sky_blue_kersey', 'all')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'shoes': F([A('brogan_jefferson', 'all')], 'RECONSTRUCTED, not documented (EG-0953)', GAP['soldier']),
    'accoutrements': F([A('crutch_wooden_hospital', 'some'), A('arm_sling_linen', 'some'), A('overcoat_sky_blue_caped', 'some')], 'RECONSTRUCTED, not documented: the delegation is documented, its dress and aids are not', EG_KIT),
}, DAYS('plausible-procedural', 'inferred', ev19=['EPK-19']),
    'the delegation of about fifty wounded soldiers from the York Hospital in the procession and on the grounds (EPK-19, count "about fifty", documented as a count; dress and aids not stated); presence on 18 November is not stated and is listed as a reconstruction (EG-0999)',
    EG_KIT, {'documented': 'the delegation and its count (Bartlett)', 'open': 'dress and aids', 'default': 'the army\'s dress with the marked aids', 'tier': 'plausible-procedural', 'register': [EG_KIT, 'EG-0953']}))


_READS = None


def reads_of(eid):
    global _READS
    if _READS is None:
        _READS = json.load(open(PAGE_READS, encoding='utf-8'))['reads']
    return [r for r in _READS if eid in r['kit_evidence']]


def build():
    srcs = {}
    for k, s in SOURCES.items():
        srcs[k] = {'label': s['label'], 'url': None, 'class': s['cls'], 'weak': False, 'claim_support_verified': False, 'origin': 'a held printed source of the library', 'file': s['file'], 'issue_date': s['date']}
    ev = {}
    for eid, (sk, quote, q, shows) in EVIDENCE.items():
        ev[eid] = {'source': sk, 'quote': quote, 'printed_page': EVIDENCE_PAGES.get(eid), 'page_status': 'read from a running head in the text' if eid in EVIDENCE_PAGES else NO_PAGE, 'ocr_quality': q, 'shows': shows}
        rd = reads_of(eid)
        if rd:
            ev[eid]['page_status'] = 'page image read (DEC-R22-EPILOGUE-PAGEREAD-1): ' + '; '.join('%s: leaf %d of %d of the archive.org scan %s, %s, box %s of the 300 dpi render, crop %s' % (r['id'], r['leaf'], r['leaves'], r['archive_identifier'], r['verdict'], r['box'], r['crop_file'].rsplit('/', 1)[-1]) for r in rd)
            ev[eid]['page_locator'] = '; '.join('leaf %d of %d (%s)' % (r['leaf'], r['leaves'], 'no printed page number' if r['scan'] != 'BART' else 'no printed folio on the page') for r in rd)
            ev[eid]['page_image_read'] = {'reads': [r['id'] for r in rd], 'verdicts': sorted({r['verdict'] for r in rd}), 'printed_reading': ' | '.join(r['printed_reading'] for r in rd)}
    return {'meta': {'schema': 'kit-1', 'kind': 'epilogue_kit', 'note': 'kit data of the epilogue (18 and 19 November 1863): every entry carries its tier, its evidence and its register entry',
                     'counts': {'units': len(UNITS), 'items': len(ITEMS), 'evidence': len(ev), 'sources': len(srcs)},
                     'rule': 'no item is documented: a held advertisement shows a class on sale on a date (inferred; the page image was read on 2027-01-02 and several advertisements are standing ones that carry their own older insertion date); that a person wore it is in no held source (F-12); an item without a source is plausible-procedural, RECONSTRUCTED, not documented, with a window equal to the two scene days',
                     'presence_status': 'present_at_dedication_1863_11', 'scene_days': SCENE_DAYS},
            'sources': srcs, 'evidence': ev, 'items': dict(sorted(ITEMS.items())), 'units': UNITS}


def norm(t):
    return re.sub(r'\s+', ' ', t)


def locate(doc, tmp=TMP):
    bad, texts = [], {}
    for eid, e in doc['evidence'].items():
        sk = e['source']; f = os.path.join(tmp, SOURCES[sk]['file'])
        if sk not in texts:
            texts[sk] = norm(open(f, encoding='utf-8', errors='replace').read()) if os.path.exists(f) else None
        if texts[sk] is None:
            bad.append('%s: held file missing %s' % (eid, f)); continue
        if norm(e['quote']) not in texts[sk]:
            bad.append('%s: quotation not found in %s' % (eid, SOURCES[sk]['file']))
    return bad


def dumps(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + '\n'


def main(argv):
    doc = build(); s = dumps(doc)
    if '--check' in argv:
        bad = []
        if not os.path.exists(OUT) or open(OUT, encoding='utf-8', newline='').read() != s:
            bad.append('epilogue_kit.json is not what the builder writes now')
        bad += locate(doc)
        print('check:', 'ok (%d units, %d items, %d quotations re-found)' % (len(doc['units']), len(doc['items']), len(doc['evidence'])) if not bad else bad)
        return 1 if bad else 0
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    print('wrote', OUT, doc['meta']['counts'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

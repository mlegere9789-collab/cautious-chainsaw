"""T1 series, batch 1 part d: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
HELD = ['jacobs', 'compiler', 'pierce']


def T1_013():
    r = R('T1-013', tags='ABT-Early; CAV-HN')
    s_l = look(r, "a second trooper named Lightner who escaped", r"lightner.{0,150}(escap|cavalry|bell)|(escap|bell).{0,150}lightner", names=HELD)
    s_w = look(r, "the rebel who shot Sandoe as one of White's men", r"sandoe.{0,200}white|white.{0,200}sandoe", names=HELD)
    s_w2 = look(r, "the rebel who shot Sandoe as one of White's men", r"sandoe.{0,200}white|white.{0,200}sandoe")
    s_h = look(r, "a clock hour for the death of Sandoe", r"sandoe.{0,200}(o.?clock|[0-9] ?p\. ?m\.)|(o.?clock|[0-9] ?p\. ?m\.).{0,200}sandoe", names=HELD)
    r.el('time', 'Jun 26 ≈16:00', 'Sandoe was shot after the rebel cavalry entered the town (at about 3 to 3.15 p. m.)', INF, PART, ['cmp_entry3', 'jac_cav'], search=[s_h], note='the Compiler places the shooting after the entry and gives no hour; about 16:00 is the plan\'s')
    r.el('place', 'Rock Creek to Baltimore Pike', "A rebel went down the turnpike as far as Nathaniel Lightner's and shot Sandoe; the monument stands near the spot", DOC, PART, ['cmp_two', 'mon_sandoe'], note='the Compiler names the turnpike and Lightner\'s; Rock Creek and the Baltimore pike are not named in the passage')
    r.el('unit', 'Pvts. Sandoe', "Mr. George Sandoe, one of two of Bell's cavalry (monument: Private George W. Sandoe)", DOC, SUP, ['cmp_sandoe', 'cmp_two'])
    r.gap('unit', 'and Lightner', 'Pvt. Lightner was the second of the two cavalrymen', search=[s_l], note="the Compiler names Nathaniel Lightner's as the place the rebel reached; the second cavalryman is not named")
    r.el('unit', '(Bell’s cavalry);', base=1)
    r.gap('unit', 'White’s men', 'The rebel was one of White\'s men', search=[s_w, s_w2], note='the Compiler says one rebel')
    r.el('action', 'Sandoe shot and killed', base=1)
    r.el('action', '(first Union death at Gettysburg in these accounts);', 'Private George W. Sandoe fell near the spot on June 26 1863 (monument text, 1914); the first Union soldier killed at Gettysburg', INF, SUP, ['mon_sandoe', 'tri_scout'], note='the monument text of 1914 is a later account; the Compiler of Jun 29 says he was killed on the spot and does not say first')
    r.gap('action', 'Lightner escapes', 'Pvt. Lightner escaped', search=[s_l])
    r.el('plan note', 'Single-source detail; CAV- HN confirms Sandoe death and White’s battalion', 'The Compiler of Jun 29 (one rebel shot Sandoe); the monument text (Sandoe fell June 26)', DOC, PART, ['cmp_sandoe', 'mon_sandoe'], note="the plan's lead CAV-HN is not a source; White's battalion is not in the Compiler's passage")
    return r


def T1_014():
    r = R('T1-014', tags='ABT-Early; W-BG; W-GC; BFR-Court')
    s_p = look(r, "militia prisoners locked in the courthouse", r"(prisoners|paroled|captured).{0,160}(court.?house|jail)|(court.?house|jail).{0,160}(prisoners|paroled|captured)", names=HELD)
    s_p2 = look(r, "militia prisoners locked in the courthouse", r"(prisoners|paroled).{0,100}(court|jail)|(court|jail).{0,100}(prisoners|paroled)")
    s_cb = look(r, "a covered bridge burned at Gettysburg", r"covered.?bridge")
    s_cb2 = look(r, "a covered bridge burned at Gettysburg", r"covered.?bridge", names=HELD + ['hoke'])
    s_tg = look(r, "telegraph or rails torn up at Gettysburg", r"telegraph", names=HELD)
    s_tr = look(r, "a tribute demanded of the town", r"\btribute\b", names=HELD)
    r.el('time', 'Jun 26 evening', 'The rebel cavalry entered at about 3 to 3.15 p. m.; Early came late in the day; the burning was in the evening of Friday', DOC, SUP, ['jac_cav', 'early_late', 'jac_evening'])
    r.el('place', 'Gettysburg square / Chambersburg St / Baltimore St', 'The advance (cavalry) entered charging up Chambersburg street; the troops were quartered in the town', DOC, PART, ['cmp_entry3', 'cmp_quarter'], note='Chambersburg street is named by the Compiler; the square and Baltimore street are not')
    r.el('unit', 'Early;', base=2)
    r.el('unit', 'Gordon’s infantry;', 'Half an hour after the cavalry came a brigade of infantry (Gordon): 2,500 to 4,000 (Compiler), 5,000 (Jacobs)', DOC, SUP, ['cmp_est', 'jac_inf'])
    r.el('unit', 'White’s cavalry', "The advance cavalry (Compiler: 150 men; Jacobs: 180 to 200) which the Compiler names as White's", DOC, PART, ['cmp_entry3', 'jac_cav'], note="Jacobs names no battalion; the county history of 1886 has Jenkins' cavalry (contradicted by the Compiler)")
    r.gap('action', 'Prisoners marched in and locked in the courthouse;', 'Prisoners were marched in and locked in the courthouse', search=[s_p, s_p2], note='the Compiler has the troops quartered in the Court-house and the 36 militia prisoners paroled there')
    r.el('action', 'Early issues supply demands;', base=2)
    r.el('action', 'borough council president D. Kendlehart offers a shop search;', base=3, note=None)
    r.el('action', 'little found;', base=4)
    r.el('action', 'cavalry loot homes;', base=6)
    r.gap('action', 'tribute demanded,', 'A tribute was demanded', search=[s_tr], note='the demand was a requisition of supplies, 1,200 lb sugar etc. or $5,000 cash (Jacobs), listed in the supply element')
    r.el('action', 'rail cars', base=7)
    r.gap('action', 'and a covered bridge burned,', 'A covered bridge was burned', search=[s_cb, s_cb2], note='the sources name the railroad bridge across Rock Creek')
    r.gap('action', 'rails and telegraph destroyed', 'Rails and telegraph were destroyed', search=[s_tg], note="Pierce: the track destroyed at the railroad bridge; the Compiler: the telegraph operator escaped with his instrument; no held text says the telegraph lines were destroyed")
    r.el('plan note', 'Time of the burnings not stated (Jun 26 per W-BG, W-GC)', base=7, note=None)
    return r


def T1_015():
    r = R('T1-015', tags='W-BG')
    s_cb = look(r, "a covered bridge burned at Gettysburg", r"covered.?bridge")
    s_cb2 = look(r, "a covered bridge burned at Gettysburg", r"covered.?bridge", names=HELD + ['hoke'])
    s_tg = look(r, "telegraph or rails torn up at Gettysburg", r"telegraph", names=HELD)
    r.el('time', 'Jun 26 evening', base=3)
    r.el('place', 'Gettysburg station area', 'The railroad bridge across Rock Creek and the cars: the track destroyed at the railroad bridge east of town', DOC, PART, ['cmp_bridge', 'pierce_track'], note='the station is not named; the bridge across Rock Creek and the cars are')
    r.el('unit', 'Early’s troops', 'Early reports that the cars were burned; Early reached the place late in the day', DOC, SUP, ['early_cars', 'early_late'])
    r.el('action', 'Rail cars', base=1)
    r.el('action', 'and the covered', 'A railroad bridge was burned (Early: a small railroad bridge; Compiler: the bridge across Rock Creek, centre span burnt)', DOC, PART, ['early_cars', 'cmp_bridge'], note='the passages say the railroad bridge; no passage says covered')
    r.gap('action', 'bridge burned;', 'A covered bridge was burned', search=[s_cb, s_cb2])
    r.el('action', 'rails', 'The track was destroyed at the railroad bridge east of town', DOC, SUP, ['pierce_track'])
    r.gap('action', 'and telegraph lines torn up', 'The telegraph lines were torn up', search=[s_tg], note='the Compiler: the operator escaped with his instrument')
    r.notclaimed('(structure removals for the building schedule)', "the plan's statement of how the product uses the event (a design note), not a historical claim")
    r.el('plan note', 'Whether burnings were evening or earlier not stated', 'The burning was in the evening of Friday (Jacobs)', DOC, SUP, ['jac_evening', 'early_late'])
    return r


def T1_016():
    r = R('T1-016', tags='BFR-RR; W-GC; ABT-Civ')
    r.el('time', 'Jun 26 or 27 (time n/s)', 'The bridge was burned in the evening of Friday Jun 26 (Jacobs; Early); on Jun 27 Early directed Colonel White to burn the railroad bridges to Hanover Junction', DOC, SUP, ['jac_evening', 'early_cars', 'early_white'])
    r.el('place', 'Rock Creek crossing east of town', 'The railroad bridge across Rock Creek', DOC, SUP, ['cmp_bridge'])
    r.el('unit', 'Early’s troops', 'The rebels set the bridge on fire; Early reports the burning of the cars and a small railroad bridge', DOC, SUP, ['cmp_bridge', 'early_cars'])
    r.el('action', 'Gettysburg Railroad', 'All the bridges on the Gettysburg Railroad were burnt', DOC, SUP, ['cmp_allbridges'])
    r.el('action', 'trestle/bridge over Rock Creek burned', base=1)
    r.el('plan note', 'Date range 26 or 27 across sources', base=2)
    return r


def T1_017():
    r = R('T1-017', tags='ABT-Early')
    s_p = look(r, "militia prisoners confined in the courthouse", r"(prisoners|paroled|captured).{0,160}(court.?house|jail)|(court.?house|jail).{0,160}(prisoners|paroled|captured)", names=HELD)
    s_p2 = look(r, "militia prisoners confined in the courthouse", r"(prisoners|paroled).{0,100}(court|jail)|(court|jail).{0,100}(prisoners|paroled)")
    s_r = look(r, "rain in the night of Jun 26 at Gettysburg", r"(night|evening).{0,100}(rain|wet)|(rain|wet).{0,100}(night|bivouac)", names=['jacobs', 'compiler'])
    s_f = look(r, "fires, pickets and the civilians' night of Jun 26 (the plan's own gap)", r"(fires?|pickets?|sentr(y|ies)).{0,100}(rebel|confederate|enemy).{0,100}(night|friday)", names=['jacobs', 'compiler', 'pierce'])
    r.el('time', 'Jun 26 NIGHT', 'Early remained in town over Friday night; a large body of rebels encamped near Mummasburg on Friday night', DOC, SUP, ['jac_early', 'cmp_battery'])
    r.el('place', 'Gettysburg town; camp near Mummasburg', 'The other brigades with the artillery encamped near Mummasburg; Hays\' brigade about a mile from Gettysburg; the troops quartered in town', DOC, SUP, ['early_mum', 'early_hays', 'cmp_quarter'])
    r.el('place', '(sequence implied)', "The camp near Mummasburg: Early's report (the brigades halted and encamped near Mummasburg)", DOC, SUP, ['early_mum'])
    r.el('unit', 'Early’s division;', 'Early remained in town over Friday night; his brigades encamped as reported', DOC, SUP, ['jac_early', 'early_mum'])
    r.el('unit', 'Gordon’s infantry;', 'Gordon\'s brigade and White\'s cavalry held the town: about half quartered in town, the balance in the neighbourhood', DOC, SUP, ['cmp_guards', 'cmp_quarter'])
    r.el('unit', 'White’s cavalry;', "several hundred more cavalry and a battery on the Mummasburg road (Compiler)", DOC, PART, ['cmp_guards', 'cmp_battery'], note="the Compiler's passage names the guards of the town; White's name for the cavalry is not in this passage")
    r.gap('unit', 'militia prisoners in the courthouse', 'Militia prisoners were held in the courthouse', search=[s_p, s_p2])
    r.el('action', 'Troops bivouac in and around town', base=3)
    r.gap('action', 'in rain;', 'The troops bivouacked in rain during the night', search=[s_r], note="Early: the day was rainy; Jacobs: rain most of the day; no passage speaks of the night's rain")
    r.gap('action', 'prisoners confined in courthouse;', 'Prisoners were confined in the courthouse', search=[s_p, s_p2])
    r.el('action', 'civilians in houses under occupation', base=5)
    r.el('plan note', 'Camp near Mummasburg is implied by the order of ABT’s narrative, not stated;', 'The camp near Mummasburg: stated by Early (encamped near Mummasburg) and the Compiler (encamped on the Mummasburg road)', DOC, SUP, ['early_mum', 'cmp_battery'])
    r.gap('plan note', 'fires, pickets and civilian night life not documented (see next row)', 'Fires, pickets and the civilians\' night life', search=[s_f], note="the plan's own statement of a gap")
    return r


ROWS = [T1_013, T1_014, T1_015, T1_016, T1_017]

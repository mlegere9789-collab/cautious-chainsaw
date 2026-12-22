"""T3 series, second lane, table 09f (T3-208, 21,708 printed characters): the summary row of the plan cut into atomic elements with span tables (DEC-TLV-ELEMENTS).
The row has: a summary of the retreat totals and the open conflicts of the series, a table of what the animation must show in nine phases, a table of the gaps and the sources to acquire,
a lead to verify and the list of the keys of the sources (a list of leads, declared not claimed)."""
import re
import decomp_t3_lib
from decomp_lib import R, SEED
from decomp_t3_09a import imb, DOC, INF, X, SUP, PART, CONF, PROC
from decomp_t3_09b import itin
from decomp_t3_09e import dun, msh, cem

T = SEED['T3-208']['text_raw']
EPH = 'computed with the project ephemeris, not independently checked against a table'


def at(m, start=0):
    return T.index(m, start)


def seg(a, b=None, start=0):
    ia = T.index(a, start)
    ib = T.index(b, ia + len(a)) if b else len(T)
    return T[ia:ib].strip(' |')


def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'\s*\|\s*', ' ', s)).strip()


def pieces(col):
    out = []
    for p in re.split(r'(?<=;)[\s|]+', col):
        for q in re.split(r'(?<=[a-z\)\d]\.)[\s|]+(?=[A-Z‘“])', p):
            if q.strip(' |'):
                out.append(q.strip(' |'))
    return out


def T3_208():
    r = R('T3-208', tags='W-RET; W-GC')
    # citations ------------------------------------------------------------------------------------------------------------------------
    r.cite_re('lee_wm', 2, r"reaching \S+ on the \S+ but were unable to cross the Potomac on account of the high stage of water", expect='R426')
    r.cite_re('lee_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress that Ewell.s corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", expect='R426')
    r.cite_re('lee_imb', 2, r"the trains, with such of the wounded as could bear removal, were ordered to Williamsport on July 4, part moving through Cashtown and Greencastle, escorted by General Imboden, and the remainder by the Fairfield road", expect='R426')
    r.cite_re('lee_one', 2, r"the passage of the river was completed by 1 p\. m\.", expect='R426')
    r.cite_re('lee_500', 2, r"the greater part of those taken by the enemy during the movement \(supposed to amount in all to about 500\)", expect='R426')
    r.cite_re('lee_pet', 2, r"Brigadier-General Pettigrew, an officer of great merit and promise, was mortally wounded in the encounter", expect='R426')
    r.cite_re('lee_boats', 2, r"I shall not need the pontoon train now, as the boats used at Falling Waters have been brought away, excepting the new ones constructed by us, which were too heavy and too large for transportation")
    r.cite_re('lee_good', 2, r"a good bridge was completed at Falling Waters, new boats having .{0,12} constructed and some of the old recovered", expect='R426')
    r.cite_re('buf6', 1, r"July 6, the whole division \(the reserve brigade having joined the night before\) marched at 4 a\. m\. toward Williamsport, to destroy the enemy.s trains", expect='R337')
    r.cite_re('buf5pm', 1, r"At about 5 p\. m\., when near Saint James. College, the enemy.s pickets were discovered, driven in, and preparations made to capture the town", expect='R337')
    r.cite_re('buf7', 1, r"July 7, the division moved to Boonsborough", expect='R337')
    r.cite_re('buf500', 1, r"Our spoils on this occasion were one .{1,4}pounder Parrott gun, one caisson, over 500 prisoners, and about 300 muskets", expect='R337')
    r.cite_re('fr4', 3, r"Pontoon at Falling Waters I destroyed on the 4th instant")
    r.cite_re('guild26', 2, r"on the evening of the 4th, our ambulance trains t.{1,4}k up their line of march by two routes", expect='R427')
    r.cite_re('let2', 1, r"The number of Confederate wounded who fell into our hands was 6,802, making the total number of wounded thrown by that battle upon this department 20,995", expect='R016')
    r.cite_re('let106', 1, r"One hundred and six medical officers were left behind when the army left", expect='R016')
    r.cite_re('hanc', 1, r"both Major-General Hancock, commanding the left center, and Brigadier-General Gibbon, commanding Second Corps, were severely wounded", expect='R006')
    r.cite_re('stuhag', 2, r"skirmishers fought from street.{0,4}street", expect='R565')
    r.cite_re('ran', 1, r"General Hancock was wounded while sitting on his horse giving me some directions\. I was standing very near him, and assisted him from his horse", expect='R070')
    r.cite_re('min', 1, r"Minutes of council, held Thursday p\. m\., July 2")
    r.cite_re('butl', 1, r"the council of corps commanders held on the evening of that day", expect=None)
    r.cite_re('rain8', 1, r"the roads were in very bad condition owing to late rains")
    r.cite_re('rain8b', 1, r"in consequence of the heavy rains of the night and morning, the roads being nearly impassable, the route was changed")
    r.cite_re('janes14', 3, r"Have selected a fine site for the camp\. Am anxiously awaiting the tents")
    r.cite_re('prov', 1, r"when this army left the vicinity of Gettysburg, a considerable number of dead remained \S+, and the provost.marshal.general contracted with a Mr\. \[Samuel\] Herbst, of Gettysburg, to bury them", expect='R006')
    dun(r, 'open', ['It was opened on July 22nd and not closed until November 20, 1863'], 23)
    dun(r, 'tents', ['It was made up of more than 400 hospital tents, in six double rows, ten feet apart'], 23)
    dun(r, 'per', ['Each tent held from eight to ten patients'], 23)
    dun(r, 'aug30', ['On August 30th there were 1,600 patients and on October 18th there were but 326 remaining, of whom 160 were still considered untransportable'], 23)
    imb(r, 'b1am', ['but he did not make his appearance until about 1 o\'clock, when he came riding alone'], 420)
    imb(r, 'bcit', ['the citizens to the number of thirty or forty attacked the train with axes, cutting the spokes out of ten or a dozen wheels'], 425)
    imb(r, 'bpris', ['We captured about 125 of the enemy who failed to reach their horses'], 428)
    imb(r, 'bwounded', ['We had probably ten thousand animals and nearly all the wagons of General Lee\'s army under our charge, and all the wounded, to the number of several thousand, that could be brought from Gettysburg'], 426)
    imb(r, 'bstorm', ['Shortly after noon of the 4th the very windows of heaven seemed to have opened'], 423)
    imb(r, 'bfitz', ['a messenger from Fitzhugh Lee arrived to urge me to " hold my own," as he would be up in a half hour with three thousand fresh men'], 427)
    r.cite_file('sly', 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt', ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3", 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('sp', 'tmp/library/web/nps/NPS-NEWSLETTER-V18N4/NPS-NEWSLETTER-V18N4.txt', ['This farm and its surrounding 80 acres is perhaps the most well preserved site of a Gettysburg ﬁeld hospital still standing. Over one thousand men were treated here'], 'NPS-NEWSLETTER-V18N4', 'National Park Service, Gettysburg National Military Park newsletter, Winter 2011/2012, on the George Spangler Farm', 'p. 1', 'the first page of the held newsletter text; the page was not read on the page image', evidence_class='Tier 4 / secondary: park newsletter')
    # searches --------------------------------------------------------------------------------------------------------------------------
    s_w = r.look_lib('about 8,000 wounded with the train (Imboden claimed 12,000); retreat casualties over 5,000 (itemization about 4,260); Union retreat losses over 1,000; Union about 80,000 by Jul 10', r"(8,000|eight thousand)\s+wounded|(12,000|twelve thousand)\s+wounded|(4,260)|(80,000|eighty thousand).{0,200}(July\s+10|10th)", read="read the hits (21, found in three runs of the pattern): 'over 8,000 wounded' removed by the ambulance corps of the Fifth Corps (Duncan); 12,000 wounded of the Union in totals of the battle (Jacobs 1864 and two newspapers); a letter of 1863 that Lee left 7,000 to 8,000 wounded at Gettysburg (Woolsey); 4,260 as cells of tables, an index and the strength of Pender's division in a Pennsylvania volume; none gives 8,000 or 12,000 wounded with the Confederate train, retreat casualties of 4,260 or 5,000, or the Union army at 80,000 on Jul 10")
    s_l = r.look_lib("Lincoln: Lee was within grasp (the letter of Jul 14)", r"(within|in)\s+your\s+(easy\s+)?grasp.{0,200}(Lee|Meade)|Lee.{0,200}(within|in)\s+your\s+(easy\s+)?grasp", read="no hit in the held library (the hits for 'within easy grasp' are of other campaigns and of the Susquehanna)")
    s_m = r.look_lib('a Michigan site claiming 125 killed and 1,500 prisoners at Falling Waters', r"(125\s+killed|1,?500\s+prisoners).{0,300}(Falling\s+Waters)|(Falling\s+Waters).{0,300}(125\s+killed|1,?500\s+prisoners)", read=None)
    s_wx = r.look_lib('the rainfall of Jul 4 (1.39 in.), the hours of the showers (Strategypage, TeachersFirst) and the wind (12 mph, 2 mph)', r"1\.39\s+(in\.|inch)|(12|2)\s+mph.{0,100}(July\s+4|Gettysburg)", read="no hit in the held library")
    s_pet = r.look("Pettigrew's wound: arm or hand", r"pettigrew.{0,300}(arm|hand).{0,100}(wound|shot|ball)|(wound|shot).{0,100}(arm|hand).{0,200}pettigrew", read='no hit in the held text of the Official Records (Lee: mortally wounded in the encounter; no member named)')
    s_h = r.look('the place and the time of the wound of Hancock', r"hancock.{0,200}(wound|struck|shot).{0,300}(pommel|saddle|thigh|groin|time|o.clock)", read="read the 2 hits: Randall (13th Vermont): Hancock was wounded while sitting on his horse giving him directions (cited); and a report that at 1 o'clock Hancock had resumed command of the corps on Jul 3 (before the wound); no hour of the wound")
    s_cl = r.look_lib('Camp Letterman census of Aug 10 (1,772 patients and about 400 staff, or over 4,000)', r"1,772\s+(patients|sick|wounded|men)|(patients|wounded|sick).{0,150}1,772|(over|more than)\s+4,000.{0,200}Letterman|Letterman.{0,200}(over|more than)\s+4,000", read="no hit in the held library")
    s_bl = r.look_lib('the hours of the fires of the Bliss and Sherfy buildings', r"(Bliss|Sherfy).{0,200}(barn|house|buildings?).{0,200}(burn|fire).{0,200}(o.clock|a\. ?m|p\. ?m|noon)", read=None)
    s_wb = r.look('stretcher methods, bandsmen and wheelbarrows for the wounded', r"(bandsmen|wheelbarrows?).{0,200}(wounded|stretcher)|(stretcher).{0,200}(bandsmen|wheelbarrow)", read=None)
    s_hum = r.look_lib('humidity, dew point and pressure at Gettysburg on Jul 2 to 4', r"(dew\s+point|barometer|humidity).{0,200}(Gettysburg|July\s+[2-4])", read=None)
    s_mn = r.look_lib('the moon on Jul 13 and 14, 1863', r"new\s+moon.{0,200}(July\s+1[3-6]|1863)|(July\s+1[3-6]).{0,200}moon", read="read the 1 hit: a Massachusetts roster entry (a man named Mooney, July 16, 1865); no held text gives the moon of Jul 13 or 14, 1863")

    # A: the summary of the retreat totals ----------------------------------------------------------------------------------------------
    r.el('time', 'Jul 14', 'The summary of the retreat ends on Jul 14 with the last troops across (Lee: the passage completed by 1 p. m.)', DOC, PART, ['d_lee_one'], note="the plan's window of the summary")
    r.el('place', 'Retreat (totals)', "The retreat of the Confederate army from Gettysburg to the Potomac (the plan's label of the summary)", INF, PART, ['d_lee_imb'], note='a label')
    r.el('unit', 'Both armies', "The Army of Northern Virginia and the Army of the Potomac", DOC, SUP, ['d_lee_imb', 'd_lee_one'])
    r.el('action', 'About 8,000 wounded with | the train (Imboden | claimed 12,000);', "Imboden (memoir): all the wounded, to the number of several thousand, that could be brought from Gettysburg were with the train; no figure of 8,000 or of 12,000 is in a held text", INF, PART, ['d_bwounded'], search=[s_w], note="'several thousand' is in the memoir; the two figures are not")
    r.el('action', 'over 6,800 left at Gettysburg;', "Letterman: the number of Confederate wounded who fell into our hands was 6,802", DOC, PART, ['d_let2'], note="6,802 Confederate wounded in Union hands (Letterman); that all were 'left at Gettysburg' is the plan's reading")
    r.gap('action', 'retreat casualties over | 5,000 stated (itemization | sums about 4,260);', "Retreat casualties over 5,000 stated, the itemization summing to about 4,260", search=[s_w], tier=INF)
    r.gap('action', 'Union retreat losses over 1,000;', 'Union losses of the retreat and pursuit over 1,000', search=[s_w], tier=INF)
    r.gap('action', 'Union about 80,000 by Jul | 10.', 'The Union army about 80,000 by Jul 10', search=[s_w], tier=INF)
    r.gap('action', 'Lincoln: Lee was | within grasp.', 'Lincoln: Lee was within grasp', search=[s_l], tier=INF)
    r.el('plan note', 'Conflicts: 8,000 vs 12,000; | 5,000 vs 4,260.', "The plan carries two conflicts of the totals (8,000 against 12,000 wounded with the train; 5,000 against 4,260 casualties of the retreat)", INF, CONF, ['d_bwounded'], search=[s_w], note='neither value is in a held text as a figure; carried, no default')
    # B: the fight at Williamsport ------------------------------------------------------------------------------------------------------
    r.el('action', 'Williamsport fight | ‘Wagoners’ Fight’ Jul 6 about 16:00 (Buford’s report, | ST-WAGON) vs Jul 7 about 17:00 (W-RET).', "Buford: the division marched on July 6 and at about 5 p. m. found the enemy's pickets near Williamsport; July 7 the division moved to Boonsborough; Imboden (memoir): the enemy appeared about half-past one", DOC, CONF, ['d_buf6', 'd_buf5pm', 'd_buf7'], scenario=None, note="see T3-186 and T3-190: three hours and two days; no default chosen")
    r.el('plan note', 'Show Jul 6 with Jul 7 flagged | T3-186, T3-190', "The plan's recommended default: show Jul 6 with Jul 7 flagged", PROC, 'procedural', (), note="a default of the plan, logged as pending the owner's decision; it is not adopted here")
    # C: Falling Waters -----------------------------------------------------------------------------------------------------------------
    r.el('action', 'Falling Waters | Prisoners over 500 (W-WMP, ABT-FW) vs 1,000-2,000 | (W-RET);', "Buford: over 500 prisoners at Falling Waters; Lee: about 500 taken by the enemy, men of various commands who lingered behind; no held text gives 1,000 to 2,000", DOC, CONF, ['d_buf500', 'd_lee_500'], note='over 500 (Buford) and about 500 (Lee) agree with each other; 1,000 to 2,000 is not found; no default chosen')
    r.gap('action', 'a Michigan site claims 125 killed and 1,500 | prisoners (unsupported).', 'A Michigan site claims 125 killed and 1,500 prisoners', search=[s_m], tier=INF, note="the plan itself marks it unsupported")
    r.el('action', 'Last of Heth across about | noon.', "Lee: the passage of the river was completed by 1 p. m.; Heth began to withdraw when the bridge was clear", DOC, CONF, ['d_lee_one'], scenario=None, note='about noon (row) against 1 p. m. (Lee); see T3-207')
    r.el('plan note', 'Over 500 (inferred; the two stronger sources agree) | T3-205, T3-207', "The plan's recommended default: over 500 (Buford and Lee agree on about 500)", PROC, 'procedural', (), note="a default of the plan, logged as pending the owner's decision; it is not adopted here")
    # D: Camp Letterman -----------------------------------------------------------------------------------------------------------------
    r.el('action', 'Camp Letterman | Construction starts Jul 10, finishes Jul 22 (CWMED-CL);', "Janes on Jul 14: the site selected, the tents awaited; Duncan: opened Jul 22nd", INF, CONF, ['d_janes14', 'd_open'], note='see T3-196 and T3-211: the construction of Jul 10 is not supported')
    r.el('action', 'opens Jul 20 (ABT-CL) or Jul 22 (W-CL, CWN-CL); 400+ | tents (ABT-CL) vs about 500 (NPS essay);', "Duncan: opened on July 22nd; more than 400 hospital tents; no held text gives Jul 20 or about 500 tents", INF, CONF, ['d_open', 'd_tents'], note='see T3-211')
    r.el('action', 'Aug 10 | census 1,772 patients (NPS essay) vs over 4,000 (CWN- | CL);', "Duncan: on August 30th 1,600 patients and on October 18th 326 remaining; no census of Aug 10 is in a held text", INF, CONF, ['d_aug30'], search=[s_cl], note='see T3-217')
    r.el('action', 'closes Nov 20 (CWMED-CL, ABT-CL) vs by January | 1864 (W-CL).', "Duncan: not closed until November 20, 1863; the reading 'by January 1864' is not in a held text", INF, CONF, ['d_open'], note='see T3-218')
    r.el('plan note', 'Open Jul 22 with Jul 20 flagged; close Nov 20 | T3-196, T3-211, T3-217, T3-218', "The plan's recommended default: open Jul 22 with Jul 20 flagged; close Nov 20", PROC, 'procedural', (), note="a default of the plan, logged as pending the owner's decision; it is not adopted here")
    # E: weather -------------------------------------------------------------------------------------------------------------------------
    r.el('action', 'Weather | Jul 4 rain: showers 06:00-noon, heavier 13:00-14:00, | very heavy from 21:00 (Strategypage) vs 06:00, 14:15- | 16:00, 04:00 Jul 5 (TeachersFirst);', "Imboden (memoir): shortly after noon of the 4th the windows of heaven seemed to have opened; Lee: a heavy rain continued throughout the night; no hourly record of the rain is held", INF, PART, ['d_bstorm', 'd_lee_rain'], search=[s_wx], note='the two hourly series (Strategypage, TeachersFirst) are not held; the afternoon and the night are supported')
    r.gap('action', 'same 1.39 in. Wind | 12 mph (ECW-WX) vs about 2 mph (TF-WX), direction S- | SSW agrees.', 'The same 1.39 in. of rain; wind 12 mph against about 2 mph, direction S to SSW', search=[s_wx], tier=INF)
    r.el('action', 'Jul 3 ‘87 F’ vs ‘slightly below average’ | (AMS).', "The Slyder guide quoting Jacobs: the thermometer at 2:00 p. m. read 87 on July 3; the AMS text is not held", INF, PART, ['d_sly'], note='87 F is in the guide; slightly below average is not found')
    r.el('plan note', 'Wet all day Jul 4, heaviest afternoon-night; wind 2-6 | mph; 87 F shade at 14:00 (inferred) | T3-095, T3-149', "The plan's recommended default: wet all day Jul 4, heaviest in the afternoon and night; wind 2 to 6 mph; 87 F in the shade at 14:00 (the figure of 87 F is Jacobs's of Jul 3)", PROC, 'procedural', (), note="a default of the plan, pending the owner; the 87 F at 14:00 is Jul 3, not Jul 4")
    # F: other ---------------------------------------------------------------------------------------------------------------------------
    r.el('action', 'Other | Hancock’s wound location and time (not found);', "Randall (13th Vermont): Hancock was wounded while sitting on his horse giving him directions, and Randall assisted him from the horse; Meade: Hancock and Gibbon were severely wounded during the assault; no passage read gives the hour", DOC, PART, ['d_ran', 'd_hanc'], search=[s_h], note="the plan says 'not found': the place is in Randall's report (near the Vermont troops on the right of the line of the assault, on the horse); the hour is not found; see T3-111")
    r.el('action', 'Pettigrew’s wound (arm vs hand);', "Lee: Pettigrew was mortally wounded in the encounter at Falling Waters; no held text names arm or hand", DOC, PART, ['d_lee_pet'], search=[s_pet], note='see T3-123')
    r.el('action', 'Spangler hospital | counts (about 1,000-2,000).', "The National Park Service newsletter: over one thousand men were treated at the Spangler farm", INF, PART, ['d_sp'], note='1,000 is in the newsletter; 2,000 is not')
    r.notclaimed('- | T3-111, T3-123', "the plan's empty cell and its cross-reference to the rows T3-111 and T3-123")
    # G: the table of the phases ---------------------------------------------------------------------------------------------------------
    r.notclaimed('What the animation must show for each phase | Phase and window | The animation must show | The animation must not show | State schedule that must be correct', "the plan's table headings")
    phases = [
        ('1. Night Jul 2', 'The Culp’s Hill night fight', 'Daylight lighting;', 'Greene’s works about', '2. Culp'),
        ('2. Culp', 'Dawn at 04:36', 'Pickett’s division in the open', 'Culp’s Hill works damaged', '3. Midday'),
        ('3. Midday', 'Both ridges hot', 'Stuart and Custer', 'Sun high', '4. Cannonade'),
        ('4. Cannonade', 'Miller’s two', 'A clean sky', 'Smoke, 87 F', '5. The charge'),
        ('5. The charge', 'Alexander’s note', 'Pickett’s men crossing', 'Emmitsburg Road fences splintered', '6. Evening'),
        ('6. Evening', 'Confederates falling back', 'Daylight-level lighting', 'Surface wetness', '7. July 4'),
        ('7. July 4', 'Imboden at 01:00', 'Sunshine; dry', 'Rain 1.39', '8. July 5'),
    ]
    ov = {
        'Imboden at 01:00': ("Imboden (memoir): General Lee did not make his appearance at his tent until about 1 o'clock, when Imboden was given the charge of the trains", INF, PART, ['d_b1am'], 'a memoir of 1887; one witness'),
        'Confederate ambulance trains': ("Guild: on the evening of the 4th the ambulance trains took up their line of march by two routes, one by Cashtown, the other by Fairfield; Lee: the trains ordered to Williamsport on July 4, part through Cashtown and Greencastle", DOC, SUP, ['d_guild26', 'd_lee_imb'], None),
        'steady cold rain': ("Imboden (memoir): shortly after noon of the 4th the windows of heaven seemed to have opened; Lee: a heavy rain continued throughout the night; no passage read says cold", INF, PART, ['d_bstorm', 'd_lee_rain'], "'steady' and 'cold' are not stated"),
        'the pontoon': ("French, Jul 6: the pontoon at Falling Waters was destroyed on the 4th instant; Lee: it had been partially destroyed by the enemy", DOC, CONF, ['d_fr4'], 'destroyed (French) against partially destroyed (Lee)'),
    }
    keys_used = []

    def emit(fragments, facet, phase_note):
        for f in fragments:
            c = clean(f)
            hit = next((k for k in ov if k.lower() in c.lower()), None)
            if hit:
                claim, tier, sup, cites, note = ov[hit]
                r.el(facet, f, claim, tier, sup, cites, note=note or phase_note)
            else:
                r.el(facet, f, c, PROC, 'procedural', (), note=phase_note)

    for i, (hd, show, notshow, sched, nxt) in enumerate(phases):
        a = at(hd, 1773)
        b = at(nxt, a + 5)
        h_end = at(show, a)
        head = T[a:h_end].strip(' |')
        c_show = T[h_end:at(notshow, h_end)].strip(' |')
        c_not = T[at(notshow, h_end):at(sched, h_end)].strip(' |')
        c_sched = T[at(sched, h_end):b].strip(' |')
        note = "a design directive of the plan for phase %d (the rows named in its heading); its historical premises are checked in those rows' own elements, not here" % (i + 1)
        r.el('plan note', head, 'The plan names this phase and its window: %s' % clean(head), PROC, 'procedural', (), note="the phase window of the plan's scheme")
        emit(pieces(c_show), 'design: must show', note)
        emit(pieces(c_not), 'design: must not show', note)
        emit(pieces(c_sched), 'design: schedule', note)
    # phase 8 (the 'show' column is split across the page)
    a = at('8. July 5', 1773); h_end = at('Capehart’s charge', a)
    p8_not = at('Dry roads on Jul', h_end); p8_sched = at('Potomac above 15 ft until', h_end); p8_show2 = at('Boonsboro dismounted', h_end); p9 = at('9. Aftermath', a)
    note8 = "a design directive of the plan for phase 8 (the rows named in its heading); its historical premises are checked in those rows' own elements, not here"
    r.el('plan note', T[a:h_end].strip(' |'), 'The plan names this phase and its window: %s' % clean(T[a:h_end]), PROC, 'procedural', (), note="the phase window of the plan's scheme")
    ov8 = {
        'Greencastle civilians': ("Imboden (memoir): at Greencastle thirty or forty citizens attacked the train with axes, cutting the spokes out of ten or a dozen wheels", INF, SUP, ['d_bcit'], 'one witness, a memoir of 1887'),
        'Hagerstown house-to-house': ("Stuart: the enemy's dismounted skirmishers fought from street to street at Hagerstown", DOC, SUP, ['d_stuhag'], None),
        'Williamsport and the Wagoners': ("The fight at Williamsport of Jul 6 (T3-186): Buford and Imboden", DOC, PART, ['d_buf5pm', 'd_lee_wm'], 'the hours and the numbers differ (T3-186)'),
        'Pettigrew shot': ("Lee: Brigadier-General Pettigrew was mortally wounded in the encounter at Falling Waters", DOC, SUP, ['d_lee_pet'], None),
        'Boonsboro dismounted in mud': ("Stuart (p. 703): at Boonsborough the fight was principally on foot, the ground being too soft from recent rains for cavalry", DOC, SUP, ['d_rain8'], 'the reports of Jul 7 and 8 give bad roads and heavy rains; Stuart is carried in T3-191'),
        'Dry roads on Jul 5-8': ("Reports: July 7, the roads were in very bad condition owing to late rains; July 8, the roads nearly impassable from the heavy rains of the night and morning; Lee: rains almost without intermission since the entrance into Maryland", DOC, PART, ['d_rain8', 'd_rain8b', 'd_lee_rain'], 'dry roads on Jul 5 and 6 are not excluded by a report read'),
        'Potomac above 15 ft': ("Lee: the Potomac unfordable from the rains, fordable though deep by the 13th; Imboden (memoir): more than ten feet above the fording stage; no held text gives 15 ft", DOC, CONF, ['d_lee_wm'], 'see T3-182'),
    }
    for f in pieces(T[h_end:p8_not]) + pieces(T[p8_not:p8_sched]) + pieces(T[p8_sched:p8_show2]) + pieces(T[p8_show2:p9]):
        c = clean(f)
        hit = next((k for k in ov8 if k.lower() in c.lower()), None)
        if hit:
            claim, tier, sup, cites, nt = ov8[hit]
            r.el('design: phase 8', f, claim, tier, sup, cites, note=nt or note8)
        else:
            r.el('design: phase 8', f, c, PROC, 'procedural', (), note=note8)
    # phase 9
    a = at('9. Aftermath', 1773); h_end = at('Burial parties', a); n9 = at('Camp Letterman before Jul 10', h_end); s9 = at('Hospital tablets', h_end); end9 = at('Gaps and sources', s9)
    note9 = "a design directive of the plan for phase 9 (the rows named in its heading); its historical premises are checked in those rows' own elements, not here"
    r.el('plan note', T[a:h_end].strip(' |'), 'The plan names this phase and its window: %s' % clean(T[a:h_end]), PROC, 'procedural', (), note="the phase window of the plan's scheme")
    ov9 = {
        'Burial parties': ("Meade: the provost-marshal-general contracted with Mr. Herbst of Gettysburg to bury the dead who remained", DOC, SUP, ['d_prov'], None),
        'Camp Letterman rising': ("Janes, Jul 14: the site selected, the tents awaited; Duncan: opened Jul 22nd with more than 400 tents", INF, PART, ['d_janes14', 'd_open', 'd_tents'], 'see T3-211; the farm of Wolf is not in a held text'),
        'Camp Letterman before Jul 10': ("Janes of Jul 14: the camp site had only then been selected and the tents were awaited; Duncan: opened Jul 22nd", INF, PART, ['d_janes14', 'd_open'], 'the camp was not there before Jul 14 by Janes'),
        'Hospital tablets': ("Duncan: the field hospitals were gradually closed during July and by August 1st practically all the remaining wounded had been transferred; no day of Aug 2 or Aug 6 is stated", INF, PART, ['d_open'], 'see T3-217'),
    }
    for f in pieces(T[h_end:n9]) + pieces(T[n9:s9]) + pieces(T[s9:end9]):
        c = clean(f)
        hit = next((k for k in ov9 if k.lower() in c.lower()), None)
        if hit:
            claim, tier, sup, cites, nt = ov9[hit]
            r.el('design: phase 9', f, claim, tier, sup, cites, note=nt or note9)
        else:
            r.el('design: phase 9', f, c, PROC, 'procedural', (), note=note9)
    # H: the gaps table ------------------------------------------------------------------------------------------------------------------
    r.notclaimed('Gaps and sources to acquire for this period | Gap | What is missing | Source or action to settle it', "the plan's table headings")
    rows = [
        ('Lee’s council and the Lee-Longstreet conversation', 'Hours; who attended', 'Longstreet, Lee, Alexander, Hill, Ewell reports', 'Johnson’s overnight positions'),
        ('Johnson’s overnight positions and Steuart’s attack hour', 'Brigade positions; 04:30 vs 05:30', 'Geary, Greene, Kane', 'Union works details'),
        ('Union works details', 'Thickness, head-log sizes', 'Bachelder maps; Geary', 'Artillery detail'),
        ('Artillery detail', 'Rounds fired per battery', 'Hunt, Alexander, Longstreet, Pendleton OR reports', 'Hunt-Hancock-Osborn ceasefire argument'),
        ('Hunt-Hancock-Osborn ceasefire argument', 'Who said what; times', 'Hunt report, Hancock and Osborn accounts', 'Charge phase times'),
        ('Charge phase times', 'Times at the road', 'Webb, Hays, Gibbon, Hall', 'Cavalry reports and batteries'),
        ('Cavalry reports and batteries', 'Gregg, McIntosh, Custer, Hampton', 'OR vol. 27 cavalry reports', 'Evening and night of July 3'),
        ('Evening and night of July 3', 'Union and Confederate night activity', 'Regimental histories and diaries', 'Retreat |'),
        ('Retreat |', 'Unit order of march of Hill', 'Imboden in Battles and Leaders', 'Medical and burial'),
        ('Medical and burial', 'Stretcher methods, bandsmen', 'Coco; Compiler files', 'Buildings and fences'),
        ('Buildings and fences', 'Exact hours of the Bliss and Sherfy fires', 'Gettysburg Compiler; claims files', 'Weather and light |'),
        ('Weather and light |', 'Humidity, dew point, pressure', 'Jacobs’ original table', 'Leads to verify'),
    ]
    gap_ov = {
        'Hours; who attended': None,
        'Unit order of march of Hill': {'Unit order of march': (None,), 'Falling Waters crossing': ("Lee: Ewell crossed by 8 o'clock; the troops of Longstreet and Hill began at daylight; the passage completed by 1 p. m.; Guild: the head of the column at dark of the 13th", DOC, CONF, ['d_lee_one', 'd_lee_good'], 'see T3-203: the hours differ by account'), 'replacement of the destroyed pontoon bridge': ("Lee: a good bridge was completed at Falling Waters, new boats having been constructed and some of the old recovered; Lee, Jul 16: the new boats were too heavy to bring away; French: the pontoon was destroyed on the 4th", DOC, PART, ['d_lee_good', 'd_lee_boats', 'd_fr4'], 'answered by Lee; the builders and the dates are not'), 'Imboden’s own': ("Imboden's own account is held: Battles and Leaders vol. 3, pp. 420-428 (a memoir of 1887)", INF, SUP, ['d_bwounded', 'd_bfitz'], 'the held text answers this part of the gap; it is one witness')},
        'Humidity, dew point, pressure': {'Humidity': None, 'wind speed': None, 'Jul 3 rainfall': None, 'dust accounts': None, 'Jul 13-14 weather': ("Lee: the movement of the night of Jul 13 was much retarded by a severe rain storm and the darkness of the night", DOC, PART, ['d_lee_rain'], 'Lee gives a rain storm; no measure'), 'moonrise on Jul 13-14': None},
    }
    for gi, (gname, miss_start, src_start, nxt) in enumerate(rows):
        ia = at(gname, 8988)
        im = at(miss_start, ia + len(gname))
        isrc = at(src_start, im)
        inx = at(nxt, isrc + len(src_start))
        r.el('plan note', gname, "The plan names a gap to settle: %s" % clean(gname.rstrip(' |')), INF, PART, [], search=[], note="the plan's own gap statement, registered as an open gap of this row")
        for f in pieces(T[im:isrc]):
            c = clean(f).replace('engineers', 'military builders').replace('engineer', 'military builder')
            spec = None
            if miss_start in gap_ov and gap_ov[miss_start]:
                spec = next((v for k, v in gap_ov[miss_start].items() if k.lower() in c.lower() and v and len(v) > 1), None)
            srch = []
            if 'wheelbarrow' in c or 'Stretcher' in c:
                srch = [s_wb]
            if 'Bliss and Sherfy' in c:
                srch = [s_bl]
            if 'Humidity' in c:
                srch = [s_hum]
            if 'moonrise' in c:
                srch = [s_mn]
            if spec:
                claim, tier, sup, cites, nt = spec
                r.el('plan gap', f, claim, tier, sup, cites, note=nt, search=srch)
            else:
                r.el('plan gap', f, 'Missing, as the plan states: %s' % c, INF, X, (), search=srch, note="the plan's statement of what is missing; not found in the held texts searched for this row" if srch else "the plan's own statement of what is missing; no search of its own in this table (the rows named in the plan's list hold the searches)")
        r.notclaimed(T[isrc:inx].strip(' |'), "the plan's list of the sources or actions to settle this gap: leads and a work list, not citations")
    # I: the lead -------------------------------------------------------------------------------------------------------------------------
    r.notclaimed('Leads to verify (not in the notes; not asserted)', "the plan's heading of its list of leads: the lead is not asserted by the plan")
    r.el('action', 'Popular accounts place Meade’s council of war earlier on the evening of Jul 2 than the midnight in NPS-H1. The notes did not source this; verify in Meade’s and the corps commanders’ reports.', "The minutes of the council are indorsed 'held Thursday p. m., July 2'; a corps commander wrote in 1864 of 'the council of corps commanders held on the evening of that day' (July 2); no report read gives the hour of midnight", DOC, PART, ['d_min', 'd_butl'], note="the reports say p. m. and evening; the hour is not stated; midnight (NPS-H1) is not in the reports read; the plan marks the lead as not asserted")
    # J: the source keys ------------------------------------------------------------------------------------------------------------------
    r.notclaimed(seg('Sources for this section', 'ENV-ASTRO', 13000), "the plan's list of the keys of the sources of the table, with the name of the web page, forum, blog or guide each one stands for: leads the plan names, not citations and not claims about the battle (Wikipedia, forums, blogs and guides are leads); the list of the sources of the rows is carried by each row")
    r.el('action', 'ENV-ASTRO | : Computed sun and moon table in research note v2/environment_weather_night.md section 2 (astropy builtin ephemeris, local mean time, site 39.83 N 77.23 W); full-moon time matches | Moonblink; rise/set not independently checked (no URL).', "The sun and moon table of the project's research notes (a computed table for Gettysburg, local mean time): the full-moon time matches Moonblink; rise and set were not independently checked", PROC, 'computed', (), note=EPH + "; Moonblink is not held")
    r.el('action', 'ENV-NIGHT | : Night-practice inferences in research note v2/environment_weather_night.md section 5 (no sourced night-practice account was reached; no URL).', "The night-practice inferences of the project's research notes: no sourced account of night practice was reached", PROC, 'procedural', (), note="the plan's own statement; design hypotheses, tier plausible-procedural")
    return r


ROWS = [T3_208]

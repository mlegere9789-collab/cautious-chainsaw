"""T3 series, second lane, batch 5 part d (T3-126 to T3-130): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '126s': "2 hits, both read: index entries of vol. 27 part 2 (Guild, p. 326, under the Fairfield Gap skirmish and the author index); the report itself names no hospital site",
    '127c': "2 hits, both read: Major Henry's battalion expended about 1,500 rounds in the two days (p. 428) and Captain Brunson's battalion 3,800 rounds in the three days (p. 679); two battalion figures, not a total of the army, and not Alexander's",
    '128m': "1 hit, read: a dispatch of the Adjutant-General at Harrisburg of Jul 3 on General Couch ordering an advance up the valley, unrelated to the field",
    '129r': "1 hit, read: Waddell's report of the rear guard on the retreat (good order restored on the first favorable ground, 17 men lost), not the rally of Jul 3",
}


def T3_126():
    r = R('T3-126', tags='GBPA-LADY; ECW-HOSP')
    r.reuse('gu_wp')
    r.cite_re('le_6802', 1, r"The number of Confederate wounded who fell into our hands was 6,802", expect='R016')
    s_l = r.look_lib("Confederate wounded at the Lady farm, the Seminary, the McPherson barn and the Rose farm on Jul 3 evening", r"(Lady|Rose|McPherson).{0,300}(Confederate|rebel).{0,100}(wounded|hospital)|(Confederate|rebel).{0,100}(wounded|hospital).{0,300}(Lady|Rose\s+farm|McPherson)", read=RD.get('126l'))
    s_s = r.look("the sites of the Confederate hospitals in the Guild report", r"Guild.{0,600}(Lady|Seminary|McPherson|Rose)", read=RD.get('126s'))
    r.gap('time', 'Jul 3 evening (hour not given)', 'Jul 3 evening, hour not given', search=[s_l], tier=INF, note="the plan's own words: hour not given")
    r.gap('place', 'Lady farm; Seminary; McPherson barn; Rose farm', 'The Lady farm, the Seminary, the McPherson barn and the Rose farm', search=[s_l, s_s], tier=INF, note="the sites rest on a Gettysburg Battlefield Preservation Association page and a book, neither held; Guild's report names no site")
    r.el('unit', 'Confederate hospitals', "Letterman: the number of Confederate wounded who fell into our hands was 6,802; Guild: those who could be removed from the battle-field and infirmaries were concentrated at Williamsport", DOC, PART, ['le_6802', 'gu_wp'], search=[s_l], note="the reports give the count and the removal, not the hospitals of Jul 3 evening")
    r.gap('action', 'Confederate wounded at Lady farm, Seminary and McPherson barn; counts by place: only these three are confirmed.', 'Confederate wounded at the Lady farm, the Seminary and the McPherson barn; counts by place; only these three are confirmed', search=[s_l, s_s], tier=INF, note="the plan's own words that only three sites are confirmed; the held texts do not confirm any")
    r.notclaimed('Source: Guild report; Coco, A Vast Sea of Misery.', "the plan's list of where to look; not a claim of this row")
    return r


def T3_127():
    r = R('T3-127', tags='(none: gap)')
    r.cite_re('hu_327', 1, r"The expenditure of ammunition in the three days amounted to 32,781 rounds, averaging over 100 rounds per gun", expect='R028')
    r.cite_re('sm_240', 1, r"Total amount of ammunition expended, 240 rounds", expect='R184')
    r.cite_re('wh_850', 1, r"Eight hundred and fifty rounds of ammunition were expended", expect='R266')
    r.cite_re('he_1500', 2, r"During the two days. fighting, lost 4 men killed and 2.{1,3} wounded\. Expended about 1,500 rounds of ammunition", expect='R463')
    r.cite_re('br_3800', 2, r"The battalion expended in the three days. fight 3,800 rounds of ammunition", expect='R564')
    r.cite_re('ca_20', 2, r"Captain McCarthy, who had, early in the morning, been placed 300 or 400 yards in advance of the skirmishers, fired 20 rounds", expect='R435')
    s_c = r.look("the Confederate expenditure of about 22,000 rounds and Alexander's ammunition figure", r"(22,000|twenty-two\s+thousand)\s+rounds|(Alexander|battalion).{0,300}(rounds\s+(fired|expended)|expended).{0,60}\d,\d{3}", read=RD.get('127c'))
    s_b = r.look("Bigelow's expenditure of about three tons of ammunition including 92 canister", r"Bigelow.{0,400}(tons?\s+of|\b92\b)|(three\s+tons|\b92\s+(rounds|canister))", read=RD.get('127b'))
    r.el('time', 'Jul 3 (artillery summary)', "Hunt: the expenditure of ammunition in the three days; the other figures are of single days or the whole battle", DOC, PART, ['hu_327'], note="a summary row of the whole battle under the heading of Jul 3")
    r.el('place', 'Both armies', "The artillery of both armies", DOC, PART, ['hu_327'], note="Hunt's figure is the Union side only")
    r.el('unit', 'Union and Confederate artillery', "The Union artillery (Hunt) and the Confederate artillery (Cabell, Alexander)", DOC, PART, ['hu_327', 'ca_20'])
    r.el('action', 'Rounds fired: Union about 32,000', "Hunt: the expenditure of ammunition in the three days amounted to 32,781 rounds, averaging over 100 rounds per gun", DOC, PART, ['hu_327'], note="32,781 for the three days; the row's about 32,000 is the plan's rounding of the same figure")
    r.el('action', 'and Confederate about 22,000 over the battle are commonly cited but unverified in the notes.', "Confederate battalions: Henry, about 1,500 rounds in the two days; Brunson, 3,800 rounds in the three days; the army's total of about 22,000 is in no report read", DOC, PART, ['he_1500', 'br_3800'], search=[s_c], note="no report read gives it; the only table located covers the Second Corps and is not legible in the held text")
    r.el('action', 'Known: Smith’s 4th NY 240 (Jul 2),', "Smith (4th New York Battery): total amount of ammunition expended, 240 rounds", DOC, SUP, ['sm_240'], note="Smith's report is of Jul 2")
    r.el('action', 'Wheeler 850 total,', "Wheeler (13th New York Battery): eight hundred and fifty rounds of ammunition were expended", DOC, SUP, ['wh_850'])
    r.el('action', 'Bigelow about three tons including 92 canister,', "Bigelow's expenditure of about three tons including 92 canister", DOC, X, (), search=[s_b], note="McGilvery names Bigelow retiring by prolonge firing canister; the weight and the 92 are in no report read")
    r.el('action', 'Cabell’s McCarthy 20.', "Cabell: Captain McCarthy fired 20 rounds", DOC, SUP, ['ca_20'])
    r.el('action', 'Alexander’s ammunition figure: gap.', "Alexander's ammunition figure", DOC, X, (), search=[s_c], note="the plan's own statement of the gap; Alexander's report gives his losses, not the rounds")
    r.notclaimed('Source: Hunt and Alexander OR reports; Gibbon’s manual; battery returns.', "the plan's list of where to look; not a claim of this row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    return r


def T3_128():
    r = R('T3-128', tags='(none: gap)')
    r.cite_re('wi_rep', 3, r"General Alpheus S\. Williams: We have repulsed them on every part of the line\. Thousands of prisoners", expect='D1042')
    r.cite_re('we_1000', 1, r"This brigade captured nearly 1,000 prisoners, 6 battle-flags \(4 have been turned in\)", expect='R104')
    r.cite_re('le_rl', 2, r"The troops were rallied and reformed, but the enemy did not pursue", expect='R426')
    s_m = r.look("Meade's response and any Union counterattack with an hour between 16:45 and 18:00 on Jul 3", r"(counter.?attack|advance\s+of\s+the\s+(Fifth|Sixth)\s+Corps|ordered\s+an?\s+advance).{0,300}(\d(\.\d\d)?\s*(o.clock|p\. ?m\.))|(\d(\.\d\d)?\s*(o.clock|p\. ?m\.)).{0,200}(counter.?attack)", read=RD.get('128m'))
    r.gap('time', 'Jul 3 ~16:45-18:00 (hour not given)', 'Jul 3 about 16:45 to 18:00, hour not given', search=[s_m], tier=INF, note="the plan's own words; the window is the plan's")
    r.el('place', 'Cemetery Ridge and Seminary Ridge', "Webb: the enemy fled and General Armistead was left within my lines; Lee: the troops were rallied and reformed; the two ridges are not named", DOC, PART, ['we_1000', 'le_rl'])
    r.el('unit', 'Meade, Union II Corps and Confederate survivors', "Webb (Second Corps): this brigade captured nearly 1,000 prisoners; Lee: the troops were rallied and reformed; Meade's own act is not in these passages", DOC, PART, ['we_1000', 'le_rl'])
    r.el('action', 'Meade’s response, any Union counterattack, prisoner handling and the Confederate rally:', "Williams's headquarters dispatch (received 4.10 p. m.): we have repulsed them on every part of the line, thousands of prisoners; Webb: nearly 1,000 prisoners taken by the brigade; Lee: the troops were rallied and reformed, but the enemy did not pursue; no counterattack with an hour is read", DOC, PART, ['wi_rep', 'we_1000', 'le_rl'], search=[s_m], note="the repulse was known at headquarters by 4.10 p. m.; Meade's response and the prisoners' handling have no hour in the reports read")
    r.gap('action', 'the notes give no hour-level Union action after the repulse.', 'No hour-level Union action after the repulse is in the notes', search=[s_m], tier=INF, note="the plan's own statement of the gap")
    r.notclaimed('Source: Meade, Hancock, Gibbon, Webb, Hays OR reports; Longstreet and Pickett accounts.', "the plan's list of where to look; not a claim of this row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    return r


def T3_129():
    r = R('T3-129', tags='(none: gap)')
    r.cite_re('le_rl', 2, r"The troops were rallied and reformed, but the enemy did not pursue", expect='R426')
    r.cite_re('wr_ret', 2, r"Late in the afternoon, it was moved forward 500 or 600 yards, to cover the retreat of Pickett.s division", expect='R539')
    r.cite_re('la_ret', 2, r"Soon after General Pickett.s troops retired behind our position.{1,2} General Wilcox began to advance", expect='R545')
    s_r = r.look("Lee's reception of the returning troops and the rally between 17:00 and 19:00 beyond the Wilcox remark", r"(Lee|General\s+Lee).{0,200}(rallied|rallying|rally).{0,300}(Pickett|Wilcox|Heth|Pettigrew)|(Pickett|Wilcox|Heth|Pettigrew).{0,300}(rallied|rallying|rally).{0,200}(Lee|General\s+Lee)", read=RD.get('129r'))
    r.gap('time', 'Jul 3 ~17:00-19:00', 'Jul 3 about 17:00 to 19:00', search=[s_r], tier=INF, note="Wright: late in the afternoon his brigade was moved forward to cover the retreat of Pickett's division; no hour in the passages")
    r.el('place', 'Seminary Ridge, Spangler’s Woods', "Wright: the brigade moved forward 500 or 600 yards to cover the retreat of Pickett's division, then to the right behind Wilcox; Lang: behind our position; Spangler's Woods is not named in the reports", DOC, PART, ['wr_ret', 'la_ret'], search=[s_r])
    r.el('unit', 'Lee, Longstreet, Alexander, Hill', "Lee: the troops were rallied and reformed; Wright: ordered by General Lee to move his brigade to the right and form in rear of Wilcox's; Longstreet, Alexander and Hill are not named in these passages", DOC, PART, ['le_rl', 'wr_ret'])
    r.el('action', 'Rallying of the Confederate line; Lee’s reception of returning troops beyond the Wilcox remark: not found.', "Lee: the troops were rallied and reformed, but the enemy did not pursue; Wright: soon after, I was ordered by General Lee to move my brigade to the right several hundred yards and form in rear of Wilcox's brigade, to support the latter in case the enemy should advance upon it; Lee's reception of the returning troops is not in the reports", DOC, PART, ['le_rl', 'wr_ret'], search=[s_r], note="the rally is documented without an hour; the reception beyond the Wilcox remark is not found, as the plan says")
    r.notclaimed('Source: Lee report, Alexander memoir, Longstreet.', "the plan's list of where to look; not a claim of this row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    return r


def T3_130():
    r = R('T3-130', tags='CABELL; ALEX')
    r.cite_re('cb_fur', 2, r"One of Lieutenant Furlong.s guns being entirely out of ammunition, was ordered to the rear", expect='R435')
    r.cite_re('cb_amm', 2, r"The ammunition of the guns was nearly exhausted", expect='R435')
    r.cite_re('cb_4', 2, r"The change in the position of the guns was made about 4 p\. ?m\. ?, with orders to hold", expect='R435')
    r.cite_re('cb_kil', 2, r"Total killed, 12; wounded.{1,6}officers, 4; enlisted men, 26; G 7 horses killed and 13 disabled", expect='R435')
    r.cite_re('al_aft', 2, r"During the afternoon, the batteries all maintained thei.{1,4} respective positions, part of the time without infantry support", expect='R464')
    r.cite_re('al_los', 2, r"In the battle of Gettysburg, July 2 and 3, killed, 19 ; wounded, 114 ; missing.{1,4}6 ; total.{1,4}139 men", expect='R464')
    r.el('time', 'Jul 3 afternoon', "Cabell: after Pickett's division was ordered back, the change in the position of the guns was made about 4 p. m., with orders to hold until night; Alexander: during the afternoon the batteries all maintained their respective positions", DOC, SUP, ['cb_4', 'al_aft'])
    r.el('place', 'Cabell’s battalion; Alexander’s battalion', "Cabell: the line of the road above the batteries' former ground, the left flank of the extended line; Alexander: the batteries maintained their respective positions", DOC, PART, ['cb_fur', 'al_aft'], note="no place name is in these passages")
    r.el('unit', 'Cabell; Alexander', "Colonel H. C. Cabell commanding his battalion; Colonel E. P. Alexander commanding his battalion", DOC, SUP, ['cb_fur', 'al_aft'])
    r.el('action', 'Cabell’s ammunition is nearly exhausted at the late Jul 3 shift', "Cabell: one of Lieutenant Furlong's guns being entirely out of ammunition was ordered to the rear; the ammunition of the guns was nearly exhausted (of the guns of the advanced line); the change of position was about 4 p. m.", DOC, PART, ['cb_fur', 'cb_amm', 'cb_4'], note="'nearly exhausted' is said of the guns of the advanced line (Furlong, Payne, Anderson), not of the whole battalion")
    r.el('action', '(12 killed, 30 wounded, 67 horses killed, 13 disabled);', "Cabell: total killed, 12; wounded, officers 4 and enlisted men 26 (30); 67 horses killed and 13 disabled (the OCR reads 67 as G 7; the four batteries give 13, 23, 13 and 18)", DOC, PART, ['cb_kil'], note="the table covers the whole report period, not Jul 3 alone")
    r.el('action', 'Alexander’s batteries hold their positions through the afternoon', "Alexander: during the afternoon the batteries all maintained their respective positions, part of the time without infantry support", DOC, SUP, ['al_aft'])
    r.el('action', '(losses 19 killed, 114 wounded, 6 missing Jul 2-3).', "Alexander: in the battle of Gettysburg, July 2 and 3, killed 19, wounded 114, missing 6, total 139 men", DOC, SUP, ['al_los'])
    r.notclaimed('-', "the plan's empty note cell")
    return r


ROWS = [T3_126, T3_127, T3_128, T3_129, T3_130]

"""T2 series, batch 6 part a (T2-172 to T2-185)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_172():
    r = R('T2-172', tags='SS2; NPS9')
    r.el('time', 'Jul 2 ~18:00', "Lang: an advanced body of the enemy opened a heavy fire of musketry upon General Wilcox's brigade and he received orders to move to his assistance (no hour)", DOC, PART, ['la_wil'], note='Wright puts the advance about 17:00; the plan has about 18:00')
    r.el('place', 'Emmitsburg Road north of Peach Orchard', "Lang's and Wilcox's brigades advanced toward the Emmitsburg road (the passage does not name the road)", DOC, PART, ['la_wil'])
    r.el('unit', 'Wilcox, Lang (Anderson’s division) vs Humphreys (Carr, Brewster)', "Lang reports (Floridians, Anderson's division) and Wilcox; Humphreys reports for his division; Carr and Brewster are his brigade commanders (the plan's names)", DOC, SUP, ['la_wil', 'hu_2088'])
    r.el('action', 'Hit Humphreys’s division;', "Lang: an advanced body of the enemy opened a heavy fire upon Wilcox's brigade", DOC, PART, ['la_wil'], note="the blow on Humphreys's division is implied by the two reports together")
    r.el('action', 'Humphreys retreats to Cemetery Ridge with about 45% losses.', 'Humphreys: the loss of my division, 5,000 strong, was 2,088 (41.8 percent)', DOC, CONF, ['hu_2088'], scenario=[], note='2,088 of 5,000 is 41.8 percent, not about 45; the retreat to Cemetery Ridge is not in the quoted words')
    return r


def T2_173():
    r = R('T2-173', tags='W-D2; NPS10; SS2; SS-HUM')
    r.cite_re('wl_kill', 1, r"after emerging from the underbrush, the line was reformed by di.{0,4}rection of Colonel Willard, and immediately afterward he was killed by a shot from a rebel battery on the hill", expect='R128')
    s_h = r.look("the Hummelbaugh farm as the II Corps hospital where Barksdale died", r"hummelbaugh")
    r.gap('time', 'Jul 2 ~18:00', 'The fight is about 18:00', tier=INF, note='Hancock\'s passage gives the direction of the brigade, not an hour')
    r.gap('place', 'Plum Run west', 'The fight is west of Plum Run', tier=INF, note='Hancock: toward the left of the original line of the Third Corps; Plum Run is not named')
    r.el('unit', 'Willard’s brigade (Hancock leading) vs Barksdale', "Hancock: the brigade (Third Brigade, Third Division, under Colonel Willard) intended for General Birney; Longstreet: General Barksdale mortally wounded", DOC, SUP, ['ha_wil', 'lo_bs'])
    r.gap('action', 'Willard drives Barksdale back;', 'Willard drives Barksdale back', tier=INF, note='not stated in the passages read')
    r.el('action', 'Willard killed,', 'Bull: the line was reformed by direction of Colonel Willard, and immediately afterward he was killed by a shot from a rebel battery on the hill', DOC, SUP, ['wl_kill'])
    r.el('action', 'Barksdale mortally wounded', 'Longstreet: General Barksdale mortally wounded', base=2)
    r.gap('action', '(treated and dies at the Hummelbaugh farm, II Corps hospital).', 'Barksdale is treated and dies at the Hummelbaugh farm, the Second Corps hospital', search=[s_h], tier=INF)
    r.el('plan note', 'Barksdale death: July 2 (SS-HUM) vs July 3 (other sources). Alexander’s artillery fire hits Willard.', "The date of Barksdale's death is carried as a conflict of secondary sources; Willard was killed by a shot from a rebel battery on the hill (the battery is not named Alexander's)", DOC, CONF, ['wl_kill', 'lo_bs'], scenario=[], note='no held report states the date of the death')
    return r


def T2_174():
    r = R('T2-174', tags='SS2')
    r.el('time', 'Jul 2 ~18:00', 'Stannard: the brigade joined the First Corps on the evening of July 1; Doubleday: the regiments joined him the next morning and were posted', DOC, 'contradicted', ['st_eve', 'do_next'], scenario=['A', 'B'], note='the reports have the brigade joining on the evening of Jul 1 and the three regiments joining the next morning; about 18:00 on Jul 2 is in neither')
    r.el('place', 'Cemetery Ridge', 'Doubleday: the regiments were posted on joining him the next morning (the place is not named in the quoted words)', DOC, PART, ['do_next'])
    r.el('unit', 'Three Vermont regiments (Stannard’s)', 'Doubleday: a third brigade of Vermont troops, under General Stannard, also reported to him about twilight (Jul 1)', base=2)
    r.el('action', 'Join the line.', 'Stannard: the brigade joined the First Corps at Gettysburg on the evening of July 1; Doubleday: they joined me the next morning, and were posted', DOC, CONF, ['st_eve', 'do_next'], scenario=['A', 'B'])
    return r


def T2_175():
    r = R('T2-175', tags='SS2; HMDB13997; NPS11; ABT-CH')
    r.cite_re('sl_geary', 1, r"Geary, by direct orders from Major-General Slocum, was directed to follow with two brigades, leaving Greene.s brigade, of his division, to hold the breastworks\. By some mistake, Geary took the road toward Littlesto.{1,3}n", expect='R')
    r.cite_re('gr_all', 1, r"I received orders to occupy the whole of the intrenchments previously occupied by the Twelfth Army Corps with my brigade", expect='R307')
    r.cite_re('gr_137', 1, r"the one hundred and thirtyseventh regiment, on my right, was moved into the position occupied by Kane.s \(second\) brigade", expect='R307')
    s_x = r.look('800 yards of line held by Greene', r"(800|eight hundred) yards.{0,200}(greene|brigade|line)|greene.{0,300}(800|eight hundred) yards",
                 read="7 hits, all read: Stevens' Fifth Maine battery firing at Rodes' column at 800 yards (two reports of Jul 2 evening); a guns' range of 1,800 yards; a division's skirmishers and line 600 to 800 yards apart (another front); Geary's assault from Greene's position (Jul 3 morning); a battery's field of 700 or 800 yards. None gives about 800 yards for the line held by Greene's brigade")
    r.el('time', 'Jul 2 ~18:00', 'Greene: until 6.30 p. m. the brigade remained in position, when the First (Williams\') Division and the First and Second Brigades of the Second Division were ordered away', base=1)
    r.el('place', 'Union right and center', "Greene's brigade remained in its position in the intrenchments on the right; the First Division and two brigades were ordered to the left", DOC, PART, ['gr_630'])
    r.el('unit', 'Slocum; XII Corps', 'Slocum reports for the Twelfth Corps (Greene, Geary, Williams)', DOC, SUP, ['gr_630', 'sl_geary'])
    r.el('action', 'Slocum pulls five XII Corps brigades from Culp’s Hill (1st and 2nd Brigades ordered to the left at 18:30);', "Greene: at 6.30 p. m. the First (Williams') Division and the First and Second Brigades of the Second Division were ordered from my right; Slocum: between 5 and 6 p. m. he was ordered to detach the First Division and Lockwood's brigade", DOC, PART, ['gr_630'], note="the hour 6.30 p. m. and the divisions named are in Greene's report; 'five brigades' is the plan's count")
    r.el('action', 'Geary’s division goes the wrong way down the Baltimore Pike.', 'Slocum: General Geary, by direct orders from Slocum, was directed to follow with two brigades, leaving Greene\'s brigade to hold the breastworks; by some mistake Geary took the road toward Littlestown', DOC, SUP, ['sl_geary'])
    r.el('action', 'After 18:30 Greene’s single brigade holds the entire corps line, about 800 yards, with the 137th NY changing front into the traverse.', "Greene: I received orders to occupy the whole of the intrenchments previously occupied by the Twelfth Army Corps with my brigade; the 137th, on my right, was moved into the position occupied by Kane's brigade", DOC, PART, ['gr_all', 'gr_137'], search=[s_x], note="the whole line by one brigade and the 137th's move are stated; 800 yards and the traverse are not")
    r.el('plan note', '18:00-19:00 for Williams’s division arriving on Cemetery Ridge. Geary’s return is overnight.', "Slocum: between 5 and 6 p. m. orders were received to detach the First Division (Ruger) and Lockwood's brigade to support the left; Geary's return is not in the passages read", DOC, PART, ['gr_630'], note='the printed times are the plan\'s; the dispatch of the First Division at 6.30 p. m. is Greene\'s')
    return r


def T2_177():
    r = R('T2-177', tags='SS-SHERFY')
    s_s = r.look('the Sherfy house and its damage in the Official Records', r"sherfy")
    r.gap('time', 'Jul 2 ~18:00', 'The damage is at about 18:00', search=[s_s], tier=INF)
    r.gap('place', 'Peach Orchard', 'The Sherfy house, orchard and fences at the Peach Orchard', search=[s_s], tier=INF)
    r.gap('unit', 'Sherfy house, orchard, fences', 'The Sherfy house, orchard and fences', search=[s_s], tier=INF)
    r.gap('action', 'House brick; south and west walls scarred, 7+ shell hits, roof punctured; orchard and fences destroyed; 48 dead horses on the farm.', 'The house is brick; the south and west walls are scarred with 7 or more shell hits and the roof is punctured; the orchard and fences are destroyed; 48 dead horses lie on the farm', search=[s_s], tier=INF, note='modern pages only; no non-lead source for the house damage')
    r.gap('plan note', 'Fence-by-fence breach points are not documented.', 'Fence-by-fence breach points', tier=INF, note="the plan's own statement")
    return r


def T2_179():
    r = R('T2-179', tags='INTRUST; ECW-HOSP; GBPA-LADY')
    s_h = r.look('Confederate hospitals at the farms and barns named', r"(lady|slyder|bushman|mcpherson|rose).{0,40}(farm|barn).{0,200}(hospital|wounded)")
    r.el('time', 'Jul 2 afternoon and evening', 'The hospitals are set up on the afternoon and evening of Jul 2', INF, X, (), search=[s_h], note='no held text gives the dates')
    r.el('place', 'Confederate hospitals', 'Dance: a battery stood near the seminary used as a Yankee hospital', DOC, PART, ['da_sem'], note='the seminary as a hospital is stated (as a Yankee hospital); no Confederate hospital sites are in the held text')
    r.gap('unit', 'Confederate wounded', 'Confederate wounded in these hospitals', search=[s_h], tier=INF)
    r.gap('action', 'Seminary (held about two days, over 400 Confederate wounded recovered there), McPherson barn, Lady farm, Slyder farm, Rose barn, Bushman barn.', 'The Seminary (held about two days, over 400 Confederate wounded recovered there), the McPherson barn, the Lady farm, the Slyder farm, the Rose barn and the Bushman barn', search=[s_h], tier=INF, note='secondary sources; Guild covers the retreat only')
    r.gap('plan note', 'Counts by place beyond these are not known.', 'Counts by place beyond these', tier=INF, note="the plan's own statement of the gap")
    r.gap('plan note', 'Confederate hospital counts by place: gap.', 'Confederate hospital counts by place', search=[s_h], tier=INF, note="the plan's own statement of the gap")
    return r


def T2_182():
    r = R('T2-182', tags='SS2; NPS8; ABT-WF3')
    r.cite_re('ba_jef', 1, r"Colonel Jeffords, command.{0,2}ing the Fourth Michigan, was thrust through with a bayonet while gallantly attempting to rescue his colors from the grasp of the enemy", expect='R189')
    s_a = r.look("Ayres's casualties 829 of 2,613 in the Wheatfield", r"2,613|829 (killed|casualties|officers|men)", read="3 hits, all read: three index pages (lists of page numbers); no casualty figure of 829 or 2,613 for Ayres's division")
    r.el('time', 'Jul 2 ~18:30', 'Sykes: the regulars were at once ordered to attack (no hour)', DOC, PART, ['sy_att'])
    r.el('place', 'Wheatfield', "Barnes: Colonel Sweitzer retired slowly, halting and firing (the Wheatfield is not named in the quoted words)", DOC, PART, ['ba_sw'])
    r.el('unit', 'Sweitzer’s stand; Brooke; Ayres’s Regulars (Burbank, Day brigades)', "Barnes reports Sweitzer's brigade; Sykes the regulars (Ayres's division); Brooke, Burbank and Day are named by the plan", DOC, PART, ['ba_sw', 'sy_att'])
    r.el('action', 'Sweitzer’s stand helps Brooke escape; Col. Jeffords of the 4th ... Michigan killed saving the flag; Ayres’s Regulars enter from the east, about 800 casualties.', "Barnes: Colonel Sweitzer directed his command to retire slowly, halting and firing; Colonel Jeffords of the Fourth Michigan was thrust through with a bayonet while attempting to rescue his colors; Sykes: the regulars were at once ordered to attack", DOC, PART, ['ba_sw', 'ba_jef', 'sy_att'], note="Jeffords's death over the colors is documented; Brooke's escape, the direction of entry and about 800 casualties are not")
    r.gap('plan note', 'Ayres: 829 of 2,613 casualties (W-D2).', 'Ayres: 829 of 2,613 casualties', search=[s_a], tier=INF, note='a modern source; no held figure')
    return r


def T2_185():
    r = R('T2-185', tags='SS2; W-D2; NPS10; WHN-CUSH')
    r.cite_re('d_13vt', 1, r"My advance, however, consisting of five companies of the Thirteenth Vermont, under Colonel Randall, met Major-General Hancock, and asked permission of him to keep on and endeavor to rescue the guns of a regular battery, which had just been captured", expect='R029')
    s_c = r.look('the Codori farm; Cushing\'s Battery A, 4th US attached to Webb engaging Wright', r"codori|cushing.{0,300}(wright|georgia)", read=None)
    r.el('time', 'Jul 2 ~18:30 to 19:00', 'Doubleday: night coming on, active operations closing for the day (the recapture by the Thirteenth Vermont)', DOC, PART, ['d_13vt'], note='the hours 18:30 to 19:00 are the plan\'s')
    r.el('place', 'Emmitsburg Road', 'Wright: the enemy\'s artillery posted along the Emmitsburg road and upon the crest of the heights on McPherson\'s farm, a little south of Cemetery Hill', base=1)
    r.el('unit', 'Lang’s Floridians (captured Weir’s guns); 13th Vermont recaptures them; Wright’s Georgia brigade overruns the 15th Massachusetts and 82nd NY at the Codori farm', "Doubleday: the Thirteenth Vermont under Colonel Randall sought to rescue the guns of a regular battery just captured; Wright reports for his Georgia brigade; Lang's capture of Weir's guns, the 15th Massachusetts, 82nd NY and the Codori farm are not in the passages", DOC, PART, ['d_13vt', 'wr_crest'], search=[s_c])
    r.el('action', 'Webb’s brigade repels Wright (SS2).', 'Wright reports that his brigade reached the crest of the heights south of Cemetery Hill (Union reports differ); Webb repelling him is not in the quoted words', DOC, CONF, ['wr_crest'], scenario=['A', 'B'], note='Wright reached the crest and was forced back (Wright, NPS) or was stopped short (Union reports, Wikipedia): two scenarios')
    r.gap('action', 'Cushing’s Battery A, 4th US, attached to Webb, engages Wright’s Georgians in late afternoon.', "Cushing's Battery A, 4th US, attached to Webb, engages Wright's Georgians in late afternoon", search=[s_c], tier=INF)
    r.el('plan note', 'Wikipedia says Stannard’s Vermonters stopped Wright; whether Wright reached the crest is disputed (Wikipedia no, NPS yes).', "Wright: his brigade advanced across a plain swept by artillery to the crest of the heights on McPherson's farm; the Thirteenth Vermont retook guns (Doubleday); who stopped Wright is not in the passages", DOC, CONF, ['wr_crest', 'd_13vt'], scenario=['A', 'B'])
    return r


ROWS = [T2_172, T2_173, T2_174, T2_175, T2_177, T2_179, T2_182, T2_185]

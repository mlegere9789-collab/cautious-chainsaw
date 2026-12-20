"""T1 series, batch 5 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"
NC_OFFSET = "the plan's own inference of a clock offset between Union and Confederate sources; the plan states that no source states it"
SC = ['A', 'B', 'C', 'D', 'E']


def T1_150():
    r = R('T1-150', tags='NPS-Sem')
    r.el('time', 'Jul 1 ≈15:30-16:00', 'Wadsworth ordered the command to retire at 3.45; Doubleday: about 4 p. m.; Rowley: until nearly 4 o\'clock; Howard: about 4 p. m. word to fall back', DOC, CONF, ['w345', 'd4', 'row4', 'h4'], scenario=['A', 'B', 'C', 'D'])
    r.el('place', 'Seminary Ridge', 'Wadsworth had received orders direct from Howard to hold Seminary Ridge as long as possible', DOC, SUP, ['w_hold'])
    r.el('unit', 'I Corps', base=3, note=None)
    r.el('action', 'Falls back to Seminary Ridge', base=1)
    r.el('plan note', '≈15:30 (NPS-Sem)', base=6)
    return r


def T1_151():
    r = R('T1-151', tags='OR-Doubleday')
    r.el('time', 'Jul 1 ≈15:45', base=1, note=None)
    r.el('place', 'I Corps front', 'The First Division, the First Corps front', DOC, SUP, ['w345'])
    r.el('unit', 'Wadsworth’s division', base=1, note=None)
    r.el('action', 'Wadsworth’s report gives 15:45 for the retirement', base=1, note=None)
    r.el('plan note', 'RETREAT: 15:45 (Wadsworth) / ≈16:00 (Doubleday) / ≈16:30 (W- FD) / ≈17:00 (Robinson)', 'Wadsworth: 3.45; Doubleday: about 4 p. m.; Howard: about 4 p. m., 4.10; Robinson: until nearly 5 p. m.', DOC, CONF, ['w345', 'd4', 'h4', 'r5'], scenario=SC)
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes explains part of the spread', INF, X, (), note=NC_OFFSET)
    return r


def T1_152():
    r = R('T1-152', tags='W-FD')
    s_c = look(r, "the 26th North Carolina falling from 839 to about 212", r"(burgwyn).{0,200}(839|212)|(839).{0,100}(burgwyn|26th north carolina)")
    r.el('time', 'Jul 1 afternoon', "Heth: the 26th North Carolina lost in this action more than half its numbers; Jones: the Twenty-sixth, not receiving the order to fall back", DOC, PART, ['heth_lost', 'j_amm'], note='the afternoon is the plan\'s; no hour in the passages')
    r.el('place', 'Seminary Ridge', 'The action of Heth\'s division on the McPherson Ridge line (Heth)', DOC, PART, ['heth_lost'], note='Seminary Ridge is not named in the passage')
    r.el('unit', '26th NC (Burgwyn)', 'The Twenty-sixth North Carolina, Colonel Burgwyn killed (Heth); shot through both lungs and died shortly afterward (Young)', DOC, CONF, ['heth_lost', 'y_burg'], scenario=['A', 'B'])
    r.el('count', 'Reduced from 839 to about 212;', 'The regiment went in with over 800 men and 216 came out (Young); more than half its numbers killed and wounded (Heth)', DOC, PART, ['y_800', 'y_216', 'heth_lost'], search=[s_c], note='over 800 and 216 (the figure 839 and 212 are not in the passages)')
    r.el('action', 'Burgwyn fatally wounded', base=3)
    return r


def T1_153():
    r = R('T1-153', tags='W-FD; OR-Hill')
    s_u = look(r, "Heth unconscious for about 24 hours", r"heth.{0,300}(unconscious|insensible|stunned).{0,100}(hours|day)")
    r.el('time', 'Jul 1 afternoon', 'Heth was wounded in the action of Jul 1 (Hill; Lee)', DOC, PART, ['hill_sl', 'lee_sl'], note='no hour in the reports')
    r.el('place', 'Pettigrew’s/Heth’s line', 'Heth hit by a ball fired from the vicinity of the McPherson barn (NPS McPherson farm study)', INF, SUP, ['nps_heth1', 'nps_heth2'])
    r.el('unit', 'Heth', base=1, note=None)
    r.el('action', 'Struck in the head by a bullet (glancing);', 'Heth was struck in the head by a bullet (NPS study); slightly wounded (Hill)', INF, PART, ['nps_heth1', 'hill_sl'], note="a glancing bullet in the head: the NPS study; 'slightly wounded': Hill")
    r.el('action', 'unconscious about 24 h', 'Heth was unconscious for about 24 hours', DOC, X, (), search=[s_u], note="Hill: slightly wounded; the held reports do not speak of unconsciousness")
    r.el('plan note', 'Hill’s OR says lightly wounded', base=1, note=None)
    return r


def T1_154():
    r = R('T1-154', tags='CS-Blackford')
    r.el('time', 'Jul 1 afternoon', 'Hays: Gordon was ordered to advance a little after 2 o\'clock; Daniel was about 2.5 miles from the town at about 12 m.; Blackford: after an hour or more of active skirmishing the enemy advanced', DOC, PART, ['hays_gordon', 'dan12', 'hour'], note='the hours of the cavalry repulse, the skirmish and the rally are not stated')
    r.el('place', 'Rodes’ division front, trees and edges of Oak Ridge', 'The corps was deployed 2 miles from Gettysburg with its left on the Heidlersburg pike; trees', DOC, SUP, ['dep', 'fwd', 'left'])
    r.el('unit', '5th Alabama Battalion (Blackford’s sharpshooters, Rodes’ division)', base=6)
    r.el('action', 'Fights as skirmishers tree to tree,', base=5)
    r.el('action', 'repulses cavalry and a double skirmish line,', 'A large force of cavalry was seen in line with a heavy line of skirmishers; the cavalry charged (Blackford); against the centre no movement heavier than a double line of sharpshooters', DOC, SUP, ['cav', 'charged', 'centre'])
    r.el('action', 'rallied by bugle', 'The men posted behind the trees were driven in and rallied (Blackford)', DOC, PART, ['rally'], search=[look(r, "a bugle used to rally the sharpshooters", r"(bugle).{0,100}(rally|rallied|sharpshooter)")], note='the bugle is not in the passage')
    r.el('plan note', 'Arms not named in the report;', 'The arms of the sharpshooters are not named in the report', DOC, SUP, ['dep', 'rodes_id'], search=[look(r, "the arms of Blackford's sharpshooters", r"(rifles|muskets|carbines|arms).{0,100}(blackford|sharpshooters)")])
    r.el('plan note', 'time within the afternoon not stated', 'The hour of the cavalry repulse, the skirmish and the rally is not stated', DOC, SUP, ['hour', 'cav'])
    return r


def T1_155():
    r = R('T1-155', tags='W-FD; OR-Hill; NPS-Sem')
    r.el('time', 'Jul 1 ≈16:00', 'Perrin: the brigade remained until about 3 o\'clock and was again ordered forward, after 4 o\'clock; Hill: about 2.30 Pender was ordered forward; a Pennsylvania address: Pender about 3.30', DOC, CONF, ['hill_ord', 'p3', 'p4', 'pa330'], scenario=['A', 'B', 'C', 'D'])
    r.el('place', 'Seminary Ridge', 'Perrin took position after position and drove the enemy through the town (Hill)', DOC, PART, ['hill_perrin'], note='Seminary Ridge is not named in the passage')
    r.el('unit', 'Pender’s division (Scales, Perrin, Lane, Thomas)', base=4, note=None)
    r.el('action', 'Passes through Heth’s men;', 'Perrin: the brigade passed (p_pass)', DOC, SUP, ['p_pass'])
    r.el('action', 'Scales devastated by about 20 guns of Wainwright;', 'Scales: advanced after about thirty minutes\' halt under severe artillery fire; every discharge made havoc; Wainwright: twelve guns; Hunt: sixteen guns; Perrin: at least thirty pieces', DOC, CONF, ['s30', 's_havoc', 'w_12', 'hunt_16', 'p_30'], scenario=['A', 'B', 'C', 'D'])
    r.el('action', 'Perrin breaks a 50-yd gap between the 121st PA and Gamble’s cavalry;', "Gamble: dismounted cavalry behind a stone wall opened a sharp and rapid carbine fire; Perrin: the enemy's artillery on the left limbered up", DOC, PART, ['g_fire', 'p_30'], search=[look(r, "a 50-yard gap between the 121st Pennsylvania and Gamble's cavalry", r"(121st|one hundred and twenty-first).{0,200}(gap|50 yards|fifty yards)")], note='the 50-yard gap and the 121st Pennsylvania are not in the passages')
    r.el('action', 'Lane held up by cavalry;', base=8)
    r.el('action', 'Thomas in reserve', base=10)
    r.el('plan note', 'PENDER: ≈14:30 advance (Hill OR) / 15:30 (NPS-Sem) / ≈16:00 (W-FD)', 'Hill: about 2.30 Pender ordered forward; a Pennsylvania volume: about 3.30', DOC, CONF, ['hill_ord', 'pa330'], scenario=['A', 'B', 'C', 'D'])
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes explains part of the spread', INF, X, (), note=NC_OFFSET)
    nc_tail(r, 'Early on Barlow’s Knoll', NC_TABLE)
    return r


def T1_156():
    r = R('T1-156', tags='OR-Doubleday; W-FD')
    r.el('time', 'Jul 1 ≈16:00', 'About 4 p. m. the enemy advanced in large numbers and Doubleday gave orders to fall back (Doubleday); 3.45 (Wadsworth)', DOC, CONF, ['d4', 'd_w345', 'h4'], scenario=['A', 'B', 'C', 'D'])
    r.el('place', 'Seminary / Cemetery Hill', 'Howard: about 4 p. m. word to Doubleday to fall back, fighting, to Cemetery Hill', DOC, SUP, ['h4', 'd_fall'])
    r.el('unit', 'Doubleday', base=1, note=None)
    r.el('action', 'Orders withdrawal', base=2)
    r.el('plan note', 'Doubleday’s report ≈16:00; W-FD 16:30', 'Doubleday: about 4 p. m.; Wadsworth: 3.45; Howard: 4.10 positive order', DOC, CONF, ['d4', 'd_w345', 'h410'], scenario=['A', 'B', 'C', 'D'])
    return r


def T1_157():
    r = R('T1-157', tags='W-FD')
    s_p = look(r, "about 1,400 prisoners of the Eleventh Corps", r"(1,400|fourteen hundred).{0,60}prisoners")
    r.el('time', 'Jul 1 ≈16:00', "At 3.20 p. m. the enemy renewed his attack; at 4.10 the troops were already giving way (Howard)", DOC, SUP, ['h320', 'h410'])
    r.el('place', 'XI Corps front', 'The retreat through the town (Schurz); the streets were filled with vehicles and overrun with men', DOC, SUP, ['s_streets', 'h410'])
    r.el('unit', 'XI Corps', base=1, note=None)
    r.el('action', 'Collapse complete;', base=3)
    r.el('count', 'XI Corps loses about 3,200', 'The loss in the corps is about 3,000 killed, wounded and missing (Howard, 10 p. m.); the Eleventh Corps took 9,197 into action and lost 3,801 (a Pennsylvania volume)', DOC, CONF, ['h_3000', 'pa_9197', 'pa_3801'], scenario=['A', 'B', 'C'])
    r.el('count', '(about 1,400 prisoners)', 'Early\'s and Rodes\' divisions entering the town together captured over 4,000 prisoners (Ewell)', DOC, CONF, ['e_4000', 'hill_2300'], scenario=['A', 'B', 'C'], search=[s_p])
    r.el('plan note', 'Loss figures from W-FD only', 'The loss figures: about 3,000 (Howard); 3,801 (a Pennsylvania volume)', DOC, CONF, ['h_3000', 'pa_3801'], scenario=['A', 'B', 'C'])
    return r


def T1_158():
    r = R('T1-158', tags='ENV-Astro')
    s_o = look(r, "an overcast sky on Jul 1 at 16:00", r"overcast", names=['jacobs'])
    r.notclaimed('Environment', "the plan's label of the actor of an environment row, not a claim")
    r.el('time', 'Jul 1 ≈16:00', 'Sun at 16:00 local mean time on Jul 1 at Gettysburg', PP, 'computed', ['eph', 'meeus', 'pyeph'])
    r.el('place', 'Sun at 37.9 deg altitude, azimuth 270 (W)', 'Sun at 16:00 LMT: altitude 37.87 degrees, azimuth 269.94 degrees', PP, 'computed', ['eph', 'meeus', 'pyeph'])
    r.el('event', 'Geometric position of the sun (shining into Union faces);', 'The sun is due west and shines into the faces of troops facing west along the ridges', PP, 'computed', ['pyeph'])
    r.gap('event', 'sky overcast, so soft light', 'The sky was overcast, so the light was soft (Jacobs)', search=[s_o], note='Jacobs\' words are not in the held text; the Illinois volume has a clear sunrise')
    r.el('plan note', 'Computed geometry;', 'Sun altitude and azimuth computed by two methods', PP, 'computed', ['eph', 'meeus', 'pyeph'])
    r.el('plan note', 'Jacobs reports overcast', 'Jacobs reports overcast', DOC, X, (), search=[s_o])
    return r


def T1_159():
    r = R('T1-159', tags='W-FD')
    r.el('time', 'Jul 1 ≈16:00-16:30', "Howard: the columns reached Cemetery Hill at 4.30 p. m.; Wainwright: a few minutes after the infantry was seen retreating", DOC, PART, ['h430', 'w_inf'], note='no hour of the batteries\' retreat in Wainwright\'s report')
    r.el('place', 'Seminary Ridge to Chambersburg St', 'The batteries passed through the town along with the other troops; the pike', DOC, SUP, ['w_town', 'w_pike'])
    r.el('unit', 'Wainwright’s artillery (17 guns)', base=9)
    r.el('action', 'Not told of the retreat;', base=1)
    r.el('action', 'gallops down Chambersburg St three abreast', 'The batteries retired at a walk, then a trot; enemy skirmishers fired from behind a paling fence; the batteries passed immediately through the town', DOC, PART, ['w_walk', 'w_trot', 'w_fence', 'w_town'], note='three abreast and the street name are not in the passages cited; 17 guns is the plan\'s count (see T1-136)')
    return r


def T1_160():
    r = R('T1-160', tags='OR-Doubleday')
    r.el('time', 'Jul 1 ≈16:00-16:20', "Captain Glenn defended the building for fully twenty minutes (Doubleday); the regiment was engaged until 4 p. m.", DOC, PART, ['d_glenn', 'pa_eng'], note='twenty minutes are stated; 16:00-16:20 are not')
    r.el('place', 'Seminary building', base=1)
    r.el('unit', 'Capt. Glenn’s guard', base=3)
    r.el('action', 'Holds the headquarters building about 20 min', base=1)
    return r


def T1_161():
    r = R('T1-161', tags='W-FD; SS')
    r.el('time', 'Jul 1 ≈16:00-17:00', 'Ordered to advance about four o\'clock (Maine at Gettysburg); Robinson: the division held until nearly 5 p. m.', DOC, CONF, ['m_4', 'r5'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('place', 'Mummasburg Rd stone wall', 'A hill commanding the road; a stone wall (Maine at Gettysburg)', DOC, SUP, ['f_alone', 'm_wall'])
    r.el('unit', '16th Maine (Col. Tilden):', base=4)
    r.el('count', '298 men, 35 survivors', 'Strength and loss: 275 engaged, killed 11, wounded 62, captured 159 (Maine at Gettysburg); Farnham: loss of the day 223', DOC, CONF, ['m_275', 'm_35', 'f_loss'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('action', 'Rear guard;', base=1)
    r.el('action', 'Tilden captured', base=4)
    r.el('plan note', 'SS 16:00; W-FD ≈16:30', 'Ordered to advance about four o\'clock (Maine at Gettysburg); Robinson: until nearly 5', DOC, CONF, ['m_4', 'r5'], scenario=['A', 'B', 'C', 'D', 'E'])
    return r


def T1_162():
    r = R('T1-162', tags='W-FD; SS; BFR-Civ')
    s_w = look(r, "General Schimmelfennig in a woodpile or a midden", r"(woodpile|wood-pile|midden|woodshed|wood-shed)")
    s_b = look(r, "Union soldiers hiding in fenced backyards", r"(backyard|back yard|yards?).{0,100}(hid|hidden|concealed).{0,100}(soldiers|union)")
    r.el('time', 'Jul 1 ≈16:00-17:00', 'The retreat through the town (Schurz, Howard); Hays and Avery drove the second line into the town (Early)', DOC, PART, ['e_town', 'h_320'], note='no hours in the passages cited')
    r.el('place', 'Town streets', base=5, note=None)
    r.el('unit', 'Retreating I and XI Corps; Hays, Avery, Ramseur pursuing', 'Hays and Avery drove the second line into the town (Early); Rodes: the division followed the enemy closely into the town; the First and Eleventh Corps came together in the town (Howard)', DOC, SUP, ['e_town', 'r_town', 'how_conf'])
    r.el('action', 'Streets clogged;', base=5)
    r.el('action', 'Schimmelfennig hides in a woodpile;', 'General Schimmelfennig hid from the enemy\'s skirmishers until July 4 (Schurz); in a woodshed (a state volume); NPS', DOC, CONF, ['s_schim', 'ny_schim', 'nps_schim'], scenario=['A', 'B', 'C', 'D'], search=[s_w])
    r.el('action', 'Rev. Horatio Howell shot;', base=8)
    r.el('action', 'retreating Union soldiers hide in basements and fenced backyards;', 'Union soldiers cut off from their lines hid in cellars and outbuildings (NPS)', DOC, PART, ['nps_cellars'], search=[s_b], note='cellars and outbuildings are stated (the National Park Service page; its text is not held in this checkout, so the quotation cannot be re-read); fenced backyards are not')
    r.el('action', 'civilians shelter in cellars', 'The people lived in their cellars (Hospital Scenes after Gettysburg, 1864)', DOC, SUP, ['hs_cellars'])
    r.el('plan note', 'Schimmelfennig hid in a woodpile (W-FD) vs a midden (SS)', 'A woodshed (a state volume); until July 4 (Schurz)', DOC, CONF, ['s_schim', 'ny_schim'], scenario=['A', 'B', 'C', 'D'], search=[s_w])
    return r


def T1_163():
    r = R('T1-163', tags='WHN-Hancock; CWM; CWN')
    r.el('time', 'Jul 1 ≈16:00', 'Hancock: at 3 p. m.; Howard: at 4 p. m. (4.30 p. m. on Cemetery Hill); 5.25 dispatch: an hour since; Pierce: 3.30 p. m.', DOC, CONF, ['h3', 'how4', 'how430', 'h525', 'pierce330'], scenario=SC + ['F'])
    r.el('place', 'Cemetery Hill', "Howard's narrative: at 4.30 the columns reached Cemetery Hill; Hancock came to him about this time", DOC, SUP, ['how430', 'how_came'])
    r.el('unit', 'Hancock', base=1, note=None)
    r.el('action', 'Arrives;', base=2)
    r.el('action', 'exchange with Howard', 'Hancock came to Howard on Cemetery Hill; Hancock: the position was already partially occupied on his arrival by direction of Howard', DOC, SUP, ['how_came', 'h_occ', 'how_agree'])
    r.el('plan note', 'Value conflict (see Hancock row)', base=3)
    return r


def T1_164():
    r = R('T1-164', tags='WHN-Hancock; W-FD')
    r.el('time', 'Jul 1 ≈16:00-17:00', 'Hancock arrived at 3 p. m.; Slocum arrived between 5 and 6 o\'clock (Hancock); Howard: about 7 p. m.', DOC, CONF, ['h3', 'h_slocum', 'how_7', 'mea_7'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('place', 'Cemetery Hill', 'A line of battle on Cemetery Hill with skirmishers (Hancock)', DOC, SUP, ['h_line'])
    r.el('unit', 'Hancock, Howard, Warren', 'Hancock, Howard (Meade: the reports of Hancock and Howard); Warren is not named in the passages', DOC, PART, ['h_line', 'meade_det'], note='Warren is not named in the passages cited here')
    r.el('action', 'Hancock rallies troops,', 'Hancock ordered a line of battle established on Cemetery Hill, with skirmishers; the position partly occupied by Howard\'s direction', DOC, SUP, ['h_line', 'h_occ', 'h_help'])
    r.el('action', 'selects Gettysburg,', base=9)
    r.el('action', 'sends units toward Culp’s Hill', 'Wadsworth\'s division and a battery were placed on the eminence just across the turnpike; a division of the Twelfth Corps arrived (Hancock)', DOC, PART, ['h_wads', 'h_will', 'how_wads'], note="the passages place Wadsworth across the turnpike; Culp's Hill by name is Hunt's (1887)")
    r.el('plan note', 'Doubleday says Howard resisted; Hancock’s marginal note denies;', 'Doubleday says Howard resisted Hancock; Hancock denies it', DOC, X, (), note='Howard\'s evening letter: it "mortified me" (the next element); no passage of Doubleday is held on this row', search=[look(r, "Doubleday saying that Howard resisted Hancock", r"doubleday.{0,300}(howard).{0,100}(resist|object|refus)")])
    r.el('plan note', 'Howard: “mortified me”', base=8)
    return r


def T1_165():
    r = R('T1-165', tags='W-FD')
    r.el('time', 'Jul 1 ≈16:30', 'The 32nd NC met the enemy about 4 o\'clock near the railroad cut (Brabble); Robinson: until nearly 5 p. m.', DOC, CONF, ['b_cut', 'r5'], scenario=['A', 'B'])
    r.el('place', 'Seminary Ridge / town', 'The railroad cut, the edge of the town (Brabble)', DOC, SUP, ['b_cut', 'b_pris'])
    r.el('unit', 'Daniel’s brigade', "Daniel's brigade: the 32nd, 43rd and 45th North Carolina", DOC, SUP, ['b_230', 'l_500', 'h_188'])
    r.el('action', 'Renews assault;', base=5)
    r.el('action', 'about 500 Union surrender', 'At the railroad cut 400 or 500 prisoners surrendered to the brigade (Lewis); the 45th captured 188 prisoners (Hopkins)', DOC, SUP, ['l_500', 'h_188', 'br_surr'])
    return r


ROWS = [T1_150, T1_151, T1_152, T1_153, T1_154, T1_155, T1_156, T1_157, T1_158, T1_159, T1_160, T1_161, T1_162, T1_163, T1_164, T1_165]

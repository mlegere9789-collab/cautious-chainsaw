"""T3 series, batch 3 part c (T3-079 to T3-097, selected rows): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"


def T3_079():
    r = R('T3-079', tags='W-ECF; W-CAVD3; SS-RUMMEL')
    r.cite_re('pl_noon', 1, r"About noon the enemy threw a heavy force of cavalry against this position", expect='R336')
    r.cite_re('gr_7mi', 1, r"The charge of this column was met by the Seventh Michigan Cavalry, of .{1,6}First .{1,4}Second.{1,4} Brigade, Third Division, but not successfully", expect='R344')
    r.reuse('ki_998')
    s_r = r.look("the Rummel farm, loopholes cut in the barn planking, 30 dead horses and Custer's horse", r"Rummel|loophole|(bugler).{0,200}(horse)", read="3 hits, all read: a battery report naming Bugler R. Mastin Smith who dismounted from his horse to fill the place of a wounded cannoneer; a regiment's casualty list with a bugler missing; a June report of a mill loopholed for musketry at a ford. None concerns the Rummel farm, a barn with loopholes, or Custer's horse")
    r.el('time', 'Jul 3 ~13:00', "Pleasonton: about noon the enemy threw a heavy force of cavalry against this position; Custer: at 10 a. m. moved out and met the enemy", DOC, CONF, ['pl_noon', 'ki_998'], scenario=['A', 'B', 'C', 'D', 'E'],
         note="the reports give about noon (Pleasonton) and 10 a. m. (a moving out); the decision record of conflict C-032 puts the start between about 13:00 and 14:00; none chosen")
    r.el('place', 'Rummel farm, East Cavalry Field', "Pleasonton and Gregg: the position on the right of the army; the Rummel farm and East Cavalry Field are not named", DOC, PART, ['pl_noon', 'gr_7mi'], search=[s_r])
    r.el('unit', '1st Va Cav (Fitz Lee); Custer’s 7th Mich (about 700 men at a fence)', "Gregg: the charge of this column was met by the Seventh Michigan Cavalry, but not successfully; the First Virginia and the 700 men are in no passage read", DOC, PART, ['gr_7mi'], search=[s_r])
    r.el('action', 'Fighting in earnest. 1st Va attacks, Fitz Lee pours through the Rummel farm; Custer leads the 7th Mich in fence-line fighting, loses his horse (takes a bugler’s); 7th Mich falls back in disorder.', "Gregg: the charge was met by the Seventh Michigan, but not successfully; Fitz Lee, the Rummel farm, the fence-line fighting and Custer's horse are in no report read", DOC, PART, ['gr_7mi'], search=[s_r], note="the repulse of the 7th Michigan is stated; the rest is not")
    r.gap('action', 'Stuart’s men cut loopholes in the Rummel barn planking; fences are destroyed; 30+ horses die on the farm.', "Stuart's men cut loopholes in the Rummel barn planking; fences are destroyed; more than 30 horses die on the farm", search=[s_r], tier=INF)
    r.el('plan note', 'Start: ~13:00 (W-ECF); ‘just before noon’ (HN- CAV). Rummel log house gone; stone-and-wood barn survives.', "Pleasonton: about noon; the other values (13:00, just before noon, 14:00 to 15:00) are in the secondary pages; the Rummel buildings are in no held report", DOC, CONF, ['pl_noon'], scenario=['A', 'B', 'C', 'D', 'E'], search=[s_r], note='carried, none chosen')
    return r


def T3_080():
    r = R('T3-080', tags='HUNT')
    r.el('time', 'Jul 3 ~13:00 (Hunt on Round Top)', 'Hunt: on the top of Round Top, when the enemy opened, at about 1 p. m., a furious cannonade on the left of our line', base=1)
    r.el('place', 'Round Top; Cemetery Ridge', 'Hunt: on the top of Round Top; then along the line to replace batteries', base=1)
    r.el('unit', 'Hunt, Lt. Rittenhouse', 'Hunt, having finished his inspection, was with Lieutenant Rittenhouse on top of Round Top', base=1)
    r.el('action', 'Hunt is on Round Top at the start;', 'Hunt: I had just finished my inspection, and was with Lieutenant Rittenhouse on the top of Round Top when the enemy opened, at about 1 p. m.', base=1)
    r.el('action', 'reports to Meade, finds HQ empty, then moves along the line replacing disabled guns.', "Hunt: I went to the park of the Artillery Reserve, and hastened to report to the commanding general, but he had left his headquarters; I then went along the line to replace batteries that became disabled", base=2)
    return r


def T3_081():
    r = R('T3-081', tags='ENV-ASTRO; TF-WX')
    r.cite_file('jac3c', SL, ['at 2:00 p.m., only 4/ 10 of heavens are covered'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.el('time', 'Jul 3 13:00', 'The cannonade starts about 13:00 (rows T3-074 and T3-075 carry the hours)', PROC, 'computed', (), note="the start hour is carried with its scenarios in rows T3-074 and T3-075")
    r.el('place', 'Whole field', 'The whole field', PROC, 'computed', (), note='a geometric value')
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Weather at the cannonade start: sun az 219 alt 69 deg;', 'At 13:00 the sun azimuth is 219 degrees and the altitude 69 degrees', PROC, 'computed', (), note='computed with the project ephemeris, not independently checked against a table')
    r.gap('action', 'humid, S-SSW breeze;', 'Humid, with a south to south-southwest breeze', tier=INF, note="not in the guide's extract of Jacobs for Jul 3 (see row T3-035)")
    r.el('action', 'cloud 4/10 at 14:00.', "The guide quoting Jacobs: at 2:00 p. m. only 4/10 of the heavens are covered", INF, SUP, ['d_jac3c'], note='a modern guide quoting a record not held')
    return r


def T3_082():
    r = R('T3-082', tags='W-PC; HN-THUNDER; NPS-LEIS')
    s_m = r.look("Meade shifting his headquarters to Powers Hill after the overshots", r"(headquarters|Meade).{0,200}(overshot|shell|struck).{0,200}(Taneytown|house|moved|removed)|Powers.? hill", read="1 hit, read: a signal station message of Jul 13 at Funkstown; no move of Meade to Powers Hill")
    r.el('time', 'Jul 3 afternoon', 'The afternoon of Jul 3', INF, X, (), search=[s_m], note="the plan's own note: the move hour is not given")
    r.notclaimed('W-PC; HN-THUNDER;', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Jul 3 afternoon', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Meade moves', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Meade moves', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Meade and HQ', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Meade shifts to Powers', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('documented', "the plan prints these cells twice; this is the repeated copy")
    r.notclaimed('Move hour not given.', "the plan prints these cells twice; this is the repeated copy")
    r.el('unit', 'Meade and HQ', 'Meade and his headquarters', INF, X, (), search=[s_m])
    r.el('action', 'Meade shifts to Powers Hill (safer location) after overshots;', 'Meade shifts to Powers Hill, a safer location, after the overshots', INF, X, (), search=[s_m], note="Powers Hill is in no held report; the Official Records have no passage on the move")
    r.el('action', 'Powers Hill guns fired at Culp’s Hill that morning.', "Guns on Powers Hill fired at Culp's Hill that morning", INF, X, (), search=[s_m], note="the reports name Slocum's Hill (row T3-022)")
    r.el('plan note', 'Move hour not given.', 'The hour of the move is not given', INF, X, (), note="the plan's own statement")
    return r


def T3_083():
    r = R('T3-083', tags='W-ECF; HAMP-RPT; AR; CWN-CARB')
    r.cite_re('st_2w', 2, r"Brigadier-General Hampton, was seriously wounded twice in this engagement", expect='R565')
    r.cite_re('ha_w3', 2, r"In the hand-to-hand fight which ensued, as I was endeavoring to extricate the First North Carolina and the Jeff\. Davis Legion, I was wounded, and had to leave the field", expect='R567')
    r.cite_re('gr_7mi', 1, r"The charge of this column was met by the Seventh Michigan Cavalry, of .{1,6}First .{1,4}Second.{1,4} Brigade, Third Division, but not successfully", expect='R344')
    s_s = r.look("Colonel Town and the 1st Michigan, Spencer rifles of the 5th and 6th Michigan, Custer's second horse and the 34th Virginia Battalion's 75 percent losses", r"Spencer.{0,300}(Michigan)|(34th|Thirty-fourth)\s+Virginia\s+Battalion.{0,300}(loss|casualt)|Colonel\s+Town", read="7 hits, all read: a letter of Lincoln of Mar 1864 and several letters and telegrams to Colonel Townsend or Lieutenant-Colonel Towns (other persons); and a report that the 1st and 6th Michigan Cavalry under Colonel Town of the former occupied Ashby's Gap on Jul 19 to 20 (the name of the colonel of the 1st Michigan, not the events of Jul 3). No Spencer arms, no 34th Virginia Battalion loss and no second horse of Custer")
    r.el('time', 'Jul 3 after the 7th Mich falls back', "Gregg: the charge of the column was met by the Seventh Michigan, but not successfully; Hampton: in the hand-to-hand fight which ensued I was wounded", DOC, PART, ['gr_7mi', 'ha_w3'], note='no hour')
    r.el('place', 'Rummel farm', 'The ground of the cavalry fight of Jul 3; the Rummel farm is not named in the passages', DOC, PART, ['ha_w3'])
    r.el('unit', 'Hampton’s brigade charging in column; Custer and Col. Charles H. Town leading the 1st Mich; 5th and 6th Mich dismounted near the farm', "Hampton: the rest of my brigade (excepting the Cobb Legion) and Fitz Lee's brigade charging; Custer's regiments are in Gregg's report; Colonel Town is in no passage read", DOC, PART, ['ha_w3', 'gr_7mi'], search=[s_s])
    r.el('action', 'Mounted collision.', 'Hampton: in the hand-to-hand fight which ensued', DOC, SUP, ['ha_w3'])
    r.el('action', 'Hampton takes a serious head wound (sabre) or hand wound (Hampton’s report);', "Stuart: Brigadier-General Hampton was seriously wounded twice in this engagement; Hampton: I was wounded, and had to leave the field (no site of the wound is given)", DOC, PART, ['st_2w', 'ha_w3'], note="the reports give the wound and no site; 'head sabre' and 'hand' are the secondary readings, not an OR conflict")
    r.gap('action', 'Custer loses a second horse. Spencer- armed 5th Mich (all) and two companies of the 6th Mich hold the skirmish line; 34th Va Bn takes about 75% casualties vs about 8.7% for the 5th Mich.', "Custer loses a second horse; the Spencer-armed 5th Michigan and two companies of the 6th hold the skirmish line; the 34th Virginia Battalion takes about 75 percent casualties against about 8.7 percent for the 5th Michigan", search=[s_s], tier=INF)
    r.gap('plan note', 'Hampton wound: head saber (W-ECF) vs hand (Hampton’s report). 1st and 7th Mich weapons: gap. Spencer: 7-shot, early rifle/short pattern, not late carbine; 6th Mich first used Spencers in the east at Hanover, Jun 30.', "The wound site (head saber against hand); the weapons of the 1st and 7th Michigan; the Spencer pattern; the 6th Michigan's first use of Spencers at Hanover on Jun 30", search=[s_s], tier=INF, note="the plan's own notes; the OR gives no wound site")
    return r


def T3_084():
    r = R('T3-084', tags='W-D3; NPS-H3; ABT-ART; STRATEGY-GUNS; 13NY; IB-HAZARD')
    r.cite_re('hu_80', 1, r"bring more than eighty to reply effectively", expect='R028')
    r.cite_re('hu_burst', 1, r"until the first burst was over", expect='R028')
    s_w = r.look("Wheeler's 13th New York in reserve behind Cemetery Hill from 13:00 to 15:00", r"Wheeler.{0,300}(Thirteenth|13th)\s+New\s+York.{0,300}(reserve|Cemetery\s+Hill)", read=None)
    s_c = r.look("the Union gun counts of 120 deployed, 106 on the ridge, 85 engaged and 136 in reserve", r"(106|136)\s+guns|(120)\s+guns.{0,100}(deployed|position)", read=None)
    r.el('time', 'Jul 3 ~13:00-13:15', "Hunt: the Union batteries held their fire until the first burst was over; McGilvery: not to return the fire until ordered; the fire came near 1 p. m. (rows T3-075)", DOC, PART, ['hu_burst'], note="the quarter hour is not in the passage")
    r.el('place', 'Cemetery Ridge', "Hunt: the batteries along the Union line", DOC, PART, ['hu_80'], note='the ridge is not named in the passage')
    r.el('unit', 'Union batteries under Hunt;', "Hunt: the batteries of the line, of which more than eighty were to reply", DOC, SUP, ['hu_80'])
    r.gap('unit', 'Wheeler’s 13th NY in reserve behind Cemetery Hill 13:00-15:00', "Wheeler's 13th New York Battery in reserve behind Cemetery Hill from 13:00 to 15:00", search=[s_w], tier=INF)
    r.el('action', 'Hold fire about 15 minutes until the Confederate batteries are located, then about 80 guns respond.', "Hunt: the batteries to bring more than eighty to reply effectively, after the first burst was over; the fifteen minutes is the row's; McGilvery has about thirty", DOC, CONF, ['hu_80', 'hu_burst'], scenario=['A', 'B'], note="15 minutes (the row) against about 30 minutes (McGilvery); carried, none chosen")
    r.el('action', 'Hazard’s II Corps batteries hold fire until the pressure is too severe, then fire everything except canister.', "Hazard's brigade batteries; the hold-fire order is in Hazard's report (row T3-052)", DOC, PART, ['hu_burst'], note="not quoted from Hazard here")
    r.gap('plan note', 'Union gun counts: about 80 answering (W-PC, NPS- H3, History Is Now); up to 120 deployed (ABT-ART); about 106 on the ridge, ~85 engaged briefly, ~136 held in reserve (STRATEGY-GUNS).', 'The counts of Union guns: about 80 answering; up to 120 deployed; about 106 on the ridge, about 85 engaged briefly, about 136 held in reserve', search=[s_c], tier=INF, note="Hunt has more than eighty in reply; the other counts are secondary")
    return r


def T3_091():
    r = R('T3-091', tags='ABT-ART; W-PC; ECW-HUNT')
    r.cite_re('hu_230', 1, r"About 2\. ?30 p\. m\. ?, finding our ammunition running low and that it was very unsafe to bring up loads of it, a number of caissons and limbers having been exploded, I direc.{1,3}ed that the fire should be gradually stopped", expect='R028')
    r.cite_re('ha_145', 1, r"After an hour and forty-five minutes, the fire of the enemy became less furious", expect='R076')
    s_q = r.look("the exchange of Hunt, Osborn and Hancock over resuming fire to lift the infantry's morale", r"Hancock.{0,300}(Hunt).{0,300}(fire).{0,200}(resume|renew|continue|morale)|Osborn.{0,200}Hunt", read="1 hit, read: Major Osborn's report of the Eleventh Corps artillery, with a table of losses, addressed to General Hunt; not an exchange among Osborn, Hunt and Hancock about resuming fire")
    r.el('time', 'Jul 3 ~14:00-15:00 (~‘two hours in’)', "Hunt: about 2.30 p. m. I directed that the fire should be gradually stopped; Hancock: after an hour and forty-five minutes the fire of the enemy became less furious", DOC, CONF, ['hu_230', 'ha_145'], scenario=['A', 'B'], note="about 14:30 (Hunt) and about 14:45 after the start (Hancock) against the row's about 14:00; carried, none chosen")
    r.el('place', 'Cemetery Ridge', "Hunt: the batteries of the Union line", DOC, PART, ['hu_230'], note='the ridge is not named in the passage')
    r.el('unit', 'Hunt vs Hancock', "Hunt directed the fire stopped; Hancock reports the enemy's fire; their quarrel is not in these reports", DOC, PART, ['hu_230', 'ha_145'], search=[s_q])
    r.el('action', 'Hunt orders fire slowed to conserve ammunition and cool guns;', "Hunt: finding our ammunition running low and a number of caissons and limbers having been exploded, I directed that the fire should be gradually stopped", DOC, SUP, ['hu_230'], note="cooling the guns is not in the passage")
    r.gap('action', 'Hancock demands it resume to lift infantry morale; Hunt’s officers say they will obey their chief;', "Hancock demands that the fire resume to lift the infantry's morale; Hunt's officers say they will obey their chief", search=[s_q], tier=INF, note="post-war accounts; not in these reports")
    r.el('action', 'Hunt withdraws damaged and low-ammunition batteries and prepares canister.', "Hunt: the batteries were replaced or withdrawn as ammunition ran low; the preparation of canister is in other passages", DOC, PART, ['hu_230'])
    r.gap('plan note', 'Timing conflict: ‘about 2 hours in’ (ABT-ART) vs inferred slowdown ~13:30- 14:00 (artillery note). The Osborn-Hunt-Hancock exchange is not detailed (gap).', "The timing of the slowdown and the exchange between Osborn, Hunt and Hancock", search=[s_q], tier=INF, note="the plan's own gap statement")
    return r


def T3_093():
    r = R('T3-093', tags='ESH')
    r.cite_re('es_30', 2, r"thirty minutes after the signal guns had been fired, our in.{0,4}fantry moved forward over the plateau in our front", expect='R466')
    r.cite_re('es_adv', 2, r"took position 400 or 500 yards to the front, and opened with deadly effect", expect='R466')
    r.cite_re('es_run', 2, r"Captain Taylor, on my right, and Major Dearing, on my left, at this juncture ran out of ammunition and withdrew", expect='R466')
    r.cite_re('es_conc', 2, r"The advanced position of Captain Miller and Lieutenant Battles made them, as soon as the batteries on their flanks had ceased firing, the center of a concentrated fire from several of the enemy.s bat.{0,4}teries", expect='R466')
    r.cite_re('es_cas', 2, r"My cas.{1,10}ties were : Wounded, 3 officers\. Killed, 3; wounded, 23, and missing, 16", expect='R466')
    r.el('time', 'Jul 3 ~14:00 (during)', "Eshleman: about thirty minutes after the signal guns had been fired our infantry moved forward; Taylor and Dearing then ran out of ammunition", DOC, CONF, ['es_30', 'es_run'], scenario=['A', 'B'], note="Eshleman places the running out of ammunition after the infantry advanced, not during the cannonade at about 14:00; carried")
    r.el('place', 'Peach Orchard', "Eshleman: Miller took position 400 or 500 yards to the front", DOC, PART, ['es_adv'], note='the Peach Orchard is not in the passage')
    r.el('unit', 'Eshleman’s Miller (advanced guns 400-500 yd forward); Taylor; Dearing', "Eshleman: Captain Miller's three pieces and one of Battles' section with one piece of Major Henry's battalion took position 400 or 500 yards to the front; Captain Taylor and Major Dearing", DOC, SUP, ['es_adv', 'es_run'])
    r.el('action', 'After neighbouring batteries stop, concentrated Union fire hits Miller;', 'Eshleman: the advanced position of Captain Miller and Lieutenant Battles made them, as soon as the batteries on their flanks had ceased firing, the center of a concentrated fire from several of the enemy\'s batteries', DOC, SUP, ['es_conc'])
    r.el('action', 'Taylor and Dearing run out of ammunition and withdraw.', 'Eshleman: Captain Taylor, on my right, and Major Dearing, on my left, at this juncture ran out of ammunition and withdrew', DOC, SUP, ['es_run'])
    r.el('count', 'Washington Artillery losses: 3 officers wounded, 3 enlisted killed, 23 wounded, 16 missing, 37 horses, 3 guns disabled, 1 limber exploded.', 'Eshleman: wounded, 3 officers; killed 3, wounded 23 and missing 16 (non-commissioned officers and privates); 37 horses killed and disabled; 3 guns disabled; 1 limber blown up', DOC, SUP, ['es_cas'])
    return r


def T3_096():
    r = R('T3-096', tags='HUNT')
    r.el('time', 'Jul 3 ~14:30', 'Hunt: about 2.30 p. m.', base=1)
    r.el('place', 'Union line', "Hunt: the batteries of the Union line", base=1)
    r.el('unit', 'Hunt', 'Hunt', base=1)
    r.el('action', 'Ammunition low and caissons exploding, so fire is gradually stopped;', 'Hunt: finding our ammunition running low and a number of caissons and limbers having been exploded, I directed that the fire should be gradually stopped', base=1)
    r.el('action', 'Confederate fire slackens too.', "Hunt: the enemy soon slackened his fire also", base=1)
    return r


def T3_097():
    r = R('T3-097', tags='ESH')
    r.cite_re('es_fall', 2, r"Our artillery fire seemed to have slackened upon the whole line, and our infantry, unable to hold the works they had so gallantly taken, were falling back", expect='R466')
    r.cite_re('es_long', 2, r"At this juncture, General Longstreet ordered that all the artillery that could be spared from the right should be sent t.{1,3} the position just evacuated by Major Dearing", expect='R466')
    r.cite_re('es_pull', 2, r"Finding my advanced guns were .{1,10} severely, I determined to change their position to that in.{0,4}dicated by General Longstreet", expect='R466')
    r.el('time', 'Jul 3 after the Union fire stops', "Eshleman: our artillery fire seemed to have slackened upon the whole line, and our infantry were falling back; at this juncture General Longstreet ordered the artillery sent to the position just evacuated by Major Dearing", DOC, CONF, ['es_fall', 'es_long'], scenario=['A', 'B'], note="the order follows the repulse of the infantry (Eshleman), not the stopping of the Union fire; carried")
    r.el('place', 'Peach Orchard', "Eshleman: the position just evacuated by Major Dearing", DOC, PART, ['es_long'], note='the Peach Orchard is not named in the passage')
    r.el('unit', 'Eshleman; Longstreet', 'Eshleman and General Longstreet', DOC, SUP, ['es_long'])
    r.el('action', 'Longstreet orders artillery from the right to replace Dearing;', "Eshleman: General Longstreet ordered that all the artillery that could be spared from the right should be sent to the position just evacuated by Major Dearing", DOC, SUP, ['es_long'])
    r.el('action', 'Miller’s guns are pulled back.', "Eshleman: finding my advanced guns were suffering severely, I determined to change their position to that indicated by General Longstreet", DOC, SUP, ['es_pull'])
    return r


ROWS = [T3_079, T3_080, T3_081, T3_082, T3_083, T3_084, T3_091, T3_093, T3_096, T3_097]

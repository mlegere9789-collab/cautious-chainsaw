"""T2 series, batch 7 part a (T2-211 to T2-219)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T2_211():
    r = R('T2-211', tags='W-D2; SS2; PHIF')
    r.cite_re('it_6c', 1, r"July 2\.. The Second, Fifth, and Sixth Corps.{0,200}reached the field of Gettysburg", expect='R007')
    r.el('time', 'Jul 2 night [NIGHT]', "Stuart: my advance reached Gettysburg July 2; Itinerary: the Second, Fifth and Sixth Corps reached the field on Jul 2; Lee: Pickett's division joined Longstreet the following morning (Jul 3)", DOC, CONF, ['s_jul2', 'it_6c'], scenario=['A', 'B', 'C'], note="all three present by night (Wikipedia, W-D2) against Pickett not until Jul 3 (Lee, Stone Sentinels); the viewer must not show Pickett before the earliest selectable arrival")
    r.el('place', 'Cemetery Hill / Culp’s Hill', "Stuart's advance reached Gettysburg; the Sixth Corps reached the field (the hills are not named in the passages)", DOC, PART, ['s_jul2', 'it_6c'])
    r.el('unit', 'Pickett, Stuart, VI Corps', "Stuart's advance; the Sixth Corps (Itinerary); Pickett's division (Lee: joined Longstreet the following morning)", DOC, SUP, ['s_jul2', 'it_6c'])
    r.el('action', 'Presence on the field by night: Wikipedia second day says all three were on the field by night; Stone Sentinels says Pickett not until July 3.', "Itinerary: the Sixth Corps reached the field Jul 2; Stuart: Jul 2; Pickett: Lee's two reports disagree (the night of Jul 2 or the morning of Jul 3)", DOC, CONF, ['s_jul2', 'it_6c'], scenario=['A', 'B', 'C'], note="Lee's two reports disagree about Pickett; no default")
    r.el('plan note', 'Carried as a conflict in B.2.5 and the B.2.4 ledger; the viewer must not show Pickett before the earliest selectable arrival.', "The arrival values of Pickett's division are carried as scenarios A, B and C; no default is adopted", DOC, CONF, ['s_jul2'], scenario=['A', 'B', 'C'])
    return r


def T2_212():
    r = R('T2-212', tags='ASTRO; STRAT; TEACH; ENV-NIGHT')
    r.notclaimed('Viewer uses a lifted exposure.', 'a rendering instruction of the plan, not a historical claim')
    r.el('time', 'Jul 2 20:38 [NIGHT]', 'Moonrise 20:38 local mean time on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Moon (95% lit)', 'The moon is 95 percent lit', PROC, 'computed', (), note=EPH)
    r.el('action', 'Moonrise (LMT).', 'Moonrise at 20:38 local mean time (upper limb with refraction)', PROC, 'computed', (), note=EPH)
    r.gap('action', 'Cirrus at 21:00 (Jacobs); Nofi: the moon was fairly bright this night.', 'Cirrus at 21:00 (Jacobs); the moon was fairly bright this night (Nofi)', tier=INF, note='secondary readings; no held primary text')
    r.el('action', 'Moon altitude 3 deg at 21:00, 13 at 22:00, 29 at 24:00, 36 at 02:00, 30 at 04:00.', 'The moon altitude is 3 degrees at 21:00, 13 at 22:00, 29 at 24:00, 36 at 02:00 and 30 at 04:00', PROC, 'computed', (), note=EPH)
    r.el('plan note', 'Computed times;', 'The times are computed', PROC, 'computed', (), note=EPH)
    r.gap('plan note', 'moonlight 0.1-0.2 lux estimated (inferred); silhouettes visible to 100-200 m, color not.', 'Moonlight of 0.1 to 0.2 lux (estimated); silhouettes visible to 100 to 200 m, colour not', tier=INF, note="the plan's own estimate; no held measurement")
    return r


def T2_213():
    r = R('T2-213', tags='NPS8; ASTRO')
    s_h = r.look('a Confederate picket singing hymns after the moon rose', r"hymn|singing|sang ", read=None)
    r.el('time', 'Jul 2 after moonrise [NIGHT]', 'After the moon rises: moonrise about 20:38 local mean time (computed)', PROC, 'computed', (), note=EPH + '; the account itself says only after the moon rises')
    r.gap('place', 'West of the Wheatfield', 'The picket is west of the Wheatfield', search=[s_h], tier=INF)
    r.gap('unit', 'A Confederate picket; nearby Union soldiers', 'A Confederate picket and nearby Union soldiers', search=[s_h], tier=INF)
    r.gap('action', 'Picket sings hymns after the moon rises; nearby Union soldiers applaud.', 'A Confederate picket sings hymns after the moon rises; nearby Union soldiers applaud', search=[s_h], tier=INF, note='an NPS account not held as text')
    r.gap('plan note', 'Time consistent with computed moonrise 20:38; the account states ‘after the moon rises’ only.', "The time is consistent with the computed moonrise; the account states 'after the moon rises' only", tier=INF, note="the plan's own statement")
    return r


def T2_215():
    r = R('T2-215', tags='CHAM')
    r.cite_re('c_rice', 1, r"Colonel Rice then directed me to make the movement to seize that crest", expect='R196')
    r.cite_re('c_noamm', 1, r"Without waiting to get ammunition, but trusting in part to the very circumstance of not exposing our movement or our small front by firing, and with bayonets fixed, the little hand.{0,6}ful of 200 men pressed up the mountain side", expect='R196')
    r.el('time', 'Jul 2 ~21:00 [NIGHT]', 'Chamberlain: it was now 9 p. m.; Fisher: at 10 p. m. ascended the hill with the Fifth and Twelfth Reserves and the 20th Maine', DOC, CONF, ['c_9pm', 'f_10'], scenario=['A', 'B'], note='about 21:00 (Chamberlain) or about 22:00 (Fisher): two scenarios')
    r.el('place', 'Round Top crest', 'Chamberlain: the little handful of 200 men pressed up the mountain side (Great Round Top); the crest is not named in the quoted words', DOC, PART, ['c_noamm'])
    r.el('unit', '20th Maine (Rice’s order)', 'Colonel Rice then directed me to make the movement to seize that crest', DOC, SUP, ['c_rice'])
    r.el('action', 'Seizes the crest of Great Round Top with bayonets fixed and no ammunition.', 'Without waiting to get ammunition, and with bayonets fixed, the little handful of 200 men pressed up the mountain side', DOC, SUP, ['c_noamm', 'c_200'])
    r.el('action', 'Night advance takes 25 prisoners (Chamberlain).', 'In the silent advance in the darkness we laid hold of 25 prisoners', base=3)
    return r


def T2_216():
    r = R('T2-216', tags='SS2; NPS-H1; NPS12; W-D2; SS-LEISTER; W-PC')
    r.cite_re('mn_q', 1, r"Minutes of council, July 2, 1863.{1,6}QUESTIONS ASKED\. 1\. Under existing circumstances, is it advisable for this army to remain in its present position, or to retire to another nearer its base of supplies", expect='R')
    r.cite_re('mn_w', 1, r"Williams : 1\. Stay\. 2\. Wait attack\. 3\. One day\.", expect='R')
    r.cite_re('mn_58', 1, r"Effective strength about 9,000, 13,500, 9,000, 6,000, 8,500, 6,000, 7,000 ; total, 58,000", expect='R')
    r.cite_re('mn_th', 1, r"Minutes of council, held Thursday p\. m\., July 2", expect='R')
    s_g = r.look("Meade telling Gibbon the attack will come on his front; the Leister house damage", r"gibbon.{0,300}(attack|assault).{0,100}(your|his) front|(attack|assault).{0,200}(on|upon) .{0,20}(your|his) front.{0,200}gibbon|leister",
                 read="1 hit, read: a report of Jul 14 to 15 that the corps encamped near Leister's mill on the Conococheague, 1 mile from Williamsport; not the Leister house and no meeting")
    r.el('time', 'Jul 2 ~21:00 [NIGHT]', 'The minutes of the council are headed held Thursday p. m., July 2; the hour is not stated; nearly midnight (NPS Handbook, Gibbon per the working record) was not re-found in a held passage', DOC, CONF, ['mn_th'], scenario=['A', 'B', 'C'], note="about 21:00 (SS2), nearly midnight (NPS Handbook, Gibbon) or late that night (Wikipedia): three scenarios; the minutes say Thursday p. m.")
    r.el('place', 'Leister house (Meade’s headquarters), east room', 'Headquarters Army of the Potomac; the minutes of the council (the house and the room are not named in the minutes)', DOC, PART, ['mn_th'], search=[s_g])
    r.el('unit', 'Corps commanders (Gibbon, A. S. Williams, ... Sykes, Newton, Howard, Hancock, Sedgwick, Slocum)', 'The minutes record the replies of Gibbon, Williams, Birney, Sykes, Newton, Howard, Hancock, Sedgwick and Slocum', DOC, SUP, ['mn_q', 'mn_w'], note='Birney is recorded in the minutes (the plan says others, Birney, are not named)')
    r.el('action', 'Council of war: discuss losses, rations (about one ... day), about 58,000 effectives; advise holding. Meade tells Gibbon the attack will come on his front.', 'The minutes: the questions asked (remain or retire; attack or wait; how long); Williams: stay, wait attack, one day; Sedgwick: effective strength total 58,000; most commanders answer to stay or remain (Birney, in the memorandum, does not know; Sedgwick doubtful); Meade telling Gibbon the attack will come on his front is in no held text', DOC, PART, ['mn_q', 'mn_w', 'mn_58'], search=[s_g], note="'one day' is the answer to how long to wait for the attack, not rations; losses and rations are not in the minutes")
    r.el('plan note', 'Time uncertain: about 21:00 (SS2) vs about ... midnight (NPS Handbook 9) vs ‘late that night’ (Wikipedia, which adds that Meade probably had already decided). Safe animation window 21:00-24:00. Attendee list from the NPS handbook text; others (Birney) not named.', 'The minutes are headed Thursday p. m., July 2; the three hours are carried as scenarios; Birney is named in the minutes', DOC, CONF, ['mn_th', 'mn_w'], scenario=['A', 'B', 'C'])
    r.gap('plan note', 'The small two-room Leister house is still intact at this hour; shot damage and fence loss happen on July 3.', 'The small two-room Leister house is still intact at this hour; shot damage and fence loss happen on Jul 3', search=[s_g], tier=INF, note='modern sources; no held text')
    return r


def T2_217():
    r = R('T2-217', tags='STRAT; TEACH; ENV-WX')
    s_t = r.look("a thermometer reading of 76 F at Gettysburg", r"thermometer|degrees (fahrenheit|above)|76 degrees|76 f", read="4 hits, all read: index lines of pages (names and page numbers); none is a thermometer reading")
    r.el('time', 'Jul 2 21:00 [NIGHT]', 'The reading is at 21:00 on Jul 2', INF, X, (), search=[s_t], note='from a secondary account of the Jacobs sheets; no held text')
    r.gap('place', 'Gettysburg thermometer (Jacobs)', "The thermometer of Jacobs at Gettysburg", search=[s_t], tier=INF)
    r.gap('unit', '(environment)', 'The weather (environment)', tier=INF, note="the plan's category label")
    r.gap('action', '76 F; cirrus sky.', '76 degrees Fahrenheit; cirrus sky', search=[s_t], tier=INF, note='the original sheets were not found (a failed lookup recorded 2026-11-04)')
    r.gap('plan note', 'Humidity never measured at Gettysburg; estimated 75-90% at dawn, 55-70% in the afternoon, very humid at night (inferred).', 'Humidity was never measured at Gettysburg; estimated 75 to 90 percent at dawn, 55 to 70 percent in the afternoon, very humid at night', tier=INF, note="the plan's own estimate")
    return r


def T2_218():
    r = R('T2-218', tags='HMDB17931')
    s_h = r.look('III Corps hospitals on the Taneytown Road moving to White Run', r"white run|hospital.{0,200}(third corps).{0,200}(taneytown|rock creek|white run)", read=None)
    r.gap('time', 'Jul 2 night [NIGHT]', 'The hospitals move that night', search=[s_h], tier=INF)
    r.gap('place', 'Hospitals: III Corps (Taneytown Road)', 'The III Corps hospitals on the Taneytown Road', search=[s_h], tier=INF)
    r.gap('unit', 'III Corps medical staff', 'The III Corps medical staff', search=[s_h], tier=INF)
    r.gap('action', 'Division hospitals in buildings on the Taneytown Road (Schoolhouse Road to Mill Road) move that night to the south side of White Run, about 300 yards from Rock Creek; over 2,500 wounded; closed about Aug 6.', 'The division hospitals in buildings on the Taneytown Road (Schoolhouse Road to Mill Road) move that night to the south side of White Run, about 300 yards from Rock Creek; over 2,500 wounded; closed about Aug 6', search=[s_h], tier=INF, note='a historical marker (not held); Letterman is general only')
    return r


def T2_219():
    r = R('T2-219', tags='HMDB17934; HN-WEI')
    s_w = r.look('the V Corps hospitals at the Weikert house and across Rock Creek', r"white run|weikert|fiscel|fiscell|clapsaddle", read=None)
    r.gap('time', 'Jul 2 night [NIGHT]', 'The hospitals move overnight', search=[s_w], tier=INF)
    r.gap('place', 'Hospitals: V Corps', 'The V Corps hospitals', search=[s_w], tier=INF)
    r.gap('unit', 'V Corps medical staff', 'The V Corps medical staff', search=[s_w], tier=INF)
    r.gap('action', 'Weikert and nearby houses; overnight the hospitals move across Rock Creek (1st Div on the Fiscel farm south of White Run, 2nd Div near the Clapsaddle house, 3rd Div west of Two Taverns); about 1,400 wounded.', 'The V Corps hospitals at the Weikert and nearby houses move overnight across Rock Creek (1st Div on the Fiscel farm south of White Run, 2nd Div near the Clapsaddle house, 3rd Div west of Two Taverns); about 1,400 wounded', search=[s_w], tier=INF)
    r.gap('action', 'Weed dies in the Weikert basement before dawn;', 'Weed dies in the Weikert basement before dawn', search=[s_w], tier=INF, note='Garrard reports Weed mortally wounded on the ridge (row T2-195); the place and hour of death are in no held text')
    r.gap('action', 'the hospital moves east toward the Baltimore Pike early July 3.', 'The hospital moves east toward the Baltimore Pike early Jul 3', search=[s_w], tier=INF, note='overnight (HMDB) or early Jul 3 (HN-WEI): two secondary readings; no scenario ids in the record')
    r.gap('plan note', 'Weikert hospital move: early July 3 (HN-WEI) vs overnight (HMDB17934). Show lanterns.', 'The Weikert hospital move: early Jul 3 or overnight; lanterns shown', tier=INF, note="a rendering instruction and a conflict of two secondary pages")
    return r


ROWS = [T2_211, T2_212, T2_213, T2_215, T2_216, T2_217, T2_218, T2_219]

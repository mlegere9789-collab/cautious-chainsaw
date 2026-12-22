"""T3 series, batch 4 part c (T3-102, 106, 107, 108, 111): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T3_102():
    r = R('T3-102', tags='ENV-ASTRO; HN-HEAT; TF-WX; COASTAL')
    r.cite_file('jac3', SL, ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('jac3c', SL, ['at 2:00 p.m., only 4/ 10 of heavens are covered'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    s_w = r.look_lib("calm, muggy air and smoke lingering over both ridges at 15:00", r"(muggy|sultry|calm).{0,200}(July\s+3|cannonade|third\s+day)|smoke.{0,200}(hung|lingered|pall).{0,200}(ridge|field)", roots=('tmp/library/ws9', 'tmp/library/town', 'tmp/library/web/nps'), read="1 hit in two copies of one file, read: a National Park Service history (Common Pride) with the words 'the density of the smoke which hung over the battlefield like...' (a modern account); not a report of calm, muggy air at 15:00")
    r.el('time', 'Jul 3 ~15:00 (87 F at 14:00)', 'The guide quoting Jacobs: the thermometer at 2:00 p. m. read 87; 15:00 is the plan\'s hour for the sun values', INF, PART, ['d_jac3'], note='a modern guide quoting a record not held')
    r.el('place', 'Whole field', 'The whole field', PROC, 'computed', (), note='a geometric value')
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Temperature 87 F in shade (Jacobs, 14:00;', "The guide quoting Jacobs: 87 at 2:00 p. m.", INF, SUP, ['d_jac3'], note='a modern guide quoting a record not held')
    r.el('action', 'about 89 F by 15:00-16:00 estimated);', 'About 89 F by 15:00 to 16:00, estimated', PROC, 'procedural', (), note="the plan's own estimate")
    r.el('action', 'sun az 259 alt 49 deg at 15:00, shining into Union faces; vertical shadows 0.86 x height pointing ENE;', 'At 15:00 the sun azimuth is 259 degrees and the altitude 49 degrees; vertical shadows 0.86 times the height, pointing east-northeast', PROC, 'computed', (), note=EPH)
    r.el('action', 'calm, muggy, mostly sunny with 4/10 cloud at 14:00.', "The guide quoting Jacobs: at 2:00 p. m. only 4/10 of the heavens are covered; calm and muggy are not in the extract", INF, PART, ['d_jac3c'], search=[s_w])
    r.el('plan note', '15:00 sun position computed. Smoke from the cannonade lingers over both ridges (inferred).', 'The sun position at 15:00 is computed; smoke from the cannonade lingers over both ridges', PROC, 'computed', (), search=[s_w], note=EPH + "; the smoke is the plan's inference")
    return r


def T3_106():
    r = R('T3-106', tags='W-PC; NPS-ANGLE; GD-WALL')
    r.cite_re('hy_4', 1, r"Four lines rose from behind our stone wall, and before the smoke of our first volley had cleared away, the enemy, in dismay and consternation, were seeking safety in f.{1,4}ht", expect='R115')
    r.cite_re('hy_hor', 1, r"Captain Corts lost 3 horses, killed, and Lieutenant Shields 1", expect='R115')
    s_w = r.look_lib("the wall 260 yards long, 2 to 3 feet or about 24 inches high, shin high, and Hays with two horses shot", r"(260\s+yards)|(wall).{0,100}(shin\s+high|two\s+(to|or)\s+three\s+feet)|Hays.{0,100}(two|2)\s+horses", roots=('tmp/library/ws9', 'tmp/library/web/nps', 'tmp/library/conflicts', 'tmp/library/town'), read=None)
    r.el('time', 'Jul 3 mid-advance', "Hays: when the enemy was within 100 yards of our line of infantry, four lines rose from behind our stone wall", DOC, PART, ['hy_4'], note='no hour')
    r.el('place', 'North of the copse', "Hays's line of infantry behind a stone wall", DOC, PART, ['hy_4'], note="'north of the copse' is not in the passage")
    r.el('unit', 'Hays’s division, stone wall 260 yd long', "Hays's division behind our stone wall; the length of 260 yards is in no report read", DOC, PART, ['hy_4'], search=[s_w])
    r.el('action', 'Musketry from riflemen up to four deep;', 'Hays: four lines rose from behind our stone wall', DOC, SUP, ['hy_4'])
    r.el('action', 'Hays has two horses shot.', "Hays: Captain Corts lost 3 horses, killed, and Lieutenant Shields 1 (his staff); no horse of Hays himself is named", DOC, CONF, ['hy_hor'], scenario=['row', 'OR'], search=[s_w], note="the report names his staff's horses, not two of Hays's own")
    r.el('action', 'Wall was a pre-existing farm wall (Angle wall 2-3 ft high originally; ‘shin high’).', "Hays: our stone wall; that it was a pre-existing farm wall of 2 to 3 feet is in no report read", DOC, PART, ['hy_4'], search=[s_w], note="the rule against building animation on pre-existing features stays")
    r.gap('plan note', 'Wall height: 2-3 ft (NPS- ANGLE) to about 24 in (GD-WALL, a critic’s opinion); modern NPS walls are 48-52 in, do not copy.', 'The wall height: 2 to 3 ft against about 24 in; the modern walls are 48 to 52 in, not to be copied', search=[s_w], tier=INF, note="a caution of the plan; no 1863 height is in a held report")
    return r


def T3_107():
    r = R('T3-107', tags='W-PC')
    s_e = r.look("the 8th Ohio (160 men under Lieutenant-Colonel Sawyer) surprising Brockenbrough's brigade and striking Davis's brigade on Jul 3, and more than 1,600 rounds", r"(Eighth|8th)\s+Ohio.{0,400}(Brockenbrough|Davis|Pettigrew)|(Brockenbrough).{0,300}(Eighth|8th)\s+Ohio", read="1 hit, read: the order of battle listing the 8th Ohio under Lieutenant-Colonel Franklin Sawyer in Snider's brigade of Hays's division; no passage joins the 8th Ohio with Brockenbrough or Davis")
    r.gap('time', 'Jul 3 mid-advance (hour not given)', 'In the middle of the advance, hour not given', search=[s_e], tier=INF)
    r.gap('place', 'Pettigrew’s flank', "Pettigrew's flank", search=[s_e], tier=INF)
    r.el('unit', '8th Ohio (160 men, Lt. Col. Sawyer)', "Carroll (Jul 2): I took the Eighth Ohio out and directed Lieutenant-Colonel Sawyer, commanding, to advance two companies deployed as skirmishers", DOC, PART, [], search=[s_e], note="the regiment and its commander are named in Carroll's report of Jul 2; the strength of 160 and the Jul 3 action are not")
    r.gap('action', 'Surprises Brockenbrough, whose men flee into Trimble’s; strikes Davis’s brigade; more than 1,600 rounds fired at Pettigrew’s men.', "The 8th Ohio surprises Brockenbrough, whose men flee into Trimble's; strikes Davis's brigade; more than 1,600 rounds are fired at Pettigrew's men", search=[s_e], tier=INF)
    return r


def T3_108():
    r = R('T3-108', tags='W-PC; NPS-H5')
    r.cite_re('hall_300', 1, r"I caused the Seventh Michigan and Twentieth Massachusetts Volunteers to open fire at about 300 yards", expect='R109')
    r.cite_re('st_flank', 1, r"As soon as the change of the point of attack became evident, I ordered a flank attack upon the enemy.s column", expect='R069')
    r.cite_re('st_wheel', 1, r"the Thirteenth changed front forward on first company; the Sixteenth, after deploying, performed the same, and formed on the left of the Thirteenth, at right angles to the main line of our army, bringing them in line of battle upon the flank of the charging division of the enemy", expect='R069')
    r.el('time', 'Jul 3 mid-advance', "Stannard: at the commencement of the attack; as soon as the change of the point of attack became evident I ordered a flank attack", DOC, PART, ['st_flank'], note='no hour')
    r.el('place', 'Union left-center', "Stannard: the open meadow in front of our lines; Hall: his line on the left of Webb", DOC, PART, ['st_wheel', 'hall_300'])
    r.el('unit', 'Stannard’s Vermont brigade (wheeling right);', "Stannard: the Thirteenth and Sixteenth Vermont changed front forward, at right angles to the main line, upon the flank of the charging division of the enemy", DOC, SUP, ['st_wheel'], note="Stannard names no Confederate brigade; Kemper's flank is an inference from the position")
    r.el('unit', 'Hall’s Michigan regiments', "Hall: the Seventh Michigan and Twentieth Massachusetts", DOC, PART, ['hall_300'], note="the Seventh Michigan is named with the Twentieth Massachusetts; the other Michigan regiment is not")
    r.el('action', 'Fire into Kemper’s flank and rear;', "Stannard: his two regiments brought into line of battle upon the flank of the charging division of the enemy and opened a destructive fire at short range", DOC, PART, ['st_wheel'], note="Kemper is not named by Stannard")
    r.el('action', 'Hall’s regiments volley.', 'Hall: I caused the Seventh Michigan and Twentieth Massachusetts Volunteers to open fire at about 300 yards', DOC, SUP, ['hall_300'])
    return r


def T3_111():
    r = R('T3-111', tags='W-PC')
    r.cite_re('me_117', 1, r"assault, both Major-General Hancock, commanding the left center, and Brigadier-General Gibbon, commanding Second Corps, were severely wounded", expect='R006')
    s_p = r.look("the bullet through the saddle pommel into the inner right thigh and Hancock's refusal of evacuation", r"Hancock.{0,200}(pommel|saddle|thigh)|(pommel).{0,100}(Hancock)", read=None)
    r.el('time', 'Jul 3 during advance', "Meade: during the assault both Major-General Hancock and Brigadier-General Gibbon were severely wounded", DOC, PART, ['me_117'], note='no hour; the exact time is a gap (the plan says so)')
    r.el('place', 'Cemetery Ridge', "Meade: Hancock commanding the left center", DOC, PART, ['me_117'])
    r.el('unit', 'Hancock', 'Meade: Major-General Hancock, commanding the left center', DOC, SUP, ['me_117'])
    r.el('action', 'Wounded (bullet through the saddle pommel into the inner right thigh); refuses evacuation.', "Meade: Hancock was severely wounded during the assault; the pommel, the thigh and the refusal of evacuation are in no passage read", DOC, PART, ['me_117'], search=[s_p])
    r.gap('plan note', 'Exact time and location: gap.', 'The exact time and location of the wound', tier=INF, note="the plan's own statement")
    return r


ROWS = [T3_102, T3_106, T3_107, T3_108, T3_111]

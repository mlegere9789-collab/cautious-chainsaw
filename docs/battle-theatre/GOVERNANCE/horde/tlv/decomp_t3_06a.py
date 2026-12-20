"""T3 series, second lane, batch 6 part a (T3-132 to T3-139): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '133r': "1 hit, read: a number in the National Park Service trails plan (a table row ending 1.39 beside Carman Avenue), unrelated to rain",
    '134s': "2 hits, both read: Meade's report (the single corps of General Sickles withstood Longstreet's onset, the Friday of the third day follows) and Haupt's telegram in part 3 (reports at Westminster represent Longstreet killed and Sickles' leg amputated, a rumour in a railway dispatch); neither gives the date of the transfer of the corps or the hour of the amputation",
    '137a': "2 hits in 2 files, read: a Park Service tour listing (Armistead's brigade at Spangler Wood) and a monuments inventory; neither says he was brought to the Spangler farm or died on Jul 5",
    '138h': "16 hits in 15 files, all read: Sickles wounded near the Trostle house (Battles and Leaders; New York at Gettysburg), a regimental note on Trostle's lane, an Eleventh Corps hospital on Trostle's land (a story page), Park Service lists of monuments near Trostle's, the Weikert farm buildings (a landscape report), a wounded private named Leister of the 31st Georgia and a battery in the Trostle farm yard; none describes a hospital at Weikert, Hummelbaugh, Trostle, Leister or the Seminary on the night of Jul 3",
}
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"
SLB = 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)'
SECG = 'Tier 4 / secondary: later guide quoting a source'
NOPG = 'the printed page was not determined in the held text'


def T3_132():
    r = R('T3-132', tags='GD-SHERFY; CWT-SHERFY; SS-SHERFY; WHB-SHERFY')
    r.cite_file('hin_b', 'tmp/library/conflicts/C-026/campfieldsketche00hinm_djvu.txt', ["Sherfy's barn had taken fire during the cannonade and was burned to the ground", 'he had assisted in the rescue of a number of wounded men, both Union and Confederate, who had crept into it for its doubtful shelter while the battle Avas still on'], 'HINMAN-1892', "W. F. Hinman (compiler), Camp and Field: Sketches of Army Life written by those who followed the flag (Cleveland 1892), a contributor's account of a talk with a Confederate gunner", '(page not determined)', NOPG, evidence_class='Tier 3: account written years later (one witness, carried at inferred)')
    r.cite_file('ti_b', 'tmp/library/web/retry/F-353/gettysburgwhatth1892minn_djvu.txt', ['Sherfy property, near the Peach Orchard, was struck by over 150 mlnie balls', 'The Sherfy barn was burned during the 3d of July'], 'TIPTON-GUIDE', "W. H. Tipton, battlefield photographer, Gettysburg: what they did here (guide pamphlet, as held)", '(page not determined)', NOPG, evidence_class='Tier 4 / secondary: visitors guide')
    s_m = r.look("the Sherfy farm, barn, house or orchard in the Official Records", r"Sherfy", read=RD.get('132m'))
    s_d = r.look_lib("the Sherfy barn as a hospital riddled with shot with a dozen wounded who died, 48 dead horses, the brick house with 7 or more shell hits, and about 20 Zouaves perished (the Compiler of Jul 20)", r"Sherfy.{0,500}(dozen|forty-eight|\b48\b\s+(dead\s+)?horses|Zouaves)|Zouaves.{0,300}(perished|burn|barn).{0,300}Sherfy", read=RD.get('132d'))
    s_s = r.look_lib("the Stone Sentinels reading that the barn stood on the morning of Jul 3, and a blog that Confederates set it alight", r"Sherfy.{0,300}(morning\s+of\s+(the\s+)?(third|3d|July\s+3))|(Confederates|rebels).{0,100}(set|fired).{0,100}Sherfy.{0,40}barn", read=RD.get('132s'))
    r.el('time', 'Jul 3 afternoon-evening (hour not given)', "Hinman (1892): the barn took fire during the cannonade and was burned to the ground; Tipton's pamphlet: the Sherfy barn was burned during the 3d of July; neither gives an hour", INF, PART, ['d_hin_b', 'd_ti_b'], note="two later texts, one witness each; the row's own words: hour not given; no report of 1863 names the farm")
    r.el('place', 'Sherfy farm, Emmitsburg Rd', "Tipton's pamphlet: the Sherfy property near the Peach Orchard; Hinman: the Sherfy house of the line where a Confederate battery engaged; the Official Records never name the farm", INF, PART, ['d_ti_b', 'd_hin_b'], search=[s_m])
    r.el('unit', 'Sherfy barn (original barn, used as hospital, ‘riddled’ with shot); ~a dozen wounded had died', "Hinman: wounded men of both armies had crept into the barn for its shelter while the battle was still on; that it was the original barn, riddled with shot, and that about a dozen wounded had died are in no text read", INF, PART, ['d_hin_b'], search=[s_d])
    r.el('action', 'Barn burns.', "Hinman (1892): Sherfy's barn had taken fire during the cannonade and was burned to the ground; Tipton: the Sherfy barn was burned during the 3d of July", INF, PART, ['d_hin_b', 'd_ti_b'], note="'the cannonade' in Hinman is the one the speaker's battery was in; the day is not stated by him; Tipton gives the 3d")
    r.gap('action', 'Orchard and fences are destroyed; 48 dead horses on the farm;', 'The orchard and the fences are destroyed; 48 dead horses lie on the farm', search=[s_d], tier=INF)
    r.el('action', 'brick house (south and west walls scarred, 7+ shell hits, roof punctured) survives.', "Tipton's pamphlet: the Sherfy property was struck by over 150 minie balls and four shells passed entirely through the building; the scars of the south and west walls, 7 or more shell hits and the punctured roof are not stated", INF, PART, ['d_ti_b'], search=[s_d], note="the building is said to be struck; whether it survives is not stated in the quoted lines")
    r.gap('action', 'The Compiler of Jul 20 reported about 20 Zouaves perished.', 'The Compiler of Jul 20 reported about 20 Zouaves perished', search=[s_d], tier=INF, note="the issue of Jul 20 is not among the held issues of the Compiler")
    r.el('plan note', 'TIMING CONFLICT: Jul 3 during the afternoon artillery, shell-ignited (GD- SHERFY, CWT-SHERFY) vs Jul 2 evening in the farmyard fight; Stone Sentinels has the barn standing the morning of Jul 3; one blog says Confederates set it alight (unreliable).', "The time of the fire: the cannonade of Jul 3 (Hinman, Tipton) against the farmyard fight of Jul 2 evening and a barn standing on the morning of Jul 3 (Stone Sentinels); no held report of 1863 decides", INF, CONF, ['d_hin_b', 'd_ti_b'], scenario=['A', 'B', 'C'], search=[s_s], note="the two held texts give Jul 3; the two other readings are carried from the record; no default")
    r.gap('plan note', 'Model a flagged uncertainty window Jul 2 evening to Jul 3 afternoon; Jul 3 afternoon most plausible (inferred).', 'Model a flagged uncertainty window from Jul 2 evening to Jul 3 afternoon; Jul 3 afternoon most plausible (inferred)', tier=INF, note="a design decision of the plan, carried as inferred; the owner's decision on defaults is pending")
    return r


def T3_133():
    r = R('T3-133', tags='ECW-WX; AMS; STRAT- MET; TF-WX')
    r.reuse('mer_4h')
    r.cite_file('jac_th', SL, ['At 8:00 a.m., sky again completely covered with cumulostratus clouds; at 2:00 p.m., only 4/ 10 of heavens are covered, at 9:00 p.m., 7/10 cumulus. Thunderstorm in the neighborhood of 6:00 p.m. The thunder seemed tame, after the artillery firing of the afternoon'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', SLB, evidence_class=SECG)
    s_r = r.look_lib("rainfall of Jul 3 measured, and the Jul 4 total of 1.39 inches", r"1\.39\s+in|rain(fall)?.{0,100}July\s+(3|4).{0,100}(inch|in\.)", read=RD.get('133r'))
    s_w = r.look_lib("the surface wetness of the ground after the storm of Jul 3", r"(wet|soaked|muddy).{0,100}(ground|field).{0,200}(storm|thunder).{0,100}(July\s+3|third)", read=RD.get('133w'))
    r.el('time', 'Jul 3 ~18:00 (thunderstorm nearby)', "The guide quoting Jacobs: a thunderstorm in the neighborhood of 6:00 p. m.; Merritt: the fight on the left lasted about four hours and was finally brought to a close by a heavy rain", DOC, PART, ['d_jac_th', 'mer_4h'], note="a modern guide quoting a record not held (one witness); Merritt's report gives a heavy rain at the close of his fight without an hour")
    r.el('place', 'Whole field', "The guide quoting Jacobs observes from Gettysburg; the storm is in the neighborhood; the whole field is the plan's extension", INF, PART, ['d_jac_th'])
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'A thunderstorm breaks out late in the day; Jacobs called thunder ‘tame’ after the afternoon artillery.', "The guide quoting Jacobs: thunderstorm in the neighborhood of 6:00 p. m.; the thunder seemed tame, after the artillery firing of the afternoon; Merritt: a heavy rain closed his fight", INF, SUP, ['d_jac_th', 'mer_4h'], note="late in the day is Merritt's heavy rain; both are single witnesses")
    r.el('action', 'Surface wetness ramps from 0 to ~0.3 after the storm (inferred);', "Surface wetness ramps from 0 to about 0.3 after the storm", PROC, 'procedural', (), search=[s_w], note="a design parameter of the plan, carried as inferred")
    r.el('action', '7/10 cumulus at 21:00.', "The guide quoting Jacobs: at 9:00 p. m., 7/10 cumulus", INF, SUP, ['d_jac_th'], note="a modern guide quoting a record not held")
    r.el('plan note', 'Storm ‘nearby about 6 pm’ from Jacobs’ observations (secondary); rainfall on Jul 3 not measured; Jul 4 total 1.39 in.', "The storm nearby about 6 p. m. is from Jacobs through a guide (secondary); the rainfall of Jul 3 was not measured; the Jul 4 total of 1.39 inches is in no held text", INF, PART, ['d_jac_th'], search=[s_r], note="the plan's own statement that the rainfall was not measured")
    return r


def T3_134():
    r = R('T3-134', tags='W-RET')
    r.cite_re('fr_9', 1, r"I joined the Third Corps, and assumed command on July 9", expect='R134')
    s_s = r.look("the transfer of the Third Corps from Sickles to French on Jul 7 and the timeline of Sickles's amputation", r"Sickles.{0,300}(amputat|leg).{0,300}(July\s+(3|4|5|6|7)|Jul\s+(3|4|5|6|7))|(July\s+7).{0,200}(French|Third\s+Corps).{0,200}Sickles", read=RD.get('134s'))
    r.gap('time', 'Jul 3 evening', 'Jul 3 evening', search=[s_s], tier=INF, note="the row is an open gap; the transfer and the amputation fall on later days")
    r.el('place', 'Gettysburg; Union camps', "French: he joined the Third Corps and assumed command on July 9 (near Williamsport); the camps at Gettysburg are not in the passage", DOC, PART, ['fr_9'])
    r.el('unit', 'Sickles (III Corps), French', "French: I joined the Third Corps, and assumed command on July 9", DOC, PART, ['fr_9'], note="Sickles is not named in the passage")
    r.el('action', 'The Jul 7 transfer of III Corps from Sickles to French is documented;', "French: assumed command of the Third Corps on July 9; the row has Jul 7 from a secondary book", DOC, CONF, ['fr_9'], scenario=['A', 'B'], note="the Third Corps was held by Birney in between (the record); carried both, none chosen")
    r.gap('action', 'Sickles’s amputation timeline beyond that: gap.', 'Sickles\'s amputation timeline beyond that is a gap', search=[s_s], tier=INF, note="the plan's own statement of the gap")
    r.notclaimed('Source: Sickles’ medical records, Bigelow, Pfanz.', "the plan's list of where to look; not a claim of this row")
    return r


def T3_135():
    r = R('T3-135', tags='ENV-ASTRO')
    r.el('time', 'Jul 3 19:32 sunset (sun az 296, alt 4.5 at 19:00)', "Sunset at 19:32 on Jul 3 1863; at 19:00 the sun azimuth is 296 degrees and the altitude 4.5 degrees", PROC, 'computed', (), note=EPH)
    r.notclaimed('Whole field', "the plan's place label for a computed sky value")
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Sunset; civil twilight ends 20:04, nautical 20:45, astronomical 21:33.', "Civil twilight ends at 20:04, nautical at 20:45 and astronomical at 21:33", PROC, 'computed', (), note=EPH)
    r.el('action', 'South Mountain raises the apparent sunset ~10-20 min earlier (not modelled).', "South Mountain raises the apparent sunset about 10 to 20 minutes earlier; the plan says it is not modelled", PROC, 'procedural', (), note="the plan's own estimate; no horizon survey is held")
    r.notclaimed('Computed values.', "the plan's own statement of how the values were obtained")
    return r


def T3_136():
    r = R('T3-136', tags='W-BG')
    r.cite_re('jo_10', 2, r"I held my original position until 10 o.clock of the night of the 3d, when, in accordance with orders, I .{1,4}ithdrew to the hill .{1,3}orth and west of Gettysburg", expect='R481')
    s_h = r.look("the hour at which Lee's army pulled back to Seminary Ridge on the evening of Jul 3 ('dusk')", r"(Seminary\s+Ridge).{0,300}(night\s+of\s+the\s+3d|dusk|after\s+dark).{0,200}(withdr|fell\s+back|retir)", read=RD.get('136h'))
    r.el('time', 'Jul 3 evening DUSK', "Johnson (Ewell's corps): I held my original position until 10 o'clock of the night of the 3d, when in accordance with orders I withdrew; no report gives dusk for the pull back to Seminary Ridge", DOC, CONF, ['jo_10'], scenario=['A', 'B'], search=[s_h], note="Ewell's corps at 22:00 and about 24:00 against the row's dusk with no hour; carried, none chosen")
    r.el('place', 'Seminary Ridge', "Johnson: withdrew to the hill north and west of Gettysburg, where we remained until the following day; Seminary Ridge is not named in the passage", DOC, PART, ['jo_10'])
    r.el('unit', 'Lee’s army', "Johnson's division of Ewell's corps", DOC, PART, ['jo_10'], note="a division, not the army")
    r.el('action', 'Pulls back to Seminary Ridge for the night (no hour in sources).', "Johnson: withdrew at 10 o'clock of the night of the 3d to the hill north and west of Gettysburg; the line of Longstreet and Hill had held Seminary Ridge since the afternoon, so the pull back is unit-specific", DOC, PART, ['jo_10'], search=[s_h])
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_137():
    r = R('T3-137', tags='HN-SPANG')
    r.reuse('we_arm')
    r.ussc('sp', ['The Eleventh Corps Hospital occupied the house and farm of Geo. Spangler. The divisions were consolidated under the charge of Dr. Armstrong. It contained 1,900 wounded, of whom 100 were said to be confederates'], 24)
    s_a = r.look_lib("Armistead brought in by ambulance to the Spangler farm at about 8 p. m. on Jul 3, Brinton and Potter, lantern-lit surgery under the forebay, his death in the summer kitchen on Jul 5", r"Armistead.{0,500}(Spangler|summer\s+kitchen|forebay)|(Spangler).{0,500}(Armistead)|(lantern|candle).{0,200}Spangler", read=RD.get('137a'))
    r.el('time', 'Jul 3 ~20:00 NIGHT', "Webb: Armistead was left mortally wounded within my lines; the hour of 20:00 at the Spangler farm is of the plan's hospital timeline and is in no report read", DOC, PART, ['we_arm'], search=[s_a])
    r.el('place', 'Spangler farm (XI Corps hospital)', "The Sanitary Commission report of 1863: the Eleventh Corps Hospital occupied the house and farm of Geo. Spangler, under the charge of Dr. Armstrong; it contained 1,900 wounded, of whom 100 were said to be Confederates", DOC, SUP, ['d_sp'], note="a report of 1863 (not an official report); it places the Eleventh Corps hospital at the farm")
    r.el('unit', 'Wounded Brig. Gen. Lewis Armistead; Brinton, Potter', "Webb: General Armistead was left mortally wounded within my lines; the Sanitary Commission report names Dr. Armstrong at the Spangler hospital; Brinton and Potter are not in these passages", DOC, PART, ['we_arm', 'd_sp'], search=[s_a])
    r.el('action', 'Armistead is brought in by ambulance (he dies in the summer kitchen on Jul 5).', "Armistead is brought in by ambulance and dies in the summer kitchen on Jul 5", DOC, X, (), search=[s_a], note="Webb has him left mortally wounded within the lines; the ambulance, the place and the date are in no held text")
    r.gap('action', 'Lantern-lit surgery continues under the forebay.', 'Lantern-lit surgery continues under the forebay', search=[s_a], tier=INF)
    r.gap('plan note', 'Hour ‘about 8 p.m.’ from the hospital timeline note; HN-SPANG says evening.', "The hour about 8 p. m. from the hospital timeline note; a Historical Marker Database page says evening", search=[s_a], tier=INF, note="both are leads; no held text states the hour")
    return r


def T3_138():
    r = R('T3-138', tags='LETT; NPS-ESSAY; HN- SPANG; ECW-HOSP; HN- WEIKERT')
    r.cite_re('le_amb', 1, r"This corps did not escape unhurt.{1,4} 1 officer and 4 privates were killed and 17 wounded while in the discharge of their duties", expect='R016')
    r.ussc('sp', ['The Eleventh Corps Hospital occupied the house and farm of Geo. Spangler'], 24)
    s_h = r.look_lib("the hospital sites of the night of Jul 3 (Weikert, Hummelbaugh, Trostle, Leister house and barn as an aid station, the Seminary, the town churches)", r"(Weikert|Hummelbaugh|Trostle|Leister).{0,300}(hospital|wounded)|(hospital|wounded).{0,300}(Weikert|Hummelbaugh|Trostle|Leister)", read=RD.get('138h'))
    s_o = r.look_lib("amputated limbs piled outside windows, chloroform and lanterns, wounded fetched after daylight from beyond the pickets under fire", r"(limbs|legs\s+and\s+arms).{0,200}(window|piled)|fetched.{0,100}(pickets).{0,100}(fire)", read=RD.get('138o'))
    r.cite_re('le_six', 1, r"six ambulances and four wagons were ordered to be left from each corps, to convey the wounded from their hospitals to the railroad depot.{1,6} for.{0,3} transportation to the other hospitals\. From the Cavalry Corps but four ambulances were ordered", expect='R016')
    r.reuse('le_tents')
    s_t = r.look("Hooker's June cut leaving only about two wagons per brigade", r"(two|2)\s+wagons\s+(per|to\s+each|for\s+each)\s+brigade|wagons.{0,60}(each|per)\s+brigade.{0,100}(Hooker|reduc)", read=RD.get('138t'))
    r.el('time', 'Jul 3 ~20:00-23:00 NIGHT', "Letterman: the corps worked through the battle and its hospitals were moved to the rear as the enemy's fire drew nearer; no hour of 20:00 to 23:00", DOC, PART, ['le_amb'])
    r.el('place', 'All hospital sites (Rock Creek-White Run complex, Weikert, Hummelbaugh, Spangler, Trostle, Leister house/barn, Seminary, town churches)', "The Sanitary Commission report of 1863: the Eleventh Corps Hospital occupied the house and farm of Geo. Spangler; the other sites of the list are not in the passages read", DOC, PART, ['d_sp'], search=[s_h])
    r.el('unit', 'Union and Confederate surgeons, stretcher- bearers, ambulance drivers (1 officer and 4 privates of the Ambulance Corps killed, 17 wounded in the battle);', "Letterman: this corps did not escape unhurt; 1 officer and 4 privates were killed and 17 wounded while in the discharge of their duties", DOC, SUP, ['le_amb'])
    r.el('unit', 'each corps left 6 ambulances and 4 wagons for the rail depot, Cavalry Corps 4', "Letterman: six ambulances and four wagons were ordered to be left from each corps to convey the wounded from their hospitals to the railroad depot; from the Cavalry Corps but four ambulances were ordered", DOC, SUP, ['le_six'])
    r.gap('action', 'Continuous operating; wounded carried in on stretchers and ambulances; amputated limbs piled outside windows; chloroform, lanterns; the Leister house and barn become an aid station after the firing ceases.', 'Continuous operating; wounded carried in on stretchers and ambulances; amputated limbs piled outside windows; chloroform, lanterns; the Leister house and barn become an aid station after the firing ceases', search=[s_h, s_o], tier=INF, note="not in the Official Records or in the held reports of 1863 read")
    r.gap('action', 'Some wounded were fetched after daylight from beyond the pickets under fire.', 'Some wounded were fetched after daylight from beyond the pickets under fire', search=[s_o], tier=INF)
    r.gap('plan note', 'Surgeons worked ‘day and night’ to Jul 6 (Jul 7 for II Corps). Stretcher-bearer methods, bandsmen, wheelbarrows: gap.', "Surgeons worked day and night to Jul 6 (Jul 7 for the II Corps); stretcher-bearer methods, bandsmen and wheelbarrows are a gap", search=[s_o], tier=INF, note="the plan's own statement of the gap")
    r.el('plan note', 'Hooker’s June cut left only about two wagons per brigade;', "Hooker's June cut left only about two wagons per brigade", DOC, X, (), search=[s_t], note="Letterman speaks of the ambulances moved with the corps; the figure of two wagons per brigade is in no passage read")
    r.el('plan note', 'tents did not arrive until Jul 5.', "Letterman: the tents and other appliances, which are as necessary, were not available until July 5", DOC, SUP, ['le_tents'])
    return r


def T3_139():
    r = R('T3-139', tags='HN-SPANG; REC-ERA; GBX-SPANG; WHB-SPANG')
    r.ussc('sp', ['The Eleventh Corps Hospital occupied the house and farm of Geo. Spangler. The divisions were consolidated under the charge of Dr. Armstrong. It contained 1,900 wounded, of whom 100 were said to be confederates'], 24)
    r.ussc('tab', ['These figures are approximative only, as that was all we sought for at the time'], 24)
    s_d = r.look_lib("about 140 who died at Spangler buried in the orchard by name and unit, and the counts of about 2,000, 1,500, 1,800 and 1,000 at one time (Brinton diary)", r"Spangler.{0,400}(1,500|1,800|2,000|1,000\s+(wounded|men|at\s+one))|(buried|grave).{0,200}Spangler.{0,200}orchard", read=RD.get('139d'))
    r.el('time', 'Jul 3 night NIGHT', "Hospital deaths and graves of the night of Jul 3; no hour", INF, PART, ['d_sp'], note="the Sanitary Commission report counts the wounded at the hospital, not the deaths of a night")
    r.el('place', 'Spangler farm; Granite Schoolhouse sites', "The Sanitary Commission report of 1863: the Eleventh Corps Hospital occupied the house and farm of Geo. Spangler; the Granite Schoolhouse is not in the passage", DOC, PART, ['d_sp'])
    r.el('unit', 'Surgeons', "The Sanitary Commission report: the divisions consolidated under the charge of Dr. Armstrong", DOC, SUP, ['d_sp'])
    r.gap('action', 'Hospital deaths: ~140 died at Spangler, mostly buried in the orchard by name and unit; grave digging in the orchard follows (inferred timing).', 'About 140 died at Spangler, mostly buried in the orchard by name and unit; grave digging in the orchard follows', search=[s_d], tier=INF, note="no held text gives the number of deaths or the burials in the orchard")
    r.el('plan note', 'Spangler counts conflict: ~1,900 (HN-SPANG), ~2,000, ~1,500, ~1,800, 1,000 at one time (Brinton diary).', "The Spangler count: the Sanitary Commission report has 1,900 wounded, of whom 100 were said to be Confederates; the plan's other values are about 2,000, 1,500, 1,800 and 1,000 at one time (Brinton's diary)", DOC, CONF, ['d_sp', 'd_tab'], scenario=['A', 'B', 'C', 'D', 'E'], search=[s_d], note="1,900 is in a report of 1863 (approximative, by its own words); the others are carried from the record; no default")
    return r


ROWS = [T3_132, T3_133, T3_134, T3_135, T3_136, T3_137, T3_138, T3_139]

"""Per-row content of the 26 register entries EG-TL-<row> (see register_timeline_gaps.py). Everything here is stated from the row as the plan prints it, the row-level correction record
(GOVERNANCE/timeline_corrections/tl-*.jsonl, the verdict and `remains_unsupported` of the shard that read the row) and the search of tools/bt/timeline_gap_search.py. Nothing is invented: where a
fact is the shard's, the entry says so; where a hit of the search was read, the reading is in READ (per search id) and the entry says what the passage says and that it does not close the gap."""

DATE = '2026-12-20'
ROW_ORDER = ['T1-018', 'T1-138', 'T1-206', 'T1-207', 'T1-208', 'T2-018', 'T2-022', 'T2-024', 'T2-027', 'T2-031', 'T2-033', 'T2-048', 'T2-053', 'T2-058', 'T2-060', 'T2-064', 'T2-068', 'T2-069', 'T2-072',
             'T2-073', 'T2-113', 'T2-121', 'T2-133', 'T2-148', 'T2-176', 'T2-178']

OQ_SRC = ('No owner decision is needed to keep the gap marked and open. It closes only by a source; free public-domain retrieval is delegated (DEC-DELEG-K: no account, no circumvention). Source to look for: %s.')
OQ_CONF = ('The default view of the competing values is the owner\'s (Law cl. 6): PENDING OWNER, none chosen here (%s). The gap itself closes only by a source; free public-domain retrieval is delegated (DEC-DELEG-K). Source to look for: %s.')
NONE_ROW = ('None applied from this entry: the row is a gap and generates no behaviour of its own (the plan\'s rule for gap rows, and the substitute stated by %s).')

ROWS = {}


def R(row, **kw):
    ROWS[row] = kw


R('T1-018', short='campfires, lights and sentries at Gettysburg on the night of Jun 26',
  rids=['R11', 'R18', 'R05', 'R21'], cat='evidence partly missing',
  gap='Whether and where campfires burned, lights showed in the houses, named picket posts stood and sentries were set over prisoners in and about Gettysburg on the night of 26-27 June (Early\'s troops in the town). The row itself names the borough civilian diaries (Broadhead, Myers, McCreary) as sources still to acquire.',
  why='No text of the library describes the night of 26 June in the town beyond the guards and the quarters. The three diaries the row names are not in the library (Broadhead: Cornell scan HTTP 403, not circumvented, no archive.org copy; Myers, McCreary: no copy). Documented by the row record (verdict partially_supported): guards around the town, about half the brigade quartered in the Court-house and on the pavements, more cavalry and a battery arriving in the evening, pickets near Oxford at midnight (Compiler of 29 Jun p.2; History of Cumberland and Adams Counties 1886 p.153; Daily National Intelligencer 29 Jun). Only the rest is the gap.',
  subst='None from this entry. The substitute for the night scene is stated by EG-0403 (a procedural night scene under the Q10 luminance floor, tier-marked); this entry adds none.',
  recon='The supported part only: guards around the town, the quartering, the pickets near Oxford. Campfires, lights in houses, named picket posts and sentries on prisoners: no reconstruction applied (EG-0403 states how a procedural fire or light would be marked).',
  tier='plausible-procedural', competing='-',
  marking='The part of the row that is not documented (campfires, picket posts by name, lights in houses, sentries on prisoners) is the gap marked open; the supported part is the row\'s documented claim.',
  impact='Night of 26 June at Gettysburg: nothing is evidenced for fires, lights or sentries, so none may be shown as documented; any such detail is plausible-procedural and marked.',
  owner_q=OQ_SRC % 'the Broadhead, Myers and McCreary diaries of the Gettysburg civilians, or another civilian account of 26 June',
  rec='Keep the row open; carry the supported part as documented and the unsupported items as marked gaps. Re-search if a copy of the diaries is found.',
  related=['EG-0403', 'EG-0179'], shows='')

R('T1-138', short='a neighbour of the McMillan farm felling his fences, Jul 1',
  rids=['R11', 'R14'], cat='evidence missing',
  gap='That a neighbour of the McMillan farm felled his own fences for Union troops on the afternoon of 1 July: who, which fences, when. The row\'s only source is a Bliss-farm article of the plan (weak).',
  why='No Official Records report, state volume, newspaper or National Park Service text of the library says it. The National Park Service texts that name McMillan describe the McMillan Woods, Orchard and Farm Lane of the Emmitsburg road ridge and modern fence installations there, not a felling in 1863. The Bliss-farm article cited by the plan is not in the library and its host is not on the reachable list. The hasty rail breastworks of the afternoon are other rows (T1-136, T1-137), thrown up by troops.',
  subst=NONE_ROW % 'EG-0483', recon='Left an open gap; the real fence removals of the afternoon are those of rows T1-136 and T1-137 (EG-0483).',
  tier='plausible-procedural', competing='-',
  marking='The whole claim of the row (the neighbour, the fences, the farm) is the gap marked open; no fence-removal event is driven from the row.',
  impact='No fence of the Emmitsburg road ridge is removed on 1 July because of this row; it adds nothing to the scene.',
  owner_q=OQ_SRC % 'the Bliss-farm article named by the plan, or a regimental history or civilian account of the McMillan farm on 1 July',
  rec='Keep open; do not drive a fence-removal event from the row.', related=['EG-0483', 'EG-0202'], shows='')

R('T1-206', short='wounded Confederates sheltered at the Klingle farm, night of Jul 1',
  rids=['R11'], cat='evidence missing',
  gap='That 14 to 16 Confederate wounded were sheltered at the Klingle (Klingel) farm east of the Emmitsburg road on the night of 1 July, and that the family left on 2 July. The plan\'s source is a secondary website (Stone Sentinels), not held.',
  why='No Official Records report and no book, newspaper or National Park Service text of the library names wounded at the Klingel farm or a departure of the family. The National Park Service texts document the farm only as a place (Daniel Klingel among the major 1863 property owners west of the Emmitsburg road; the Klingel house tablet of 1900). Verdict of the row record: unsupported.',
  subst='None beyond the marked reconstruction stated by EG-0539.', recon='Show the Klingel house and barn as a place; show no wounded scene until a source is found (EG-0539).',
  tier='plausible-procedural', competing='-',
  marking='The wounded and the family\'s departure are the gap marked open; the farm as a place is documented by the National Park Service texts and is not part of the gap.',
  impact='No wounded-men scene at the Klingel farm on the night of 1 July may be shown as documented.',
  owner_q=OQ_SRC % 'Klingel family accounts, Confederate surgeons\' reports, or a civilian account of the farm on 1-2 July',
  rec='Keep open; sister row T2-024 is the same claim.', related=['EG-0539', 'EG-0221', 'EG-TL-T2-024'], shows='')

R('T1-207', short='cavalry camped at the edge of Ogden\'s wheat field (Rose farm), night of Jul 1',
  rids=['R11'], cat='evidence partly missing',
  gap='Which cavalry, if any, camped at the edge of the tenant Ogden\'s wheat field on the Rose farm on the night of 1 July. The row says "Cavalry (unit not named)" and lists it as an open question whose cavalry (Buford\'s brigades withdrew by 2 July).',
  why='No passage of the library names the Rose farm or the wheat field for cavalry on the night of 1 July. Documented by the row record (verdict gap): Buford\'s division bivouacked that night "on the left of our position, with pickets extending almost to Fairfield"; Devin\'s brigade was ordered "to the extreme left, where it bivouacked for the night"; the Reserve Brigade (Merritt) was at Mechanicstown and marched to Emmitsburg on 2 July (Official Records vol. 27 part 1). That is division level, not the Rose farm. The unit, if the camp existed, can only be inferred as part of Buford\'s division.',
  subst='None beyond the marked reconstruction stated by EG-0540.', recon='Show Buford\'s division bivouacked on the left of the position with pickets toward Fairfield (documented at division level); keep the Rose-farm camp out of the product (EG-0540).',
  tier='plausible-procedural', competing='-',
  marking='The Rose-farm camp and its unit are the gap marked open; the left-flank bivouac of Buford\'s division is documented at division level only.',
  impact='No cavalry camp is shown at the Rose farm on the night of 1 July as documented.',
  owner_q=OQ_SRC % 'a regimental history or report naming the Rose farm for Buford\'s division on 1 July (the earlier shard names A Little Piece of Hell, not public domain, and the regimental histories)',
  rec='Keep open; sister row T2-033 is the same claim.', related=['EG-0540', 'EG-0222', 'EG-0240', 'EG-TL-T2-033'], shows='')

R('T1-208', short='a Confederate hospital at the Daniel Lady farm, night of Jul 1',
  rids=['R11'], cat='evidence missing',
  gap='The existence of a Confederate field hospital at the Daniel Lady farm and the date it was established (the row puts it on the night of 1 July and says the date of establishment is not stated).',
  why='No passage of the library names the Daniel Lady farm as a Confederate hospital at any hour. The plan\'s source (a Gettysburg Battlefield Preservation Association page) was not retrievable. The earlier shard found that sources that were read tie the hospital to 2-3 July, not to the night of 1 July.',
  subst='None beyond the marked reconstruction stated by EG-0541.', recon='Show no Lady-farm hospital on the night of 1 July; if drawn later it carries the plausible-procedural marker (EG-0541).',
  tier='plausible-procedural', competing='-',
  marking='The existence and the date of the Lady-farm hospital are the gap marked open.',
  impact='No Confederate hospital at the Lady farm on the night of 1 July may be shown as documented.',
  owner_q=OQ_SRC % 'the Gettysburg Battlefield Preservation Association page named by the plan when reachable, a Confederate surgeon\'s report, or a Lady family account',
  rec='Keep open.', related=['EG-0541', 'EG-0221'], shows='')

R('T2-018', short='when Lee\'s headquarters were established at the Thompson house',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The day and the hour at which Lee\'s headquarters were established at the Thompson house north of the Chambersburg Pike. The row says the date is not stated and gives the evening of 1 July as the usual reading; the one source the earlier shard read that places it in time (an interpretive National Park Service article) says morning.',
  why='The earlier shard found neither the time of day nor the date in a primary passage (no statement of Lee, Long, Venable or Marshall was read; the Official Records of vol. 27 do not name the Thompson house, as the position ledger D records). That shard\'s verdict was gap, a time-of-day conflict (evening against an interpretive NPS article that says morning) with no primary source. This filing\'s search found a contemporary local account (Jacobs, January 1864) that says Wednesday evening: a lead below, not applied.',
  subst='Supported parts carried as documented; the unsupported part carried at its own tier and marked; the conflict is not resolved (EG-0563).', recon='None for the establishment time (no local text supports it); see EG-0563 and EG-0234.',
  tier='plausible-procedural', competing='evening of 1 July (the plan\'s row) against morning (an interpretive National Park Service article); neither is chosen.',
  marking='The establishment date and hour are the gap marked open; the place (the Thompson house as Lee\'s headquarters) is not the gap.',
  impact='Whether Lee\'s headquarters stand at the Thompson house on the evening of 1 July is not evidenced by this row.',
  owner_q=OQ_CONF % ('evening or morning', 'Lee\'s, Long\'s, Venable\'s or Marshall\'s own statement of when the headquarters were set up, or a staff diary; the Jacobs lead of Evidence searched is for the verification lane'),
  rec='Keep open; no default.', related=['EG-0563', 'EG-0234'], shows='')

R('T2-022', short='which buildings served as hospitals in town on the night of Jul 1, with dates and counts',
  rids=['R11', 'R04', 'R05'], cat='evidence partly missing',
  gap='The list of hospital sites in the town and at the Seminary on the evening and night of 1 July (Presbyterian church, Seminary, college, court-house, St. Francis Xavier church), the date the Old Dorm\'s last patient left (16 September 1863 in the plan), the surgeons staying with the wounded, and the amputations at St. Francis Xavier since about noon.',
  why='Official Records reports show the Seminary used as a hospital (McFarland: 173 wounded collected by 6 July; Dance: a battery near the Seminary used as a Yankee hospital); the Presbyterian church, college, court-house and St. Francis Xavier hospitals, the Old Dorm date and the surgeons-stay claim rest on sources the shard did not read (source keys HMDB17939, HMDB17936, ALETEIA, W-SEMRIDGE). A later newspaper record (timeline_corrections/web-newspapers.jsonl) supports in part that the Confederates took over the Pennsylvania College hospital, with a dated press statement for the forenoon or noon of 2 July; it does not say whose wounded were in it.',
  subst='Supported parts carried as documented; every other part carried at its own tier and marked (EG-0567).', recon='None for the site list, dates and counts (EG-0567, EG-0236).',
  tier='plausible-procedural', competing='-',
  marking='The site list, the dates and the counts are the gap marked open; hospital use of the Seminary is the supported part.',
  impact='Which town buildings are hospitals on the night of 1 July is only partly evidenced.',
  owner_q=OQ_SRC % 'the reports of the surgeons of the First Corps and the cavalry left in town, the Pennsylvania College and Seminary histories, or the Gettysburg Compiler lists of hospital sites',
  rec='Keep open; the newspaper record of the college hospital is a partial lead already recorded by the shard, not a closing source.', related=['EG-0567', 'EG-0236'], shows='')

R('T2-024', short='wounded Confederates at the Klingle farm through the night of Jul 1',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The same claim as T1-206: 14 to 16 wounded Confederates sheltered at the Klingle farm through the night and the family leaving on 2 July.',
  why='The plan\'s source is Stone Sentinels only; no non-lead source was retrieved. No passage of the library names wounded or a departure at the Klingel farm (see EG-TL-T1-206).',
  subst='None; supported parts carried as documented, every other part marked (EG-0569).', recon='None (no local text supports any part); see EG-0539 for the place.',
  tier='plausible-procedural', competing='-',
  marking='The wounded and the family\'s departure are the gap marked open.',
  impact='No wounded-men scene at the Klingel farm on the night of 1 July may be shown as documented.',
  owner_q=OQ_SRC % 'Klingel family accounts or a Confederate surgeon\'s report',
  rec='Keep open; resolve together with T1-206.', related=['EG-0569', 'EG-0539', 'EG-TL-T1-206'], shows='')

R('T2-027', short='13th Massachusetts gathering rails and digging a rifle pit, night of Jul 1-2',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='That the 13th Massachusetts (Robinson\'s division, I Corps) gathered rails and dug a rifle pit on Cemetery Ridge south of the Bryan farm on the night of 1-2 July and stayed undisturbed; and, as the row itself notes, whether anything was dug by lantern or moon (cloud hid the moon, Nofi).',
  why='The regiment\'s own report (Batchelder) has it on Cemetery Hill supporting batteries on 2 July; no passage read names rails, a rifle pit or the Bryan farm for the night of 1-2 July. The plan\'s source key is 13MA. Verdict of the row record: unsupported.',
  subst='None; every part marked (EG-0572).', recon='None (no local text supports any part); see EG-0238.',
  tier='plausible-procedural', competing='-',
  marking='The rails, the rifle pit and the Bryan-farm location are the gap marked open.',
  impact='No rifle pit of the 13th Massachusetts may be built on the night of 1-2 July as documented (R14: no earthwork is pre-placed; a work is built on screen in a sourced window only).',
  owner_q=OQ_SRC % 'the 13th Massachusetts regimental history or a member\'s account of the night of 1 July',
  rec='Keep open; do not build the pit from this row.', related=['EG-0572', 'EG-0238'], shows='')

R('T2-031', short='civilians in cellars, house searches and snipers, night of Jul 1 to dawn Jul 2',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='Civilians sheltering in cellars, Confederates controlling the town and searching houses on the night of 1 July, and Confederate snipers occupying buildings from dawn on 2 July. The row itself says night activity of civilians beyond sheltering is not sourced.',
  why='The plan rests on a Gettysburg Daily page, an ABT page and Wikipedia; no civilian diary or account was read directly by the shard (verdict gap).',
  subst='None; every part marked (EG-0576).', recon='None (no local text supports any part); see EG-0236.',
  tier='plausible-procedural', competing='-',
  marking='The cellars, the house searches and the snipers are the gap marked open.',
  impact='No civilian or sniper detail for the night of 1 July may be shown as documented.',
  owner_q=OQ_SRC % 'a civilian diary or account read directly (Tillie Pierce, the Jacobs and Compiler texts held, or other borough accounts)',
  rec='Keep open.', related=['EG-0576', 'EG-0236'], shows='')

R('T2-033', short='a cavalry camp at the edge of the Rose/Ogden wheat field, night of Jul 1',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The same claim as T1-207: a cavalry camp (unit not named) at the edge of the tenant\'s wheat field on the Rose/Ogden land on the night of 1 July; the row says it is not named whether the cavalry was Union or Confederate and that Buford\'s division had left the field.',
  why='The plan\'s source is Stone Sentinels; Buford\'s report puts his division bivouacked on the left of the position and names no wheat field. The unit and the place of the camp are unsupported (verdict unsupported).',
  subst='None; every part marked (EG-0578).', recon='None (no local text supports any part); see EG-0540 and EG-0240.',
  tier='plausible-procedural', competing='-',
  marking='The camp, its unit and its place are the gap marked open.',
  impact='No cavalry camp at the Rose farm wheat field on the night of 1 July may be shown as documented.',
  owner_q=OQ_SRC % 'a regimental history or report naming the camp (the row says the unit is to be treated as open)',
  rec='Keep open; resolve together with T1-207.', related=['EG-0578', 'EG-0240', 'EG-0540', 'EG-TL-T1-207'], shows='')

R('T2-048', short='Longstreet leaves camp and Law\'s brigade starts at 03:00 on Jul 2',
  rids=['R11', 'R04', 'R05'], cat='source conflict',
  gap='The 03:00 departure of Longstreet from camp (Dr. Cullen, via Freeman) and of Law\'s brigade (Battles and Leaders p.319, via Freeman) on 2 July. The row\'s own note records that EPP (a source key of the plan) has Law at New Guilford at 06:00 and starting then, and Law reaching Hood about noon.',
  why='Neither 03:00 is in any Official Records report of the library. Longstreet\'s report (vol. 27 part 2 p.358) has Law\'s brigade ordered forward during the day and joining about noon on the 2d; that part is documented. The earlier shard read Cullen and the Battles and Leaders page only through the secondary Freeman; this filing found both texts in the library (Cullen\'s letter in Annals of the War, Law\'s article in Battles and Leaders vol. 3) and they state the two 03:00 times: leads below, not applied. Flagged weak source in the plan. Verdict of the row record: unsupported (the 03:00 part).',
  subst='Supported parts carried as documented; the 03:00 times marked (EG-0592).', recon='Law\'s brigade joined about noon on 2 July (Longstreet, vol. 27 pt 2 p.358, documented); the 03:00 and 06:00 starts are not reconstructed.',
  tier='plausible-procedural', competing='03:00 start (Freeman, citing Cullen and Battles and Leaders; Law\'s own account and Alexander 1907 say 3 A.M.) against 06:00 (EPP, the row\'s note) for Law; neither is chosen here.',
  marking='The 03:00 departures are the gap marked open; the noon junction of Law\'s brigade is documented.',
  impact='The hour at which Law\'s brigade steps off on 2 July is not evidenced by this row.',
  owner_q=OQ_CONF % ('03:00 or 06:00 for Law\'s start', 'Law\'s own report or letter, Cullen\'s account, the Battles and Leaders page 319 article'),
  rec='Keep open; no default.', related=['EG-0592'], shows='')

R('T2-053', short='foggy dawn, 74 F at 07:00 and overcast at 08:00 on Jul 2 (Jacobs)',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The primary readings behind "foggy dawn, overcast, humid, 74 F at 07:00, gentle south breeze" on 2 July: the original Jacobs thermometer table (07:00 74 F, overcast at 08:00).',
  why='The earlier shard found the readings only through secondary summaries (source keys STRAT, TEACH, ECW-WX) of the Jacobs record; the Jacobs register is held by the National Archives / Smithsonian and was not reached (failed lookup). This filing found a transcription of the Jacobs table in an NPS teaching guide held in the library (a lead below, not applied; the guide is secondary and the source article is not held). One Official Records report documents fog at the Third Corps position on the morning of 2 July (McAllister) with no clock hour, temperature or cloud cover.',
  subst='None; the weather of the product for 2 July follows the environment lane\'s own entries (EG-0597).', recon='None from this row.',
  tier='plausible-procedural', competing='The wind-speed and drizzle conflicts of the weather rows (C-045 and the T2-113 conflict) are carried by the environment lane.',
  marking='The readings are the gap marked open; the fog of the Third Corps position is documented separately.',
  impact='The 07:00 temperature and the morning overcast are not evidenced by a primary source.',
  owner_q=OQ_SRC % 'the original Jacobs meteorological record for July 1863 (held, per the shard, by the National Archives or the Smithsonian), or a printed copy of it',
  rec='Keep open; resolve together with T2-068, T2-073 and T2-113.', related=['EG-0597', 'EG-0257'], shows='')

R('T2-058', short='the hour of the Lee-Longstreet conference on the morning of Jul 2',
  rids=['R11', 'R04', 'R05'], cat='source conflict',
  gap='The hour at which Lee and Longstreet conferred on the morning of 2 July. The sources give: Taylor 08:00; "daylight"; before dawn (Longstreet\'s memoir); Hood "shortly after daybreak"; Fremantle after 05:00; Freeman\'s estimate about 05:15.',
  why='No Official Records statement of the hour is in the library, and none from a local text; the values reach the repository through secondary summaries. The product carries them as the selectable conflict C-006 with no default.',
  subst='Both positions carried as selectable values (C-006); no default chosen (EG-0602, EG-0243).', recon='"By about 05:00 (first light to 05:15): Longstreet with Lee on Seminary Ridge" is the weighted reading of C-006 (tier inferred); it is not chosen as a default.',
  tier='inferred', competing='C-006: Taylor 08:00; daylight; before dawn; Hood shortly after daybreak; Fremantle after 05:00; Freeman about 05:15.',
  marking='The conference hour is the gap marked open; the conflict is selectable in Sources (C-006).',
  impact='Whether Longstreet is with Lee by about 05:00 or about 08:00 on 2 July is a source conflict; the hour is not documented.',
  owner_q=OQ_CONF % ('C-006: the default view among the values', 'Longstreet\'s memoir (Battles and Leaders, held), Taylor\'s Four Years with General Lee, Fremantle, Hood, Freeman'),
  rec='Keep open; the verification lane may read Longstreet in Battles and Leaders (see the lead, if any, in Evidence searched).', related=['EG-0602', 'EG-0243'], shows='')

R('T2-060', short='Capt. Johnston\'s two reports on the Union left, morning of Jul 2',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='Captain Johnston\'s (Lee\'s engineer) reports that one Union regiment and a battery were on the Emmitsburg Road, and a mid-morning report of no large formations on the Union left (inaccurate).',
  why='Neither report is in the Official Records of the library (Pendleton\'s different, contrary observation is). The plan\'s source key is PHIF. Verdict of the row record: unsupported.',
  subst='None; every part marked (EG-0604).', recon='None (no local text supports any part); see EG-0244.',
  tier='plausible-procedural', competing='-',
  marking='Johnston\'s two reports are the gap marked open.',
  impact='What Lee\'s scouts reported at what hour on 2 July is not evidenced by this row.',
  owner_q=OQ_SRC % 'Johnston\'s own report or a staff account (Long, Venable, Marshall) of the reconnaissance',
  rec='Keep open.', related=['EG-0604', 'EG-0244'], shows='')

R('T2-064', short='the hour Hood\'s division arrives behind Seminary Ridge, Jul 2',
  rids=['R11', 'R04', 'R05'], cat='source conflict',
  gap='The hour at which Hood\'s division arrived behind Seminary Ridge on 2 July (the row: about 06:30; Freeman computes the head about 05:30 and the whole division 07:00-07:30).',
  why='No Official Records passage of the library gives the arrival at 05:30-07:30. Longstreet (vol. 27 part 2 p.358) has Hood within nearly the same distance, about 4 miles of the town, about 12 o\'clock at night, which is documented; the morning hours are Freeman\'s computation (secondary; flagged weak source in the plan).',
  subst='Values carried as the selectable conflict C-005; no default chosen (EG-0608, EG-0256).', recon='"About 05:00 (sunrise to 05:30): Hood and the head of his division on the ridge; the tail could be up by 07:30" is the weighted reading of C-005 (tier inferred); it is not chosen as a default.',
  tier='inferred', competing='C-005: the head about 05:30 and the whole division 07:00-07:30 (Freeman); about 06:30 (the plan\'s row); "shortly after daybreak" (Hood\'s own letter); between 6 and 8 A.M. (Alexander 1907); "at sunrise" (Longstreet 1896).',
  marking='The arrival hour is the gap marked open; the midnight position (about 4 miles out) is documented; the conflict is selectable in Sources (C-005).',
  impact='When Hood\'s division stands behind Seminary Ridge on the morning of 2 July is a computed range, not a documented hour.',
  owner_q=OQ_CONF % ('C-005', 'Hood\'s own report, a brigade report of Hood\'s division (Law, Robertson, Anderson, Benning); the witness values are in the lead of Evidence searched'),
  rec='Keep open.', related=['EG-0608', 'EG-0256'], shows='')

R('T2-068', short='07:00 on Jul 2: 74 F, overcast, wind S/SSW, and the wind speed',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The original Jacobs reading at 07:00 on 2 July (74 F, overcast, wind S/SSW light) and the wind speed (12 mph in Emerging Civil War against about 2 mph in TeachersFirst; the product renders 2 to 6 mph). The "dust from columns on roads dry after 28-30 June" remark of the row is an inference.',
  why='The earlier shard found the reading only through secondary summaries and typed transcriptions; the Official Records carry no instrument readings; the Jacobs sheets were not found (failed lookup). This filing found the 07:00 reading and the sky of 8:00 a.m. in a transcription of the Jacobs table in an NPS teaching guide (a lead below, not applied; secondary). An Official Records report (Eshleman) mentions dust on the approach march of 25 June to 2 July, not a clock hour of 2 July.',
  subst='Wind carried as the conflict C-045 (a marked stand-in of 2 to 6 mph); dust is inferred (EG-0611).', recon='"Light wind, drawn at 2 to 6 mph (marked stand-in)" (C-045, tier plausible-procedural).',
  tier='plausible-procedural', competing='C-045: 12 mph (Emerging Civil War) against about 2 mph (TeachersFirst); the product draws 2 to 6 mph as a marked stand-in.',
  marking='The 07:00 reading and the wind speed are the gap marked open; the wind is a marked stand-in (C-045).',
  impact='The wind at 07:00 on 2 July is drawn as a marked stand-in, not as a measured value.',
  owner_q=OQ_CONF % ('C-045', 'the original Jacobs record or a printed copy'),
  rec='Keep open; resolve with T2-053, T2-073, T2-113.', related=['EG-0611', 'EG-0257'], shows='')

R('T2-069', short='the Weikert farm hospital, V Corps surgeons and Sanitary Commission supplies, morning of Jul 2',
  rids=['R11', 'R04', 'R05'], cat='evidence partly missing',
  gap='The Weikert farm as the V Corps second-division hospital on the morning of 2 July (surgeons operating, amputated limbs piled outside a window, up to about 950 patients, some Confederates), Sanitary Commission supplies reaching the army, and which Weikert (George or Jacob) it was.',
  why='Letterman (vol. 27 part 1 p.196): on 2 July the trains were ordered still farther to the rear and parked near Westminster, nearly 25 miles from the battlefield; that part is documented. The Weikert hospital, the V Corps surgeons, the 950 figure and the Sanitary Commission supplies are not in the Official Records. One National Park Service report states the two large Weikert farm buildings were field hospitals during and after the battle (one official secondary source; the records it names were not read).',
  subst='Supported part carried as documented; the rest marked (EG-0612).', recon='The trains\' withdrawal to the rear is documented; the Weikert hospital detail is not reconstructed.',
  tier='plausible-procedural', competing='Which Weikert (George or Jacob): a name conflict in the plan\'s sources (row record: conflict); Duncan 1914 and Tillie Pierce 1889 name the house of Jacob Weikert (a lead below).',
  marking='The Weikert hospital detail and the supplies are the gap marked open; the withdrawal of the trains is documented.',
  impact='The Weikert farm as a hospital on the morning of 2 July is only partly evidenced.',
  owner_q=OQ_SRC % 'the V Corps surgeons\' reports, the Sanitary Commission report on Gettysburg, a Weikert family account',
  rec='Keep open.', related=['EG-0612', 'EG-0259'], shows='')

R('T2-072', short='the hour McLaws\'s division arrives behind Seminary Ridge, Jul 2',
  rids=['R11', 'R04', 'R05'], cat='source conflict',
  gap='The hour at which McLaws\'s division arrived behind Seminary Ridge on 2 July (the row: Arrives (EPP); Freeman estimates the second division by 08:00-08:30).',
  why='No Official Records hour of the arrival. Kershaw (vol. 27 part 2 p.366) says he did not leave camp until about sunrise and halted until about noon (documented); 08:00-08:30 is Freeman\'s estimate (secondary; flagged weak source in the plan).',
  subst='Values carried as the selectable conflict C-007; no default chosen (EG-0615, EG-0256).', recon='"About 07:00: the head of McLaws\'s division on the ridge; the whole division up by 08:00 to 08:30" is the weighted reading of C-007 (tier inferred); it is not chosen as a default.',
  tier='inferred', competing='C-007: the head about 07:00 and the whole division 08:00-08:30 (Freeman); "before 8 A. M." for the head (McLaws 1896); between 6 and 8 A.M. for the infantry of the corps (Alexander 1907); Kershaw\'s report (left camp about sunrise, halted until about noon).',
  marking='The arrival hour is the gap marked open; the conflict is selectable in Sources (C-007).',
  impact='When McLaws\'s division stands behind Seminary Ridge on the morning of 2 July is a computed range, not a documented hour.',
  owner_q=OQ_CONF % ('C-007', 'McLaws\'s own report, a brigade report of his division (Kershaw, Semmes, Barksdale, Wofford); the witness values are in the lead of Evidence searched'),
  rec='Keep open.', related=['EG-0615', 'EG-0256'], shows='')

R('T2-073', short='overcast, humid, foggy dawn burning off, 81 F at 14:00 on Jul 2 (Jacobs)',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The primary Jacobs readings behind "overcast, humid, foggy dawn burning off slowly; temperature rising toward 81 F at 14:00" on 2 July.',
  why='The earlier shard found the values only in Strategypage and TeachersFirst; the Jacobs original is not retrievable and the Official Records carry no instrument readings (failed lookup). This filing found the 81 at 2:00 p.m. and the 8:00 a.m. sky in a transcription of the Jacobs table in an NPS teaching guide (a lead below, not applied; secondary). A reading of the weather of the afternoon by a witness (Pierce, 1889: the Weikert farm) conflicts with the foggy overcast morning of the row and is carried as a selectable value by the weather lane.',
  subst='None; the product\'s weather follows the environment lane\'s own entries (EG-0616).', recon='None from this row.',
  tier='plausible-procedural', competing='Fog and overcast (the row, McAllister) against a reading in Pierce 1889 (the Weikert farm; recorded in timeline_corrections/web-lookups.jsonl) that conflicts with the foggy overcast dawn; carried as selectable values by the weather lane, no default.',
  marking='The readings are the gap marked open.',
  impact='The 14:00 temperature and the day\'s cloud are not evidenced by a primary source.',
  owner_q=OQ_SRC % 'the original Jacobs meteorological record for July 1863',
  rec='Keep open; resolve with T2-053, T2-068 and T2-113.', related=['EG-0616', 'EG-0257'], shows='')

R('T2-113', short='81 F at 14:00, cloud 3/10, drizzle or clearing, heat index, Jul 2 (Jacobs)',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='The primary basis of "Jacobs reading 81 F at 14:00; afternoon cloud 3/10 or less; Strategypage notes afternoon drizzle (mizzling); heat index at least 90 F, about 100 F in sun" on 2 July, and the drizzle-against-clearing conflict (the plan\'s default: brief drizzle possible around midday, clearing late afternoon, cirrus by evening).',
  why='The earlier shard found the figures only in secondary articles (source keys STRAT, TEACH, COASTAL, HN-HEAT); the Jacobs original is not retrievable (failed lookup). This filing found the 81 at 2:00 p.m., the 2:00 p.m. sky and the cirrus of 9:00 p.m. in a transcription of the Jacobs table in an NPS teaching guide (a lead below, not applied; secondary); that record has no drizzle and no heat index. A newspaper record (timeline_corrections/web-newspapers.jsonl) agrees with the row\'s heat at midday and afternoon on the right of the line, prints no drizzle for the noon hour, and gives no temperature, cloud amount or wind: one writer.',
  subst='None; the product\'s weather follows the environment lane\'s own entries (EG-0655).', recon='None from this row.',
  tier='plausible-procedural', competing='Drizzle against clearing (the plan\'s row; B.2.5 default is the plan\'s, PENDING OWNER); no default chosen here.',
  marking='The readings, the cloud, the drizzle and the heat index are the gap marked open; the conflict is carried by the weather lane.',
  impact='Whether it drizzled around midday on 2 July is a source conflict; the afternoon temperature is not measured evidence.',
  owner_q=OQ_CONF % ('the drizzle-or-clearing reading', 'the original Jacobs record or a printed copy; newspaper pages of 3 to 6 July'),
  rec='Keep open; the newspaper record is a partial lead already recorded by the shard, not a closing source.', related=['EG-0655', 'EG-0257'], shows='')

R('T2-121', short='Humphreys\'s division ordered toward Little Round Top, then recalled, after 15:00 on Jul 2',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='An order sending Humphreys\'s division toward Little Round Top after 15:00 on 2 July and a recall (the plan\'s source is Hess).',
  why='The only Official Records passage the shard found is Birney\'s order to withdraw to the Round Top ridge during the assault (in Humphreys\'s report), which is not an order toward Little Round Top followed by a recall after 15:00. Hess is secondary. Verdict of the row record: gap.',
  subst='None; marked (EG-0663).', recon='None (no local text supports it); see EG-0266.',
  tier='plausible-procedural', competing='A source conflict about this row is carried in EG-0265.',
  marking='The order toward Little Round Top and the recall are the gap marked open.',
  impact='Where Humphreys\'s division is sent after 15:00 on 2 July is not evidenced by this row.',
  owner_q=OQ_SRC % 'Humphreys\'s report and the reports of Carr, Brewster and Burling, read for the orders of the afternoon',
  rec='Keep open.', related=['EG-0663', 'EG-0266', 'EG-0265'], shows='')

R('T2-133', short='Warren at the Little Round Top signal station, Jul 2, about 16:00',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='That Warren, the chief engineer, found only the signal station on Little Round Top, saw Confederate bayonets to the south-west and sent Roebling and others for help, at about 16:00 (SS2) on 2 July; the row says no clock time is in the cited account.',
  why='The earlier shard found no Official Records report of Warren for Gettysburg, read the National Park Service seminar paper only in part, and recorded Battles and Leaders vol. 3 as not local; this filing found that volume in the library (tmp/library/misc), with Warren\'s own letter of 1872: a lead below, not applied. Verdict of the row record: gap.',
  subst='None; marked (EG-0675).', recon='None (no local text supports it); see EG-0267.',
  tier='plausible-procedural', competing='-',
  marking='Warren\'s act, the bayonets and the summoning of Roebling are the gap marked open.',
  impact='What Warren saw and did at Little Round Top on the afternoon of 2 July is not evidenced by this row.',
  owner_q=OQ_SRC % 'Warren\'s own account (Battles and Leaders vol. 3), Roebling\'s account, or a signal officer\'s report',
  rec='Keep open.', related=['EG-0675', 'EG-0267'], shows='')

R('T2-148', short='Spencer rifles of the 6th Michigan at Hunterstown, Jul 2',
  rids=['R11', 'R04', 'R05'], cat='evidence missing',
  gap='What arms Co. A of the 6th Michigan (Custer\'s brigade) carried at Hunterstown on 2 July: the row says the 5th Michigan and part of the 6th carried Spencer rifles on 3 July and that the 6th reportedly used them at Hanover on 30 June; arms at Hunterstown are not stated; the Spencer model and the October 1863 production date are flagged for verification.',
  why='The Official Records of the library have no Spencer-rifle statement for the 6th Michigan at Hunterstown (the shard\'s claim check found 23 hits, all personal names); the row\'s sources (American Rifleman, Wikipedia) do not qualify. Verdict of the row record: gap.',
  subst='None; marked (EG-0689).', recon='None (no local text supports it); see EG-0268.',
  tier='plausible-procedural', competing='-',
  marking='The arms of the 6th Michigan at Hunterstown are the gap marked open.',
  impact='Which weapon the Michigan Brigade troopers carry at Hunterstown on 2 July is not evidenced by this row (a Spencer must not be shown there as documented).',
  owner_q=OQ_SRC % 'a Michigan regimental history, a Custer or Kidd report, or an ordnance return naming the arms of the Michigan Brigade in June-July 1863',
  rec='Keep open.', related=['EG-0689', 'EG-0268'], shows='')

R('T2-176', short='Sherfy barn as a hospital, its dead and when and how it burned, Jul 2-3',
  rids=['R11', 'R04', 'R05'], cat='source conflict',
  gap='The Sherfy barn as a hospital riddled with shot, about a dozen wounded dying and about twenty Zouaves perishing (the Compiler), and the fire: the plan gives July 2 evening (one account) against July 3 during the afternoon artillery (most sources) and a Stone Sentinels reading with the barn standing on the morning of 3 July; the cause (shell, Union fire, Confederates) is also disputed.',
  why='The barn as a hospital, the dead and the fire timing rest on Stone Sentinels read through a summarizer; the Official Records of the library carry no Sherfy statement (the shard\'s claim check o2). Verdict of the row record: gap with a source conflict.',
  subst='Values carried as the selectable conflict C-026; no default chosen (EG-0716, EG-0269).', recon='"During the battle: from the Jul 2 afternoon fight (once wounded men were in the barn) to the end of Jul 3" is the uncertainty window of C-026 (tier inferred); it is not chosen as a default.',
  tier='inferred', competing='C-026: Jul 2 evening; Jul 3 during the afternoon artillery; Jul 3 morning barn still standing; the cause disputed.',
  marking='The barn\'s use, its dead and the fire are the gap marked open; the uncertainty window is selectable in Sources (C-026).',
  impact='When the Sherfy barn burns, and with how many dead, is a source conflict, not a documented time.',
  owner_q=OQ_CONF % ('C-026', 'a non-lead source for the barn fire and the casualties: Sherfy\'s damage claim, the Compiler pages of July 1863, a regimental history of the Peach Orchard fight'),
  rec='Keep open.', related=['EG-0716', 'EG-0269', 'EG-0265'], shows='')

R('T2-178', short='the corps hospital sites on Jul 2 and the 2,379 wounded of the I Corps',
  rids=['R11', 'R04', 'R05'], cat='evidence partly missing',
  gap='The corps hospital sites set up in the Rock Creek / White Run belt as the wounded arrived on 2 July (I Corps at the White Church, 2,379 wounded; II Corps both sides of Rock Creek east of the Bushman house; XII Corps west of the Bushman house; VI Corps north of the Trostle house near Goulden Road) and the figure 2,379; the "Trostle house" of the VI Corps differs from Peter Trostle\'s farm on the Taneytown side (name conflict).',
  why='Letterman (vol. 27 part 1 p.196): hospitals were moved farther to the rear and the trains parked near Westminster (documented). The Official Records name none of the corps hospital sites; the HMDB and PA Roots tablets were not re-fetched. A newspaper record (timeline_corrections/web-newspapers.jsonl) supports in part that the other corps\' hospitals were out on the Baltimore turnpike side, 2 to 4 miles from town, with a 17 July census; its later paragraphs on each corps hospital were not read in full.',
  subst='Supported part carried as documented; the rest marked (EG-0718).', recon='The moving of hospitals to the rear is documented; the site list is not reconstructed.',
  tier='plausible-procedural', competing='Which Trostle house (name conflict of the plan\'s sources): Duncan 1914, Story and the Sanitary Commission report put the Sixth Corps hospital near John Trostle\'s house (a lead below).',
  marking='The site list and the 2,379 count are the gap marked open; the withdrawal of the hospitals and trains to the rear is documented.',
  impact='Where each corps hospital stands on 2 July is only partly evidenced.',
  owner_q=OQ_SRC % 'the corps medical directors\' reports (Letterman\'s annexes), the Sanitary Commission report on Gettysburg, or the HMDB tablets read in full',
  rec='Keep open; the newspaper record is a partial lead already recorded by the shard, not a closing source.', related=['EG-0718', 'EG-0270', 'EG-0265'], shows='')


# ------------------------------------------------------------------ the reading of the search (register_timeline_gaps_read.py)
from register_timeline_gaps_read import READ, RESULT, LEADS  # noqa: E402
for _k in ROW_ORDER:
    ROWS[_k]['read'] = READ[_k]
    ROWS[_k]['result'] = RESULT[_k]
    ROWS[_k]['leads'] = LEADS.get(_k, [])

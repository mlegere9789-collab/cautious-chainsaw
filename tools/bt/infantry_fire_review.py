"""The review of the candidates of the rules of tools/bt/infantry_fire_extract.py (DEC-INFFIRE-1): what enters the record, by whom it was read, and why.

The rules find CANDIDATES (a sentence with a fire verb, a clock, a day and a subject). A candidate is NOT an event of the record until it is ACCEPTED here after the sentence and the days around it were read in the
report (the day of a candidate is the latest day mark before the sentence, which is wrong when a narrative runs on past midnight, when a diary lists a later date, or when the author speaks for a brigade).
A clause the rules cannot read (an elided subject, a clock whose meridian is not printed, a start that is a clock of the sentence before) is ADDED by hand with its verbatim quote; the builder finds the quote
again in the report text (it stops if it does not) and every added event carries `review: added`.  Nothing here is a source: every event rests on a quote of a report of the Official Records.

ACCEPT: (report id, the first words of the candidate's quote, roster unit, day, note)       the candidate is kept; unit and day must equal the candidate's, or the builder stops
ADD:    dict(report, quote, unit, day, cls, role, clock_text, clock_min | clock_rule, kind, tier, basis, why)
REJECTED_READ: reports and passages read and NOT used, each with the reason (kept so that a re-read does not repeat the work, and shown in the register entry).
"""

ACCEPT = [
    ('OR27-1-R155', 'I opened fire from the battalion reserve', 'us-3c-1d-trobriand-5mi', 2, 'Pulford, Fifth Michigan: day 2 from "About 1 p. m. on the 2d"'),
    ('OR27-1-R155', 'We continued firing until 6. 30 p. m.', 'us-3c-1d-trobriand-5mi', 2, 'same passage'),
    ('OR27-1-R112', "The engagement lasted from 4 o'clock until dusk", 'us-2c-2d-hall-7mi', 2, 'Curtis, Seventh Michigan: the paragraph of 2 July ("About 4 p. m. the enemy opened fire from their artillery")'),
    ('OR27-1-R170', 'At this time we engaged the enemy', 'us-3c-2d-brewster-70ny', 2, 'Hugo, Seventieth New York: "At 8 a. m. of the 2d ... until 4 o\'clock"'),
    ('OR27-1-R305', 'At 10.30 a. m. we were relieved', 'us-12c-2d-kane-109pa', 3, 'Gimber, 109th Pennsylvania: "At 4 o\'clock on the morning of the 3d"'),
    ('OR27-1-R292', 'Relieving these companies from time to time', 'us-12c-1d-colgrove-3wi', 3, 'Hawley, Third Wisconsin: "At daybreak on the morning of the 3d"'),
    ('OR27-1-R162', 'The regiment was engaged with the enemy until 8 p. m.', 'us-3c-2d-carr-11ma', 2, 'Tripp, Eleventh Massachusetts: "on the 2d instant" in the sentence'),
    ('OR27-1-R050', 'Went into the fight at about 1 p. m.', 'us-1c-2d-paul-107pa', 1, 'MacThomson, 107th Pennsylvania: "the engagement of July 1"'),
    ('OR27-1-R163', 'Lay in reserve until 3 p. m., when we were ordered to support a battery', 'us-3c-2d-carr-16ma', 3, 'Donovan, Sixteenth Massachusetts: the diary entry of Friday 3 July (cannonade at 6 a. m.; Carr R160: the brigade ordered to the centre at 3.22 p. m.)'),
    ('OR27-2-R508', 'From this position, it fell back, by orders, about 5 p. m.', 'cs-2c-rodes-daniel-32nc', 1, 'Brabble, 32nd North Carolina: "On July 1" paragraph of the report'),
    ('OR27-1-R175', 'At 4.30 p. m. the Third Maine was withdrawn', 'us-3c-1d-ward-3me', 2, 'Bailey, Third Maine: "the 2d instant"'),
    ('OR27-1-R144', 'About 11 a. m. were withdrawn', 'us-3c-1d-ward-4me', 2, 'Sawyer, Fourth Maine: "On the morning of the 2d"'),
    ('OR27-1-R137', 'At 5.30 p. m. the regiment was relieved', 'us-3c-1d-graham-63pa', 2, 'Danks, 63rd Pennsylvania: "On the morning of July 2"'),
    ('OR27-1-R196', 'About noon on the 3d of July, we were withdrawn', 'us-5c-1d-vincent-20me', 3, 'Chamberlain, Twentieth Maine: day printed in the sentence'),
    ('OR27-1-R201', 'Remained here until 10 a. m., when, being relieved', 'us-5c-1d-vincent-83pa', 3, 'Woodward, 83rd Pennsylvania: "At 1.30 a. m. on the 3d"'),
    ('OR27-1-R202', 'July 3. — Remained on the field of the previous day', 'us-5c-1d-vincent-83pa', 3, 'Lamont, 83rd Pennsylvania: "July 3." in the sentence'),
    ('OR27-1-R195', '(See previous report. ) July 3. — Remained on the field', 'us-5c-1d-vincent-44ny', 3, 'Rice, 44th New York: "July 3." in the sentence'),
    ('OR27-1-R040', 'Fought in the trenches, and lay m reserve until 5 p. m.', 'us-1c-1d-cutler-84ny', 3, 'Fowler, 84th New York: "On the 3d instant"'),
    ('OR27-1-R059', 'We remained in the same', 'us-1c-3d-biddle-142pa', 3, 'McCalmont, 142nd Pennsylvania: "Early in the forenoon of the 3d"'),
    ('OR27-1-R095', 'At daybreak on the 3d, I withdrew', 'us-2c-1d-brooke-53pa', 3, 'McMichael, 53rd Pennsylvania: day printed in the sentence'),
    ('OR27-1-R248', 'On the evening of the 1st, the regiment was placed in line', 'us-11c-1d-ames-25oh', 2, 'White, 25th Ohio: "until 2 p. m. of the 2d"'),
]

# (report, unit, day, quote, class, role, clock text, minute of the day or None, clock_rule, clock kind, clock tier, basis, why)
ADD = []


def _add(report, unit, day, quote, cls, role, clock_text, minute, kind, tier, basis, why, rule='P1', clock_rule=None):
    ADD.append(dict(report=report, unit=unit, day=day, quote=quote, cls=cls, role=role, clock_text=clock_text, clock_min=minute, clock_rule=clock_rule, kind=kind, tier=tier, basis=basis, why=why, rule=rule))


# 2 July, Third Corps
_add('OR27-1-R170', 'us-3c-2d-brewster-70ny', 2, "We lay in this position under a heavy fire of artillery until 4 o'clock. At this time we engaged the enemy, and held our ground against a superior force until dark, when we were relieved by the Second Corps.",
     'engaged', 'start', "4 o'clock", 16 * 60, 'hour', 'inferred', 'the clock of the sentence before ("At this time"); the meridian is not printed in the sentence, p. m. read from the paragraph (8 a. m., 1 p. m. and 4 o\'clock in the order of the day, and "until dark")', 'Hugo (70th New York), 2 July')
_add('OR27-1-R161', 'us-3c-2d-carr-1ma', 2, 'Held our position until 4 p. m., when the enemy advanced in force, and a general engagement took place.', 'engaged', 'start', '4 p. m.', 16 * 60, 'printed', 'documented', 'printed "4 p. m."', 'Baldwin (1st Massachusetts): "Jtdy 2. — At 11 a. m. sent to the front as skirmishers"; the general engagement of the regiment')
_add('OR27-1-R161', 'us-3c-2d-carr-1ma', 2, 'We retired, and formed line of battle in connection with the brigade, fighting until dark closed the contestj bivouacked on the battle-field at night.', 'continued_until', 'end', 'until dark', 19 * 60 + 32, 'convention', 'plausible-procedural', 'the period word "dark": the labelled convention dusk 19:32 (history/placement.mjs PERIODS)', 'Baldwin (1st Massachusetts), 2 July')
# DEC-RECON-ROSTER-3: the unit of this reviewed event is Blackford's battalion (it stood here as the 5th Alabama Infantry before the roster held the battalion: rule P0-SHARP of build_infantry_record.py)
_add('OR27-2-R527', 'cs-2c-rodes-blackford', 3, 'At daybreak on the 3d, we opened fire upon the enemy\'s artillery and skirmishers, and upon their lines of battle whenever they advanced, as they frequently did.', 'opened_fire', 'start', 'At daybreak', None, 'convention', 'inferred', '"daybreak" (no clock): the civil dawn of the day from the ephemeris of the app', 'Blackford (Fifth Alabama Battalion of sharpshooters), 3 July; no end clock of the fire is printed (the "11 p. m." of the report is of 4 July)', clock_rule='civil_dawn')

# 2 July, Twelfth Corps, Culp's Hill (evening attack)
_add('OR27-1-R310', 'us-12c-2d-greene-78ny', 2, "I joined the One hundred and second New York, and we, with the rest of the brigade, succeeded in repulsing a most furious attack of the enemy, beginning at 6.40 o'clock and ending at 9.30 o'clock, when the enemy fell back, and we fired our last round of ammunition.",
     'engaged', 'start', "6.40 o'clock", 18 * 60 + 40, 'hour', 'inferred', 'printed "6.40 o\'clock"; the meridian is read from the next sentence of the report ("with the same energy which the rebels displayed on the evening before")', 'von Hammerstein (78th New York), 2 July evening: the attack the regiment helped repulse')
_add('OR27-1-R310', 'us-12c-2d-greene-78ny', 2, "I joined the One hundred and second New York, and we, with the rest of the brigade, succeeded in repulsing a most furious attack of the enemy, beginning at 6.40 o'clock and ending at 9.30 o'clock, when the enemy fell back, and we fired our last round of ammunition.",
     'ammo_exhausted', 'end', "9.30 o'clock", 21 * 60 + 30, 'hour', 'inferred', 'printed "9.30 o\'clock"; the meridian is read from the next sentence ("the evening before")', 'von Hammerstein (78th New York): the attack ended at 9.30 and the regiment fired its last round of ammunition')
_add('OR27-1-R313', 'us-12c-2d-greene-149ny', 2, 'A substantial breastwork of stones, logs, rails, and earth was hastily constructed, and the regiment rested in its rear until about 6.45 p. m., when the enemy drove in our skirmishers and attacked us in large force.', 'engaged', 'start', '6.45 p. m.', 18 * 60 + 45, 'printed', 'documented', 'printed "about 6.45 p. m."', 'Barnum (149th New York), 2 July: the regiment attacked in large force')
_add('OR27-1-R313', 'us-12c-2d-greene-149ny', 2, 'At about 9.30 p. m. the enemy, repulsed in his every effort, withdrew.', 'ceased_fire', 'end', '9.30 p. m.', 21 * 60 + 30, 'printed', 'inferred', 'printed "about 9.30 p. m.": the enemy withdrew; the regiment\'s fire ended with the attack (read, not printed)', 'Barnum (149th New York), 2 July')
_add('OR27-1-R311', 'us-12c-2d-greene-102ny', 3, 'At 3.30 a. m. the engagement recommenced with renewed intensity, this regiment holding the breastworks until nearly 9 a. m., in the face of a fearfully destructive fire, when they were relieved by the One hundred and fiftieth New York Volunteers.',
     'engaged', 'start', '3.30 a. m.', 3 * 60 + 30, 'printed', 'documented', 'printed "3.30 a. m."', 'Stegman (102nd New York), 3 July: the engagement recommenced')
_add('OR27-1-R311', 'us-12c-2d-greene-102ny', 3, 'At 3.30 a. m. the engagement recommenced with renewed intensity, this regiment holding the breastworks until nearly 9 a. m., in the face of a fearfully destructive fire, when they were relieved by the One hundred and fiftieth New York Volunteers.',
     'fell_back', 'end', 'nearly 9 a. m.', 9 * 60, 'printed', 'documented', 'printed "until nearly 9 a. m.", the relief by the 150th New York (a bound: the fire may have stopped before)', 'Stegman (102nd New York), 3 July')

# 3 July, Culp's Hill (morning)
_add('OR27-1-R313', 'us-12c-2d-greene-149ny', 3, 'At about 4 a. m. of the 3d, the regiment was again put into the trenches, and had barely settled into position when the enemy again furiously attacked us.', 'engaged', 'start', '4 a. m.', 4 * 60, 'printed', 'documented', 'printed "about 4 a. m."', 'Barnum (149th New York), 3 July')
_add('OR27-1-R313', 'us-12c-2d-greene-149ny', 3, "The regiment was relieved at 6.30 o'clock, but went into the works three other times before the fight closed, which was about! p. m.", 'fell_back', 'end', "6.30 o'clock", 6 * 60 + 30, 'hour', 'inferred', 'printed "6.30 o\'clock"; the meridian is read from the paragraph (the regiment was put into the trenches "about 4 a. m."), a bound of the first stretch', 'Barnum (149th New York), 3 July')
_add('OR27-1-R304', 'us-12c-2d-kane-29pa', 3, 'At 3.30 a. m. the enemy again opened on us from behind trees and rocks and the breastworks on our front, and the fight became general.', 'engaged', 'start', '3.30 a. m.', 3 * 60 + 30, 'printed', 'documented', 'printed "3.30 a. m."', 'Rickards (29th Pennsylvania), 3 July')
_add('OR27-1-R304', 'us-12c-2d-kane-29pa', 3, 'The fight was, however, still continued from behind the rocks and trees by the enemy, and our last supply of ammunition having been expended, we were relieved by the First Maryland, Colonel Maulsby, at 11 a. m.', 'ammo_exhausted', 'end', '11 a. m.', 11 * 60, 'printed', 'inferred', 'printed "at 11 a. m.": the last supply of ammunition expended and the relief by the First Maryland (the stop is read from it)', 'Rickards (29th Pennsylvania), 3 July')
_add('OR27-1-R306', 'us-12c-2d-kane-111pa', 3, 'Picket firing began with the first streak of light, and about 3.45 o\'clock the line of the enemy advanced with a yell.', 'engaged', 'start', "3.45 o'clock", 3 * 60 + 45, 'hour', 'inferred', 'printed "about 3.45 o\'clock"; the meridian is read from the paragraph ("watching the enemy until 3 a. m.", "awaiting daylight", "the first streak of light")', 'Walker (111th Pennsylvania), 3 July: the line of the enemy advanced on the regiment')
_add('OR27-1-R306', 'us-12c-2d-kane-111pa', 3, 'We continued fighting in this way until 5. 55 o\'clock, when we were relieved by the Twenty-ninth Regiment Pennsylvania Volunteers, for the purpose of renewing our ammunition.', 'fell_back', 'end', "5. 55 o'clock", 5 * 60 + 55, 'hour', 'inferred', 'printed "5. 55 o\'clock"; the meridian is read from the paragraph (the morning of 3 July); relieved to renew ammunition: a bound', 'Walker (111th Pennsylvania), 3 July')
_add('OR27-1-R305', 'us-12c-2d-kane-109pa', 3, "At 4 o'clock on the morning of the 3d, the firing commenced immediately in our front, we occupying the right of the brigade.", 'engaged', 'start', "4 o'clock", 4 * 60, 'hour', 'documented', 'printed "4 o\'clock on the morning" (the meridian is printed in the sentence)', 'Gimber (109th Pennsylvania), 3 July: the firing commenced in front of the regiment (whose fire it was is not printed: the regiment "in action six consecutive hours" until its relief)')
_add('OR27-1-R292', 'us-12c-1d-colgrove-3wi', 3, 'At daybreak on the morning of the 3d, I was aroused by a volley from the enemy.', 'engaged', 'start', 'At daybreak', None, 'convention', 'inferred', '"daybreak" (no clock): the civil dawn of the day from the ephemeris of the app; the regiment\'s fire followed at once (Hawley: skirmishers thrown forward, "I kept up a constant fire")', 'Hawley (Third Wisconsin), 3 July', clock_rule='civil_dawn')
_add('OR27-1-R276', 'us-12c-1d-mcdougall-20ct', 3, 'A little after 5 a. m. my regiment advanced under orders into the edge of the woods.', 'engaged', 'start', '5 a. m.', 5 * 60, 'printed', 'inferred', 'printed "a little after 5 a. m." (the advance into the woods; the fighting is read from the next sentence)', 'Wooster (20th Connecticut), 3 July')
_add('OR27-1-R276', 'us-12c-1d-mcdougall-20ct', 3, 'We continued thus advancing and fighting until about 10.30 a. m., when, the rebels having been driven by our fire and shells from the stone wall and breastworks in our front, my regiment steadily advanced in line, and occupied both the wall and breastworks under a continuous fire from sharpshooters in tree-tops, whom we had been unable thus far to silence.',
     'continued_until', 'end', '10.30 a. m.', 10 * 60 + 30, 'printed', 'inferred', 'printed "until about 10.30 a. m.": advancing and fighting', 'Wooster (20th Connecticut), 3 July')
_add('OR27-1-R298', 'us-12c-2d-candy-29oh', 3, 'The regimtot went into action the second time at 9.55 a. m.', 'engaged', 'start', '9.55 a. m.', 9 * 60 + 55, 'printed', 'documented', 'printed "9.55 a. m." (OCR "regimtot")', 'Hayes (29th Ohio), 3 July')
_add('OR27-1-R298', 'us-12c-2d-candy-29oh', 3, 'The firing was heavy on both sides suaitil about 11 a. m., when the enemy withdrew from our front, some 5 of their men showing a flag of truce and coining in as prisoners.', 'continued_until', 'end', '11 a. m.', 11 * 60, 'printed', 'inferred', 'printed "until about 11 a. m." (OCR "suaitil"): the firing heavy on both sides; the regiment\'s own fire is read from it', 'Hayes (29th Ohio), 3 July')
_add('OR27-1-R298', 'us-12c-2d-candy-29oh', 3, 'Excepting an occasional shot from the enemy\'s sharpshooters, there was very little fighting from this time until 1 p. m., when the enemy again showed themselves in some force, and the fight was pretty general until nearly 3 p. m., when it again slackened.',
     'engaged', 'start', '1 p. m.', 13 * 60, 'printed', 'inferred', 'printed "until 1 p. m., when the enemy again showed themselves in some force, and the fight was pretty general"', 'Hayes (29th Ohio), 3 July')
_add('OR27-1-R298', 'us-12c-2d-candy-29oh', 3, 'Excepting an occasional shot from the enemy\'s sharpshooters, there was very little fighting from this time until 1 p. m., when the enemy again showed themselves in some force, and the fight was pretty general until nearly 3 p. m., when it again slackened.',
     'continued_until', 'end', '3 p. m.', 15 * 60, 'printed', 'inferred', 'printed "until nearly 3 p. m., when it again slackened"', 'Hayes (29th Ohio), 3 July')

# 2 July, Second Corps (7th Michigan)
_add('OR27-1-R112', 'us-2c-2d-hall-7mi', 2, "The engagement lasted from 4 o'clock until dusk, when the firing ceased along the front.", 'engaged', 'start', "4 o'clock", 16 * 60, 'hour', 'inferred', 'printed "from 4 o\'clock until dusk"; p. m. read from "dusk" in the sentence and "About 4 p. m." in the sentence before', 'Curtis (7th Michigan), 2 July')


# Cartridge stock and expenditure PER MAN as printed (documented): the box allowance of the kit and the Ordnance Manual is in the record's `play.stock`; these lines are what a report prints for its own men.
# (report, unit or None, scope, day or None, kind, rounds per man, approx, quote)
AMMO = [
    ('OR27-1-R306', 'us-12c-2d-kane-111pa', 'regiment', 3, 'expended_per_man', 160, False, 'We expended 160 rounds to the man.'),
    ('OR27-1-R070', 'us-1c-3d-stannard-13vt', 'regiment', 3, 'expended_per_man', 10, True, 'We had fired about 10 rounds per man when they seemed to be in utter confusion'),
    ('OR27-1-R062', 'us-1c-3d-stone', 'brigade', 1, 'supplied_per_man', 60, False, 'The supply of ammunition, 60 rounds per man , becoming exhausted, was here renewed.'),
    ('OR27-1-R063', 'us-1c-3d-stone', 'brigade', 1, 'supplied_per_man', 60, False, 'The supply of ammunition — 60 rounds per man — having been exhausted, was here replaced and expended.'),
    ('OR27-1-R030', None, 'corps', None, 'supplied_per_man', 60, False, 'The entire command is supplied with 60 rounds of ammunition per man'),
]


def accepted(e):
    for rid, prefix, unit, day, note in ACCEPT:
        if e['report_id'] == rid and e['quote'].startswith(prefix):
            if e['unit'] != unit or e['day'] != day: raise SystemExit('review: %s %r is read as %s day %s, the review says %s day %s' % (rid, prefix, e['unit'], e['day'], unit, day))
            return note
    return None


# Passages read and NOT used (kept so a re-read does not repeat the work)
REJECTED_READ = [
    ('OR27-1-R288', 'Second Massachusetts: "Firing was kept up until 5.30 o\'clock, when the regiment was ordered to charge the woods" (3 July): the clock cannot be 5.30 a. m. or p. m. of the charge as other reports print it (the OCR may read a digit wrongly); the scan is not held, so the clock is not used.'),
    ('OR27-1-R044', 'Eleventh Pennsylvania: the author commands "regiment and First Brigade"; "the line", "we" and "this brigade" are not separable: no statement is read for either.'),
    ('OR27-1-R246', 'Seventy-fifth Ohio: the author commands "regiment and Second Brigade"; "my skirmishers commenced a heavy fire" at daylight is not read for the regiment.'),
    ('OR27-1-R085', 'Sixty-ninth New York: "engaged during the morning and up to 5 p. m. in taking down fences": not a fire.'),
    ('OR27-1-R130', 'One hundred and eleventh New York: "which fire died away at about 9 a. m." is the enemy\'s shelling.'),
    ('OR27-1-R513', 'Iverson: "fell back about 3 a. m. of July 4": day 4, out of the battle days read.'),
    ('OR27-1-R462', 'Twentieth Georgia: "Shortly after nightfall, the firing ceased": the day of the sentence is not fixed by the report (2 or 3 July).'),
    ('OR27-1-R045', 'Sixteenth Maine: "July 6. The regiment was relieved at 12 m.": 6 July.'),
    ('OR27-1-R160', 'Carr: "At 6.30 a. m. on Friday, July 10, I was relieved": 10 July.'),
]

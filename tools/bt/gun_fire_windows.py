"""The fire windows, conflicts and registered gaps read from the reports of the batteries (DEC-DELEG-K K9, the lane after K8).

Read by tools/bt/build_gun_record.py. Every quote is found again, verbatim, in the OCR text of the Official Records vol. 27 by tools/bt/or27_find.verify (the builder stops otherwise); the
printed page and the part come from that hit. Nothing here is a lead: every source is an Official Records report.

How a window is read (the rules are the same for every entry; none is chosen per battery):
  start  S1 a clock the report prints for the opening of fire                                      -> start_tier documented
         S2 a clock the report prints for the order or the move into position, the first round following ("immediately", "at once") -> inferred
         S3 a clock of another report that fixes the same event                                    -> corroboration only
         S4 "daylight" / "at daylight" (no clock): the CIVIL DAWN of that date from the app's ephemeris (history/arrivals.mjs "dawn", helpers.civilDawn) -> inferred
  end    E1 a printed clock of the end of the fire                                                 -> end_tier documented
         E2 the start plus a printed duration ("fired for fifteen minutes", "about four hours")    -> documented (derived)
         E3 the printed clock of a later event of the same battery that ends the fire there (relieved, ordered to retire): the window ENDS AT it; the fire may have stopped before -> plausible-procedural, "upper bound"
         E4 a printed clock at which the same report still has the battery firing, nothing printed after it: the window ENDS THERE and the fire may have run on -> plausible-procedural, "lower bound"
         E5 a period word the report prints ("until dark", "near night", "just before sundown"): the labelled convention of history/placement.mjs PERIODS (dusk 19:32, night 20:04) -> plausible-procedural
         E6 a duration printed by OTHER reports for the same fire applied to this start (XII Corps alternatives)          -> inferred
  A report that gives neither a start nor any end of this kinds leaves a registered gap (GAPS), never a time.
The window tier is the weakest of its start and end. Partial = the report fires only part of the battery: such a window is recorded and NOT played, unless it carries `play` (DEC-CIN16-VISUAL-14: the pieces the report names by type, or a marked stand-in where it names a number, are played and the others stand).
Conflicts: where two reports print different clocks for the same battery's fire, each is a window with the same `conflict` id and its own `alt` key; none is picked here (see
src/history/fire-windows.mjs for the view an unset choice takes: the rule of C-028)."""

XII = ['us-12c-art-1nym', 'us-12c-art-4usf', 'us-12c-art-5usk', 'us-12c-art-pae']
DUSK, NIGHT = (19, 32), (20, 4)      # history/placement.mjs PERIODS: labelled conventions (PDF B.2.2), not historical claims


def S(rid, quote, role):
    return {'rid': rid, 'quote': quote, 'role': role}


def W(id, units, day, frm, to=None, *, dur=None, kind='continuous', rng=None, rounds=None, place=None, start_tier, end_tier, start_basis, end_basis, sources, note='', conflict=None, alt=None, partial=None, ocr=None, play=None):
    return dict(id=id, units=units, day=day, frm=frm, to=to, dur=dur, kind=kind, rng=rng, rounds=rounds, place=place, start_tier=start_tier, end_tier=end_tier, start_basis=start_basis, end_basis=end_basis,
                sources=sources, note=note, conflict=conflict, alt=alt, partial=partial, ocr=ocr, play=play)


# ---------------------------------------------------------------------------------------------------------------------------------- the 3 July XII Corps first fire (CF-GUN-XII-START)
C_XII = 'CF-GUN-XII-START'
R_DUR = S('R314', 'fired for fifteen minutes without intermission at a range of from 600 to 800 yards', 'duration and range of the first fire (Muhlenberg; Hunt and Williams print the same)')
XII_ALTS = [
    W('GW-XII-0330-1-geary', XII, 3, (3, 30), (3, 40), start_tier='inferred', end_tier='documented', start_basis='printed: "at 3.30 a. m. (early dawn) a simultaneous attack was made by artillery and the infantry" (Geary names the artillery of his division: Knap\'s and the batteries on his front; that these are the four batteries of the record is inferred)',
      end_basis='derived: the printed start plus Geary\'s own "for ten miautes" (OCR spelling kept in the quote); he then has the fire "again to open" after "a lapse of twenty minutes"', rng=[600, 800],
      sources=[S('R293', 'at 3.30 a. m. (early dawn) a simultaneous attack was made by artillery and the infantry', 'start'), S('R293', 'Our artillery fire continued, by previous arrangement, for ten miautes', 'duration (Geary\'s own figure; the other reports print fifteen)'),
               S('R293', 'After a lapse of twenty minutes, I directed the artillery fire again to open', 'a second opening of the artillery by Geary, not played (no gun is named)')],
      note='Geary (Second Division): 3.30 a. m. (early dawn), ten minutes. The range 600 to 800 yd is printed by Muhlenberg, Hunt and Williams for the opening fire and is applied here (inferred).', conflict=C_XII, alt='geary'),
    W('GW-XII-0330-1-candy', XII, 3, (3, 45), (4, 0), start_tier='inferred', end_tier='inferred', start_basis='printed: "3.45 a. m. [July 3], when the enemy were opened upon by a battery placed for the purpose of shelling them": ONE battery, not named; shown for the four of the record (inferred)',
      end_basis='inferred: Candy prints "after several rounds" and no duration; the fifteen minutes of Muhlenberg, Hunt and Williams are applied', rng=[600, 800],
      sources=[S('R294', 'Remained in the latter position until 3.45 a. m. [July 3], when the enemy were opened upon by a battery placed for the purpose of shelling them', 'start (one battery, not named)'), R_DUR],
      note='Candy (First Brigade, Second Division): 3.45 a. m. The report names one battery; which of the four is not printed.', conflict=C_XII, alt='candy'),
    W('GW-XII-0330-1-slocum', XII, 3, (4, 0), (4, 15), start_tier='documented', end_tier='inferred', start_basis='printed: the four batteries "opened the battle at 4 a. m. on the following morning" (Slocum names Battery F 4th US, K 5th US, M 1st NY and Knap\'s)',
      end_basis='inferred: Slocum prints no duration; the fifteen minutes of Muhlenberg, Hunt and Williams are applied', rng=[600, 800],
      sources=[S('R271', 'The artillery of the Twelfth Corps, consisting of Battery F, Fourth U. S. Artillery; Battery K, Fifth U. S. Artillery; Battery M, First New York, and Knap\'s Pennsylvania battery, was placed in position during the night by Lieutenant-Colonel Best, and opened the battle at 4 a. m. on the following morning', 'start; the batteries named'), R_DUR],
      note='Slocum (corps commander), written in August. 4 a. m.', conflict=C_XII, alt='slocum'),
    W('GW-XII-0330-1-williams', XII, 3, ('daylight', 3), None, dur=15, start_tier='inferred', end_tier='documented', start_basis='printed: "at daylight" (no clock): the CIVIL DAWN of 3 July from the ephemeris of the app (the "daylight" convention of this record; sunrise is 33 minutes later)',
      end_basis='derived: the start plus Williams\' own "continued by arrangement for fifteen minutes"', rng=[600, 800],
      sources=[S('R272', 'The artillery opened with a tremendous fire at daylight, . at from 600 to 800 yards range, which was continued by arrangement for fifteen minutes', 'start (daylight), range and duration')],
      note='Williams (commanding the corps\' First Division): "at daylight". The clock of daylight is a convention (civil dawn), not a printed time.', conflict=C_XII, alt='williams'),
]
XII_MUHLENBERG_ALSO = [S('R273', 'At 4. .30 o\'clock on the morning of July 3, fire was opened on the position held by the enemy from a battery placed in position during the night', 'start corroborated by Ruger (OCR "4. .30"; two batteries named, not all four)')]

# ---------------------------------------------------------------------------------------------------------------------------------- 2 July, First Corps batteries on Cemetery Hill (CF-GUN-1C-2JUL-DUEL)
C_1C = 'CF-GUN-1C-2JUL-DUEL'
WAIN = S('R071', 'no engagements occurred until about 4 p. m., when they planted a battery of four 20-pounders and six 10-pounder Parrotts in a wheat-field on our immediate front, at about 1,300 yards, and opened the most accurate fire I have ever yet seen from their artillery. We replied with our thirteen 3-inch guns with good effect. It was an hour and a half, however, before we were able to compel them to withdraw', 'start, range and duration (Wainwright, commanding the First Corps artillery: "thirteen 3-inch guns": Wiedrich four, Cooper four, Reynolds five)')
C1_WINDOWS = [
    W('GW-1NYL-2JUL-1600-own', ['us-1c-art-1nyl'], 2, (16, 0), None, dur=240, kind='continuous', start_tier='documented', end_tier='documented', start_basis='printed: "until about 4 p. m., when ... a line of batteries directly in my front opened ... to which we replied steadily"',
      end_basis='derived: the printed start plus "This action continued about four hours, almost without intermission" (the same sentence says "before dusk"; 20:00 is after the dusk convention 19:32)',
      sources=[S('R074', 'until about 4 p. m., when the enemy attempted to break our lines on the left. At the same time, a line of batteries directly in my front opened a simultaneous and very severe fire, to which we replied steadily', 'start'), S('R074', 'This action continued about four hours, almost without intermission', 'duration')],
      note='Battery L, 1st NY (Breck, the battery\'s own report), cemetery gate position. Five pieces were in the field (Breck prints "the five remaining pieces").', conflict=C_1C, alt='own'),
    W('GW-1NYL-2JUL-1600-wainwright', ['us-1c-art-1nyl'], 2, (16, 0), None, dur=90, rng=[1300, 1300], start_tier='documented', end_tier='documented', start_basis='printed: "about 4 p. m." (Wainwright)',
      end_basis='derived: the printed start plus "an hour and a half ... before we were able to compel them to withdraw"', sources=[WAIN],
      note='Wainwright speaks for the thirteen 3-inch guns of the Cemetery Hill front (Wiedrich four of six, Cooper four, Reynolds five); the 1st NY Light L is included in them.', conflict=C_1C, alt='wainwright'),
    W('GW-1PAB-2JUL-1600-own', ['us-1c-art-1pab'], 2, (16, 0), (19, 0), kind='continuous', rng=[1400, 2000], start_tier='documented', end_tier='documented', start_basis='printed: "until 4 p. m., when the enemy brought ... guns ... and opened a vigorous fire ... To this fire the battery replied"',
      end_basis='printed: "fired occasional shots into the position of these batteries until about 7 p. m., when it was relieved by Captain Ricketts\' battery" (the heavy fire silenced them "in about two and a half hours\' firing", i.e. about 18:30)',
      sources=[S('R075', 'until 4 p. m., when the enemy brought a number of 10 and 20 pounder Parrott guns into position in uie open field about 1,400 and 2,000 yards distant, and opened a vigorous fire upon the position. To this fire the battery replied', 'start and range (OCR "uie" kept)'),
               S('R075', 'The battery fired occasional shots into the position of these batteries until about 7 p. m., when it was relieved by Captain Ricketts\' battery', 'end')],
      note='Battery B, 1st PA (Cooper, the battery\'s own report). Heavy fire to about 18:30 ("two and a half hours"), occasional shots to 19:00.', conflict=C_1C, alt='own'),
    W('GW-1PAB-2JUL-1600-wainwright', ['us-1c-art-1pab'], 2, (16, 0), None, dur=90, rng=[1300, 1300], start_tier='documented', end_tier='documented', start_basis='printed: "about 4 p. m." (Wainwright)',
      end_basis='derived: the printed start plus "an hour and a half"', sources=[WAIN], note='Wainwright\'s account of the same fire; Cooper prints two and a half hours of heavy fire and occasional shots to 19:00.', conflict=C_1C, alt='wainwright'),
]
W_1PAB_MORNING = W('GW-1PAB-2JUL-0930', ['us-1c-art-1pab'], 2, (9, 30), (16, 0), kind='intervals', start_tier='documented', end_tier='documented', start_basis='printed: "9.30 a. m., July 2, when occasional shots were fired"', end_basis='printed: "until 4 p. m."',
                   sources=[S('R075', 'The battery remained in this position without firing until 9.30 a. m., July 2, when occasional shots were fired at small bodies of the enemy\'s infantry and cavalry which were maneuvering in the skirts of timber from 1 mile to li miles distant until 4 p. m.', 'window; the range is printed in miles ("1 mile to li miles", OCR)'),
                            S('R071', 'During the morning several moving columns of the enemy were shelled at intervals', 'corroborates (Wainwright, First Corps artillery: the morning of 2 July)')],
                   note='"Occasional shots" prints no rate: the cadence is the product\'s own (plausible-procedural). The range is printed in miles and is not converted here.')

# ---------------------------------------------------------------------------------------------------------------------------------- Third Corps, 2 July
W_3C = [
    W('GW-4USK-2JUL-1500', ['us-3c-art-4usk'], 2, (15, 0), None, dur=15, rng=[800, 800], rounds=['solid shot', 'spherical case'], start_tier='inferred', end_tier='documented',
      start_basis='printed: "About 3 p. m. ... was ordered to a position ... We immediately opened fire"; Randolph: "about 3 p. m., ... became immediately engaged" (the clock is of the order, the first round followed at once: inferred)', end_basis='derived: the printed start plus "lasting about fifteen minutes"',
      sources=[S('R186', 'About 3 p. m. on the afternoon of the 2d instant, the battery, under command of First Lieut. F. W. Seeley, Fourth U. S. Artillery, was ordered to a position on the crest of a small hill', 'start (the order)'), S('R186', 'and distant about 800 yards, and were firing with good effect upon the infantry in our rear', 'range (OCR "haid", "jjosted" in the sentence before)'),
               S('R186', 'We immediately opened fire with solid shot and spherical case, and, after a rapid and well-directed fire, lasting about fifteen minutes, succeeded in silencing this battery', 'round and duration'),
               S('R181', 'was placed near the left of our corps line about 3 p. m., andT became immediately engaged with artillery and infantry in its direct front', 'start corroborated (Randolph)')],
      note='Battery K, 4th US (Seeley, then James). A second fire at about 5.30 p. m. and a fire at daybreak on 3 July are printed without an end (registered gaps, EG-GUN-03).'),
    W('GW-1NJB-2JUL-1500', ['us-3c-art-1njb'], 2, (15, 0), (18, 30), rounds=['shell', 'case shot'], start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "About 3 p. m. ... a rebel battery ... opened fire on my position, and I was ordered ... to go back and attack the battery. This I did, using shell and case shot"',
      end_basis='LOWER BOUND (E4): "About 6.30 p. m. ... I began firing canister": the report still has the battery firing then and prints no stop (the retirement has no clock); the fire may have run on',
      sources=[S('R182', 'Nothing more transpired until about 3 p. m. (at this time the battery was in line at the foot of the next slope, near the peach orchard), when a rebel battery, which had just been placed in position near a house on the Emmitsburg road, about 1,400 yards to our front, opened fire on my position, and I was ordered by you to go back and attack the battery. This I did, using shell and case shot', 'start and rounds (range 1,400 yd is the first battery\'s)'),
               S('R182', 'About 6.30 p. m. another of the enemy\'s columns commenced moving across my front, and distant about 350 yards, when I began firing canister', 'lower bound of the window (the canister at 350 yd)')],
      note='Battery B, 1st NJ (Clark). The 2 p. m. fire (6 or 7 rounds, "very slowly") is registered as a gap: no end is printed ("Nothing more transpired until about 3 p. m.").'),
    W('GW-4NY-2JUL-1430', ['us-3c-art-4ny'], 2, (14, 30), (14, 50), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "About 2.30 p. m. the enemy opened fire ... I was ordered ... to return their fire, which order i complied with" (the clock is of the enemy\'s opening)',
      end_basis='LOWER BOUND (E4): "Twenty minutes later I discovered ..." (he is still serving the guns then); no end is printed for the duel that follows ("lasting nearly twenty minutes" after an unclocked "Soon after")',
      sources=[S('R184', 'About 2.30 p. m. the enemy opened fire on my right and front from several guns, directing a portion of their fire upon my position. I was ordered by one of General Ward\'s aides\' to return their fire, which order i complied with. Twenty minutes later I discovered the enemy was endeavoring to get a section of light 12-pounder guns in position', 'start and the next clock')],
      note='Fourth New York Battery (Smith). Total expenditure 240 rounds on 2 July (the same report).'),
]
# ---------------------------------------------------------------------------------------------------------------------------------- Fifth Corps
W_5C = [
    W('GW-5USD-2JUL-1630', ['us-5c-art-5usd'], 2, (16, 30), NIGHT, start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "about 4.30 p. m., Battery D ... was moved ... and posted on an eminence ... Immediately upon taking up the position, the battery opened" (the clock is of the move)',
      end_basis='CONVENTION (E5): "kept up a continuous fire until dark": night = 20:04 (history/placement.mjs PERIODS, PDF B.2.2), a labelled convention, not a printed clock', sources=[
          S('R221', 'On the 2d instant, about 4.30 p. m., Battery D, Fifth U. S. Artillery, was moved to the left of the First Division about three-quarters of a mile, and posted on an eminence known as Rock Hill [Round Top]', 'start (the move)'),
          S('R221', 'Immediately upon taking up the position, the battery opened upon the enemy, who was engaging the First Division, completely enfilading the enemy\'s lines with marked effect. The battery kept up a continuous fire until dark', 'opening and end (dark)')],
      note='Battery D, 5th US (Hazlett, killed about an hour after the opening: "The battery had been engaged only about an hour when First Lieut. Charles E. Hazlett ... was shot in the head ... died at 8 p. m."; the guns went on under Rittenhouse).')]

# ---------------------------------------------------------------------------------------------------------------------------------- Artillery Reserve, the peach orchard (CF-GUN-PEACH-END)
C_PO = 'CF-GUN-PEACH-END'
MCG_RETIRE = S('R318', 'At about a quarter to 6 o\'clock the enemy\'s infantry gained possession of the woods immediately on the left of my line of batteries, and our infantry fell back both on our right and left, when great disorder ensued on both flanks of the line of batteries. At this period of the action, all of the batteries were exposed to a warm infantry fire from both flanks and front, whereupon I ordered them to retire 350 yards and renew their fire', 'McGilvery: the order to retire (about 17:45), after which the batteries renew their fire')
W_PO = [
    W('GW-5MA-2JUL-1600-own', ['us-art-reserve-mcgilvery-5ma'], 2, (16, 0), (17, 0), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "At 4 o\'clock I was ordered into action, and took position" (the clock is of the order)',
      end_basis='UPPER BOUND (E3): "Toward 5 o\'clock ... upon receiving the order from you, I limbered to the rear and retired": the fire stopped at or before 17:00',
      sources=[S('R319', 'At 4 o\'clock I was ordered into action, and took position on the right of Captain Bigelow and left of Captain Hart', 'start (the order)'), S('R319', 'Toward 5 o\'clock the enemy succeeded in forcing back our lines on our right and left, and the battery was subjected to a heavy musketry fire on both flanks. Accordingly, upon receiving the order from you, I limbered to the rear and retired', 'end')],
      note='Battery E, Massachusetts (Phillips). The battery then "came into battery by the side of the Sixth Maine Battery" and fired until its ammunition was spent: no clock.', conflict=C_PO, alt='own'),
    W('GW-5MA-2JUL-1600-mcgilvery', ['us-art-reserve-mcgilvery-5ma'], 2, (16, 0), (17, 45), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed (Phillips): "At 4 o\'clock I was ordered into action"; McGilvery prints only "at about 3.30 p. m." for the order to report to Sickles',
      end_basis='UPPER BOUND (E3): McGilvery orders the batteries to retire 350 yd "about a quarter to 6"; Phillips prints "toward 5 o\'clock"',
      sources=[S('R319', 'At 4 o\'clock I was ordered into action, and took position on the right of Captain Bigelow and left of Captain Hart', 'start (the order)'), MCG_RETIRE,
              S('R318', 'being in park at a central position near our line of battle, at about 3.30 p. m. on July 2, 1 received an order from yourself to report to General Sickles with one light 12-pounder and one rifled battery', 'McGilvery\'s order about 15:30 (OCR "1 received")')],
      note='McGilvery (First Volunteer Brigade) against Phillips: the retirement toward 5 o\'clock or about a quarter to 6.', conflict=C_PO, alt='mcgilvery'),
    W('GW-9MA-2JUL-1600-own', ['us-art-reserve-mcgilvery-9ma'], 2, (16, 0), None, dur=60, kind='intervals', rng=[1600, 1600], start_tier='inferred', end_tier='inferred', start_basis='printed: "Remained in park until 4 p. m., when ordered ... to move to the left ... Went in battery ... opened fire" (the clock is of the order)',
      end_basis='derived: the inferred start plus "After an hour\'s slow firing, the batteries fell back"',
      sources=[S('R320', 'Remained in park until 4 p. m., when ordered by Lieutenant-Colonel McGilvery to move to the left, to the support of General Sickles\' corps', 'start (the order)'), S('R320', 'opened fire upon the enemy\'s batteries, about 1,600 yards in front of us', 'range'), S('R320', 'After an hour\'s slow firing, the batteries fell back', 'duration')],
      note='Ninth Massachusetts Battery (Milton; Bigelow commanded). The layer places the battery at the park (EG-GUN-03): the window plays only where the record places the guns.', conflict=C_PO, alt='own'),
    W('GW-9MA-2JUL-1600-mcgilvery', ['us-art-reserve-mcgilvery-9ma'], 2, (16, 0), (17, 45), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed (Milton): "until 4 p. m., when ordered"',
      end_basis='UPPER BOUND (E3): McGilvery orders the batteries to retire 350 yd "about a quarter to 6" (Bigelow retired by prolonge, event GE-9MA-RETIRE)', sources=[S('R320', 'Remained in park until 4 p. m., when ordered by Lieutenant-Colonel McGilvery to move to the left, to the support of General Sickles\' corps', 'start (the order)'), MCG_RETIRE],
      note='McGilvery against Milton: after an hour\'s slow firing (17:00) or at about a quarter to 6.', conflict=C_PO, alt='mcgilvery'),
    W('GW-15NY-2JUL-1630-own', ['us-art-reserve-mcgilvery-15ny'], 2, (16, 30), (18, 30), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "ordered to take up our position, which we did, in a peach orchard ... at 4.30 p. m. We opened fire" (the clock is of taking the position)',
      end_basis='UPPER BOUND (E3): "We were then ordered to retire, which we did at 6.30 p. m."; the fire (shell, then canister) ran "until the infantry ... were driven back and the battery on our right had limbered up"',
      sources=[S('R322', 'On the 2d instant, we were ordered to take up our position, which we did, in a peach orchard on the left and center at 4.30 p. m. We opened fire upon a rebel battery which had taken up position about 1,100 yards directly in front of us', 'start and first range (1,100 yd; the canister that follows has no range)'),
               S('R322', 'We were then ordered to retire, which we did at 6.30 p. m.', 'end (the retirement)')],
      note='Fifteenth New York Battery (McMahon for Hart). The range 1,100 yd is of the first target only and is not attached to the window.', conflict=C_PO, alt='own'),
    W('GW-15NY-2JUL-1630-mcgilvery', ['us-art-reserve-mcgilvery-15ny'], 2, (16, 30), (17, 45), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed (McMahon): "at 4.30 p. m."', end_basis='UPPER BOUND (E3): McGilvery: "The Fifteenth New York Battery also retired from the field" after his order at about a quarter to 6',
      sources=[S('R322', 'On the 2d instant, we were ordered to take up our position, which we did, in a peach orchard on the left and center at 4.30 p. m. We opened fire upon a rebel battery which had taken up position about 1,100 yards directly in front of us', 'start'), MCG_RETIRE,
               S('R318', 'The Fifteenth New York Battery also retired from the field', 'the battery named')],
      note='McGilvery against McMahon: about a quarter to 6 or 6.30.', conflict=C_PO, alt='mcgilvery'),
    W('GW-PAC-2JUL-1700-own', ['us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf'], 2, (17, 0), (18, 0), start_tier='inferred', end_tier='inferred', start_basis='printed: "at about 5 p. m. [the date reads "^^ +iVo 9,1 instant" in the OCR: the 2d is read from "the action of the 2d instant" later in the report] ... I proceeded with my battery to the front, and took a position"',
      end_basis='derived: the inferred start plus "was engaged with the enemy\'s infantry and artillery for about one hour"',
      sources=[S('R323', 'I would most respectfully report that at about 5 p. m.', 'start (the date of this sentence is OCR-damaged)'), S('R323', 'was engaged with the enemy\'s infantry and artillery for about one hour, when the enemy advanced and drove back our infantry supports', 'duration'),
               S('R323', 'under a heavy musketry fire (in action of the 2d instant)', 'the date of the action')],
      note='Batteries C and F, Pennsylvania (Thompson), one report for both: both roster batteries carry the window. Two guns faced west, four south.', conflict=C_PO, alt='own'),
    W('GW-PAC-2JUL-1700-mcgilvery', ['us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf'], 2, (17, 0), (17, 45), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed (Thompson): "at about 5 p. m."', end_basis='UPPER BOUND (E3): McGilvery orders all batteries to retire at about a quarter to 6; Thompson leaves a piece "while retiring"',
      sources=[S('R323', 'I would most respectfully report that at about 5 p. m.', 'start'), MCG_RETIRE], note='McGilvery against Thompson: about 17:45 or after one hour (18:00).', conflict=C_PO, alt='mcgilvery'),
    W('GW-6ME-2JUL-1800-dow', ['us-art-reserve-fitzhugh-6me'], 2, (18, 0), (19, 30), start_tier='inferred', end_tier='inferred', start_basis='derived: the printed relief at 7.30 p. m. less "in action altogether about one hour and a half"; the order to report is printed "about 6 p. m."',
      end_basis='printed: "At 7.80 p. m. I was relieved by Major McGilvery" (OCR 7.80; 7.30 is read, a minute count above 59 cannot be a clock); "about 7 o\'clock when the enemy retired"',
      sources=[S('R331', 'I received orders from General Tyler, through Lieutenant Blucher, to report to General Sickles\' (Third) corps, on the left center, about 6 p. m. 2d instant', 'the order'), S('R331', 'It was about 7 o\'clock when the enemy retired, and I was in action altogether about one hour and a half', 'duration'),
               S('R331', 'I was relieved by Major McGilvery, who placed Seeley\'s battery, under command of Lieutenant James, in my position', 'the relief (clock "7.80" in the OCR)')],
      note='Sixth Maine Battery (Dow). McGilvery prints that Dow reported "just before sundown" and fired until about 8 o\'clock (alternative below).', conflict='CF-GUN-6ME-2JUL', alt='dow', ocr='7.80 read as 7.30'),
    W('GW-6ME-2JUL-1930-mcgilvery', ['us-art-reserve-fitzhugh-6me'], 2, DUSK, (20, 0), start_tier='plausible-procedural', end_tier='documented', start_basis='UPPER BOUND (E5): "As soon as the Sixth Maine Battery reported, which was just before sundown": sunset 19:32 (history/placement.mjs PERIODS)',
      end_basis='printed: "kept up a well-directed fire upon the enemy\'s lines untu they had ceased firing, which was about 8 o\'clock" (OCR "untu")',
      sources=[S('R318', 'As soon as the Sixth Maine Battery reported, which was just before sundown, I ordered canister to be used on the low bushes in front', 'start'), S('R318', 'Lieutenant Dow, with the Sixth Maine and one section of the Fifth Massachusetts, Captain Phillips, remained in position, and kept up a well-directed fire upon the enemy\'s lines untu they had ceased firing, which was about 8 o\'clock', 'end')],
      note='McGilvery against Dow: the battery in action from about sundown to 20:00, where Dow prints 18:00 to 19:30.', conflict='CF-GUN-6ME-2JUL', alt='mcgilvery'),
    W('GW-1NYG-2JUL-1500', ['us-art-reserve-fitzhugh-1nyg'], 2, (15, 0), (17, 30), start_tier='documented', end_tier='documented', start_basis='derived: the printed relief at 5.30 p. m. less "engaged for two and alialf hours" (OCR); the order to move up is printed "3 p. m."', end_basis='printed: "at 5.30 p. m. I was relieved by Battery I, Fifth U.S. Artillery"',
      sources=[S('R334', 'I remained there until 3 p. m. , when Captain Randolph, chief of artillery Third Army Corps, ordered me to move forward about 800 yards, take position in a thick peach orchard, and engage the enemy\'s batteries at a distance of 850 yards', 'the order, 3 p. m.'),
               S('R334', 'After having been engaged for two and alialf hours, at 5.30 p. m. I was relieved by Battery I, Fifth U.S. Artillery', 'duration and end (OCR "alialf")')],
      note='Battery G, 1st NY (Ames). Spherical case and shell, then solid shot as ammunition ran low. The order named a distance of 850 yd; the flank battery stood 500 yd off.'),
    W('GW-5NY-2JUL-1700', ['us-art-reserve-taft-5ny'], 2, (17, 0), NIGHT, start_tier='documented', end_tier='plausible-procedural', start_basis='printed: "At 5 p. m. took position in the cemetery, and engaged a battery"',
      end_basis='CONVENTION (E5): "firing until too dark to be effective": night = 20:04 (history/placement.mjs PERIODS), a labelled convention',
      sources=[S('R325', 'At 5 p. m. took position in the cemetery, and engaged a battery on the north of the cemetery with four guns, and one west with two guns, also firing at the enemy\'s infantry to the west, at times with good effect, firing until too dark to be effective', 'window')],
      note='Fifth New York Battery (Taft): four guns north, two west (all six).'),
    W('GW-5NY-3JUL-0800', ['us-art-reserve-taft-5ny'], 3, (8, 0), (10, 0), kind='intervals', start_tier='inferred', end_tier='documented', start_basis='printed: "the enemy opened fire about 8 a. m. I returned it": the return follows the enemy\'s opening (inferred)', end_basis='printed: "at intervals until about 10 a. m."',
      sources=[S('R325', 'the enemy opened fire about 8 a. m. I returned it at intervals until about 10 a. m.', 'window')], note='"At intervals" prints no rate: the cadence is the product\'s own (plausible-procedural).'),
    W('GW-5NY-3JUL-1330', ['us-art-reserve-taft-5ny'], 3, (13, 30), (18, 0), start_tier='inferred', end_tier='documented', start_basis='printed: "The enemy opened fire again about 1.30 p. m., which was returned by my battery"', end_basis='printed: "until the close of the engagement, about 6 p. m."', partial='Taft prints that from 3 p. m. only the three guns of the westward section fired, from 4 p. m. those three guns; one gun burst at the muzzle: the battery did not fire whole to 18:00',
      sources=[S('R325', 'The enemy opened fire again about 1.30 p. m., which was returned by my battery', 'start'), S('R325', 'and at 4 p. m. those three guns relieved the section firing westward, and remained firing on the enemy\'s artillery and infantry until the close of the engagement, about 6 p. m.', 'end (three guns)')],
      note='Recorded, not played: the layer serves a battery whole.'),
]
# ---------------------------------------------------------------------------------------------------------------------------------- Rigby's Maryland A, 3 July (CF-GUN-RIGBY-3JUL)
C_RIG = 'CF-GUN-RIGBY-3JUL'
W_RIG = [
    W('GW-MDA-3JUL-daylight-rigby', ['us-art-reserve-fitzhugh-mda'], 3, ('daylight', 3), None, dur=180, kind='intervals', start_tier='inferred', end_tier='inferred', start_basis='printed: "At daylight on the morning of the 3d, I commenced shelling the woods" (Tyler: "At daylight on July 3, Captain Rigby\'s battery ... opened fire, by direction of Major-General Slocum"): the civil dawn of 3 July from the app\'s ephemeris',
      end_basis='derived from the convention start plus "continued firing slowly for about three hours"',
      sources=[S('R332', 'At daylight on the morning of the 3d, I commenced shelling the woods in my front, and continued firing slowly for about three hours', 'window (Rigby)'), S('R315', 'At daylight on July 3, Captain Rigby\'s battery (A, First Maryland Artillery) opened fire, by direction of Major-General Slocum, upon the troops across Rock Creek moving on our right', 'start corroborated (Tyler)')],
      note='Battery A, Maryland (Rigby): 211 rounds in all (41 Schenkl percussion shell, 170 Hotchkiss shell). Daylight is a convention (civil dawn), not a printed clock.', conflict=C_RIG, alt='rigby'),
    W('GW-MDA-3JUL-0530-hunt', ['us-art-reserve-fitzhugh-mda'], 3, (5, 30), (10, 0), kind='intervals', start_tier='inferred', end_tier='documented', start_basis='printed (Hunt): "Soon after daylight, Rigby\'s battery ... was also placed on the hill, and at 5.30 a. m. all the batteries opened": Rigby\'s battery is among "all" (inferred)', end_basis='printed: "continued firing at intervals until 10 a. m."',
      sources=[S('R028', 'Soon after daylight, Rigby\'s battery (A, Maryland, six 3-inch) was also T)laced on the hill, and at 5.30 a. m. all the tiatteries opened, and continued firing at intervals until 10 a. m.', 'window (Hunt; OCR "T)laced", "tiatteries")')],
      note='Hunt (chief of artillery) puts Rigby\'s fire with the general fire from 5.30 to 10; Rigby prints daylight and about three hours.', conflict=C_RIG, alt='hunt'),
]
# ---------------------------------------------------------------------------------------------------------------------------------- Confederate
C_AND = 'CF-GUN-ANDREWS-2JUL'
W_CS = [
    W('GW-ALEX-BATH-2JUL-1600', ['cs-1c-res-art-alexander-bath'], 2, (16, 0), (16, 30), rng=[500, 500], rounds=['canister', 'spherical case'], start_tier='documented', end_tier='documented', start_basis='printed: "about 4 p. m. I placed four batteries ... in action" (Alexander); "About 4 p.m. I was ordered into position" (Taylor)',
      end_basis='derived: the printed start plus "After a spirited engagement of a half hour"; Taylor: "until our infantry ... began their charge"',
      sources=[S('R464', 'about 4 p. m. I placed four batteries (those of Captains [George V.J Moody, [W. W.] Parker, [0. TB.] Taylor, and [A. B.] Rhett', 'start (OCR of the names kept)'), S('R464', 'in action against a heavy artillery and infantry force of the enemy, about 500 yards distant, in a peach orchard on the Emmitsburg pike. After a spirited engagement of a half hour', 'range and duration'),
               S('R465', 'About 4 p.m. I was ordered into position within 500 yards of the enemy\'s batteries, and to dislodge them, if possible, from a commanding position wliich they held. I opened upon the batteries with my four Napoleons, firing canister and spherical case until our infantry, who were present, began their charge', 'Taylor\'s own report: start, range and rounds')],
      note='Bath battery (Capt. O. B. Taylor, four Napoleons), Alexander\'s battalion, peach orchard, 2 July.'),
    W('GW-ALEX-MADISONLA-2JUL-1600', ['cs-1c-res-art-alexander-madisonla'], 2, (16, 0), (16, 30), rng=[500, 500], start_tier='documented', end_tier='documented', start_basis='printed: "about 4 p. m. I placed four batteries (those of Captains Moody, Parker, Taylor and Rhett) ... in action" (Alexander names Moody\'s battery, the Madison Light Artillery)',
      end_basis='derived: the printed start plus "After a spirited engagement of a half hour"',
      sources=[S('R464', 'about 4 p. m. I placed four batteries (those of Captains [George V.J Moody, [W. W.] Parker, [0. TB.] Taylor, and [A. B.] Rhett', 'start (OCR of the names kept)'), S('R464', 'in action against a heavy artillery and infantry force of the enemy, about 500 yards distant, in a peach orchard on the Emmitsburg pike. After a spirited engagement of a half hour', 'range and duration')],
      note='Madison Light Artillery (Capt. G. V. Moody), Alexander\'s battalion. Moody made no report that was found; the clock is Alexander\'s for the four batteries.'),
    W('GW-WASH-3JUL-signal-1pm', ['cs-1c-res-art-washington'], 3, (13, 0), (13, 30), start_tier='documented', end_tier='plausible-procedural', start_basis='printed: "Between 1 and 2 p. m. you ordered me to give the signal for opening along the entire line": the printed RANGE; its earlier end (1 p. m.)',
      end_basis='LOWER BOUND (E4): "About thirty minutes after the signal guns had been fired, our infantry moved forward": the battalion was still firing then; the fire ran on (the advance, the guns that ran out of ammunition)',
      partial='Eshleman prints eight Napoleons and two 12-pounder howitzers, the howitzers "held in reserve": eight of ten pieces opened at the signal',
      play={'select': 'type', 'type_id': 'napoleon_12pdr_m1857', 'count': 8, 'of': 10, 'tier': 'documented', 'basis': 'Eshleman prints "eight Napoleon guns and two 12-pounder howitzers" and the two howitzers "were held in reserve": the pieces of the Napoleon type serve, the howitzers do not (the report names the type, not the position of each piece in the line)'},
      sources=[S('R466', '1 and 2 p. m. you ordered me to give the signal for opening along the entire', 'start (a range of an hour; the OCR of the word before it, Between, is garbled)'), S('R466', 'Ahout thirty minutes after the signal guns had been fired, our infantry moved forward over the plateau in our front', 'lower bound (OCR "Ahout")')],
      note='Washington Artillery Battalion (Eshleman), the signal guns of the cannonade of 3 July. Played for the eight Napoleons the report names (DEC-CIN16-VISUAL-14); the two howitzers held in reserve do not serve.', conflict='CF-GUN-WASH-3JUL', alt='one_pm'),
    W('GW-WASH-3JUL-signal-2pm', ['cs-1c-res-art-washington'], 3, (14, 0), (14, 30), start_tier='documented', end_tier='plausible-procedural', start_basis='printed: "Between 1 and 2 p. m. ...": the printed RANGE; its later end (2 p. m.)', end_basis='LOWER BOUND (E4): thirty minutes after the signal the infantry moved forward',
      partial='Eight of ten pieces (the two howitzers were held in reserve)',
      play={'select': 'type', 'type_id': 'napoleon_12pdr_m1857', 'count': 8, 'of': 10, 'tier': 'documented', 'basis': 'Eshleman prints "eight Napoleon guns and two 12-pounder howitzers" and the two howitzers "were held in reserve": the pieces of the Napoleon type serve, the howitzers do not (the report names the type, not the position of each piece in the line)'},
      sources=[S('R466', '1 and 2 p. m. you ordered me to give the signal for opening along the entire', 'start (a range of an hour; the OCR of the word before is "Bet\\\\\'(_-en")'), S('R466', 'Ahout thirty minutes after the signal guns had been fired, our infantry moved forward over the plateau in our front', 'lower bound (OCR "Ahout")')],
      note='The other end of the printed range. Played for the eight Napoleons the report names (DEC-CIN16-VISUAL-14).', conflict='CF-GUN-WASH-3JUL', alt='two_pm'),
    W('GW-ANDREWS-2JUL-1600-brown', ['cs-2c-johnson-andrews'], 2, (16, 0), DUSK, start_tier='inferred', end_tier='plausible-procedural', start_basis='printed (Brown): "On the 2d, about 4 o\'clock, a heavy fire was opened upon the enemy\'s line from Andrews\' battalion"; the meridian is not printed (p. m. read from the context); Andrews\' own report has the hour OCR-damaged ("About -1 o\'clock")',
      end_basis='CONVENTION (E5): Andrews: "sustained ... until near night"; Ewell: the artillery firing "ceased ... just before sundown": sunset 19:32 (history/placement.mjs PERIODS)',
      sources=[S('R468', 'On the 2d, about 4 o\'clock, a heavy fire was opened upon the enemy\'s line from Andrews\' battalion (under Major [J. W. ] Latimer), on our extreme left', 'start (Brown, chief of artillery of the corps)'), S('R505', 'This unequal contest was sustained by both the officers and men with great fortitude until near night', 'end (Andrews)'),
               S('R467', 'Immediately after the artillery tiring ceased, wliich was just before sundown', 'end (Ewell; OCR "tiring", "wliich")')],
      note='Andrews\' battalion under Latimer (Benner\'s Hill). Most guns were withdrawn earlier; four were left (Andrews): the end is the last artillery fire.', conflict=C_AND, alt='brown', ocr='the hour of R505 is OCR "-1 o\'clock"'),
    W('GW-ANDREWS-2JUL-1700-ewell', ['cs-2c-johnson-andrews'], 2, (17, 0), None, dur=60, start_tier='documented', end_tier='documented', start_basis='printed: "about 5 p. m. , when General Longstreet\'s guns opened. General Johnson commenced a heavy cannonade from Andrews\' battalion and [Archibald] Graham\'s battery"',
      end_basis='derived: the printed start plus "After an hour\'s firing", when Latimer withdrew all but one battery',
      sources=[S('R467', 'General Johnson commenced a heavy cannonade from Andrews\' battalion and [Archibald] Graham\'s battery', 'start battery (Ewell)'), S('R467', 'and about 5 p. m. , when General Longstreet\'s guns', 'start clock (the OCR has "oi^ened" after it)'), S('R467', 'After an hour\'s firing, finding that', 'duration (OCR "liis" follows)')],
      note='Ewell (corps commander): about 5 p. m., an hour. Brown and Andrews print about 4 o\'clock and until near night.', conflict=C_AND, alt='ewell'),
]

# the windows in the order they are written (the first two keep their indexes: the XII Corps windows of commit 6635230b)
ALL = XII_ALTS + C1_WINDOWS + [W_1PAB_MORNING] + W_3C + W_5C + W_PO + W_RIG + W_CS


# ---------------------------------------------------------------------------------------------------------------------------------- the Great Cannonade, 3 July (DEC-CIN16-VISUAL-14)
# Windows built ONLY from the words the reports print (rules S1-S4 / E1-E6 above): every unit named here is a battery of the layer whose gun count is drawn; a battalion whose guns the layer does not draw has no pieces to play
# and is listed under GAPS (kind 'no_guns_drawn') with the clock its report prints. The two alternatives of the signal are the clocks the reports print for it (CF-GUN-WASH-3JUL): about 1 p. m. (Lee, Pendleton, Cabell,
# Walker, Eshleman's earlier end) and about 2 p. m. (Longstreet, Eshleman's later end); the Union side's two ends are CF-GUN-UNION-CANNON-END. None is picked.
# `play` = which pieces of a battery the window plays: select 'type' (the type the report prints, matched on the layer's type list) or 'count_first' (the report prints the number and not which pieces: a STAND-IN, plausible-procedural).
C_UEND = 'CF-GUN-UNION-CANNON-END'
S_LEE = S('R426', 'About 1 p. m., at a given signal, a heavy cannonade was opened, and continued for about two hours with marked effect', 'the signal at about 1 p. m. and the length of the cannonade (Lee, the army\'s report): the advance of the infantry follows it')
S_LS = S('R430', 'All of the batteries of the First and Third Corps, and some of those of the Second, were put into the best positions', 'the batteries named: First and Third Corps (Longstreet)')
S_LS2 = S('R430', 'About 2 p. m. General Pickett, who had been charged with the duty of arranging the lines behind our batteries, reported that the troops were in order', 'the clock of the order to open (Longstreet): about 2 p. m.')
S_LS3 = S('R430', 'Colonel Walton was ordered to open the batteries. The signal guns were fired, and all the batteries opened very handsomely', 'the signal guns fired and all the batteries opened (Longstreet)')
S_SIG = S('R466', '1 and 2 p. m. you ordered me to give the signal for opening along the entire', 'the signal: a range of an hour (Eshleman; OCR garbles the word before it)')
S_THIRTY = S('R466', 'Ahout thirty minutes after the signal guns had been fired, our infantry moved forward over the plateau in our front', 'lower bound (OCR "Ahout")')
S_TAYLOR = S('R466', 'Captain Taylor, on my right, and Major Dearing, on my left, at this juncture ran out of ammunition and withdrew', 'Taylor (the Bath battery) was in the line at the signal and ran out of ammunition after the infantry moved: the fire ran at least to the thirty minutes (Eshleman)')
S_TAYLOR2 = S('R465', 'I remained in this position until after the heavy cannonade of the 3d', 'Taylor\'s own report: the battery stood in its position through the cannonade (no clock)')
S_WALKER = S('R535', 'kept up an incessant fire from about 1 j). m. to the time of the advance of the infantry', 'the clock of the fire of the Third Corps battalions (Walker, chief of artillery of the corps; OCR "j)." for "p.")')
S_WALKER2 = S('R535', 'the battalions f)f Pegram, ^Mcintosh, Lane, and a part of Garnett\'s battalion, under Major Richardson, were put in position', 'the battalions named (OCR kept); Poague\'s "later in the day"')
S_CAB = S('R435', 'The fire of the artillery was opened about 1 p. m. For over two hours the cannonading on both sides was almost continuous and incessant', 'the clock of the fire (Cabell: about 1 p. m., over two hours)')
S_CAB2 = S('R435', 'The artillery ceased firing, and a part of Pickett\'s division passed over the ground occupied by these batteries', 'the end of the fire (no clock): Pickett\'s division passes')
S_HUNT_END = S('R028', 'About 2. 30 p. m. , finding our ammunition running low and that it was very unsafe to bring up loads of it', 'the clock of the order to stop (Hunt; OCR spacing kept)')
S_HUNT_END2 = S('R028', 'I directed that the fire should be gradually stopped, which was done', 'the order to stop the fire of the line (Hunt, chief of artillery)')
S_MCG = [S('R318', 'At about 12.30 o\'clock the enemy opened a terrific fire upon our lines with at least one hundred and forty guns', 'the enemy\'s opening (McGilvery): 12.30'),
         S('R318', 'After the enemyhad fired about one hour and a half, and expended at least 10,000 rounds of ammunition', 'the interval before the battery\'s own slow fire (OCR "enemyhad")'),
         S('R318', 'a slow, well-directed fire from all the guns under my command was concentrated upon single batteries of the enemy', 'the fire of all his guns (McGilvery): 12.30 plus about an hour and a half')]
S_MCG3 = S('R318', 'At about 3 p. m. a line of battle of about 3,000 or 4,000 men appeared, advancing directly upon our front, which was completely broken up and scattered by our fire', 'the fire is still going at about 3 p. m.: lower bound')
MCG_BASIS = 'derived: the enemy opened "at about 12.30 o\'clock" and the slow fire of "all the guns under my command" followed "after the enemy had fired about one hour and a half": about 14:00 (two "about" clocks of one report; the unit is on his list of guns)'
MCG_LOWER = 'LOWER BOUND (E4): "At about 3 p. m." his line is still firing ("broken up and scattered by our fire"); nothing is printed after it; the window ends there'
HUNT_UPPER = 'UPPER BOUND (E3): "About 2.30 p. m. ... I directed that the fire should be gradually stopped, which was done" (Hunt, chief of artillery): the fire of the line ends there, the stop being gradual'
END_ALT = ' Alternatives: Hunt (14:30) and the brigade commander\'s own report; none is picked (rule range_end).'


def mcg(uid, short, qs, role):
    note = 'The brigade commander\'s report (McGilvery R318) names ' + role + ' on his line of 39 guns and fires "all the guns under my command" from about 14:00. The unit has no report of its own for the cannonade (or it is quoted); the pieces are the layer\'s present pieces (guns-by-date): none is chosen.' + END_ALT
    return [W('GW-%s-3JUL-1400-own' % short, [uid], 3, (14, 0), (15, 0), start_tier='inferred', end_tier='plausible-procedural', start_basis=MCG_BASIS, end_basis=MCG_LOWER, sources=S_MCG + [S_MCG3] + qs, note=note, conflict=C_UEND, alt='own'),
            W('GW-%s-3JUL-1400-hunt' % short, [uid], 3, (14, 0), (14, 30), start_tier='inferred', end_tier='plausible-procedural', start_basis=MCG_BASIS, end_basis=HUNT_UPPER, sources=S_MCG + [S_HUNT_END, S_HUNT_END2] + qs, note=note, conflict=C_UEND, alt='hunt')]


def sig(wid, uid, frm_a, to_a, frm_b, to_b, start_tier_a, start_basis_a, end_tier, end_basis, srcs_a, srcs_b, note, play=None, end_tier_b=None, end_basis_b=None):
    return [W(wid + '-1pm', [uid], 3, frm_a, to_a, start_tier=start_tier_a, end_tier=end_tier, start_basis=start_basis_a, end_basis=end_basis, sources=srcs_a, note=note, conflict='CF-GUN-WASH-3JUL', alt='one_pm', play=play),
            W(wid + '-2pm', [uid], 3, frm_b, to_b, start_tier='inferred', end_tier=end_tier_b or end_tier, start_basis='printed (Longstreet): "About 2 p. m. ... Colonel Walton was ordered to open the batteries. The signal guns were fired, and all the batteries opened": the batteries of the First and Third Corps (the unit is of one of them: inferred)',
              end_basis=end_basis_b or end_basis, sources=srcs_b, note=note, conflict='CF-GUN-WASH-3JUL', alt='two_pm', play=play)]


END_ADV = 'inferred: the fire is printed as ending at "the advance of the infantry" (Walker) / "The artillery ceased firing, and a part of Pickett\'s division passed over the ground" (Cabell); Lee prints the cannonade "about two hours" after about 1 p. m.: 15:00. Eshleman (about 30 minutes after the signal) and Alexander print earlier clocks for the advance (C-030); that axis is carried in C-030 and not here'
W_CAN = []
# Bath battery (Taylor, four Napoleons): the signal's alternatives; the window is the lower bound of the Washington windows (the same sentence of Eshleman)
W_CAN += sig('GW-BATH-3JUL-signal', 'cs-1c-res-art-alexander-bath', (13, 0), (13, 30), (14, 0), (14, 30), 'inferred',
             'printed (Eshleman): the signal was ordered "Between 1 and 2 p. m. ... for opening along the entire line" and "all the battalions along the line" opened with the Washington guns; Taylor (the Bath battery) stood on Eshleman\'s right (the earlier end 13:00; inferred for this battery)',
             'plausible-procedural', 'LOWER BOUND (E4): Eshleman: thirty minutes after the signal the infantry moved forward and Taylor "at this juncture ran out of ammunition and withdrew": the battery was firing at least that long; the end is not printed',
             [S_SIG, S_THIRTY, S_TAYLOR, S_TAYLOR2], [S_SIG, S_LS, S_LS2, S_LS3, S_THIRTY, S_TAYLOR, S_TAYLOR2],
             'Bath battery (Capt. O. B. Taylor, four Napoleons), Alexander\'s battalion, on the right of the Washington Artillery near the peach orchard. No clock of its own for the cannonade is printed: Eshleman\'s signal and the thirty minutes are the words. The four guns are the whole battery.')
# Cabell's battalion (15 pieces): one report; its own clock and the end printed as an event
W_CAN += sig('GW-CABELL-3JUL-cannonade', 'cs-1c-mclaws-cabell', (13, 0), (15, 0), (14, 0), (15, 0), 'documented',
             'printed: "The fire of the artillery was opened about 1 p. m." (Cabell)',
             'inferred', 'derived: "For over two hours the cannonading ... almost continuous and incessant" (a lower bound of the length) and the end event "The artillery ceased firing, and a part of Pickett\'s division passed over the ground": 15:00 (Lee: about two hours after about 1 p. m.)',
             [S_CAB, S_CAB2, S_LEE], [S_CAB, S_CAB2, S_LEE, S_LS, S_LS2, S_LS3],
             'Cabell\'s battalion (the layer draws 15 pieces, the types of the table open): the report names Carlton\'s battery and a section of McCarthy\'s (two Napoleons) in the line opposite the cemetery and the sections of Payne, Anderson and Furlong on the advanced line; it does not say which pieces fire at which minute. The layer plays its present pieces (stand-in selection, plausible-procedural). The placement clause of 2 July (AC-24, serve_guns from 16:00 with no end) no longer decides for this battalion: its windows decide (K9).',
             play={'select': 'all_present', 'tier': 'plausible-procedural', 'basis': 'Cabell names the batteries in action and the clock, not each piece (his battalion\'s pieces are drawn undated, types open): every piece the layer shows present serves; no piece is chosen.'},
             end_tier_b='inferred')
# the Third Corps battalions: Walker's clock for the battalions he names
WALK_START = 'printed (Walker, chief of artillery of the Third Corps): the battalions "kept up an incessant fire from about 1 p. m."; the report of the battalion itself prints no clock (inferred for this battalion)'
for uid, short, note, play, extra in [
    ('cs-3c-res-art-mcintosh', 'McINTOSH', 'McIntosh\'s battalion (15 pieces): his own report prints "Previous to the charge of our men, a general fire of artillery commenced on the right, and extended along the left" and no clock; Walker prints the clock for the battalions he names. The layer plays its present pieces.',
     {'select': 'all_present', 'tier': 'plausible-procedural', 'basis': 'Walker and McIntosh name the battalion and the time, not each piece: every piece the layer shows present serves; no piece is chosen.'}, [S('R563', 'Previous to the charge of our men. a general fire of artillery commenced on the right, and extended along the left', 'the battalion fires in the general fire before the charge (McIntosh; no clock)')]),
]:
    W_CAN += sig('GW-%s-3JUL-cannonade' % short, uid, (13, 0), (15, 0), (14, 0), (15, 0), 'inferred', WALK_START, 'inferred', END_ADV,
                 [S_WALKER, S_WALKER2, S_LEE] + extra, [S_WALKER, S_WALKER2, S_LEE, S_LS, S_LS2, S_LS3] + extra, note, play=play)
# DEC-RECON-ROSTER-3: Cutts' and Poague's battalions are formations of batteries now (the roster holds the Sumter companies and Poague's four batteries), so the stand-in of ten pieces that the reports of Lane and Poague gave the battalion
# (count_first 10 of 17, 10 of 16) is re-read for each battery from the words of the two reports. Where a report names the pieces of a battery the window plays exactly those; where it prints a number for two batteries together the number is
# divided by the rule of the gun lane (evenly, the remainder to the first by unit id) and marked plausible-procedural; a battery of which the report does not say where it stood on the 3d has no window and a gap of its own.
S_LANE_WINGFIELD = S('R548', 'Wingfield, consisting of two 20-pounder Parrotts and three', "Wingfield's battery at the position: two 20-pounder Parrotts and three 3-inch navy Parrotts (Lane; the text layer prints \":)-inch\" for \"3-inch\", read on the scan, p. 635)")
S_LANE_ROSS = S('R548', 'embracing three 10-pounder Parrotts, one', "the five pieces of Ross' battery at the position: three 10-pounder Parrotts, one 3-inch navy Parrott and one Napoleon (Lane; the howitzer of Ross' battery was sent to Wilcox)")
S_LANE_PART = S('R548', 'With these guns immediately under my command, I took part in the actions of the 2d and', 'the pieces at the position took part in the actions of the 2d and 3d (Lane; OCR ";3d")')
S_POAGUE_GENERAL = S('R562', 'In the general engagement that occurred about the middle of the day, the battalion participated', 'the battalion participates in the general engagement (Poague: "about the middle of the day", no clock)')
S_POAGUE_TEN = S('R562', 'at last succeeded in getting ten of my guns into position. The balance (six howitzers) were kept a short distance in rear', 'ten guns in position, six howitzers in rear')
S_POAGUE_NOSERVICE = S('R562', 'I got no service out of those useless guns', 'the six howitzers fire no shot')
S_POAGUE_LEFT = S('R562', 'three rifles and two Napoleons were posted on the left of Anderson\'s division', 'the left position: three rifles and two Napoleons')
S_POAGUE_WG = S('R562', 'and two of Graham\'s guns, was placed in charge of Captain [James W.] Wyatt', 'that part of the battalion: three of Wyatt\'s and two of Graham\'s guns, in charge of Captain Wyatt (the OCR prints "Wyatfs")')
S_POAGUE_WARD = S('R562', 'Captain [George] Ward was directed to superintend the guns of his own and of Brooke\'s battery', 'the right position: Ward\'s own guns and Brooke\'s, under Captain Ward')
S_POAGUE_FIVE = S('R562', 'five Napoleons were placed', 'the right position: five Napoleons (for Ward\'s and Brooke\'s batteries together)')
_BAT = [
    ('cs-3c-anderson-cutts-coa', 'CUTTS-ROSS', "Sumter Battalion, Company A (Capt. Ross), Lane's report: the five pieces \"remaining\" of Ross' battery (three 10-pounder Parrotts, one 3-inch navy Parrott, one Napoleon) went into position with Lane east of the town, fronting Cemetery Hill, and \"took part in the actions of the 2d and 3d\"; the sixth piece, one howitzer, had been sent to Wilcox on the morning of 2 July. The pieces that are not howitzers play.",
     {'select': 'type_not', 'type_id': '12pdr_howitzer', 'tier': 'plausible-procedural', 'basis': "Lane prints that the five remaining pieces of Ross' battery (three 10-pounder Parrotts, one 3-inch navy Parrott, one Napoleon) were at the position and that one howitzer of the battery was sent to Wilcox: the pieces that serve are the pieces that are not howitzers (the howitzer is the sixth piece of the battery's six; its pounds are illegible in the text layer and read 12 on the scan)."},
     [S_LANE_ROSS, S_LANE_PART]),
    ('cs-3c-anderson-cutts-coc', 'CUTTS-WINGFIELD', "Sumter Battalion, Company C (Capt. Wingfield), Lane's report: the battery (two 20-pounder Parrotts and three 3-inch navy Parrotts, five pieces) went into position with Lane east of the town, fronting Cemetery Hill, and \"took part in the actions of the 2d and 3d\". Every piece of the battery plays.",
     {'select': 'all_present', 'tier': 'plausible-procedural', 'basis': "Lane prints the whole battery (two 20-pounder Parrotts and three 3-inch navy Parrotts) at the position: every piece the layer shows present serves; no piece is chosen."},
     [S_LANE_WINGFIELD, S_LANE_PART]),
    ('cs-3c-pender-poague-albemarle', 'POAGUE-WYATT', "Albemarle Artillery (Capt. Wyatt), Poague's report: three of Wyatt's guns were in the left position (three rifles and two Napoleons with two of Graham's guns) and Poague prints that \"the battalion participated\" in the general engagement of the middle of the day; Walker prints the clock. Three pieces play (a stand-in: the types are open in the layer).",
     {'select': 'count_first', 'count': 3, 'of': 4, 'tier': 'plausible-procedural', 'basis': "Poague prints three of Wyatt's guns in position (the rest of the battalion's sixteen are six howitzers kept in rear, which fired no shot): three pieces play, the first three by number stand in (plausible-procedural); the battery's own total is a share (EG-RECON-ROSTER-5), not a printed figure."},
     [S_POAGUE_GENERAL, S_POAGUE_WG, S_POAGUE_LEFT, S_POAGUE_NOSERVICE]),
    ('cs-3c-pender-poague-charlottenc', 'POAGUE-GRAHAM', "Charlotte Artillery (Capt. Graham), Poague's report: two of Graham's guns were in the left position, in charge of Captain Wyatt, and the battalion \"participated\" in the general engagement of the middle of the day; Walker prints the clock. Two pieces play (a stand-in).",
     {'select': 'count_first', 'count': 2, 'of': 4, 'tier': 'plausible-procedural', 'basis': "Poague prints two of Graham's guns in position (in charge of Wyatt): two pieces play, the first two by number stand in (plausible-procedural); the battery's own total is a share (EG-RECON-ROSTER-5), not a printed figure."},
     [S_POAGUE_GENERAL, S_POAGUE_WG, S_POAGUE_LEFT, S_POAGUE_NOSERVICE]),
    ('cs-3c-pender-poague-brooke', 'POAGUE-BROOKE', "Virginia Battery (Capt. Brooke), Poague's report: five Napoleons stood in the right position, for Ward's battery and Brooke's together (\"the guns of his own and of Brooke's battery\", under Captain Ward); the report does not divide the five. The five are divided 3 and 2 by the rule of the gun lane (the remainder to the first by unit id).",
     {'select': 'count_first', 'count': 3, 'of': 4, 'tier': 'plausible-procedural', 'basis': "Poague prints five Napoleons for the batteries of Ward and Brooke together and not how many are Brooke's: the five are divided evenly, the remainder to the first by unit id (Brooke 3, Ward 2), the first three pieces by number stand in (plausible-procedural)."},
     [S_POAGUE_GENERAL, S_POAGUE_WARD, S_POAGUE_FIVE, S_POAGUE_NOSERVICE]),
    ('cs-3c-pender-poague-madisonms', 'POAGUE-WARD', "Madison Light Artillery (Capt. Ward), Poague's report: five Napoleons stood in the right position, for Ward's battery and Brooke's together, under Captain Ward; the report does not divide the five. The five are divided 3 and 2 by the rule of the gun lane (Brooke 3, Ward 2).",
     {'select': 'count_first', 'count': 2, 'of': 4, 'tier': 'plausible-procedural', 'basis': "Poague prints five Napoleons for the batteries of Ward and Brooke together and not how many are Ward's: the five are divided evenly, the remainder to the first by unit id (Brooke 3, Ward 2), the first two pieces by number stand in (plausible-procedural)."},
     [S_POAGUE_GENERAL, S_POAGUE_WARD, S_POAGUE_FIVE, S_POAGUE_NOSERVICE]),
]
for uid, short, note, play, extra in _BAT:
    W_CAN += sig('GW-%s-3JUL-cannonade' % short, uid, (13, 0), (15, 0), (14, 0), (15, 0), 'inferred', WALK_START, 'inferred', END_ADV,
                 [S_WALKER, S_WALKER2, S_LEE] + extra, [S_WALKER, S_WALKER2, S_LEE, S_LS, S_LS2, S_LS3] + extra, note, play=play)
# Taft's 5th New York: its own report (13.30 to 3 p. m.), Hunt's end as the alternative
TAFT = [S('R325', 'The enemy opened fire again about 1.30 p. m., which was returned by my battery. Soon after, one of my guns burst at the muzzle, and at 3 p. m. that portion of the battery firing northward ceased firing', 'start (the return of the enemy\'s fire), the burst gun, the northward guns cease at 3 p. m. (Taft)')]
TAFT_PLAY = {'select': 'count_first', 'count': 5, 'of': 6, 'tier': 'plausible-procedural', 'basis': 'Taft prints that "one of my guns burst at the muzzle" soon after 1.30 p. m. (no clock, no gun named): five of the six pieces serve to the end of the window; the first five by number stand in (plausible-procedural); the sixth fired before it burst and is not played.'}
W_CAN += [
    W('GW-5NY-3JUL-1330-cannonade-own', ['us-art-reserve-taft-5ny'], 3, (13, 30), (15, 0), start_tier='inferred', end_tier='documented', start_basis='printed: "The enemy opened fire again about 1.30 p. m., which was returned by my battery": the return follows the enemy\'s opening (inferred)',
      end_basis='printed: "at 3 p. m. that portion of the battery firing northward ceased firing" (the other three guns went on to 4 p. m.: recorded in GW-5NY-3JUL-1330, not played)', sources=TAFT, play=TAFT_PLAY, conflict=C_UEND, alt='own',
      note='Taft (5th New York, 20-pounder Parrotts) on Cemetery Hill: the cannonade stretch of the recorded window GW-5NY-3JUL-1330 (13.30 to about 18.00, partial, not played): 13:30 to 15:00, five of six pieces.' + END_ALT),
    W('GW-5NY-3JUL-1330-cannonade-hunt', ['us-art-reserve-taft-5ny'], 3, (13, 30), (14, 30), start_tier='inferred', end_tier='plausible-procedural', start_basis='printed: "The enemy opened fire again about 1.30 p. m., which was returned by my battery": the return follows the enemy\'s opening (inferred)',
      end_basis=HUNT_UPPER, sources=TAFT + [S_HUNT_END, S_HUNT_END2], play=TAFT_PLAY, conflict=C_UEND, alt='hunt',
      note='Taft\'s start with Hunt\'s end of the line\'s fire (14:30).' + END_ALT)]
# McGilvery's line (R318): the units of the layer on his list of 39 guns that his report fires from about 14:00
W_CAN += mcg('us-art-reserve-mcgilvery-5ma', '5MA', [S('R318', 'Phillips\' Fifth Massachusetts, six 3-inch rifled guns', 'the battery on his line (McGilvery)'), S('R319', 'Having received orders from General Hunt and from you not to reply to their batteries, I remained silent for the first half hour', 'Phillips: silent for the first half hour (a short fire by Hancock\'s order then; "we soon ceased firing": no clock)')], 'Phillips\' Fifth Massachusetts')
W_CAN += mcg('us-art-reserve-mcgilvery-15ny', '15NY', [S('R318', 'Hart\'s Fifteenth New York Independent Battery, four light 12- pounders', 'the battery on his line (McGilvery)'), S('R321', 'After the enemy opened with all of his batteries, I was ordered by Major McGilvery to return their fire, which I did', 'Hart: ordered to return the fire (no clock)')], 'Hart\'s Fifteenth New York')
W_CAN += mcg('us-art-reserve-taft-2ct', '2CT', [S('R318', 'First [Second] Connecticut, four James rifled and two howitzers', 'the battery on his line (McGilvery; the brackets are the printed correction)')], 'the Second Connecticut (four James rifles and two howitzers)')
W_CAN += mcg('us-art-reserve-mcgilvery-pac', 'PAC', [S('R318', 'Thompson\'s battery, F and C, consolidated Pennsylvania Artillery, five 3-inch rifled guns', 'the consolidated battery on his line (McGilvery)')], 'Thompson\'s consolidated Pennsylvania batteries C and F (five guns: three of C and two of F in the layer\'s schedule)')
W_CAN += mcg('us-art-reserve-mcgilvery-paf', 'PAF', [S('R318', 'Thompson\'s battery, F and C, consolidated Pennsylvania Artillery, five 3-inch rifled guns', 'the consolidated battery on his line (McGilvery)')], 'Thompson\'s consolidated Pennsylvania batteries C and F (five guns: three of C and two of F in the layer\'s schedule)')
W_CAN += mcg('us-art-reserve-fitzhugh-6me', '6ME', [S('R318', 'Dow\'s Sixth Maiiie Battery, four light 12-pounders', 'the battery on his line (McGilvery; OCR "Maiiie")'), S('R331', 'This fire lasted without much abatement about one hour and a half, when we discovered the enemy advancing under cover of the artillery', 'Dow\'s own clocks run earlier ("about 11 o\'clock" for the enemy\'s opening): his fire would begin about 12:30; no end is printed: not an alternative of this record, listed in EG-GUN-03')], 'Dow\'s Sixth Maine')
ALL = ALL + W_CAN

# ---------------------------------------------------------------------------------------------------------------------------------- the conflicts (descriptors read by the scenario panel)
CONFLICTS = [
    {'id': C_XII, 'element': 'start of the first artillery fire of 3 July at Culp\'s Hill (the Twelfth Corps batteries)', 'rule': 'range_end',
     'pdf_note': 'The plan\'s register row C-028 prints 04:30 and 05:30 as rival values; they are two events (04:30 first fire, 05:30 general fire). The delegated resolution of C-028 (2026-11-16) animates the first fire at the later end of the printed range, 04:30, "not earlier than any source".',
     'cands': [('geary', 'Geary (R293): 3.30 a. m. (early dawn), ten minutes'), ('candy', 'Candy (R294): 3.45 a. m., one battery'), ('slocum', 'Slocum (R271): 4 a. m., the four batteries'), ('williams', 'Williams (R272): at daylight (civil dawn), fifteen minutes'), ('muhlenberg', 'Muhlenberg (R314), Hunt (R028), Ruger (R273): 4.30 a. m., fifteen minutes')],
     'register': 'EG-GUN-05', 'ref': 'C-028'},
    {'id': C_1C, 'element': 'length of the fire of the First Corps batteries on Cemetery Hill on 2 July from about 4 p. m.', 'rule': 'range_end',
     'pdf_note': 'Not a row of the plan.', 'cands': [('own', 'the battery\'s own report: Breck about four hours (to 20:00); Cooper two and a half hours of heavy fire and occasional shots to about 7 p. m. (19:00)'), ('wainwright', 'Wainwright (R071): an hour and a half (to 17:30), thirteen 3-inch guns')],
     'register': 'EG-GUN-05', 'ref': None},
    {'id': C_PO, 'element': 'end of the fire of the Artillery Reserve batteries at the peach orchard on 2 July', 'rule': 'range_end',
     'pdf_note': 'Not a row of the plan.', 'cands': [('own', 'the battery\'s own report: Phillips toward 5 o\'clock, Milton after an hour (17:00), McMahon 6.30 p. m., Thompson after one hour (18:00)'), ('mcgilvery', 'McGilvery (R318): the order to retire about a quarter to 6 (17:45)')],
     'register': 'EG-GUN-05', 'ref': None},
    {'id': 'CF-GUN-6ME-2JUL', 'element': 'the fire of the Sixth Maine Battery on the evening of 2 July', 'rule': 'range_end',
     'pdf_note': 'Not a row of the plan.', 'cands': [('dow', 'Dow (R331): about 6 p. m. to 7.30 p. m. (relieved)'), ('mcgilvery', 'McGilvery (R318): reported just before sundown, fired until about 8 o\'clock')],
     'register': 'EG-GUN-05', 'ref': None},
    {'id': C_RIG, 'element': 'the fire of Rigby\'s Maryland A battery on the morning of 3 July', 'rule': 'range_end',
     'pdf_note': 'Related to C-028 (the general fire at 05:30).', 'cands': [('rigby', 'Rigby (R332), Tyler (R315): from daylight (civil dawn), about three hours'), ('hunt', 'Hunt (R028): with all the batteries from 5.30 a. m. to 10 a. m., at intervals')],
     'register': 'EG-GUN-05', 'ref': 'C-028'},
    {'id': 'CF-GUN-WASH-3JUL', 'element': 'the clock of the signal guns of the cannonade of 3 July (the Washington Artillery Battalion and every battery whose report puts it in action at the signal)', 'rule': 'range_end',
     'pdf_note': 'Not a row of the plan (C-029 is the end of the cannonade, C-030 the step-off of the infantry; neither is wired to these windows).',
     'cands': [('one_pm', 'About 1 p. m.: Lee (R426: "About 1 p. m., at a given signal, a heavy cannonade was opened"), Pendleton (R428), Cabell (R435), Walker (R535, the Third Corps battalions), Eshleman (R466: between 1 and 2 p. m., the earlier end, 13:00)'),
               ('two_pm', 'About 2 p. m.: Longstreet (R430: "About 2 p. m. ... The signal guns were fired, and all the batteries opened"), Eshleman (R466: between 1 and 2 p. m., the later end, 14:00)')],
     'register': 'EG-GUN-05', 'ref': None},
    {'id': C_UEND, 'element': 'the end of the fire of the Union batteries of the Third Day\'s cannonade (Cemetery Hill and the line of the Artillery Reserve)', 'rule': 'range_end',
     'pdf_note': 'Related to C-029 (the end of the cannonade: 14:00, 14:30, 15:00), which is not wired to these windows.',
     'cands': [('own', 'the brigade commander\'s own report: Taft (R325) the northward guns cease at 3 p. m. (15:00); McGilvery (R318) his line is still firing at about 3 p. m. (15:00, a lower bound)'),
               ('hunt', 'Hunt (R028): "About 2.30 p. m. ... I directed that the fire should be gradually stopped" (14:30)')],
     'register': 'EG-GUN-05', 'ref': 'C-029'},
    {'id': C_AND, 'element': 'the fire of Andrews\' battalion (Johnson\'s division) on the afternoon of 2 July', 'rule': 'range_end',
     'pdf_note': 'Not a row of the plan.', 'cands': [('brown', 'Brown (R468), Andrews (R505): about 4 o\'clock until near night'), ('ewell', 'Ewell (R467): about 5 p. m., an hour')],
     'register': 'EG-GUN-05', 'ref': None},
]

# ---------------------------------------------------------------------------------------------------------------------------------- registered gaps (no window: nothing is invented)
# kind: 'start_only' the report prints a start but no end of any kind; 'position_clock' the clocks are of arrival, order or position and not of the fire; 'unit_clock' the clocks are of the brigade or division;
#       'no_clock' no clock; 'partial' the clock is of part of the battery; 'conflict_no_end' reports differ on the start and none prints an end; 'not_engaged' the report says the battery did not fire
def G(unit, guns, kind, why, rids, quotes=None):
    return {'unit': unit, 'guns': guns, 'kind': kind, 'why': why, 'reports_read': rids, 'sources': quotes or []}


GAPS = [
    G('us-1c-art-5me', 6, 'start_only', 'Whittier opens fire "At a few minutes past 2, July 1" and at "dusk" (the "3d" of the printed sentence is the 2d: the next sentence has "the Sd instant" again) but prints no end of either fire: the withdrawal through the town and "the ammunition exhausted" carry no clock (10.30 p. m. is the return to the position). The first of the printed "3d" fires ("after firing for an hour") has no clock.', ['R073', 'R071', 'R029', 'R034'],
      [S('R073', 'At a few minutes past 2, July 1, the battery being in position on the left of the seminary, orders were received by Captain Stevens to relieve Stewart\'s battery', 'the start of 1 July: no end follows')]),
    G('us-2c-art-1rib', 6, 'unit_clock', 'Brown\'s battery: Webb and Gibbon print clocks of the brigade and division (assault 6.30 p. m., enemy fire 1 p. m., "silenced by 2.45" on 3 July); no report clocks the battery\'s own first round or its stop.', ['R132', 'R098', 'R104', 'R076']),
    G('us-2c-art-4usa', 6, 'unit_clock', 'Cushing\'s battery: same reports as Brown\'s (Hazard: "silenced by 2.45 ... all the guns but one of Cushing\'s" is the enemy\'s fire, not an end of firing by choice); no clock of its own first round.', ['R132', 'R098', 'R104', 'R076']),
    G('us-3c-art-1rie', 6, 'start_only', 'Freeborn: "remaining there without firing until 3 p. m., when it was ordered to the front ... Commenced firing immediately"; no end is clocked ("for twenty minutes before we left the battery was without any support"). Documented: no fire before 3 p. m.', ['R185', 'R181'],
      [S('R185', 'remaining there without firing until 3 p. m. , when it was ordered to the front', 'no fire before the clock'), ]),
    G('us-5c-art-1ohl', 6, 'no_clock', 'Gibbs prints only "about the middle of the afternoon" for the call to the left; Martin prints that the artillery entered the field "between 4 and 5 p. m."; no clock of the opening or the end of its fire.', ['R222', 'R221']),
    G('us-6c-art-1ny', 6, 'position_clock', 'Cowan: "Here I remained till about noon, when the rebels suddenly opened a heavy artillery fire" (the enemy\'s opening, 3 July); his own opening of fire has no clock, the move up follows "orders ... as quickly as possible"; he "held this position for over an hour" before the next move.', ['R239'],
      [S('R239', 'Here I remained till about noon, when the rebels suddenly opened a heavy artillery fire on our lines', 'the enemy\'s clock (the battery\'s own opening is not clocked)')]),
    G('us-11c-art-1nyi', 6, 'start_only', 'Wiedrich: 1 July "about 5 p. m." opened with shells, the fire "kept up until late in the evening"; 2 July "from early in the morning until about 3 p. m." shots exchanged, "About 8 p. m." canister at the charge; none has both a start and an end clock. The 2 July duel of Wainwright\'s thirteen guns covers four of this battery\'s six guns (partial).', ['R265', 'R071']),
    G('us-art-reserve-ransom-5usc', 6, 'position_clock', 'Weir: "About 4 o\'clock was ordered ... to take up a position", "ordered ... to open fire to the left" in "a short time"; 3 July "relieved about 6.30"; no clock for the first round of either fire.', ['R317', 'R315']),
    G('us-art-reserve-huntington-1nh', 6, 'start_only', 'Edgell: 2 July "at 4 p. m. ... went into position", "later in the afternoon gradually ceased" (no clock); 3 July "At 2.30 p. m. ... commenced again", "at about 4 p. m. ... a rapid fire of case shot", no end clocks. Printed range "2,000 yards and over".', ['R326']),
    G('us-art-reserve-huntington-1ohh', 6, 'start_only', 'Norton: "put in position on Cemetery Hill ... about 4 p. m. ... and opened fire ... continued firing at intervals all the afternoon"; "Toward evening" a duel of about twenty minutes at about 1,800 yards (no clock).', ['R327']),
    G('us-art-reserve-huntington-1paf', 3, 'start_only', 'Ricketts (one report for F and G): ordered to report "At 4 p. m."; "About 8 p. m." the column charged and the canister was spent; no end clock.', ['R328']),
    G('us-art-reserve-huntington-1pag', 3, 'start_only', 'Same report as 1st PA F (Ricketts: Batteries F and G in one report); no clock for the fire of either battery except the evening charge, which has no end.', ['R328']),
    G('us-art-reserve-huntington-wvc', 4, 'position_clock', 'Hill: "about 4.30 p. m., the Third Brigade was ordered to the front ... immediately ordered into position"; "Shortly after engaging the enemy" has no clock.', ['R329']),
    G('us-art-reserve-fitzhugh-1nj', 6, 'conflict_no_end', 'Parsons: "about 3 p. m., I received orders from General Hunt to move the battery to the front", about 120 and 80 rounds, then "orders ... to cease firing" (no clock); Fitzhugh: the batteries "unengaged until 1 p. m. of Friday, July 3 ... put them in position". The starts differ (13:00 and about 15:00) and no report prints an end: two starts are carried in the register, no window.', ['R333', 'R330', 'R315'],
      [S('R333', 'on the 3d instant, about 3 p. m., I received orders from General Hunt to move the battery to the front as quickly as possible', 'Parsons: about 3 p. m.'), S('R330', 'remained unengaged until 1 p. m. of Friday, July 3, when, by order of General Hunt, I put them in position', 'Fitzhugh: 1 p. m.')]),
    G('us-art-reserve-fitzhugh-1nyk', 6, 'conflict_no_end', 'Fitzhugh for Battery K: unengaged until 1 p. m., then fired "percussion and time shell"; the other report on the same wing (Parsons) has about 3 p. m.; no end clock.', ['R330', 'R333'],
      [S('R330', 'remained unengaged until 1 p. m. of Friday, July 3, when, by order of General Hunt, I put them in position', 'Fitzhugh: 1 p. m.')]),
    G('us-1c-art-4usb', 4, 'start_only', 'Doubleday: "about 3 p. m. Battery B, Fourth Regular Artillery, commanded by Lieutenant Stewart, came to our assistance"; Wainwright and Dawes give no clock for the fire.', ['R029', 'R035', 'R071']),
    G('us-2c-art-1nyb', 4, 'unit_clock', 'Rorty\'s battery took the field "as it was about to engage" on 2 July (Hazard); the brigade clocks (11 a. m., about 4, 6 p. m.; 3 July 8 a. m., 1 p. m.) are not the battery\'s.', ['R132', 'R076']),
    G('us-2c-art-1ria', 6, 'unit_clock', 'Arnold: Hazard and Hancock print brigade and corps clocks only.', ['R132', 'R076']),
    G('us-2c-art-1usi', 6, 'unit_clock', 'Woodruff: Hazard prints "eight separate engagements" in the forenoon of 3 July without a clock; 1 p. m. is the enemy\'s fire.', ['R132', 'R076']),
    G('us-3c-art-1nyd', 6, 'start_only', 'Winslow: "A battery of the enemy ... opened between 3 and 4 p. m. ... by command of General Hunt, fired a few rounds"; no later clock.', ['R183', 'R181']),
    G('us-5c-art-3ma', 6, 'not_engaged', 'Martin: Battery C, Massachusetts "not having been relieved until about dark, was not put in position with the Fifth Corps"; the fire is not clocked.', ['R221']),
    G('us-5c-art-1nyc', 4, 'not_engaged', 'Martin: Battery C, 1st NY "remained in position under fire until the fighting ceased, without firing a shot": documented as not firing.', ['R221'],
      [S('R221', 'The battery remained in position under fire until the fighting ceased, without firing a shot or losing anything in men, horses, or materiel', 'documented not firing')]),
    G('us-5c-art-5usi', 4, 'no_clock', 'MacConnell (in Martin): the enemy "appeared shortly - say twenty minutes - after taking position"; no clock.', ['R221']),
    G('us-art-reserve-ransom-1ush', 6, 'no_clock', 'Tyler: Lieutenant Eakin "ordered to Cemetery Hill, where he was wounded soon after his guns went into battery": no clock.', ['R315']),
    G('us-art-reserve-ransom-3usf', 3, 'no_clock', 'Tyler: Turnbull\'s F and K, 3rd US ordered forward "to General Humphreys" when the assault was made; no clock for the fire.', ['R315', 'R320']),
    G('us-art-reserve-ransom-3usk', 3, 'no_clock', 'Same report as 3rd US F (Tyler on Turnbull\'s F and K, 3rd US, one battery of two): no clock for the fire.', ['R315', 'R320']),
    G('us-art-reserve-ransom-4usc', 6, 'no_clock', 'Tyler: Lieutenant Thomas "held the crest of the hill, and did excellent service in repelling the attack on our center": no clock.', ['R315']),
    G('us-art-reserve-taft-2ct', 6, 'no_clock', 'McGilvery names the "First [Second] Connecticut" battery in his line on 3 July; Sterling made no report that was found; no clock.', ['R318', 'R315']),
    G('cs-3c-res-art-mcintosh', 15, 'no_clock', 'McIntosh: "The firing in the afternoon became extremely warm" (2 July) and the "general fire of artillery" of 3 July before the charge: no clock.', ['R563']),
]
# 1c: the 2 p. m. fire of Clark (1st NJ B) is a gap inside a battery that has a window (GW-1NJB-2JUL-1500); Seeley\'s 5.30 p. m. and daybreak fires, Rigby\'s 2 o\'clock fire likewise
GAPS_INSIDE = [
    ('us-3c-art-1njb', 'the 2 p. m. fire: "after some 6 or 7 rounds" and "Nothing more transpired until about 3 p. m.": a start clock and a round count, no end.'),
    ('us-3c-art-4usk', 'the fire from about 5.30 p. m. (enemy batteries at 1,000 yd; "we ceased firing, and prepared to receive them ... with canister") and the fire "At daybreak on the morning of the 3d": no end clock.'),
    ('us-art-reserve-fitzhugh-mda', 'the fire of 2 July "at about 2 o\'clock ... distant about 2,500 yards ... I ceased firing for that day": no end clock.'),
    ('us-art-reserve-mcgilvery-9ma', 'the 3 July fire at "12 o\'clock" under Baxter (15 rounds at skirmishers in a barn about 600 yd): no end clock.'),
    ('us-art-reserve-fitzhugh-6me', 'the 3 July fire after the cannonade: "This fire lasted ... about one hour and a half" from about 11 o\'clock, so about 12.30; no end clock.'),
]


# ---------------------------------------------------------------------------------------------------------------------------------- the Great Cannonade: what each report prints for the batteries that have no window (DEC-CIN16-VISUAL-14)
# Every battery or battalion whose report was read for the cannonade of 3 July is either played above (W_CAN, with the words) or listed here with the words the reports print and the reason they give no window:
# a start with no end, an end with no start, the enemy's clock and not the battery's, no clock, "not engaged". Nothing is filled. `kind` 'no_guns_drawn' = the report prints a clock but the layer draws no guns for the battalion (DEC-DELEG-K K7: no count is invented).
_MOVE_TO_INSIDE = {                    # units that now carry a window: their old gap stays as a gap INSIDE a windowed battery
    'cs-3c-res-art-mcintosh': 'the fire of 1 and 2 July ("The firing in the afternoon became extremely warm"): no clock; the 3 July fire is played from Walker\'s clock (GW-McINTOSH-3JUL-cannonade-*), all present pieces.',
    'us-art-reserve-taft-2ct': 'no report of the battery itself was found (Sterling made none): the 3 July fire is McGilvery\'s (GW-2CT-3JUL-1400-*), from about 14:00; 2 July none.',
}
GAPS = [g for g in GAPS if g['unit'] not in _MOVE_TO_INSIDE]
GAPS_INSIDE = GAPS_INSIDE + list(_MOVE_TO_INSIDE.items())
# DEC-RECON-ROSTER-3: the gaps of Cutts' and Poague's batteries, per battery (the two battalions were one gap or one gap inside a window each before the roster held their batteries)
GAPS += [
    G('cs-3c-anderson-cutts-cob', 6, 'no_clock', "Lane: Patterson's battery (two Napoleons and four 12-pounder howitzers, with one howitzer of Ross' battery) was sent to Wilcox on the morning of 2 July; \"From Captain Patterson's report, I learn that he went into action only on the second day\"; the report does not say where the battery stood on the 3d, and Patterson's own report is not found (\"Not found; but see p. 843\"): no clock of any fire, no window.", ['R548'],
      [S('R548', "From Captain Patterson's report, I learn that he went into action only on the second day", "Patterson went into action only on the second day, with Wilcox's brigade (Lane)")]),
]
GAPS_INSIDE += [
    ('cs-3c-anderson-cutts-coa', "the 2 July fire (Lane: \"took part in the actions of the 2d and 3d\", no clock) and the one howitzer sent to Wilcox on 2 July: the report does not say where it stood on the 3d; the 3 July fire of the five pieces at the position is played from Walker's clock (GW-CUTTS-ROSS-3JUL-cannonade-*)."),
    ('cs-3c-anderson-cutts-coc', "the 2 July fire (Lane: \"took part in the actions of the 2d and 3d\", no clock); the 3 July fire is played from Walker's clock (GW-CUTTS-WINGFIELD-3JUL-cannonade-*), every piece."),
    ('cs-3c-pender-poague-albemarle', "the 7 a. m. fire on 3 July of five guns, three of Wyatt's and two of Graham's (\"the guns under Captain Wyatt opened ... In a few minutes ... I directed the firing to cease\"): a start, no end clock; the fire of \"about the middle of the day\" is played from Walker's clock (GW-POAGUE-WYATT-3JUL-cannonade-*), three pieces."),
    ('cs-3c-pender-poague-charlottenc', "the 7 a. m. fire on 3 July of five guns, three of Wyatt's and two of Graham's (\"the guns under Captain Wyatt opened ... In a few minutes ... I directed the firing to cease\"): a start, no end clock; the fire of \"about the middle of the day\" is played from Walker's clock (GW-POAGUE-GRAHAM-3JUL-cannonade-*), two pieces."),
]
_2C = [S('R076', 'The artillery of the corps, imperfectly supplied with ammunition, replied to the enemy most gallantly', 'the batteries of the Second Corps replied (Hancock): no clock for the first round'),
       S('R076', 'The remaining batteries continued their fire until only canister remained to them, and then ceased', 'the fire ended when only canister remained (Hancock): no clock'),
       S('R076', 'After an hour and forty-five minutes, the fire of the enemy became less furious', 'the enemy\'s fire (not the batteries\') slackens after 1 h 45 min (Hancock)'),
       S('R098', 'for two hours the most terrific shower of shot and shell continued, ably responded to by our batteries', 'Gibbon: two hours from 1 o\'clock, "ably responded to by our batteries" (the division\'s batteries, not named, no clock of their own first round)'),
       S('R132', 'At 1 p. m. the artillery of the enemy opened along the whole line', 'the enemy\'s clock (Hazard, chief of artillery of the corps)'),
       S('R132', 'The batteries did not at first reply, till the fire of the enemy becoming too terrible, they returned it till all their ammunition, excepting canister, had been expended', 'the brigade\'s reply began after a delay with no clock and ended when the ammunition but canister was spent (Hazard): no start, no end clock'),
       S('R104', 'By 2.45 o\'clock had silenced the Rhode Island battery and all the guns but one of Cushing\'s battery', 'an upper bound for Brown\'s and Cushing\'s fire (Webb): silenced by 14:45; no start')]
_2C_WHY = ' CANNONADE (3 July, DEC-CIN16-VISUAL-14): Hancock, Gibbon, Hazard and Webb put the Second Corps batteries in action in the cannonade (the enemy opened at 1 p. m.; "for two hours ... ably responded to by our batteries"; Brown and Cushing silenced by 2.45) but the brigade commander prints that "The batteries did not at first reply" with no clock for the first round, and no end clock either (fire "until only canister remained"): a window from 13:00 would claim fire before the reply began, so none is built; the upper bound 14:45 and the enemy\'s clocks are kept here.'
_ADD = {
    'us-2c-art-1rib': (_2C_WHY + ' Brown "retired before the cannonading ceased" (Hancock).', _2C + [S('R076', 'Brown\'s battery (B, First Rhode Island), which had suffered severely on the 2d, and expended all of its canister on that day, retired before the cannonading ceased', 'Brown retired before the cannonade ceased (Hancock)')], ['R076', 'R098', 'R104', 'R132']),
    'us-2c-art-4usa': (_2C_WHY, _2C, ['R076', 'R098', 'R104', 'R132']),
    'us-2c-art-1ria': (_2C_WHY, _2C, ['R076', 'R098', 'R132']),
    'us-2c-art-1usi': (_2C_WHY, _2C, ['R076', 'R098', 'R132']),
    'us-2c-art-1nyb': (_2C_WHY + ' Rorty was killed and the battery "entirely exhausted" (Hazard).', _2C, ['R076', 'R098', 'R132']),
    'us-art-reserve-huntington-1nh': (' CANNONADE (3 July): Edgell prints "At 2.30 p. m. I was ordered to take up my old position on Cemetery Hill ... I commenced again to throw shell at the enemy\'s batteries" and that "by the direction of General Meade the firing was discontinued by the batteries on the hill" before the attack "at about 4 p. m."; the discontinuing has no clock: a start (14:30), no end: no window.',
        [S('R326', 'At 2.30 p. m. I was ordered to take up my old position on Cemetery Hill', 'the start of the cannonade fire (Edgell): 14:30'), S('R326', 'by the direction of General Meade the firing was discontinued by the batteries on the hill', 'the end of the fire (Edgell): no clock')], ['R326']),
    'us-art-reserve-fitzhugh-1nj': (' CANNONADE (3 July): Hunt prints that Fitzhugh\'s, Parsons\', Weir\'s and Cowan\'s batteries "reached this point" and were put in position "About 3 p. m., and soon after the enemy\'s fire had ceased": the cannonade was over when they came (no window in 13:00 to 15:00).',
        [S('R028', 'About 3 p. m., and soon after the enemy\'s fire had ceased, he formed a column of attack in the edge of the woods in front of the Second Corps', 'Hunt: the enemy\'s fire had ceased by about 3 p. m.; the batteries came then')], ['R028']),
    'us-art-reserve-fitzhugh-1nyk': (' CANNONADE (3 July): see 1st NJ A (Hunt: the batteries of Fitzhugh, Parsons, Weir and Cowan came about 3 p. m.).', [], ['R028']),
    'us-art-reserve-ransom-5usc': (' CANNONADE (3 July): Weir: "Remained in park until 1.3( o\'clock ... when the enemy opened fire along the whole line, and it became so hot that we fell back out of range" (OCR "1.3(", read 1.30): in park, not in action in the cannonade.',
        [S('R317', 'when the enemy opened fire along the whole line, and it became so hot that we fell bacK out of range', 'Weir: in park at the enemy\'s opening, out of range (no fire of the battery)')], ['R317']),
    'us-5c-art-1ohl': (' CANNONADE (3 July): Hunt prints "Gibbs\' was, however, too distant from the enemy\'s position for 12-pounders, and was not used during the day, although under fire": documented not firing.', [S('R028', 'Gibbs\' was, however, too distant from the enemy\'s position for 12-pounders, and was not used during the day, although under fire', 'documented not firing (Hunt)')], ['R028']),
    'us-1c-art-4usb': (' CANNONADE (3 July): no report of the battery or of Wainwright\'s brigade gives its fire a clock in 13:00 to 15:00.', [], ['R071']),
    'us-11c-art-1nyi': (' CANNONADE (3 July): Wiedrich prints "until about 1 p. m., when the battle became general"; Osborn prints "About 3 p. m. they opened along our whole front ... I ordered all our guns to cease firing" (OCR; the clock differs from every other report, 13:00 to 14:00; no clock of the battery\'s own first round or end): no window.',
        [S('R265', 'until about 1 p. m., when the battle became general, and the enemy Isrought all his gjins to bear on our lines', 'the general fire at about 1 p. m. (Wiedrich; OCR kept): no clock for the battery\'s own fire'), S('R264', 'About 3 p. m. they opened along our whole front with an unbroken line of artillery', 'Osborn (OCR "3"): the enemy opened about 3 p. m.; the order to cease firing has no clock')], ['R265', 'R264']),
    'us-art-reserve-huntington-1paf': (' CANNONADE (3 July): the report (Ricketts) has no clock of the cannonade for either battery.', [], ['R328']),
    'us-art-reserve-huntington-1pag': (' CANNONADE (3 July): see 1st PA F.', [], ['R328']),
    'us-art-reserve-ransom-1ush': (' CANNONADE (3 July): Tyler: the reserve park was shelled "about 12 o\'clock ... the cannonading being kept up for more than two hours" and the batteries of the park were ordered to the rear; no fire of the battery is clocked.', [S('R315', 'the enemy opened a terrific fire of artillery,\' which, passing over the crest of the hill, concentrated behind the lines where the reserve was lying', 'the reserve park under fire (Tyler; OCR kept): not a fire of the batteries')], ['R315']),
}
for g in GAPS:
    a = _ADD.get(g['unit'])
    if a:
        g['why'] += a[0]; g['sources'] = g['sources'] + a[1]; g['reports_read'] = sorted(set(g['reports_read'] + a[2]))
# new gaps: a battery of the layer with guns drawn that no earlier lane listed (the report prints no clock for its fire in the cannonade) and the battalions whose guns the layer does not draw
GAPS += [
    G('cs-2c-rodes-carter', 16, 'no_clock', 'Carter: "On Friday, July 3, ten rifled guns were posted on the high ridge on the right and left of the railroad cut, and their fires directed on the batteries planted on the Cemetery Hill ... to divert the fire of the enemy\'s guns from Hill\'s and Pickett\'s troops in their charge"; Brown (R468): "On the 3d, the First Virginia Artillery and a portion of Carter\'s and Nelson\'s battalions engaged the enemy\'s batteries, in order to divert their fire from our infantry advancing from the right": the fire is tied to the charge, with no clock; ten of sixteen pieces would be the number printed, nothing else.', ['R531', 'R468', 'R532'],
      [S('R531', 'On Friday, July 3, ten rifled guns were posted on the high ridge on the right and left of the railroad cut', 'ten rifled guns, no clock'), S('R468', 'On the 3d, the First Virginia Artillery and a portion of Carter\'s and [William] Nelson\'s battalions engaged the enemy\'s batteries, in order to divert their fire from our infantry advancing from the right', 'the fire is timed by the infantry\'s advance, no clock (Brown)')]),
    G('cs-1c-pickett-dearing', None, 'no_guns_drawn', 'Dearing: "When the signal guns were fired, I at once brought my battalion in battery to the front, and commenced firing slowly and deliberately": a start (the signal: 13:00 or 14:00 by the alternatives), and "I had sent back my caissons an hour and a half before for a fresh supply": the end has no clock. The layer draws no guns for the battalion (the count of the verified table is an inferred line, DEC-DELEG-K K7): there is nothing to play.', ['R442', 'R466'],
      [S('R442', 'When the signal guns were fired, I at once brought my battalion in battery to the front, and commenced firing slowly and deliberately', 'start: the signal'), S('R442', 'I had sent back my caissons an hour and a half before for a fresh supply', 'the ammunition ran out: no clock')]),
    G('cs-1c-hood-henry', None, 'no_guns_drawn', 'Henry: "July 3. - Engaged the enemy again in the same position with the whole battalion ... Expended about 1,500 rounds of ammunition" (two days): no clock; Eshleman prints that one piece of Henry\'s battalion advanced with Miller. No guns drawn for the battalion (K7).', ['R463', 'R466'],
      [S('R463', 'Engaged the enemy again in the same position', 'the 3d: engaged, no clock')]),
    G('cs-3c-res-art-pegram', None, 'no_guns_drawn', 'Walker prints the clock for Pegram\'s battalion with the others of the Third Corps ("kept up an incessant fire from about 1 p. m. to the time of the advance of the infantry"); Brunson (Pegram\'s battalion) prints "3,800 rounds ... in the three days\' fight" and no clock. The layer draws no guns for the battalion (K7): the clock is Walker\'s and nothing is played.', ['R535', 'R564'],
      [S('R535', 'kept up an incessant fire from about 1 j). m. to the time of the advance of the infantry', 'the clock (Walker)')]),
    G('cs-3c-heth-garnett', None, 'no_guns_drawn', 'Walker names "a part of Garnett\'s battalion, under Major Richardson" in the line on the 2d and 3d; Pendleton detailed two batteries of it to Imboden on the 4th; Garnett and Richardson print no clock for the 3d. No guns drawn (K7).', ['R535', 'R554', 'R555'], [S('R535', 'the battalions f)f Pegram, ^Mcintosh, Lane, and a part of Garnett\'s battalion, under Major Richardson, were put in position', 'in position (Walker; OCR kept)')]),
    G('cs-1c-res-art-alexander-ashland', None, 'no_guns_drawn', 'Alexander\'s report (R464) prints no clock for the 3d: "at dawn I again placed the whole battalion in position ... During the afternoon, the batteries all maintained their respective positions"; Dearing sent for Moody\'s and Taylor\'s batteries after his ammunition ran out. Ashland, Bedford, Brooks and Richmond: no guns drawn (K7).', ['R464', 'R442'],
      [S('R464', 'at dawn I again placed the whole battalion in position for the attack upon the enemy\'s new line', 'the 3d: in position at dawn, no clock for any fire')]),
    G('cs-1c-res-art-alexander-bedford', None, 'no_guns_drawn', 'See Ashland (Alexander\'s battalion, no guns drawn).', ['R464']),
    G('cs-1c-res-art-alexander-brookssc', None, 'no_guns_drawn', 'See Ashland (Alexander\'s battalion, no guns drawn).', ['R464']),
    G('cs-1c-res-art-alexander-richmond', None, 'no_guns_drawn', 'See Ashland (Alexander\'s battalion, no guns drawn).', ['R464']),
    G('cs-2c-res-art-1vaartbn', None, 'no_guns_drawn', 'Dance (1st Virginia Artillery): "The firing commenced at this position about 2 o\'clock, and was continued for several hours, until the assaults made by Generals A. P. Hill and Longstreet were abandoned" (the batteries of Watson and Smith and two rifled guns of Hupp; "we were ordered to fire only solid shot"): a start (14:00, Longstreet\'s alternative) and an end with no clock. Carter: "These three batteries had been ordered to fire, in conjunction with a large number of guns on their right, on a salient part of the enemy\'s line prior to the charge". The battalion is not drawn (no count).', ['R532', 'R531'],
      [S('R532', 'The firing commenced at this position about 2 o\'clock, and was continued for several hours, until the assaults made by Generals A. P. Hill and Longstreet were abandoned', 'start about 2 o\'clock, end: the assaults abandoned (no clock)')]),
    G('cs-2c-res-art-nelson', 13, 'no_guns_drawn', 'Nelson: "About 12 m. I was ordered to draw the attention of the enemy\'s batteries from our infantry ... and fired about 20 or 25 rounds from a point to the left and somewhat in advance of Captain Graham\'s position": noon, 20 to 25 rounds, before every other report\'s opening; the battalion is not drawn (not on the field in the layer).', ['R533'],
      [S('R533', 'About 12 m. I was ordered to draw the attention of the enemy\'s batteries from our infantry, in connection with Captain Graham, ', 'noon: 20 or 25 rounds (Nelson)')]),
]
# windowed batteries whose cannonade fire the reports leave without a clock
GAPS_INSIDE += [
    ('cs-1c-mclaws-cabell', 'the 2 July fire: the placement clause AC-24 ("Jul 2 16:00 Huger\'s four batteries and Cabell open", a printed start, no end) played from the unit\'s arrival at 18:51 until its 448-round ceiling was spent after midnight; now that the battalion has windows its windows decide and the clause does not (K9: "a clause with no end does not"). Cabell prints no clock for 2 July; Alexander prints "a half hour" for his four batteries "assisted by Cabell\'s battalion" (not a window of Cabell\'s own): the 2 July fire of this battalion has no window and is an open gap.'),
    ('cs-1c-res-art-alexander-madisonla', 'the 3 July fire: Dearing prints that "Captain Moody\'s four 24-pounder howitzers" and a part of his battery "remained under a very heavy fire for upward of an hour without being able to fire a single shot" and were then sent to Dearing near 6 o\'clock; no clock for any shot of the cannonade: not played.'),
    ('us-art-reserve-fitzhugh-1nyg', 'the 3 July cannonade: McGilvery lists Ames\' six guns on his line from the morning, but Ames prints that he was ordered to the rear at about 10 a. m. ("I remained sheltered until about 12 m."), then to the front "to charge upon our lines" where he fired at the advancing lines: his own report has him sheltered in the cannonade (no window: the two reports differ).'),
    ('us-1c-art-1nyl', 'the 3 July cannonade: Breck prints "At about 2 p. m. a battery nearly 3,500 yards distant on my front opened and delivered at intervals an irregular and inaccurate fire, to which at first my gunners replied, but shortly after were forbidden to return the fire": a start (14:00), no end clock.'),
    ('us-1c-art-1pab', 'the 3 July cannonade: Cooper prints "about 3 p. m., during a heavy cannonade, the battery was ordered into position among the batteries in the Second Corps front, and immediately opened": the start (15:00) is the end of the window; no fire before it is printed.'),
    ('us-1c-art-5me', 'the 3 July fire: "In the afternoon, engaged at extreme range the enemy\'s battery": no clock (Whittier).'),
    ('us-12c-art-4usf', 'the 3 July afternoon: Muhlenberg prints that the batteries "were exposed to a most terrific fire during the afternoon of the 3d, the enemy opening with all his artillery upon the left and center of the army": the enemy\'s fire, no clock for the batteries\' own.'),
    ('us-12c-art-5usk', 'the 3 July afternoon: same words of Muhlenberg as for Battery F, 4th US: no clock for the batteries\' own fire.'),
    ('us-5c-art-5usd', 'the 3 July fire: Martin: "the battery opened upon the enemy at intervals during the day, whenever he made his appearance in force": no clock.'),
    ('cs-2c-johnson-andrews', 'the 3 July cannonade: Andrews (R505) prints that on 3 July the battalion was parked near the ordnance train "and await further orders" and went to the front "the same evening": documented not in the cannonade.'),
]

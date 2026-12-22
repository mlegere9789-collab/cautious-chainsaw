"""T1 series, batch 1 part f: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_NEXTDAY = "the heading line of the next day's weather table, which the extraction ran into this row; it is the claim of the next day's own row, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_ACTOR = "the plan's label of the actor of a weather row (the weather of the area), not a claim"


def T1_024():
    r = R('T1-024', tags='W-GC; V1-TL')
    r.el('time', 'Jun 28 ≈03:00', 'Hampton crossed early in the night and before 12 o\'clock every piece was over (Stuart); Stuart crossed at Rowser\'s Ford at midnight of the 27th (Alexander); no text has 03:00', DOC, CONF, ['stuart_mid', 'alex_mid'], scenario=['A', 'C', 'D'],
         note='the seed value 03:00 conflicts with the crossing before midnight')
    r.el('time', '(or dawn)', 'The crossing was at dawn on Jun 28; the sources have the crossing in the night of Jun 27 to 28, before midnight (Stuart), and newspapers of Jun 28 to Jul 1 speak of the crossing near Seneca', DOC, CONF, ['stuart_mid', 'alex_mid', 'cht_seneca'], scenario=['B', 'E', 'F'])
    r.el('place', 'Rowser’s Ford, Potomac', base=2)
    r.el('unit', 'Stuart’s three cavalry brigades', "Stuart's command crossed: Hampton's brigade crossed early in the night, and before 12 o'clock the entire command was in bivouac on Maryland soil", DOC, SUP, ['stuart_mid'])
    r.el('action', 'Cross into Maryland', base=1, note=None)
    r.el('plan note', '03:00 (W-GC per approach note) vs “dawn” (V1 note of W-GC)', 'The plan carries 03:00 and dawn; the reports carry before midnight (Stuart), midnight (Alexander), and the night of Jun 27-28 (newspapers)', DOC, CONF, ['stuart_mid', 'alex_mid', 'cht_seneca'], scenario=['A', 'B', 'C', 'D', 'E', 'F'])
    return r


def T1_026():
    r = R('T1-026', tags='W-GC; CAV-Stuart-W')
    r.el('time', 'Jun 28 (day)', 'More than 125 best-model United States wagons with teams were secured at Rockville on Jun 28', DOC, SUP, ['stuart125'])
    r.el('place', 'Rockville, MD', base=1)
    r.el('unit', 'Stuart’s brigades', "Stuart: 'my command' secured the wagons at Rockville", DOC, SUP, ['stuart125'])
    r.el('action', 'Capture a wagon train at', base=2, note='the train was about eight miles long (Alexander)')
    r.el('count', 'Rockville (about 140 wagons)', 'Wagons captured at Rockville: more than 125 (Stuart); 150 (Halleck, Meigs); about 140 (Chicago Daily Tribune); 175 (New-York Daily Tribune); 178 (Evening Star, National Intelligencer)', DOC, CONF,
          ['stuart125', 'halleck150', 'cht_140', 'tri_175', 'star_178h'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('plan note', 'Count: 125+ / ≈150 / ≈140', 'The counts 125+ (Stuart), about 150 (Halleck, Meigs) and about 140 (Chicago Daily Tribune)', DOC, CONF, ['stuart125', 'halleck150', 'cht_140'], scenario=['A', 'B', 'C'])
    return r


def T1_028():
    r = R('T1-028', tags='W-GC; OR-Gordon')
    recut(r, 'T1-028', 'gord_1200', ['We moved by the direct pike to Wrightsville', 'reported by the commanding officer', 'at 1,200 men, strongly intrenched'], 'g1200')
    recut(r, 'T1-029', 'early_smoke', ['A short time before night, I rode out in the direction of Columbia Bridge', 'I saw an immense smoke rising in the direction of the Susquehanna', 'to proceed from the burning of the bridge in question'], 'smoke')
    r.el('time', 'Jun 28', 'Early saw an immense smoke over the Susquehanna a short time before night on Jun 28 (Gordon marched into York that morning); Jacobs: Sunday, June 28, a portion of his command was sent to Wrightsville', DOC, SUP, ['smoke', 'early_york28', 'jac_wright'])
    r.el('place', 'Wrightsville, Susquehanna', 'Gordon moved by the direct pike to Wrightsville, on the Susquehanna', DOC, SUP, ['g1200'])
    r.el('unit', 'Gordon’s brigade (Early’s division),', "Gordon's brigade; Early reports Gordon's expedition and the burning of the bridge", DOC, SUP, ['g1200', 'smoke'])
    r.el('count', '≈20-mile march', 'The march of 20 miles (Gordon: excessive fatigue of the men from the march of 20 miles; Early: a little over 20 miles on a very warm day)', DOC, SUP, ['gord_20', 'early_warm'])
    r.el('action', 'Reaches the river; militia', 'Gordon reached the Susquehanna at Wrightsville and found a body of Pennsylvania militia, strongly intrenched, which fled at the bursting of the third shell (Early)', DOC, SUP, ['g1200', 'early_fled'])
    r.el('count', '(about 1,200 opposed)', 'The militia numbered about 1,200 (Gordon, the figure of their captured commander) or 1,300 (Early, some 1,300 strong; Ewell: 1,300)', DOC, CONF, ['g1200', 'early_1200'], scenario=['G1200', 'E1300'],
         note='two values: 1,200 (Gordon) and 1,300 (Early; Ewell p. 443); the correction record read Early as 1,200, the printed text reads 1.300')
    r.el('action', 'burn the bridge;', 'The bridge was fired about midway by the retreating militia and was entirely consumed; it was one mile and a quarter long', DOC, SUP, ['gord_fired', 'gord_fire', 'early_bridge'])
    r.el('action', 'Gordon forms lines to stop the town fire', "Gordon formed his brigade in line around the burning buildings and resisted the progress of the flames until they were checked", DOC, SUP, ['gord_line'])
    r.el('plan note', 'OR-Gordon report undated in extract; W-GC places arrival Jun 28', 'Early dates the smoke and the burning on the evening of Jun 28 (a short time before night); Jacobs dates the march of Gordon to Wrightsville Sunday Jun 28', DOC, SUP, ['smoke', 'jac_wright'])
    return r


ROWS = [T1_024, T1_026, T1_028]

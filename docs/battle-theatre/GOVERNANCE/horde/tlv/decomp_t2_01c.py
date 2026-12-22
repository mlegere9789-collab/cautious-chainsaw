"""T2 series, batch 1 part c (T2-023 to T2-030)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_W = "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)"


def T2_023():
    r = R('T2-023', tags='SS-MCPH; ECW-HOSP; NPS-BLD')
    s_m = r.look('the McPherson barn in OR27', r"mcpherson.{0,200}barn|barn.{0,200}mcpherson",
                 read="1 hit, read: a report of Jul 1 (offset 1190120 of part 1) names the retreat 'from McPherson's barn to the Seminary' by Colonel Dana's brigade; it places the barn in the fight of the morning and says nothing of a hospital, a capture or a night")
    s_l = r.look('Major Lauson / 55th Virginia at the McPherson barn', r"lauson|55th virginia.{0,300}(barn|hospital)|fifty-fifth virginia.{0,300}(barn|hospital)",
                 read="1 hit, read: a cavalry report of battle-flags captured from the 40th, 47th and 55th Virginia (an action in June); unrelated to a barn or Major Lauson")
    r.el('time', 'Jul 1 night [NIGHT]', 'The barn is a hospital on the night of Jul 1', INF, X, (), search=[s_m], note="the date is inferred by the plan's source note; no held text")
    r.gap('place', 'McPherson barn', 'The McPherson barn', search=[s_m], tier=INF)
    r.gap('unit', '55th Virginia (Maj. Lauson) and Union wounded', 'The 55th Virginia (Major Lauson) and Union wounded are at the barn', search=[s_l], tier=INF)
    r.gap('action', 'Barn captured and used as a field hospital (I Corps and Confederate wounded).', 'The barn is captured and used as a field hospital for I Corps and Confederate wounded', search=[s_m], tier=INF, note='no non-lead primary or NPS building record held')
    r.gap('action', 'The barn survives today; it did not burn.', 'The barn survives today and did not burn', tier=INF, note='a modern-source claim; no NPS building record held')
    r.gap('plan note', 'Date inferred as July 1 by the source note.', 'The date is inferred as Jul 1', tier=INF, note="the plan's own statement of how the date was got")
    r.gap('plan note', 'CORRECTION carried: the McPherson barn did not burn on July 1; the house burned in 1895.', 'The McPherson barn did not burn on Jul 1; the house burned in 1895', tier=INF, note='a modern-source claim; no held text')
    return r


def T2_024():
    r = R('T2-024', tags='SS-KLINGLE')
    s_k = r.look('the Klingle farm and its wounded in OR27', r"klingle")
    r.el('time', 'Jul 1 night [NIGHT]', 'The wounded were sheltered through the night of Jul 1', INF, X, (), search=[s_k])
    r.gap('place', 'Klingle farm, east of the Emmitsburg Road', 'The Klingle farm lies east of the Emmitsburg Road', search=[s_k], tier=INF)
    r.gap('unit', '14-16 wounded Confederates; Klingle family', '14 to 16 wounded Confederates and the Klingle family', search=[s_k], tier=INF)
    r.gap('action', 'Wounded sheltered in the house through the night;', 'The wounded are sheltered in the house through the night', search=[s_k], tier=INF)
    r.gap('action', 'the family leaves on July 2.', 'The Klingle family leaves on Jul 2', search=[s_k], tier=INF)
    return r


def T2_025():
    r = R('T2-025', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    s_c = r.look("Lee cancelling the shift order after Ewell's report", r"(lee|commanding general).{0,200}(countermand|cancel|revoke).{0,200}(ewell|shift|right)|(countermand|cancel).{0,100}orders.{0,100}ewell")
    r.gap('time', 'Jul 1 ~22:00 [NIGHT]', 'The exchange is at about 22:00', tier=INF, note='EPP; Ewell reports that he returned to his headquarters after 12 o\'clock at night', search=[s_c])
    r.el('place', 'Confederate left', "Ewell was on the Confederate left with Johnson's division and returned to his headquarters after 12 o'clock at night", DOC, PART, ['e_orders'])
    r.el('unit', 'Ewell to Lee', 'Ewell represented to the commanding general that the hill was unoccupied by the enemy; the commanding general decided to let him remain', base=1)
    r.el('action', 'Ewell, unaware Johnson had not taken Culp’s Hill,', "Ewell sent orders to Johnson after 12 o'clock at night to take possession of the hill if he had not already done so", DOC, PART, ['e_orders'], note="that Ewell was unaware of Johnson's failure to take the hill is the plan's reading")
    r.el('action', 'says an attack is possible;', 'Ewell represented that the hill was unoccupied by the enemy and commanded their position', base=1)
    r.el('action', 'Lee cancels the shift order.', 'The commanding general decided to let Ewell remain (the order to draw his corps to the right was not carried out)', base=1, support=PART, note="the report says Lee decided to let him remain; 'cancels the shift order' is the plan's wording")
    return r


def T2_026():
    r = R('T2-026', tags='W-D1')
    s_g = r.look("Early sending Gordon and Smith to the York Pike on Jul 1 evening", r"early.{0,400}(york pike|york road).{0,300}(gordon|smith)|(gordon|smith).{0,200}(york pike|york road).{0,300}early")
    r.el('time', 'Jul 1 evening [NIGHT]', 'Early rode to find the corps commander for the purpose of urging an immediate advance', DOC, PART, ['e_urge'], note='no hour in the passage; the plan says hour not stated; evening')
    r.el('place', 'Culp’s Hill debate / York Pike', 'Early rode to find the corps commander', DOC, PART, ['e_urge'])
    r.el('unit', 'Early, Gordon, Brig. Gen. William Smith', "Early's report of urging an immediate advance names the corps commander; Gordon and Smith are not named in the passage", DOC, PART, ['e_urge'])
    r.el('action', 'Early opposes attacking Culp’s Hill when Union troops are reported on the York Pike', "Early rode to find the corps commander 'for the purpose of urging an immediate advance'; the plan's 'opposes attacking' is contradicted by his own report", DOC, CONF, ['e_urge'], scenario=['A', 'B'], note='two readings carried: opposes (the plan, W-D1) and urges (his report); no default')
    r.el('action', 'and sends Gordon and Smith.', 'Gordon and Smith are sent toward the York Pike', DOC, PART, ['e_urge'], search=[s_g], note="the passage cited does not state it; the record's remaining-unsupported list names this detachment")
    r.el('plan note', 'Hour not stated; evening.', 'The hour is not stated', INF, X, (), note="the plan's own admission")
    return r


def T2_027():
    r = R('T2-027', tags='13MA')
    s_b = r.look('the 13th Massachusetts rails and rifle pit on the night of Jul 1-2', r"(thirteenth massachusetts|13th massachusetts).{0,500}(rail|rifle.?pit|bryan)|bryan.{0,300}(thirteenth|13th) massachusetts",
                 read="1 hit, read: a regiment's report that it marched 'by the right flank in rear of the thirteenth Massachusetts regiment across the railroad embankment' on Jul 1; no rails, rifle pit or Bryan farm")
    s_y = r.look('the Bryan farm in OR27', r"bryan.{0,8}(house|barn|farm|orchard|lane)|(house|barn|farm|orchard|lane) of .{0,15}bryan")
    r.el('time', 'Jul 1-2 night [NIGHT]', 'The 13th Massachusetts spent the night of Jul 1-2 undisturbed', INF, X, (), search=[s_b])
    r.gap('place', 'Cemetery Ridge, south of the Bryan farm', 'The position is on Cemetery Ridge south of the Bryan farm', search=[s_y], tier=INF)
    r.gap('unit', '13th Massachusetts (Robinson’s division, I Corps)', 'The 13th Massachusetts, Robinson\'s division, I Corps', search=[s_b], tier=INF)
    r.gap('action', 'Gathers rails and digs a rifle pit;', 'The regiment gathers rails and digs a rifle pit', search=[s_b], tier=INF)
    r.gap('action', 'stays undisturbed overnight.', 'The regiment stays undisturbed overnight', search=[s_b], tier=INF)
    r.gap('plan note', 'Documented digging by lantern or moon is not stated; cloud hid the moon (Nofi).', 'Digging by lantern or moon is not stated; cloud hid the moon', tier=INF, note="the plan's own admission; the cloud statement is a secondary reading")
    return r


def T2_028():
    r = R('T2-028', tags='SS-CALEF; CALEF-CWT')
    s_c = r.look("Calef's battery of six 3-inch rifles and the Third Corps position", r"calef.{0,400}(three-inch|3-inch).{0,200}(rifle)|(six).{0,60}(three-inch|3-inch).{0,200}calef")
    r.el('time', 'Jul 1 night [NIGHT]', 'Calef: remained in this position until toward evening, when we moved to the left about a mile and bivouacked for the night', DOC, PART, ['c_mile'], note="the night's date is the plan's assumption ('July 1 night assumed')")
    r.el('place', 'Cemetery Ridge, Union left, and the Baltimore Pike', 'The battery moved to the left about a mile and bivouacked', DOC, PART, ['c_mile'], note='the report gives the distance and the direction only')
    r.el('unit', 'Calef’s Battery A, 2nd US (six 3-inch rifles);', "Calef's report: the battery's own account", DOC, PART, ['c_mile'], search=[s_c], note='the battery is the reporting unit; the six 3-inch rifles are not in the passage')
    r.gap('unit', 'Third Corps position', "The battery's night position is near the Third Corps", search=[s_c], tier=INF, note='not in the passage')
    r.el('action', 'Monument says the battery was resupplied after July 1 and at night stood about a mile to the left near the Third Corps.', 'Calef: moved to the left about a mile toward evening and bivouacked for the night', base=1, support=PART, note='the report states the mile and the bivouac; the resupply and the Third Corps are the monument text\'s (a lead)')
    r.el('plan note', 'Night date not explicit on the monument text as relayed; July 1 night assumed.', 'The night is assumed to be Jul 1', INF, X, (), note="the plan's own statement")
    return r


def T2_029():
    r = R('T2-029', tags='')
    s_p = r.look('picket fires, sentry posts and picket details of the armies on the night of Jul 1', r"(picket|sentr(y|ies)|sentinel)s?.{0,40}\bfires?\b.{0,60}(night|dark)|no fires.{0,100}(picket|line)|(picket|sentry) (posts?|details?) .{0,60}(night of the 1st|night of july 1)")
    r.notclaimed('none (open gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source that would settle it: regimental histories and OR reports of the picket details (for example Gibbon, Hays, Geary, Early, Rodes).', "the plan's list of where to look; not a claim of this row")
    r.el('time', 'Jul 1 night (all night) [NIGHT]', 'Johnson: pickets were thrown well to the front and the troops slept on their arms; Geary: the command rested on their arms during the night', DOC, PART, ['j_pick', 'g_rest'])
    r.el('place', 'Union lines and Confederate lines, pickets', 'Pickets were thrown well to the front (Johnson, Confederate); the command rested on their arms (Geary, Union)', DOC, PART, ['j_pick', 'g_rest'])
    r.el('unit', 'Pickets of both armies', 'Pickets of Johnson\'s division (Confederate); Geary\'s command (Union) rested on their arms', DOC, PART, ['j_pick', 'g_rest'])
    r.gap('action', 'Picket detail, picket fires, sentry posts: no source retrieved.', 'Picket details, picket fires and sentry posts', search=[s_p], note='the plan itself says no source was retrieved; the OR passages above give pickets and sleeping on arms only')
    return r


def T2_030():
    r = R('T2-030', tags='ENV-NIGHT')
    s_f = r.look('campfires and cooking in rear camps on the night of Jul 1', r"(camp.?fires?|fires).{0,200}(rear|cook).{0,100}(night|dark)|(cook|coffee).{0,100}(camp.?fires?|fires).{0,100}(night|dark)",
                 read="1 hit, read: a New Jersey regiment's report of a June march ('orders were that no fires should be built; received orders to build fires and cook two days' rations'); not the night of Jul 1 and not a statement of rear-camp practice")
    r.el('time', 'Jul 1 night [NIGHT]', 'The night of Jul 1', PROC, 'procedural', (), note='a design hypothesis of the plan (unsourced military practice)')
    r.el('place', 'Camps of both armies', 'The camps of both armies', PROC, 'procedural', (), note='a design hypothesis')
    r.el('unit', 'Rear camps', 'Rear camps', PROC, 'procedural', (), note='a design hypothesis')
    r.el('action', 'Campfires and cooking in rear camps; no fires on contact lines.', 'Campfires and cooking in the rear camps; no fires on the lines of contact', PROC, 'procedural', (), search=[s_f], note='a procedural reconstruction, marked as such; no held text states it')
    r.el('plan note', 'Design hypothesis from the environment note (unsourced military practice); show fires at 2000-2500 K, low intensity, in rear areas only.', 'Show fires at 2000 to 2500 K, low intensity, in rear areas only', PROC, 'procedural', (), note='a rendering instruction of the plan; not a historical claim')
    return r


ROWS = [T2_023, T2_024, T2_025, T2_026, T2_027, T2_028, T2_029, T2_030]

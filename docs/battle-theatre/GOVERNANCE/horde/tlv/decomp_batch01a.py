"""Batch 1 (part a): decomposition of 14 of the 40 rows of horde/tlv/batch-01.jsonl into atomic elements (DEC-TLV-ELEMENTS). Spans are copied from the printed row."""
from decomp_lib import R

G, I, X, DOC, INF, GAPT, PROC = 'gap', 'inferred', 'unsupported', 'documented', 'inferred', 'open gap', 'plausible-procedural'
S, SUP = 'supported', 'supported'


def T2_008():
    r = R('T2-008', tags='HN-WF; HN-KH')
    s_sp = r.look('the spades and shovels of the 6th Wisconsin, and the 6th Wisconsin at the works on Jul 1', r"dozen spades|spades and shovels|sixth wisconsin.{0,200}(intrench|breastwork|spade)")
    s_kn = r.look("Stevens' Knoll in the OR27", r"stevens.{0,3} knoll")
    s_n = r.look("the whole division at work by nightfall (logs and earth)", r"(intrench|breastwork|log).{0,200}(wadsworth|division).{0,100}night|wadsworth.{0,300}(intrench|breastwork)",
                 read="one hit, read: the 7th Indiana's own report (the passage already cited): its regiment, by command of Wadsworth, took position on the hill east of Gettysburg and began a temporary breastwork; it says nothing of the rest of the division or of nightfall")
    r.el('time', 'Jul 1 evening (about 18:00-21:00)', 'The first works begin on the evening of Jul 1, about 18:00-21:00', INF, X, (), note='the plan infers the window from "evening" and "by nightfall"; the 7th Indiana passage prints no hour', register=None)
    r.el('place', "Culp’s Hill north slope, Stevens’ Knoll to the summit", "The works are on Culp's Hill, north slope, from Stevens' Knoll to the summit", INF, X, (), note="the held report says only 'the hill east of Gettysburg'; Stevens' Knoll is in no OR27 text", search=[s_kn])
    r.el('unit', "Wadsworth’s 1st Division, I Corps", "Wadsworth's 1st Division, I Corps builds the works", INF, SUP, ['g_bw'], note='shown by one regiment of the division (the 7th Indiana, Cutler\'s brigade) speaking for itself, not by a report of the division')
    r.gap('unit', '(6th Wisconsin first, Dawes)', 'The 6th Wisconsin (Dawes) is first', search=[s_sp])
    r.el('action', 'First rudimentary works begin.', 'A temporary breastwork is begun at once on taking position on the hill east of Gettysburg (7th Indiana)', base=1)
    r.gap('action', 'The 6th Wisconsin starts on its own initiative with about a dozen spades and shovels from its regimental wagon', 'The 6th Wisconsin starts on its own initiative with about a dozen spades and shovels from its regimental wagon', note='Dawes\'s memoir (written decades later) is the only source and is not held as text', tier=INF, search=[s_sp])
    r.gap('action', 'the rest of the division follows by nightfall (logs and earth)', 'The rest of the division follows by nightfall, with logs and earth', search=[s_n])
    r.notclaimed('Time window is inferred from ‘evening’ and ‘by nightfall’.', "the plan's own statement of how it inferred the window; the window itself is the time element above, marked as a gap")
    r.notclaimed('Do not show these works as finished profiles;', 'a display instruction of the plan, not a historical claim')
    r.gap('plan note', 'later reconstruction by veterans and the CCC changed the surviving earthworks.', 'Later reconstruction by veterans and the CCC changed the surviving earthworks', note='a post-war statement; no held 1863 text speaks to it')
    return r


def T2_114():
    r = R('T2-114', tags='SS-WARFIELD')
    s_w = r.look('the Warfield house (property) in the OR27', r"warfield")
    r.el('time', 'Jul 2 afternoon', 'Kershaw came into the open field about 3 p. m. on Jul 2', DOC, SUP, ['k_3pm'], note='the passage prints about 3 p.m.; "afternoon" is the printed row\'s word and is covered by it')
    r.gap('place', 'Warfield house and Millerstown Road', 'The place is the Warfield house and the Millerstown Road', note='no OR27 text names the Warfield house; Kershaw names a road wall', search=[s_w])
    r.el('unit', 'Kershaw’s brigade forms;', "Kershaw's column came into the open field and formed behind the road wall", base=1)
    r.gap('action', 'Confederate artillery east of the house', 'Confederate artillery stands east of the house', search=[s_w])
    r.gap('action', 'Kershaw forms at the Warfield house; artillery positioned east of the house draws counterbattery fire;', 'Kershaw forms at the Warfield house and the artillery east of it draws counterbattery fire', note='the house is not named in the OR27; no counterbattery report at this place was found', search=[s_w])
    r.gap('action', 'orchard, garden and buildings are badly damaged.', 'The orchard, garden and buildings are badly damaged', note='rests on an NPS page that is not held as text')
    r.gap('plan note', 'Fence loss claims at Warfield are documented; clock time not stated.', 'Fence loss claims at the Warfield property are documented', note='the claims are the NPS page\'s, not held; "clock time not stated" is the plan\'s own admission', tier=INF)
    return r


def T2_123():
    r = R('T2-123', tags='PHIF; W-D2')
    s_b = r.look("the second line of Hood's division: G. T. Anderson left, Benning right", r"anderson.{0,250}benning.{0,250}(second line|rear line|support)|benning.{0,250}anderson.{0,250}(second line|support)",
                 read="one hit, read: Robertson (OR27-2) sent to Generals Anderson and Benning 'urging them to hurry up to my support' and they 'came up, joined us, and fought gallantly'; it states no left/right order of a second line and no strength")
    s_n = r.look('2,600 and 2,800 men on the two lines of Hood\'s division', r"2,?600.{0,200}2,?800|2,?800.{0,200}2,?600")
    s_p = r.look("Biesecker's Woods in the OR27", r"biesecker")
    r.el('time', 'Jul 2 ~15:30', 'Positions are taken about 15:30', INF, X, (), note='Benning was told about 2 or 3 p.m. that the division would attack (Benning p.414); no report prints 15:30 for the positions', search=[])
    r.gap('place', 'Biesecker’s Woods', "The positions are in Biesecker's Woods", search=[s_p])
    r.el('unit', "Hood’s division: front line Robertson (Texas Brigade) left, Law right;", "Robertson is ordered to keep his right well closed on Law's left and to let his left rest on the Emmitsburg pike (front line: Robertson left, Law right)", base=1)
    r.gap('unit', 'rear line G. T. Anderson left, Benning right', 'Rear line: G. T. Anderson left, Benning right', search=[s_b])
    r.gap('count', '(about 2,600 front, 2,800 second)', 'About 2,600 men on the front line and 2,800 on the second', search=[s_n])
    r.el('action', 'Positions taken.', 'Benning was informed by Hood about 2 or 3 p. m. that the division would attack (the preparation of the position)', DOC, 'partial', ['be_23'], note='the passage states the notice of the attack, not that the positions were taken')
    return r


def T2_130():
    r = R('T2-130', tags='SS2')
    r.cite_re('cald', 1, r"was dispatched to the scene of conflict\. The division was assigned to its position by one of Major-General Sykes' staff", expect='Hancock')
    s_f = r.look('five Reserve batteries under McGilvery sent to the Wheatfield Road', r"five .{0,40}batteries.{0,200}mcgilvery|mcgilvery.{0,200}five .{0,40}batteries")
    s_s = r.look("Sykes sends his lead division to the left on Jul 2", r"sykes.{0,200}(first division|lead|advance).{0,200}(left|round top)",
                 read="3 hits, read: (1) a report that the Fifth Corps 'came up' and was put in position by General Sickles to the left of the Third Corps; (2) Hancock's passage already cited (Caldwell's division, assigned its position by a staff officer of Sykes); (3) Crawford's orders of Jul 3 from Sykes: none states that Sykes sent his lead division to the Wheatfield")
    r.el('time', 'Jul 2 ~16:00', 'The moves are made about 16:00', INF, X, (), note='McGilvery received his order at about 3.30 p.m. (McGilvery p.881); Hancock prints no hour in the passage found')
    r.el('place', 'Union left', 'The moves are on the Union left (McGilvery is ordered to report to General Sickles, Third Corps)', INF, SUP, ['mc_330'], note='"Union left" is the plan\'s area name; the report names the Third Corps, not the left')
    r.gap('unit', 'McGilvery with five Reserve batteries;', 'McGilvery with five Reserve batteries', note='the OR27 prints three (Hunt p.235) and two (Tyler p.872): a count conflict, not a count of five; the batteries are carried as unsupported until the owner chooses', search=[s_f])
    r.el('unit', 'Hancock’s division;', "Hancock's First Division, Caldwell commanding, was sent to the assistance of the Third Corps with orders to report to General Sykes", DOC, SUP, ['cald', 'ha_cal'], note='Hancock p.369; the place on the line is stated by the second quotation')
    r.gap('unit', 'Sykes’s lead division', "Sykes's lead division", search=[s_s])
    r.el('action', 'Hunt sends five Reserve batteries under McGilvery to the Wheatfield Road;', 'McGilvery received an order at about 3.30 p.m. to report to General Sickles with one light 12-pounder and one rifled battery', base=1, tier=DOC, support='partial', note='states an order to report to Sickles with two batteries, not five batteries to the Wheatfield Road')
    r.el('action', 'Hancock sends a division;', "Hancock's First Division (Caldwell) was dispatched to the scene of conflict", DOC, SUP, ['cald'])
    r.gap('action', 'Sykes sends his lead division.', 'Sykes sends his lead division', search=[s_s])
    return r


ROWS = [T2_008, T2_114, T2_123, T2_130]

"""Batch 1 (part e): T2-016 and T2-125, the two rows for which the earlier part of the lane wrote evaluated proposals with new OR27 citations (horde/tlv/batch-01.proposals.jsonl)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T2_016():
    r = R('T2-016', basis='the seed row cut into atomic elements on the proposal record of batch 1 (new OR27 citations, 8 scenarios carried with no default)')
    r.el('time', 'Jul 1 ~20:00 (night march begins) [DUSK]', 'The march begins: just before dark (Wright), about 9 p.m. (Wright), about 10 p.m. (Torbert, Upton), 1 a.m. on Jul 3 as printed (Howe)', DOC, 'conflict', ['w_dark', 'wright9pm', 'torb35', 'upton32', 'howe33'], scenario=['H1', 'H2', 'H3', 'H4'], note='the OR27 itself prints four different starts; none is chosen')
    r.el('place', 'Manchester, Md.,', 'In camp near Manchester on the evening of Jul 1', base=1)
    r.el('place', 'about 30-35 miles from Gettysburg', 'The distance is 30 (Neill; Sedgwick "more than 30"), 32 (Upton), 33 (Howe; Wright "33 to 35") or 35 miles (Torbert)', DOC, 'conflict', ['sedg30', 'neill30', 'upton32', 'howe33', 'wright3335', 'torb35'], scenario=['D30', 'D32', 'D33', 'D35'], note='a conflict inside the Tier 2 reports')
    r.el('unit', 'VI Corps (Sedgwick)', 'The corps, in camp near Manchester, received orders to move to Taneytown and was immediately put in motion (Wright)', base=1)
    r.el('action', 'Receives march orders and is on the road within the hour;', 'Just before dark on the evening of Jul 1, the corps being in camp near Manchester, orders were received to move to Taneytown and the troops were immediately put in motion', base=1)
    r.el('action', 'marches through the night.', 'During the night other orders changed the destination to Gettysburg; the brigade started on the night of Jul 1, about 10 o\'clock, for Gettysburg (Torbert)', DOC, SUP, ['w_night', 'torb35'])
    r.el('plan note', 'Distance about 30 miles (W-D2) vs about 35 miles (SS1).', 'The OR27 prints 30, 32, 33, 33 to 35 and 35 miles', DOC, 'conflict', ['sedg30', 'neill30', 'upton32', 'howe33', 'wright3335', 'torb35'], scenario=['D30', 'D32', 'D33', 'D35'])
    r.el('plan note', 'Arrival times on July 2 conflict (see rows 14:00 SS1; W-D2 and 17:00).', 'Howe: reached the field at Gettysburg at 5 p. m.; Sedgwick: arrived on the afternoon of July 2', DOC, 'conflict', ['howe33', 'sedg30'], note='the arrival is the subject of the two rows named in the plan note; not resolved here')
    return r


def T2_125():
    r = R('T2-125', tags='CABELLR; ALEXR; W-D2', basis='the seed row cut into atomic elements on the proposal record of batch 1 (new OR27 citations: Alexander p.429-430, Cabell p.375)')
    s1 = r.look("Dearing's battalion at the Peach Orchard on Jul 2", r"dearing.{0,300}(peach orchard|emmitsburg)", read=None)
    r.el('time', 'Jul 2 afternoon', 'About 4 p. m. Alexander placed four batteries in action', DOC, SUP, ['al4pm'])
    r.el('place', 'Peach Orchard region', 'A peach orchard on the Emmitsburg pike, about 500 yards distant (Alexander); the edge of the wood by the Gettysburg-Emmitsburg road (Cabell)', DOC, SUP, ['al4pm', 'cabedge'])
    r.el('unit', 'Huger’s four batteries (Moody, Parker, Taylor, Rhett under Gilbert);', 'Four batteries (Moody, Parker, Taylor, Rhett under Lieut. Gilbert, the whole under Major Huger)', DOC, SUP, ['al4pm'])
    r.el('unit', 'Cabell’s battalion;', "Cabell's battalion took position on the edge of the wood by the Gettysburg-Emmitsburg road", DOC, SUP, ['cabedge'])
    r.gap('unit', 'Dearing', "Dearing's battalion is engaged here", search=[s1])
    r.el('action', 'Cabell’s guns are first to open from the edge of the woods by the Emmitsburg Road, the Peach Orchard battery 600-700 yards away.', "Cabell's battalion on the edge of the wood; directly in front about 600 or 700 yards distant a large number of batteries in a peach orchard; the battalion first to open fire", DOC, SUP, ['cabedge', 'ca_700', 'ca_first'])
    r.el('action', 'Alexander: Huger’s four batteries open about 16:00 about 500 yards from the enemy and silence the Union guns in half an hour.', 'About 4 p. m. four batteries in action against a heavy artillery and infantry force about 500 yards distant; after a spirited engagement of a half hour the enemy guns were silenced', DOC, SUP, ['al4pm', 'al_500'])
    r.gap('plan note', '36 Confederate guns fire about 30 minutes at the Peach Orchard and Houck’s Ridge at about 16:00 (W-D2).', '36 Confederate guns fire about 30 minutes at the Peach Orchard and Houck\'s Ridge about 16:00', note="no OR27 count of 36 guns; the OR27 names the peach orchard on the Emmitsburg pike, not Houck's Ridge; W-D2 is a lead")
    r.el('count', 'Alexander’s battalion total: 19 killed, 114 wounded, 6 missing (July 2-3), 116 horses lost.', "Alexander's battalion lost at Gettysburg (July 2 and 3) 19 killed, 114 wounded, 6 missing, 139 men; horses killed and disabled 116", DOC, SUP, ['al_loss', 'al116'])
    return r


ROWS = [T2_016, T2_125]

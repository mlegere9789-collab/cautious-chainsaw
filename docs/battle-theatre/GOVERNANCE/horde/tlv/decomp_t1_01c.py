"""T1 series, batch 1 part c: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'


def T1_010():
    r = R('T1-010', tags='ABT-Early')
    s_co = look(r, "Company E of White's battalion and Lt. H. M. Strickler", r"strickler|company e.{0,40}white")
    s_ca = look(r, "a raid on an abandoned camp of the militia", r"abandoned.{0,80}(camp|tents)|(camp|tents).{0,80}abandoned")
    s_ca2 = look(r, "a raid on an abandoned camp of the militia", r"abandoned.{0,80}(camp|tents)|(camp|tents).{0,80}abandoned", names=['jacobs', 'compiler'])
    r.el('time', 'Jun 26 early afternoon', 'The militia were met in the afternoon (Jacobs: about 3 p. m.; county history: in the afternoon)', DOC, PART, ['jac_3pm', 'hist_sent'], note="'early' afternoon is not stated; about 3 p. m. is Jacobs's hour")
    r.el('place', 'Chambersburg Pike', 'The regiment was sent out on the Chambersburg turnpike and met the rebels there (county history); the prisoners were taken on the Chambersburg pike (Dowling)', DOC, SUP, ['hist_sent', 'tri_dowling'])
    r.gap('unit', 'Co. E,', "Company E of the battalion made the charge", search=[s_co], note="the held reports name White's battalion and give no company")
    r.el('unit', 'White’s battalion', "White's cavalry battalion charged and routed the militia regiment in front of Gettysburg", DOC, SUP, ['gord_rout', 'ewell_rout'])
    r.gap('unit', '(Lt. H.M. Strickler)', 'Lt. H. M. Strickler commanded the company', search=[s_co], note="the only Strickler of the Official Records is a Union captain commanding scouts at Columbia bridge; no officer of White's battalion of that name")
    r.el('action', 'Charge scatters militia;', base=1)
    r.el('count', 'about 3 dozen captured;', 'About three dozen were captured: 36 paroled at Gettysburg and two officers taken along (Compiler), 40 (Jacobs); 170 (Ewell) and 175 (Early) for the whole affair; about 300 lost (a Union report)', DOC, CONF, ['cmp_stevens', 'jac_3pm', 'ewell_rout', 'early_175', 'star_300'], scenario=['A', 'B', 'C', 'D'])
    r.gap('action', 'troopers raid abandoned camp', 'The troopers raided the abandoned camp of the militia', search=[s_ca, s_ca2], note='no held text names an abandoned camp raided')
    return r


def T1_011():
    r = R('T1-011', tags='ABT-Early')
    s_b = look(r, "the Belmont road in the flight of the militia", r"belmont")
    s_b2 = look(r, "the Belmont road in the flight of the militia", r"belmont", names=['jacobs', 'compiler', 'hoke'])
    s_d = look(r, "Bell's cavalry disbanding near Rock Creek on the Hanover road", r"(bell|cavalry).{0,160}(disband|dispers|scatter).{0,120}(rock creek|hanover)", names=['jacobs', 'compiler', 'pierce'])
    s_rk = look(r, "Rock Creek on the Hanover road in the afternoon of Jun 26", r"rock creek.{0,150}(jennings|militia|bell)|(jennings|militia|bell).{0,150}rock creek", names=['jacobs', 'compiler'])
    r.el('time', 'Jun 26 afternoon', 'The rebels in force appeared about 3 p. m. (Jacobs); the cavalry overtook the militia in the afternoon (Richards)', DOC, SUP, ['jac_3pm', 'rich_witmer'])
    r.gap('place', 'Belmont Rd,', 'The flight went by the Belmont Road', search=[s_b, s_b2])
    r.el('place', 'Mummasburg Rd,', 'The militia took across the fields between Mummasburg and Gettysburg; rebel cavalry captured a number near Mr. Leer\'s on the Mummasburg road', DOC, PART, ['early_fields', 'cmp_leer'], note='the passages name the Mummasburg direction and the Mummasburg road; the order Belmont road, then Mummasburg road is not stated')
    r.gap('place', 'Hanover Rd at Rock Creek', 'The cavalry disbanded on the Hanover Road at Rock Creek', search=[s_d, s_rk])
    r.el('unit', 'Fleeing militia;', base=2)
    r.el('unit', 'Bell’s cavalry', base=5)
    r.el('action', 'Militia flee east across fields', base=2)
    r.gap('action', 'to Belmont Rd then Mummasburg Rd', 'The militia fled to the Belmont Road and then the Mummasburg Road', search=[s_b, s_b2])
    r.el('action', 'toward the rail station;', base=6)
    r.el('action', 'cavalry gallop through town and', "Bell's cavalry and the City Troop retired from town a short time before the rebels entered", DOC, PART, ['cmp_retired'], note="'retired from town' is the Compiler's; a gallop through the town is not stated")
    r.gap('action', 'disband near Rock Creek on Hanover Rd', 'The cavalry disbanded near Rock Creek on the Hanover Road', search=[s_d, s_rk])
    return r


def T1_012():
    r = R('T1-012', tags='ABT-Early')
    s_br = look(r, "a wooden bridge in the capture of the militia", r"(wooden|covered) bridge.{0,200}(militia|jennings|26th|captured|prisoner)|(militia|jennings|26th).{0,200}(wooden|covered) bridge", names=['jacobs', 'compiler', 'pierce'])
    s_by = look(r, "Bayly's Hill", r"bayly|bayley")
    s_by2 = look(r, "Bayly's Hill", r"bayly'?s hill", names=['jacobs', 'compiler', 'hoke'])
    r.el('time', 'Jun 26 afternoon', base=3)
    r.el('place', 'NE of town, Witmer farm', "The cavalry overtook the regiment at Witmer's house: on the Hunterstown road, four miles from the town (Pennypacker); 4 1/2 miles from Gettysburg on the Carlisle road (Richards)", DOC, PART, ['penny_witmer', 'rich_witmer'], note='the two accounts differ on the road; the farm of Witmer (Whitmer) is common to both')
    r.gap('place', 'near Bayly’s Hill', "The capture took place near Bayly's Hill", search=[s_by, s_by2])
    r.el('unit', 'French’s 17th Va Cav vs', "Col. French's cavalry was sent in pursuit of the militia (Early); Pennypacker has White's cavalry overtake the regiment", DOC, CONF, ['early_french', 'penny_witmer'], scenario=['A', 'B'])
    r.el('unit', 'militia rear guard (Capt. Carnahan)', 'The rear company of the regiment (Co. B, Capt. Carnaghan) was almost all captured (Pennypacker)', DOC, SUP, ['penny_carn'], note='the name is printed Carnaghan by Pennypacker; the Official Records do not name the captain')
    r.el('count', 'About 175 militia captured', base=4)
    r.gap('place', 'at a wooden bridge', 'The prisoners were taken at a wooden bridge', search=[s_br], note='no held account names a bridge at the capture')
    r.el('plan note', 'Request text said “17th PA cavalry”; source says 17th Virginia', "Col. William H. French's Seventeenth Virginia Cavalry reported to Early and remained with him until Gettysburg; Early sent French with his cavalry in pursuit of the militia", DOC, SUP, ['early_french', 'early_hays'])
    return r


ROWS = [T1_010, T1_011, T1_012]

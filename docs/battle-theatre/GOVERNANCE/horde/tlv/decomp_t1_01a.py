"""T1 series, batch 1 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS). Spans are copied from the printed row; each element is read against the held text."""
from decomp_t1_lib import R, look, cite_file

DOC, INF, X, SUP, PART, CONF, PP = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T1_001():
    r = R('T1-001', tags='HOSP-Letterman')
    r.cite_re('janes', 3, r"We have been short of nurses, surgeons, and transportation, both ambulance and railroad", expect='D1307')
    r.cites['d_janes']['author'] = 'Surg. Henry Janes, Gettysburg, to Surg. Letterman (dispatch of July 9, 1863)'
    s = look(r, "an ambulance shortage at Gettysburg stated in OR27", r"ambulances?.{0,80}(short|insufficient|not enough|lack|scarc|deficien)|(short|insufficien|lack|scarc|deficien)\w*.{0,50}ambulance",
             read="4 hits, all read: (1) Surgeon Janes, Gettysburg, 9 Jul 1863: short of nurses, surgeons and transportation, both ambulance and railroad (about 20,000 wounded; a shortage after the battle, no cause named); (2) a regiment's report of its march after the battle (the Potomac crossed at Berlin on the 19th, Warrenton Junction on the 25th): sick men sent to the rear for the deficiency in the number of ambulances (not Gettysburg); (3) a Confederate medical dispatch (OR27 pt 3, pp. 916-917) asking for 12 or 15 surgeons because of rapid movements, skirmishing and insufficient ambulance (the Confederate army); (4) an order to a cavalry command holding the Blue Ridge gaps to keep ready to move with its ambulances and ammunition train (no shortage). None says that the cut of Hooker produced an ambulance shortage")
    r.el('time', 'June (before Jun 26; date n/s)', base=3)
    r.el('unit', 'Army of the Potomac Medical Department', 'The department is the medical department of the Army of the Potomac (Surg. Letterman, Medical Director)', DOC, SUP, ['c1'])
    r.el('action', 'Hooker cuts medical transport to about two wagons per brigade', base=1)
    r.el('action', 'over Letterman’s objection', base=2)
    r.el('plan note', 'Sets the Union ambulance shortage at Gettysburg', 'The cut of the department\'s transport set up a shortage of ambulances at Gettysburg', DOC, PART, ['c2', 'c5', 'janes'], search=[s],
         note='Letterman (p. 199): shelter and supplies for the wounded at Gettysburg were less abundant than necessary on account of the reduced transportation; Janes (9 Jul): short of transportation, both ambulance and railroad; no held text says the ambulance shortage was caused by the cut')
    return r


def T1_002():
    r = R('T1-002', tags='CAV-Stuart-W; CAV-ABT')
    r.cite_re('chamb', 2, r"w\. ?h\. ?f\. Lee's, commanded by Chambliss", expect='Stuart')
    r.cite_re('lee_around', 2, r"General Stuart determined to .{0,6}ass around the rear of the Federal Army with three brigades", expect='Lee')
    r.el('time', 'Jun 25 ≈01:00 (context)', base=1)
    r.el('place', 'Salem Depot, VA', 'The brigades rendezvoused secretly near Salem Depot', DOC, SUP, ['rend'])
    r.el('unit', 'Stuart’s 3 cavalry brigades (Hampton, F. Lee, Chambliss)', "Hampton's, Fitz. Lee's and W. H. F. Lee's brigades (the last commanded by Colonel Chambliss, who is named for it in the same report)", DOC, SUP, ['rend', 'chamb'])
    r.el('action', 'Stuart departs on the ride around the Union army;', "Stuart determined to pass around the rear of the Federal Army with three brigades and marched from Salem on the night of June 24 (Lee); the brigades moved out at 1 o'clock at night (Stuart)", DOC, SUP, ['lee_around', 'move'])
    r.el('action', 'Federal infantry blocks the planned route;', base=2)
    r.el('action', 'Lee’s army will have no main cavalry screen on the Gettysburg axis until Jul 2', "Lee's movements before the battle were much embarrassed by the absence of the cavalry; Stuart's advance reached Gettysburg July 2", DOC, SUP, ['lee321', 'lee307', 'arr'])
    r.el('plan note', 'Sets up Stuart’s absence;', "The absence of Stuart's three brigades left the army without its cavalry before the battle", DOC, SUP, ['lee321'])
    r.el('plan note', 'Jenkins,', base=6)
    r.el('plan note', 'Imboden and', base=7)
    r.el('plan note', 'Jones/Robertson operate separately', base=3)
    return r


ROWS = [T1_001, T1_002]

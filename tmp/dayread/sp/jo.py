import sys;sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from vd import *
g='johnson'
L,ev,dec=maps(g)
edit(g,['0135'],as_of='1863-07-03',note_add="The report narrates one action only: at about daybreak on Friday [3d] the regiment occupied the hill and 'a short time after daylight, we became engaged' (about 1,100 characters before the quote); it names no earlier fighting, so the going into action is 3 July 1863 (as in line 0136, the officers of the same sentence).")
edit(g,['0163'],note_add="The tally is the regiment's total loss for the report (the number that went into action, lines 0135 and 0136); the report narrates fighting on 3 July only, but it does not say that the whole loss fell on that day, and the Guild and Addenda rows count the same regiment's loss at Gettysburg, so as_of stays the span of the battle, 1 to 3 July 1863.")
edit(g,['0161'],note_add="The closing sentence is the regiment's total for the report, 'the engagement at Gettysburg', which the report narrates from the march of 1 July; the fighting it describes is that of 3 July, but the sentence does not date the loss and the morning of the 2d names skirmishers firing, so as_of stays the span 1 to 3 July 1863 (the same quantity as the Guild and Addenda rows).")
edit(g,['0142','0144','0145','0146','0147'],as_of='1863-07-02',note_sub=("The quote does not state the day; as_of is the span of the battle, 1 to 3 July 1863.","The quote names no day itself, but it stands in the report's one account of the brigade's action, the advance 'at the lateness of the hour' in 'the darkness in the woods' of the evening of 2 July (the report dates 1 July and the daylight of 2 July before it and names no later day); as_of is 2 July 1863, as for line 0141 (the same sentence)."))
edit(g,['0153'],note_add="The quote says only 'before the battle' and the article gives no day of the muster; the range 1 to 3 July is kept as the span in which the brigade went into the battle (the article's attack ran from 9 P.M. July 2d to the morning of the 3d).")
edit(g,['0157'],waive=("ASOF_WIDE","the diary entry is dated July 4, the day the total was written; the loss itself accumulated in the attack of the night of 2 July and the morning of 3 July (the article gives 9 P.M. July 2d to 10 A.M. July 3d) and the passage dates no day of it, so the span 2 to 4 July (attack to entry) is kept"))
edit(g,[i for i,o in ev.items() if o['field']=='dress' and o['as_of']=='1863-06-01/1863-06-30'],waive=("ASOF_WIDE","the statement describes the army as it started the campaign: the paragraph cites the return of 31 May 'just four days before the commencement of the movement' and the next paragraph has Ewell's corps resume the march on 11 June; the arms and shoes sentence itself names no day (31 May is the date of a return the statement does not cite), so the month of June in which the campaign opened is kept"))
E_=json.load(open(ROOT+'tmp/dayread/edits-johnson.json'))
for i,o in ev.items():
    if i in E_:
        e=E_[i]
        if 'as_of' in e:
            r="The sentence is the report's going into action; the report narrates one action only, the engagement of 3 July after daybreak; sibling line 0136 (officers of the same sentence) was already 3 July." if i.endswith('0135') else "Same sentence as line 0141 (Jones wounded in the evening advance of 2 July, the one action the brigade report narrates, after 1 July and the daylight of 2 July); sibling lines made consistent."
            verdict(g,[i],'changed',r,e['as_of'])
        else: verdict(g,[i],'kept (note/waiver reason made true)',str(e.get('note_add') or e.get('waive'))[:260])
        continue
    rid=o.get('report_id'); a=o['as_of']
    if rid=='OR27-2-R424' and a=='1863-07-01/1863-07-03': r,v="The organization table is headed 'Organization of the Army of Northern Virginia at the battle of Gettysburg, July 1-3': the printed span; the row names no day.",'kept'
    elif rid=='OR27-2-R424': r,v="Single day from the table's own footnote (commanders as reported for June 14); not a range.",'kept (single day)'
    elif rid=='OR27-2-R427' and '/' in a: r,v="Return titled 'at the battle of Gettysburg, Pa., July 1, 2, and 3, 1863' (Guild, p. 330ff) and Addenda 'Casualties ... at the battle of Gettysburg, July 1-3' (p. 338ff): the printed span; the row/footnote names no day of its own (waiver reason on the footnote lines true: the only day the probe found is the report's dateline 'July 2U').",'kept'
    elif rid=='OR27-2-R481': r,v="Inclosure block 'At Gettysburg' of the division statement: the brigade's whole Gettysburg loss; the block names no day.",'kept'
    elif a=='1863-06-01/1863-06-30': r,v="Early's army-wide statement of arms at the start of the campaign (return of 31 May four days before the movement; march resumed 11 June): no day stated; June kept.",'kept'
    elif '/' in a and a!='1863-07-01/1863-07-03': r,v="Read in context: quote dates the two wounds the evening of the 2d and next morning (3d); the day of Crane's accession is not given (waiver true); or McKim's loss figures of the attack 9 P.M. 2 July to 10 A.M. 3 July (157: through the diary entry of 4 July).",'kept'
    elif '/' in a: r,v="Report of the 5th/27th/48th/25th/44th Va: read in context; sentence undated, spans battle; see sibling decisions.",'kept'
    else: r,v="Single day stated or read in this report/context.",'kept (single day)'
    verdict(g,[i],v,r)

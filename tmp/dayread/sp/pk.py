import sys;sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from vd import *
g='pickett'
L,ev,dec=maps(g)
tx="Day read from the source: Hunton's account of the charge of Pickett's division at Gettysburg (this passage, with the 205 men behind the artillery and the 8th's loss) ends 'This was July 3, 1863, and was the high tide of the war' about 1,500 characters after the quote, so the event is dated 3 July 1863 by the author himself (same account as lines 0062 to 0064)."
edit(g,['0059','0060'],as_of='1863-07-03',note_add=tx)
edit(g,['0059','0060'],note_sub=("The quote does not state the day; as_of is the span of the battle, 1 to 3 July 1863. The quote and its surroundings state no day, so change.date is null.","change.date stays null: the day is read from the account, not from the sentence."))
edit(g,['0062','0064'],note_sub=("the scope of the line and the report ('the late battle near Gettysburg, Pa., July 3') name 3 July.","Hunton's own text names the day: the account of the charge ends 'This was July 3, 1863' (527 characters after the quote)."))
edit(g,['0063'],note_add="Hunton's account of the charge, which this sentence opens, ends 'This was July 3, 1863' (2,346 characters after the quote), so the day is the author's own.")
edit(g,['0077'],as_of='1863-07-01/1863-07-03',vset={'scope':'division, the fresh troops of the assault of Pickett, Pettigrew and Trimble'},note_set="Longstreet's memoir (1896), in the chapter comparing the assaults of Fredericksburg and Gettysburg. The passage names the assaulting columns of Pickett, Pettigrew and Trimble but no day; the day of that assault is dated in other lines of this group (Peyton's report, Hunton's account, Pickett's correction, Heth: 3 July) and not here, so as_of is the span of the battle and the earlier statement that a report in this passage names 3 July is withdrawn (the quote cited belonged to Peyton's report).")
E_=json.load(open(ROOT+'tmp/dayread/edits-pickett.json'))
for i,o in ev.items():
    rid=o.get('report_id'); a=o['as_of']
    if i in E_:
        e=E_[i]
        if 'as_of' in e:
            r={'0077':"Day was taken from a neighbouring report (Peyton's heading) not from this passage; the scope also named 3 July; the memoir passage names no day: range restored, scope reworded."}.get(i[-4:],"Hunton's account of the charge ends 'This was July 3, 1863' (author's own text, 1,500 characters after); event dated by the source.")
            verdict(g,[i],'changed',r,e['as_of'])
        else: verdict(g,[i],'kept (note corrected)',"Single day 3 July is Hunton's own ('This was July 3, 1863' after the quote); the old note cited Peyton's report, which is another source.")
        continue
    if rid=='OR27-2-R424': r,v="Table headed 'Organization of the Army of Northern Virginia at the battle of Gettysburg, July 1-3': printed span; no day for the row.",'kept'
    elif rid=='OR27-2-R427' and '/' in a: r,v="Return titled 'at the battle of Gettysburg, July 1, 2, and 3, 1863' / Addenda 'July 1-3': printed span; the row names no day.",'kept'
    elif i[-4:]=='0058': r,v="Longstreet's list of distinguished officers names no day for Kemper; the next sentence dates Barksdale (the 2d), not Kemper; waiver true; range kept.",'kept'
    elif i[-4:]=='0053': r,v="Taylor's statement that Corse's brigade remained at Hanover Junction and Pickett had three brigades at Gettysburg names no day: battle span, with the roster conclusion 'engaged: no'.",'kept'
    elif '/' in a: r,v="reviewed in context; undated, span of the battle",'kept'
    elif i[-4:]=='0080': r,v="Fremantle's diary entry '3d July (Friday)' precedes the sentence by 2,400 characters.",'kept (single day)'
    elif i[-4:]=='0078': r,v="Author says 'my attack of the 3d' 193 characters after the quote.",'kept (single day)'
    elif i[-4:]=='0079': r,v="Heth: 'The attack on July 3, known as Pickett's charge' in the same sentence.",'kept (single day)'
    else: r,v="Single day stated by the report (Peyton, 'July 3') or return date/footnote.",'kept (single day)'
    verdict(g,[i],v,r)

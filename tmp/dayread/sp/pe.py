import sys;sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from vd import *
g='pender'
L,ev,dec=maps(g)
edit(g,['0127'],as_of='1863-07-02',note_add="Dated by the report text before the quote: Pender was wounded late in the afternoon of 2 July, 'the command of the division devolved upon General Lane', who was informed by Ewell that he would move at dark and ordered Thomas and Perrin forward, 'supporting these two brigades with his own, commanded by Col. C. M. Avery'; the assumption of command is therefore the evening of 2 July (the sentence after the quote, 'although wounded on the 1st', refers to Lowrance). as_of is 2 July 1863; how long Avery kept the brigade is not stated here.")
for i in ['0132','0133','0134']:
    edit(g,[i],as_of='1863-07-03',note_add="Day read from the report: Lane's report narrates the brigade's engagement as the advance in support of Pettigrew on 3 July ('this bloody engagement') and states that 'our loss on the 1st and 2d' was 'but slight'; the regimental paragraph that holds this sentence follows that account ('desperate and hard-fought battle', 'leading their companies to the charge'), so the wound is placed on 3 July 1863 by inference (the sentence itself names no day).")
edit(g,['0136'],as_of='1863-07-01',note_add="The sentence states the composition of the division as it 'moved from that position at 8 o'clock on the morning of July 1' (the same sentence), so the organization is read as of 1 July 1863; the sentence does not say how long Perrin kept McGowan's brigade.")
edit(g,['0137'],note_add="The sentence names no day; 1 July is inferred as the day the brigade formed line of battle ('on the morning of July 1, we moved ... and formed line of battle', the first sentence of the report), the effective total being the strength that entered the battle against which the loss of the 1st to 3d is set.")
edit(g,['0138'],note_add="The passage names no day; 1 July is inferred as for line 0137 (the entry strength of the battle, set against the loss of the brigade).")
for i,o in ev.items():
    pass
E_=json.load(open(ROOT+'tmp/dayread/edits-pender.json'))
for i,o in ev.items():
    rid=o.get('report_id'); a=o['as_of']
    if i in E_:
        e=E_[i]
        if 'as_of' in e:
            r={'0127':"Report text before the quote dates it: Pender wounded late afternoon 2 July, division devolved on Lane, move at dark; Avery commands the brigade then (2 July). Waiver reason (only day near is the 1st, which belongs to Lowrance) was true but the day is in the preceding paragraph.",
               '0136':"The sentence states the division's composition as it moved on the morning of 1 July; waiver reason said the opposite, now narrowed."}.get(i[-4:],"Lane's report: the brigade's engagement is 3 July (charge in support of Pettigrew), losses of the 1st and 2d 'but slight'; the regimental paragraph follows that account. Inferred day, tier inferred.")
            verdict(g,[i],'changed',r,e['as_of'])
        else: verdict(g,[i],'kept (note made true, single day basis stated)',e['note_add'][:230])
        continue
    if rid=='OR27-2-R424': r,v="Table headed 'Organization of the Army of Northern Virginia at the battle of Gettysburg, July 1-3': printed span; no day for the row.",'kept'
    elif rid=='OR27-2-R427' and '/' in a: r,v=("Return titled 'at the battle of Gettysburg, July 1, 2, and 3, 1863' / Addenda 'July 1-3': printed span; footnote lines carry a true waiver (dateline 'July 2U' of the report only)."),'kept'
    elif i.endswith('0140'): r,v="History of the 33rd NC: the sentence follows the account of the third day's charge but also repeats the return figures of the whole battle (63 = return 1 to 3 July); it names no day; waiver true.",'kept'
    elif i[-4:] in('0144','0145'): r,v="Arms state of the regiment read from a regimental history (exchange of 1862, no later change appears): inferred state continuing through the battle, basis in the note.",'kept'
    elif a=='1863-06-01/1863-06-30': r,v="Early's army-wide arms statement at the start of the campaign (31 May return, movement four days later): no day; June kept.",'kept'
    elif '/' in a: r,v="reviewed in context; undated sentence of the battle",'kept'
    else: r,v="Single day stated in the report (Scales' report is of Wednesday July 1; Perrin 1 July; Engelhard 2 and 3 July; Lowrance evening 1 July and advance of 3 July) or return date.",'kept (single day)'
    verdict(g,[i],v,r)

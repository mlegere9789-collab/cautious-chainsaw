import sys;sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from vd import *
g='rodes'
L,ev,dec=maps(g)
FN="The quoted figure is a footnote of the Addenda return (a table of casualties of the whole battle, titled 'July 1-3') and names no day. The only day of the range the probe found is the dateline 'July 2U' of the report that holds the table (the OCR prints 'July 2U', a day in the twenties, which the probe takes for July 2); it dates the report, not the footnote, and no day lies in the 6,000 characters before the footnote (only unit ordinals such as '2d Louisiana'), so as_of stays the span 1 to 3 July."
edit(g,['0127','0128','0283'],waive=('ASOF_REPORT_DAY',FN))
edit(g,['0197'],waive=('ASOF_REPORT_DAY',"Sillers' report says the regiment 'was actively engaged only during the early part of the afternoon of Wednesday, July 1' and then 'sustained some losses during Thursday and Friday, chiefly among sharpshooters', and gives the total after that sentence; the 1 July of the probe dates the engagement, not the whole loss, so as_of stays the span 1 to 3 July."))
dr=[i for i,o in ev.items() if o['field']=='dress' and o['as_of']=='1863-06-04/1863-07-19']
edit(g,dr,as_of='1863-06-12/1863-07-22',note_add="Day range read from Rodes' report: the barefooted state is 'when the division reached Darkesville' (the report gives no day of arrival; it says the division remained near Darkesville until July 22) and a fourth of the men had been so 'since we crossed the Blue Ridge' (June 12 in the same report), so as_of is 12 June to 22 July 1863; the earlier bounds 4 June and 19 July came from no sentence of this report.")
edit(g,['0266','0267'],as_of='1861-06-01/1861-07-21',note_add="Window read from the sketch: the companies assembled at Garysburg in June 1861, the arms were issued 'either here [Rocketts, four nights from 17 July], or just before leaving Garysburg', and the regiment entrained for Manassas early on 21 July; so the issue lies between 1 June and 21 July 1861.")
edit(g,['0186','0187'],note_add="The sentence stands in the closing remarks on the conduct of the troops after the narrative of 1 to 4 July ('suffered most loss'); it names no day, so the span of the battle is kept.")
edit(g,['0192','0193'],note_add="The report's diary names 1 July (engaged for a number of hours) and 3 July (the charges); 2 July 'not particularly engaged'; the sentence is a total of 'the above engagements', no day of its own: the span 1 to 3 July is kept.")
edit(g,['0194','0195'],note_add="The report narrates fighting on 1 July (from 11 a.m.) and 3 July (attack at 8 o'clock); the figures are the totals of 'this action' and name no day: the span 1 to 3 July is kept.")
E_=json.load(open(ROOT+'tmp/dayread/edits-rodes.json'))
for i,o in ev.items():
    rid=o.get('report_id'); a=o['as_of']
    if i in E_:
        e=E_[i]
        if 'as_of' in e: verdict(g,[i],'changed',{'dress':"Range bounds were not in this report; read: crossed the Blue Ridge June 12, remained near Darkesville until July 22."}.get('dress') if o['field']=='dress' else "First issue of arms: companies assembled June 1861, entrained for Manassas early 21 July, so the window ends 21 July not 31 July.",e['as_of'])
        else: verdict(g,[i],'kept (waiver reason/note made true)',(e.get('note_add') or str(e.get('waive')))[:240])
        continue
    if rid=='OR27-2-R424' and '/' in a: r,v="Table headed 'at the battle of Gettysburg, July 1-3': printed span.",'kept'
    elif rid=='OR27-2-R427' and '/' in a: r,v="Return/Addenda titled 'at the battle of Gettysburg, July 1-3': printed span.",'kept'
    elif i[-4:] in('0129','0130','0131','0132','0133','0134'): r,v="Appendix A 'in the battle of Gettysburg': whole battle; no day.",'kept'
    elif i[-4:]=='0185': r,v="Daniel's total loss up to Hagerstown (arrival 7 July from the same march narrative of the corps reports); span 1 July to 7 July kept.",'kept'
    elif i[-4:]=='0188': r,v="Brabble reports 'the action of July 1, 2, and 3'; the loss sentence is the regiment's total.",'kept'
    elif i[-4:] in('0196',): r,v="Lambeth: 'our loss during the entire engagement' of the report commencing 1 July.",'kept'
    elif i[-4:] in('0202','0205'): r,v="Blackford reports 'the battle of July 1, 2, and 3'; sentence undated.",'kept'
    elif '/' in a and rid is None: r,v="Source-wide statement read in context (Early arms June; Clark arms undated, window from first issue to eve of campaign; Green's 1861).",'kept'
    elif '/' in a: r,v="Read in context: undated sentence of the report spanning the battle.",'kept'
    else: r,v="Single day stated in the report/return (1 July engagement; 3 July charge; Carlisle return 30 June; dates of detail).",'kept (single day)'
    verdict(g,[i],v,r)

"""List, for every ASOF_WIDE waiver, the dated tokens near the quote (3000 chars back, 600 forward) and the line's anchors: python3 -I tools/bt/kit_asof_sweep.py OUT.txt [line ids]. Read-only."""
import sys,json,glob,re,os
sys.path.insert(0,'/home/user/cautious-chainsaw/tools/bt')
import kit_evidence_lib as K
EVD='/home/user/cautious-chainsaw/docs/battle-theatre/kit/evidence/'
TOK=re.compile(r"\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b|\bJuly\s+\d{1,2}(?:st|d|nd|rd|th)?\b|\b(?:the\s+)?\d{1,2}(?:st|d|nd|rd|th)\s+(?:inst|instant|of July|day)\b|\bthe\s+(?:1st|2d|3d|4th|1|2|3)(?:st|d)?\b(?!\s+(?:Corps|Division|Brigade|Regiment|Battery|Maine|New|Pennsylvania|Wisconsin))|\b(?:arriv\w+|reach(?:ed|ing)|next morning|following (?:day|morning)|yesterday|this morning|that night|first day|second day|third day|\d{1,2}\s*(?:o'clock|[ap]\.?\s?m\b))", re.I)
only=set(sys.argv[2:]) if len(sys.argv)>2 else None
out=[]
declared={}
for f in sorted(glob.glob(EVD+'*.jsonl')):
    g=os.path.basename(f)[:-6]
    if g=='examples':continue
    L=[json.loads(l) for l in open(f,encoding='utf-8') if l.strip()]
    sup={o.get('supersedes') for o in L}
    for o in L:
        if o['type']=='source': declared[o['id']]=o
    for o in L:
        if o['type']!='evidence' or o['id'] in sup or not isinstance(o.get('waive_rules'),dict) or 'ASOF_WIDE' not in o['waive_rules']: continue
        if only and o['id'] not in only: continue
        try:
            src=K.get_source(o['source_id'],{k:{'title':v['title'],'class':v.get('class'),'class_note':'','lead':False,'local_path':v.get('local_path'),'sha256':v.get('sha256'),'chars':v.get('chars')} for k,v in declared.items()})
            raw=src.raw
        except Exception as e:
            raw=None
        off=o['offset']; q=o['quote']
        rec=[ '#### %s  as_of=%s period=%s field=%s unit=%s'%(o['id'],o['as_of'],(o.get('value') or {}).get('period'),o['field'],o.get('unit_id')),
              'QUOTE: '+q[:300].replace('\n',' '),
              'ANCHORS: '+' || '.join('%s@%s'%(a['text'][:150],a['offset']) for a in o.get('anchor',[])),
              'WAIVER: '+o['waive_rules']['ASOF_WIDE'][:400],
              'NOTE: '+(o.get('note') or '')[:250]]
        if raw is None:
            rec.append('SOURCE NOT READABLE'); out.append('\n'.join(rec)); continue
        lo=max(0,off-3000); end=off+len(q); hi=min(len(raw),end+600)
        win=raw[lo:hi]
        # report bounds
        try:
            rid,rs,re_=src.record_at(off)
            if isinstance(rs,int): lo2=max(lo,rs); hi2=min(hi,re_)
            else: lo2,hi2=lo,hi
        except Exception: lo2,hi2=lo,hi
        hits=[]
        for m in TOK.finditer(raw,lo2,hi2):
            p=m.start()
            if off<=p<end: continue
            s=raw[max(0,p-70):p+90].replace('\n',' ')
            hits.append('  [%+d] %s'%(p-off if p<off else p-end, s))
        rec.append('TOKENS (%d):'%len(hits))
        rec+=hits[:40]
        out.append('\n'.join(rec))
open(sys.argv[1],'w').write('\n\n'.join(out))
print(len(out))

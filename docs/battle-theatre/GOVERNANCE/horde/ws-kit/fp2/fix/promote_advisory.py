"""FP2 lane P: promote advisory rules to error level once their hits are gone from the 26 groups.

    python3 docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp2/fix/promote_advisory.py CODE [CODE ...]     the listed codes
    python3 docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp2/fix/promote_advisory.py ALL                  every code of ALL, and ENFORCE_ALL = True in kit_evidence_fp1f.py

It removes each code from the ADVISORY tuple lines of tools/bt/kit_evidence_rules.py (a line left empty is dropped) and from the module sets (ADVISORY_CODES of kit_evidence_fp1b, fp1c, fp1e, fp1g, fp2p;
FP1H_WARNING_CODES of kit_evidence_fp1h). Run it only on a tree that holds every lane's fixes, after `kit_evidence_check.py <group> --strict` of each of the 26 groups has shown no
unwaived hit of the code. The assertions that name a warning must then be edited by hand (a trial of ALL on the tree of lane P broke 7 checks of kit_evidence_selftest.py: the FP1 lane A, C, D, E and
F checks, FP1 AS_OF_CONTEXT_CIRCULAR and the FP2 lane P check; and tests/governance/test_kit_evidence_fp1a.py, fp1b.py (Live), fp1d.py, fp1f.py, fp1h.py (Live) and fp2p.py (levels, Live)).
The paths are those of the worktree of lane P: set WT before use."""
import re,sys
import os
WT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..','..','..','..','tools','bt')+os.sep
ALL=['SCAN_HELD_CLAIMED_UNHELD','COMBINED_KINDS_UNPRINTED','SAME_FIGURE_TWO_UNITS','OCR_CORRECTED_IS_LAYER','NOTE_HEADING_OF_PART','DOC_HISTORY_YEAR_UNPRINTED','NOTE_LINE_POINTER','SCAN_HELD_WAIVER_FALSE','TIME_OF_DAY_NOTE_VS_BASIS','LABEL_READ_ORDINAL','VALUE_PRINTED_LAYER_MISPRINT','DAMAGED_QUOTE_NOTE_SILENT','FP1H_ORDINAL_LABEL_ND','FP1H_ALEXANDER_PAGE_ADDS','FP1H_EARLY_WAIVER_ONLY_DAY','BASIS_KIND_NOT_NAMED']
codes=ALL if sys.argv[1:]==['ALL'] else sys.argv[1:]
def strip(tup_src,codes):
    names=re.findall(r"'([A-Z0-9_]+)'",tup_src)
    keep=[n for n in names if n not in codes]
    return keep
# rules.py ADVISORY lines
p=WT+'kit_evidence_rules.py'
s=open(p,encoding='utf8').read()
out=[]
for ln in s.split('\n'):
    m=re.match(r"^(ADVISORY = (?:ADVISORY \+ )?)\(([^)]*)\)(.*)$",ln)
    if m and any(("'%s'"%c) in m.group(2) for c in codes):
        keep=strip(m.group(2),codes)
        if not keep:
            continue   # drop the whole line
        ln=m.group(1)+'('+', '.join("'%s'"%k for k in keep)+(',' if len(keep)==1 else '')+')'+m.group(3)
    out.append(ln)
open(p,'w',encoding='utf8').write('\n'.join(out))
for fn,var in (('fp1b','ADVISORY_CODES'),('fp1c','ADVISORY_CODES'),('fp1e','ADVISORY_CODES'),('fp1g','ADVISORY_CODES'),('fp1h','FP1H_WARNING_CODES'),('fp2p','ADVISORY_CODES')):
    p=WT+'kit_evidence_%s.py'%fn
    s=open(p,encoding='utf8').read()
    m=re.search(r"^%s = \(([^)]*)\)"%var,s,re.M)
    if m:
        keep=strip(m.group(1),codes)
        new='%s = (%s)'%(var,', '.join("'%s'"%k for k in keep)+(',' if len(keep)==1 else ''))
        s=s[:m.start()]+new+s[m.end():]
        open(p,'w',encoding='utf8').write(s)
if 'ALL' in sys.argv[1:] or True:
    p=WT+'kit_evidence_fp1f.py'
    s=open(p,encoding='utf8').read()
    if len(sys.argv)>1 and sys.argv[1]=='ALL' or 'FP1F' in sys.argv[1:]:
        s=s.replace('ENFORCE_ALL = False','ENFORCE_ALL = True'); open(p,'w',encoding='utf8').write(s)
print('done',codes)

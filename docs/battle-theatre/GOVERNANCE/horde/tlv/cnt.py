import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decomp_t1_lib as L
from decomp_lib import scan
for spec in sys.stdin.read().strip().split('\n'):
    names, _, pat = spec.partition('|')
    names=names.split(',') if names.strip() else None
    n,out=scan(pat,[L.fpath(x) for x in names] if names else None, ctx=70)
    print(n, '|', spec[:110])
    if 0<n<=2:
        for o in out: print('      ', o[:230])

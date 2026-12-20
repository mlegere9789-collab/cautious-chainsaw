"""drafting aid: python3 -I g.py 'regex' [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decomp_t1_lib as L
L.grep(sys.argv[1], sys.argv[2:] or None, ctx=int(os.environ.get('CTX', 140)), maxn=int(os.environ.get('MAXN', 8)))

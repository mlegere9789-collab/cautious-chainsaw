import sys,time,json,urllib.parse,subprocess
# usage: cat.py "query" ; 4 s spacing kept by caller via sleep file
q=sys.argv[1]
url='https://archive.org/advancedsearch.php?q='+urllib.parse.quote(q)+'&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=date&fl%5B%5D=publisher&fl%5B%5D=downloads&rows=100&page='+(sys.argv[2] if len(sys.argv)>2 else "1")+'&output=json'
r=subprocess.run(['curl','-sS','-m','40','-A','library-research-client/1.0','-w','\nHTTP %{http_code}\n',url],capture_output=True,text=True)
out=r.stdout
try:
    body,code=out.rsplit('\nHTTP ',1)
    d=json.loads(body)['response']['docs']
    print('HTTP',code.strip(),len(d))
    for x in d: print(x.get('identifier'),'|',x.get('title'),'|',x.get('date','')[:10],'|',(x.get('publisher') or '')[:40] if isinstance(x.get('publisher'),str) else '')
except Exception as e:
    print('ERR',e,out[:200],r.stderr[:300])

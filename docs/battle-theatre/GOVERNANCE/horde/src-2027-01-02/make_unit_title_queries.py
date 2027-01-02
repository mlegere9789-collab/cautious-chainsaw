import json,re
u=json.load(open('/home/user/wt-src/docs/battle-theatre/kit/verified_oob.json'))['units']
ST={'WI':'Wisconsin','NY':'New York','CT':'Connecticut','IN':'Indiana','WV':'West Virginia','DE':'Delaware','MA':'Massachusetts','PA':'Pennsylvania','ME':'Maine','MI':'Michigan','NJ':'New Jersey','OH':'Ohio','NH':'New Hampshire','VT':'Vermont','MN':'Minnesota','RI':'Rhode Island','MD':'Maryland','IL':'Illinois','KY':'Kentucky','SC':'South Carolina','GA':'Georgia','NC':'North Carolina','VA':'Virginia','MS':'Mississippi','AL':'Alabama','TX':'Texas','AR':'Arkansas','LA':'Louisiana','FL':'Florida','TN':'Tennessee'}
o1=['','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','thirteenth','fourteenth','fifteenth','sixteenth','seventeenth','eighteenth','nineteenth']
t=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
tt={20:'twentieth',30:'thirtieth',40:'fortieth',50:'fiftieth',60:'sixtieth',70:'seventieth',80:'eightieth',90:'ninetieth'}
def w(n):
    if n<20: return o1[n]
    if n<100:
        return tt[n] if n%10==0 else t[n//10]+'-'+o1[n%10]
    if n==100: return 'hundredth'
    return 'one hundred and '+w(n-100) if n-100 else 'hundredth'
out=[]
for uid,v in u.items():
    if v['fields'].get('strength')!='gap' or v['level'] not in('regiment','battalion'): continue
    m=re.match(r'^(\d+)(?:st|nd|rd|th|d)?\s+([A-Z]{2})$',v['name'].strip())
    if not m or m.group(2) not in ST: continue
    n=int(m.group(1)); s=ST[m.group(2)]
    if n>=101 : ww='"one hundred"'; 
    q='title:(("%s" OR "%s%s") AND "%s") AND mediatype:texts AND date:[1863-01-01 TO 1922-12-31] AND NOT title:(pension OR roster OR index)'%(w(n).replace('one hundred and ','one hundred and '), str(n), {1:'st',2:'d',3:'d'}.get(n%10,'th') if n%100 not in(11,12,13) else 'th', s)
    out.append((uid,v['name'],q))
json.dump(out,open('unitq.json','w'))
print(len(out)); print(out[0][2]);print(out[-1][2])

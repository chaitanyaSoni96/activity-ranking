import json,urllib.request
from elev import *
E=json.load(open('data/elev.json'))
for k in [k for k in T if not E.get(k)]:
    la,lo=T[k];P=[pt(la,lo,b,r) for r in R for b in B]
    for a in range(5):
        try: E[k]=json.load(urllib.request.urlopen('https://api.open-meteo.com/v1/elevation?latitude='+','.join(f'{a:.5f}' for a,_ in P)+'&longitude='+','.join(f'{b:.5f}' for _,b in P),timeout=15))['elevation'];print(k,'ok');break
        except Exception as x: print(k,x,getattr(x,'read',lambda:b'')()[:200])
json.dump(E,open('data/elev.json','w'))

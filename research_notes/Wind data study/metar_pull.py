import time,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
P={'chicago':('ORD','America/Chicago'),'newyork':('LGA','America/New_York'),'seattle':('SEA','America/Los_Angeles'),'miami':('MIA','America/New_York'),'zurich':('LSZH','Europe/Zurich'),'barcelona':('LEBL','Europe/Madrid'),'melbourne':('YMML','Australia/Melbourne'),'sydney':('YSSY','Australia/Sydney')}
Q=[((2025,12,24),(2026,3,1)),((2026,3,1),(2026,5,1)),((2026,5,1),(2026,7,1)),((2026,7,1),(2026,9,1)),((2026,9,1),(2026,11,1)),((2026,11,1),(2026,12,23))]
T0=time.time()
def f(j):
    n,i=j;p=f'data/mp_{n}_{i}.csv'
    if os.path.exists(p): return
    s,z=P[n];a,b=Q[i];u=f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={s}&data=wxcodes&year1={a[0]}&month1={a[1]}&day1={a[2]}&year2={b[0]}&month2={b[1]}&day2={b[2]}&tz={z}&format=onlycomma&latlon=no&missing=empty&trace=empty&report_type=3&report_type=4"
    for t in range(4):
        if time.time()-T0>420: return j,'time'
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
            if not r.startswith(b'station'): raise ValueError(r[:80])
            open(p,'wb').write(r);return
        except Exception as e: err=repr(e)[:90];time.sleep(2)
    return j,err
with ThreadPoolExecutor(1) as p: print([r for r in p.map(f,[(n,i) for n in P for i in range(6)]) if r])
for n in P:
    ps=[f'data/mp_{n}_{i}.csv' for i in range(6)]
    if all(map(os.path.exists,ps)): open(f'data/metar_{n}.csv','w').write('station,valid,wxcodes\n'+''.join(''.join(open(q).readlines()[1:]) for q in ps))
    else: print(n,'incomplete')
print(round(time.time()-T0),'s')

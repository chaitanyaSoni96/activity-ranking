import io,contextlib,json,numpy as np
with contextlib.redirect_stdout(io.StringIO()): from ana3 import ST,T,Z
from collections import defaultdict
print('700 hPa mean and danger rate by town and season; and monthly mean at Davos')
for y in(2021,2022,2023,2024):
    d=json.load(open(f'data/sw_{y}.json'))
    for i,n in enumerate(T):
        h=d[i]['hourly'];o=defaultdict(list)
        for t,v in zip(h['time'],h['wind_speed_700hPa']):
            if v is not None and 8<=int(t[11:13])<=18:o[t[:10]].append(v)
        q=[(max(v),ST[n][k]) for k,v in o.items() if k in ST[n]];f=lambda a,b:[g>=72 for u,g in q if a<=u<b]
        mm=defaultdict(list);[mm[k[:7]].append(max(v)) for k,v in o.items()]
        print(y,n,'mean 700',round(np.mean([u for u,_ in q])),'mean gust',round(np.mean([g for _,g in q])),'| dangerous share <30,30-50,50-70,70+:',[f"{100*np.mean(f(a,b)):.0f}%({len(f(a,b))})" if f(a,b) else '-' for a,b in((0,30),(30,50),(50,70),(70,300))],{k:round(np.mean(v)) for k,v in mm.items()} if n=='davos' else '')
for n in T: q=[(v,ST[n][d]) for (m,d),v in Z.items() if m==n and d in ST[n] and d[5:7] in('11','12','01','02','03','04')];print('2026',n,round(np.mean([a for a,_ in q])),round(np.mean([b for _,b in q])))

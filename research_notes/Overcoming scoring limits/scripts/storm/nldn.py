# how many "misses" and "false alarms" does the airport definition itself create? CG flashes in 0.1-degree tiles, UTC days
import gzip,glob,math
from ev import *
from om import C
US='chicago newyork miami seattle atlanta denver houston kansascity'.split();near={n:{} for n in US}
for p in sorted(glob.glob('nldn/*.gz')):
    for l in gzip.open(p,'rt'):
        if l[0]=='#': continue
        z,lo,la,c=l.split(',');lo,la=float(lo),float(la)
        for n in US:
            a,o=C[n]
            if abs(la-a)<.3 and abs(lo-o)<.4:
                k=math.hypot((la-a)*111.2,(lo-o)*111.2*math.cos(math.radians(a)))
                if k<=20: d=f'{z[:4]}-{z[4:6]}-{z[6:8]}';near[n][d]=near[n].get(d,0)+int(c)
R=[r for r in rows(US) if '2026-04-01'<=r['d']<='2026-09-30'];cur=RULES['current: code | CAPE500 in wet hour']
nx=lambda d:(dt.date.fromisoformat(d)+dt.timedelta(1)).isoformat()
for r in R: r['L']=near[r['city']].get(r['d'],0)
def pc(S): return f"{sum(r['L']>0 for r in S)}/{len(S)} = {100*sum(r['L']>0 for r in S)/max(1,len(S)):.0f}%"
print('US city-days Apr-Sep',len(R),'| any CG flash within 20 km of the centre on the same UTC day:')
print('  airport thunder days:',pc([r for r in R if r['y']]));print('  airport thunder-free days:',pc([r for r in R if not r['y']]))
print('  flagged, airport thunder-free ("false alarms"):',pc([r for r in R if cur(r) and not r['y']]));print('  not flagged, thunder-free:',pc([r for r in R if not cur(r) and not r['y']]))
for nm,f in (('current',cur),('risk>=0.3',RULES['risk>=0.3'])):
    for t in('y','L'):
        y=np.array([r[t]>0 for r in R],bool);F=np.array([bool(f(r)) for r in R]);print(f'  {nm} against {"airport thunder" if t=="y" else "lightning <=20 km, UTC day"}:','right %.2f catch %.2f CSI %.2f fpr %.2f'%tuple(st(F,y)),'events',y.sum())

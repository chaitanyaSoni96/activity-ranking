# 700 hPa by lead (single runs, best_match) and multi-year checks
import json,csv,glob,sys,os,numpy as np,datetime as dt
sys.path.insert(0,'wind-year')
from lib import spear,auc
from score import band
WY='wind-year/data/'
T=['davos','zermatt','engelberg']
def st(fs):
    o={}
    for f in fs:
        if not os.path.exists(f): continue
        for r in csv.DictReader(open(f,encoding='latin-1'),delimiter=';'):
            t=dt.datetime.strptime(r['reference_timestamp'],'%d.%m.%Y %H:%M')+dt.timedelta(hours=1)
            if 8<=t.hour<=18 and r['fu3010h1']: x=o.setdefault(t.date().isoformat(),{});x[t.hour]=float(r['fu3010h1'])
    return {k:max(v.values()) for k,v in o.items() if len(v)>=9}
ST={n:st([f'data/hist_{s}.csv',WY+f'st_{s}.csv']) for n,s in zip(T,('wfj','gor','tit'))}
B={k:[] for k in range(8)}
for f in sorted(glob.glob('data/u7_*.json')):
    run=dt.date.fromisoformat(f[-15:-5])
    for n,r in zip(T,json.load(open(f))):
        o={}
        for t,v in zip(r['hourly']['time'],r['hourly']['wind_speed_700hPa']):
            z=dt.datetime.fromisoformat(t)+dt.timedelta(hours=1)
            if v is not None and 8<=z.hour<=18: o.setdefault(z.date(),[]).append(v)
        for d,v in o.items():
            k=(d-run).days
            if len(v)==11 and 0<=k<=7: B[k].append((n,d.isoformat(),max(v)))
R={(n,d):v for n,d,v in B[0]}
def day0():
    o={}
    for n in T:
        h=json.load(open(WY+f'up_{n}.json'))['hourly']
        for t,v in zip(h['time'],h['wind_speed_700hPa']):
            if v is not None and 8<=int(t[11:13])<=18: o[n,t[:10]]=max(o.get((n,t[:10]),0),v)
    return o
Z=day0();lim=lambda v:band(v,[(50,100),(70,10)])
print('700 hPa daytime max by lead (runs every 2 days, Apr + Oct-Dec 2026): vs archive short-range, and vs measured summit gust')
for k in range(8):
    q=[(v,Z[n,d],ST[n].get(d)) for n,d,v in B[k] if (n,d) in Z]
    if not q: continue
    a=np.array([x[0] for x in q]);b=np.array([x[1] for x in q]);s=[(x[0],x[2]) for x in q if x[2] is not None]
    L=np.array([lim(x) for x in a])-np.array([lim(x) for x in b]);hot=[i for i in range(len(b)) if b[i]>=50];y=[p>=72 for _,p in s]
    fl=[p for v,p in s if v>=50]
    print(f"  lead {k}: n={len(q)} MAE {abs(a-b).mean():.1f} bias {(a-b).mean():+.1f} km/h | ski limit moved 10+ pts on {100*np.mean(abs(L)>=10):.0f}% of days; days >=50 in archive also >=50 here {100*np.mean(a[hot]>=50) if hot else 0:.0f}% (n={len(hot)}) | vs station: spearman {spear(*map(list,zip(*s))):.2f} AUC>=72 {auc([v for v,_ in s],y):.2f} ({sum(y)} bad days); >=50 flags {len(fl)}, right {100*np.mean([p>=72 for p in fl]) if fl else 0:.0f}%, catches {100*sum(p>=72 for p in fl)/max(1,sum(y)):.0f}%")
print('MULTI-YEAR Swiss: Nov-Apr seasons; spearman with summit gust (town wind / town gust / 700) and flag skill')
tot=[]
for y in(2021,2022,2023,2024,2025):
    A=[]
    for i,n in enumerate(T):
        if y<2025:
            p=f'data/sw_{y}.json'
            if not os.path.exists(p): continue
            h=json.load(open(p))[i]['hourly'];o={}
            for j,t in enumerate(h['time']):
                if 8<=int(t[11:13])<=18:
                    v=[h[q][j] for q in('wind_speed_10m','wind_gusts_10m','wind_speed_700hPa')]
                    if None not in v: o.setdefault(t[:10],[]).append(v)
            W={d:[max(c) for c in zip(*v)] for d,v in o.items() if len(v)>=9}
        else:
            h=json.load(open(WY+f'wx_{n}.json'))['hourly'];o={}
            for j,t in enumerate(h['time']):
                if 8<=int(t[11:13])<=18 and t[:7]<='2026-04': o.setdefault(t[:10],[]).append((h['wind_speed_10m'][j],h['wind_gusts_10m'][j]))
            W={d:[max(c) for c in zip(*v)]+[Z.get((n,d))] for d,v in o.items() if (n,d) in Z}
        A+=[(n,*W[d],ST[n][d]) for d in W if d in ST[n]]
    if not A: print(' ',y,'no data');continue
    tot+=A;b=[a[4]>=72 for a in A];g=lambda c,s:[a[c] for a in s]
    rs=[' '.join(f"{spear(g(c,s),g(4,s)):.2f}" for c in(1,2,3)) for n in T if (s:=[a for a in A if a[0]==n])]
    fl=[a for a in A if a[3]>=50];tg=[a for a in A if a[2]>=50]
    print(f"  {y}-{y+1-2000}: n={len(A)} bad {sum(b)} | {' ; '.join(rs)} | AUC {auc(g(1,A),b):.2f} {auc(g(2,A),b):.2f} {auc(g(3,A),b):.2f} | 700>=50 flags {len(fl)} right {100*np.mean([a[4]>=72 for a in fl]):.0f}% catches {100*sum(a[4]>=72 for a in fl)/sum(b):.0f}% | town gust>=50 flags {len(tg)} catches {100*sum(a[4]>=72 for a in tg)/sum(b):.0f}%")
for lo,hi in((0,30),(30,40),(40,50),(50,60),(60,70),(70,300)):
    q=[a[4]>=72 for a in tot if lo<=a[3]<hi]
    if q: print(f"    pooled 700 {lo}-{hi}: {100*np.mean(q):.0f}% dangerous (n={len(q)})")
print('MULTI-YEAR US warnings vs gust')
C=dict(seattle=-8,chicago=-6,newyork=-5,truckee=-8,santacruz=-8);PO=[]
for y in(2022,2023,2024,2025):
    A=[]
    for i,(n,z) in enumerate(C.items()):
        p=f'data/us_{y}.json' if y<2025 else WY+f'wx_{n}.json';wp=f'data/w_{n}.json' if y<2025 else WY+f'warn_{n}.json'
        if not(os.path.exists(p) and os.path.exists(wp)): continue
        h=json.load(open(p));h=(h[i] if y<2025 else h)['hourly'];o={}
        for j,t in enumerate(h['time']):
            if 8<=int(t[11:13])<=18 and h['wind_speed_10m'][j] is not None and h['wind_gusts_10m'][j] is not None: o.setdefault(t[:10],[]).append((h['wind_speed_10m'][j],h['wind_gusts_10m'][j]))
        F=set()
        for e in json.load(open(wp))['events']:
            if e['phenomena'] in('HW','WI','EW') and e['significance'] in('W','Y'):
                a,b=[dt.datetime.fromisoformat(e[q].rstrip('Z'))+dt.timedelta(hours=z) for q in('issue','expire')];d=a.date()
                while d<=b.date():
                    if a<dt.datetime.combine(d,dt.time(18)) and b>dt.datetime.combine(d,dt.time(8)): F.add(d.isoformat())
                    d+=dt.timedelta(1)
        A+=[(n,max(v[0] for v in vs),max(v[1] for v in vs),d in F) for d,vs in o.items() if len(vs)>=9]
    if not A: print(' ',y,'no data');continue
    PO+=A if y<2025 else [];Y=[a[3] for a in A]
    print(f"  {y+1}: city-days {len(A)} warning days {sum(Y)} | mean within-city AUC sustained/gust",*[f"{np.nanmean([auc([a[c] for a in A if a[0]==n],[a[3] for a in A if a[0]==n]) for n in C if any(a[0]==n and a[3] for a in A)]):.3f}" for c in(1,2)],'|',' '.join(f"{lo}-{hi}: {100*np.mean(q):.0f}% ({len(q)})" for lo,hi in((0,40),(40,50),(50,60),(60,70),(70,80),(80,300)) if (q:=[a[3] for a in A if lo<=a[2]<hi])),f"| warn days with sustained<40: {sum(a[1]<40 for a in A if a[3])}")
if PO: print('  pooled earlier years',' '.join(f"{lo}-{hi}: {100*np.mean(q):.0f}% ({len(q)})" for lo,hi in((0,40),(40,50),(50,60),(60,70),(70,80),(80,300)) if (q:=[a[3] for a in PO if lo<=a[2]<hi])),f"gust<warning median {np.median([a[2] for a in PO if a[3]]):.0f}")

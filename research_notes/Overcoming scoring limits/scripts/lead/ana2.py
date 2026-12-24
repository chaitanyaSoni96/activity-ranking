# station check, neutral shrink, best-3 bias, ensemble spread, lagged spread
from ana import *
import csv
WY='wind-year/data/'
def st(p):
    o={}
    for r in csv.DictReader(open(p,encoding='latin-1'),delimiter=';'):
        t=dt.datetime.strptime(r['reference_timestamp'],'%d.%m.%Y %H:%M')  # UTC, value stamped at end of hour per MeteoSwiss convention used in earlier study
        t+=dt.timedelta(hours=2 if dt.date(2026,3,29)<=t.date()<dt.date(2026,10,25) else 1)
        f=lambda k: float(r[k]) if r.get(k) not in('',None) else None
        o.setdefault(t.date().isoformat(),{})[t.hour]=(f('tre200hx'),f('rre150h0'),f('sre000h0'),f('fkl010h0'),f('fkl010h1'))
    R={}
    for d,h in o.items():
        if len(h)<24: continue
        day=[h[k] for k in range(8,19)]
        if any(x[i] is None for x in h.values() for i in(0,2)) or any(x[i] is None for x in day for i in(1,3,4)): continue
        R[d]=dict(T=max(x[0] for x in h.values()),rain=sum(x[1] for x in day),sun=sum(x[2] for x in h.values())/60,w=max(x[3] for x in day)*3.6,g=max(x[4] for x in day)*3.6,storm=False,snow=0)
    return R
P=[n for n in LAT if sum(os.path.exists(D+f"prev_{n}_{i}.json") for i in range(4))>=int(os.environ.get("MINQ","4"))]
C={n:scores(n) for n in P}
print('STATION: outdoor score from forecast vs from Swiss station (no storm flag); MAE (bias) label-changed%, and T/rain/wind/gust MAE')
for n,p in(('zurich',D+'st_sma.csv'),('davos',WY+'st_dav.csv'),('engelberg',WY+'st_eng.csv')):
    if n not in P: continue
    O=st(p);X,_=C[n]
    for k in(0,1,3,5,6,7):
        v=[(outdoor(dict(X[k][d],storm=False),daylight(LAT[n],d)),outdoor(O[d],daylight(LAT[n],d)),d) for d in X[k] if d in O and d in X[7]]
        if not v: print(n,k,'none');continue
        e=np.array([a-b for a,b,_ in v]);u=lambda f:np.mean([abs(X[k][d][f]-O[d][f]) for *_,d in v])
        print(f"  {n:10} lead {k}: n={len(v)} score MAE {abs(e).mean():.1f} ({e.mean():+.1f}) label {100*np.mean([label(a)!=label(b) for a,b,_ in v]):.0f}% | T {u('T'):.1f} rain {u('rain'):.1f} sun {u('sun'):.1f} wind {u('w'):.1f} gust {u('g'):.1f}")
print('SHRINK later days towards the place mean of the month (leave-year-in, latest run): MAE at lead 5,6 for weight on forecast; and label change')
for a in('outdoor','surf'):
    for k in(3,5,6):
        r=[]
        for w in(1,.9,.8,.7,.6,.5):
            e=[];l=[]
            for n in P:
                S=C[n][1];nm={}
                for d,v in S[0].items():
                    if a in v: nm.setdefault(d[5:7],[]).append(v[a])
                for d,v in S[k].items():
                    if a in v and d in S[0] and a in S[0][d]:
                        q=w*v[a]+(1-w)*np.mean(nm[d[5:7]]);e.append(abs(q-S[0][d][a]));l.append(label(q)!=label(S[0][d][a]))
            r.append(f"{w}: {np.mean(e):.1f}/{100*np.mean(l):.0f}%")
        print(f'  {a} lead {k}',' '.join(r))
print('LAGGED SPREAD (|lead k - lead k+1| of the same day, needs yesterday\'s forecast) vs error at lead k: spearman')
from lib import spear
for a in('outdoor','surf'):
    for k in(2,4,6):
        x=[];y=[]
        for n in P:
            S=C[n][1]
            for d in S[k]:
                if d in S[k+1] and d in S[0] and all(a in s[d] for s in(S[k],S[k+1],S[0])): x.append(abs(S[k][d][a]-S[k+1][d][a]));y.append(abs(S[k][d][a]-S[0][d][a]))
        if x:
            q=np.quantile(x,[1/3,2/3]);x=np.array(x);y=np.array(y);print(f"  {a} lead {k}: n={len(x)} rho {spear(list(x),list(y)):.2f}; mean error in low/mid/high spread third {y[x<=q[0]].mean():.1f} {y[(x>q[0])&(x<=q[1])].mean():.1f} {y[x>q[1]].mean():.1f}")
print('ENSEMBLE stored mean+spread (ECMWF 0.25) at leads 2,4,6 vs error, ~90 days')
for k in(2,4,6):
    XX={f:([],[]) for f in('T','rain','w')};sc=([],[]);per=[]
    for n in P:
        p=D+f'ens_{n}.json'
        if not os.path.exists(p): continue
        h=json.load(open(p))['hourly'];l=f'_previous_day{k}';o={}
        X,S=C[n]
        for i,t in enumerate(h['time']):
            if 8<=int(t[11:13])<=18: o.setdefault(t[:10],[]).append(i)
        a_,b_=[],[]
        for d,ix in o.items():
            if d not in X[0] or d not in X[k]: continue
            g=lambda v:[h[v][i] for i in ix]
            sT,sP,sW=g('temperature_2m_spread'+l),g('precipitation_spread'+l),g('wind_speed_10m_spread'+l);mT,mP,mW=g('temperature_2m'+l),g('precipitation'+l),g('wind_speed_10m'+l)
            if any(q is None for q in sT+sP+sW+mT+mP+mW): continue
            m=dict(X[k][d]);hi=dict(m)
            XX['T'][0].append(np.mean(sT));XX['T'][1].append(abs(X[k][d]['T']-X[0][d]['T']))
            XX['rain'][0].append(sum(sP));XX['rain'][1].append(abs(X[k][d]['rain']-X[0][d]['rain']))
            XX['w'][0].append(np.mean(sW));XX['w'][1].append(abs(X[k][d]['w']-X[0][d]['w']))
            dl=daylight(LAT[n],d);r0=X[k][d]
            # score-space spread: move rain and temperature by one spread each way
            alt=[outdoor(dict(r0,T=r0['T']+u*np.mean(sT),rain=max(0,r0['rain']+v*sum(sP)),w=max(0,r0['w']+z*np.mean(sW))),dl) for u in(-1,1) for v in(-1,1) for z in(-1,1)]
            s=max(alt)-min(alt);e=abs(S[k][d]['outdoor']-S[0][d]['outdoor']);sc[0].append(s);sc[1].append(e);a_.append(s);b_.append(e)
        if a_: per.append((n,len(a_),round(spear(a_,b_),2)))
    if sc[0]:
        x,y=map(np.array,sc);q=np.quantile(x,[1/3,2/3])
        print(f"  lead {k}: n={len(x)} spearman spread~error T {spear(*XX['T']):.2f} rain {spear(*XX['rain']):.2f} wind {spear(*XX['w']):.2f} | outdoor score {spear(*sc):.2f}; mean score error low/mid/high third {y[x<=q[0]].mean():.1f} {y[(x>q[0])&(x<=q[1])].mean():.1f} {y[x>q[1]].mean():.1f}",per)
print('SCORE LEVEL as free confidence signal: outdoor error at leads 4-6 by forecast rain')
z=[(C[n][0][k][d]['rain'],abs(C[n][1][k][d]['outdoor']-C[n][1][0][d]['outdoor'])) for n in P for k in(4,5,6) for d in C[n][1][k] if d in C[n][1][0]]
for lo,hi in((0,.1),(.1,1),(1,5),(5,999)): q=[e for r,e in z if lo<=r<hi];print(f"  rain {lo}-{hi}: n={len(q)} mean err {np.mean(q):.1f}")

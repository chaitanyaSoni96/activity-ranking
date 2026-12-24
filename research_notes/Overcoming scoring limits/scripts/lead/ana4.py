# chosen-day bias, display options, ski stress test with 700 hPa (and snow) errors by lead
from ana import *
from ana3 import B,Z
import glob,random
random.seed(1);P=[n for n in LAT if sum(os.path.exists(D+f'prev_{n}_{i}.json') for i in range(4))>=int(os.environ.get('MINQ','4'))]
SN={3:[],6:[]};runs={f[-15:-5]:json.load(open(f)) for f in glob.glob('data/ifs_*.json')}
def dm(r,d): v=[x for t,x in zip(r['hourly']['time'],r['hourly']['snow_depth']) if t[:10]==d and x is not None];return max(v) if v else None
for r0,q in runs.items():
    for k in(3,6):
        d=(dt.date.fromisoformat(r0)+dt.timedelta(k)).isoformat()
        if d in runs:
            for i,n in enumerate(('davos','engelberg','truckee')):
                a,b=dm(q[i],d),dm(runs[d][i],d)
                if a is not None and b is not None: SN[k].append((n,a,b))
for k in SN:
    if SN[k]: e=np.array([a-b for _,a,b in SN[k]]);s=np.array([.35*(band(a,[(.05,0),(.3,60),(.5,85),(.7,100)])-band(b,[(.05,0),(.3,60),(.5,85),(.7,100)])) for _,a,b in SN[k]]);print(f"snow depth lead {k}: n={len(e)} MAE {100*abs(e).mean():.0f} cm bias {100*e.mean():+.0f} cm, mean depth {100*np.mean([b for *_,b in SN[k]]):.0f} cm; effect on ski score via its weight MAE {abs(s).mean():.1f}, p90 {np.percentile(abs(s),90):.1f}")
RES={k:[(v,v-Z[n,d]) for n,d,v in B[k] if (n,d) in Z] for k in range(1,8)}
def runw(noise):
    Wk=[];dayE=[]
    for n in P:
        X,S=scores(n);T=S[0];H=None
        if noise and n in('davos','engelberg','truckee'):
            wy='wind-year/data/';dep={};up={}
            h=json.load(open(wy+f'wx_{n}.json'))['hourly']
            for t,v in zip(h['time'],h['snow_depth']): dep[t[:10]]=max(dep.get(t[:10],0),v or 0)
            h=json.load(open(wy+f'up_{n}.json'))['hourly']
            for t,v in zip(h['time'],h['wind_speed_700hPa']):
                if v is not None and 8<=int(t[11:13])<=18: up[t[:10]]=max(up.get(t[:10],0),v)
            for k in range(1,7):
                for d in S[k]:
                    if 'ski' in S[k][d]:
                        near=[e for v,e in RES[k] if abs((v-e)-up[d])<15] or [e for _,e in RES[k]]
                        S[k][d]['ski']=ski(X[k][d],dep[d],max(0,up[d]+random.choice(near)))
                        if d in T and d[5:7] in('12','01','02','03','04'): dayE.append((k,S[k][d]['ski'],T[d]['ski']))
        for d0 in sorted(T):
            w=[(dt.date.fromisoformat(d0)+dt.timedelta(j)).isoformat() for j in range(7)]
            if not all(d in S[j] and d in T for j,d in enumerate(w)): continue
            ac=[a for a in ACT if all(a in S[j][d] and a in T[d] for j,d in enumerate(w))]
            Wk.append((n,d0,{a:([S[j][d][a] for j,d in enumerate(w)],[T[d][a] for d in w]) for a in ac}))
    return Wk,dayE
for noise in(0,1):
    W,E=runw(noise);print('== with resampled 700 hPa errors' if noise else '== as measured')
    for k in(1,3,5,6):
        q=[(a,b) for kk,a,b in E if kk==k]
        if q: print(f"  ski day score lead {k}: n={len(q)} MAE {np.mean([abs(a-b) for a,b in q]):.1f} label changed {100*np.mean([label(a)!=label(b) for a,b in q]):.0f}%")
    for a in('ski','surf','outdoor'):
        q=[w[2][a] for w in W if a in w[2] and (a!='ski' or w[1][5:7] in('12','01','02','03','04'))]
        if not q: continue
        ch=[];wk=[]
        for f,t in q:
            ix=sorted(range(7),key=lambda j:-f[j])[:3];ch.append(np.mean([f[j] for j in ix])-np.mean([t[j] for j in ix]));wk.append(week(f,a)-week(t,a))
        print(f"  {a}: n={len(q)} week-score MAE {np.mean(np.abs(wk)):.1f} bias vs true best-3 {np.mean(wk):+.1f}; forecast for the 3 chosen days minus what those days turned out {np.mean(ch):+.1f}")
    sel=[w for w in W if w[0] in('davos','engelberg','truckee') and w[1][5:7] in('12','01','02','03','04')] if noise else W
    f=[({a:week(v[0],a) for a,v in w[2].items()},{a:week(v[1],a) for a,v in w[2].items()}) for w in sel]
    od=lambda x:sorted(x,key=lambda a:(-x[a],ACT.index(a)))
    if f: print(f"  {'ski towns Dec-Apr ' if noise else ''}order changed {100*np.mean([od(a)!=od(b) for a,b in f]):.0f}%, top changed {100*np.mean([od(a)[0]!=od(b)[0] for a,b in f]):.0f}% (n={len(f)})")
    if not noise:
        gaps=[]
        for a,b in f:
            o=od(a);gaps.append((a[o[0]]-a[o[1]],o[0]!=od(b)[0]))
        for t in(3,5,8,10): m=[c for g,c in gaps if g<t];r=[c for g,c in gaps if g>=t];print(f"  top-two gap <{t}: shown on {100*len(m)/len(gaps):.0f}% of screens, winner really changes {100*np.mean(m):.0f}% of those vs {100*np.mean(r):.1f}% of the rest")

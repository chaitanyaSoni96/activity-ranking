import json,sys,os,math,numpy as np,datetime as dt
sys.path.insert(0,'wind-year')
from score import band,R0
D='data/'
L=['']+[f'_previous_day{k}' for k in range(1,8)]
SK=[(-30,0),(-20,30),(-10,100),(3,100),(10,30),(15,0)]
def ld(pre):
    H={}
    for i in range(4):
        p=D+f'{pre}_{i}.json'
        if not os.path.exists(p): continue
        h=json.load(open(p))['hourly']
        for k,v in h.items(): H.setdefault(k,[]).extend(v)
    return H
def daylight(lat,d):
    n=dt.date.fromisoformat(d).timetuple().tm_yday;dec=math.radians(23.44)*math.sin(2*math.pi*(n-81)/365)
    c=-math.tan(math.radians(lat))*math.tan(dec)-math.sin(math.radians(.83))/(math.cos(math.radians(lat))*math.cos(dec));return 24/math.pi*math.acos(max(-1,min(1,c)))
def days(H,l):
    "design aggregation for one lead; None where any needed hour is missing"
    o={}
    for i,t in enumerate(H['time']): o.setdefault(t[:10],[]).append((int(t[11:13]),i))
    R={}
    for d,hs in o.items():
        g=lambda v,day:[H[v+l][i] for h,i in hs if not day or 8<=h<=18]
        T,sn,su=g('temperature_2m',0),g('snowfall',0),g('sunshine_duration',0);r,w,gu,wc,ca=[g(v,1) for v in('precipitation','wind_speed_10m','wind_gusts_10m','weather_code','cape')]
        if any(x is None for x in T+su+r+w) or len(r)<11: continue
        gu=[x for x in gu if x is not None];sn=[x or 0 for x in sn]
        R[d]=dict(T=max(T),rain=sum(r),sun=sum(su)/3600,snow=sum(sn),w=max(w),g=max(gu+[max(w)]),storm=any(95<=(c or 0)<=99 for c in wc) or any((c or 0)>=500 and p>=.1 for c,p in zip(ca,r)))
    return R
def outdoor(x,day):
    r=band(x['rain'],R0);t=band(x['T'],[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,0)])
    s=min(.4*r+.35*t+.15*band(x['sun']/day,[(0,10),(.8,100)])+.1*band(x['w'],[(20,100),(50,0)]),band(x['g'],[(50,100),(80,10)]))
    return min(s,50) if x['storm'] else s
def ski(x,dep,up):
    s=.35*band(dep,[(.05,0),(.3,60),(.5,85),(.7,100)])+.15*band(x['snow'],[(0,60),(10,100),(20,100),(40,60)])+.2*band(x['T'],SK)+.15*band(x['w'],[(15,100),(40,0)])+.15*band(x['sun'],[(0,30),(5,100)])
    return min(s,band(dep,[(.05,0),(.15,100)]),band(up,[(50,100),(70,10)]))
def surf(h,p,w,storm):
    H=band(h,[(.3,0),(.6,60),(1,100),(2,100),(3,50),(4,20),(5,0)])
    s=min(.5*H+.3*band(p,[(5,0),(8,60),(11,100)])+.2*band(w,[(10,100),(40,0)]),H,band(w,[(25,100),(45,10)]))
    if p<5.5:s=min(s,25)
    return min(s,30) if storm else s
def label(s): r=math.floor(s+.5);return 3 if r>=75 else 2 if r>=50 else 1 if r>=25 else 0
LAT={'zurich':47.4,'chicago':41.9,'melbourne':-37.8,'davos':46.8,'engelberg':46.8,'truckee':39.3,'newquay':50.4,'biarritz':43.5,'bondi':-33.9}
def scores(n):
    H=ld('prev_'+n);X=[days(H,l) for l in L];S=[{} for _ in L];M=None
    if os.path.exists(D+f'mar_{n}.json'): M=json.load(open(D+f'mar_{n}.json'))['hourly']
    dep=up=None
    if n in('davos','engelberg','truckee'):
        W=json.load(open(f'wind-year/data/wx_{n}.json'))['hourly'];dep={}
        for t,v in zip(W['time'],W['snow_depth']): dep[t[:10]]=max(dep.get(t[:10],0),v or 0)
        U=json.load(open(f'wind-year/data/up_{n}.json'))['hourly'];up={}
        for t,v in zip(U['time'],U['wind_speed_700hPa']):
            if v is not None and 8<=int(t[11:13])<=18: up[t[:10]]=max(up.get(t[:10],0),v)
    for k,l in enumerate(L):
        sea={}
        if M:
            for i,t in enumerate(M['time']):
                if 8<=int(t[11:13])<=18:
                    a,b=M['wave_height'+l][i],M['wave_period'+l][i]
                    if a is not None and b is not None: sea.setdefault(t[:10],[]).append((a,b))
        for d,x in X[k].items():
            o=outdoor(x,daylight(LAT[n],d));S[k][d]={'outdoor':o,'indoor':40+.6*(100-o)}
            if M and len(sea.get(d,[]))>=9: S[k][d]['surf']=surf(sum(a for a,_ in sea[d])/len(sea[d]),sum(b for _,b in sea[d])/len(sea[d]),x['w'],x['storm'])
            if dep and d in dep and d in up: S[k][d]['ski']=ski(x,dep[d],up[d])
    return X,S
ACT=['ski','surf','outdoor','indoor']
def week(v,a): v=sorted(v,reverse=True);return sum(v)/len(v) if a=='indoor' else sum(v[:3])/len(v[:3])
if __name__=='__main__':
    P=[n for n in LAT if sum(os.path.exists(D+f'prev_{n}_{i}.json') for i in range(4))>=int(os.environ.get("MINQ","4"))];A={};Wk=[];I={}
    for n in P:
        X,S=scores(n);T=S[0]
        for k in range(1,8):
            for d in S[k]:
                if d not in T: continue
                for a in T[d]:
                    if a in S[k][d]:
                        if a=='ski' and d[5:7] not in('12','01','02','03','04'): continue
                        A.setdefault((a,k),[]).append((S[k][d][a],T[d][a],n))
                for f in('T','rain','sun','w','g','snow'): I.setdefault((f,k),[]).append(X[k][d][f]-X[0][d][f])
        ds=sorted(T)
        for d0 in ds:
            w=[(dt.date.fromisoformat(d0)+dt.timedelta(j)).isoformat() for j in range(7)]
            if not all(d in S[j] and d in T for j,d in enumerate(w)): continue
            ac=[a for a in ACT if all(a in S[j][d] and a in T[d] for j,d in enumerate(w))]
            f={a:week([S[j][d][a] for j,d in enumerate(w)],a) for a in ac};t={a:week([T[d][a] for d in w],a) for a in ac}
            fo=sorted(ac,key=lambda a:-f[a]);to=sorted(ac,key=lambda a:-t[a])
            bd=lambda S_,a:max(range(7),key=lambda j:(S_[j],-j))
            Wk.append(dict(n=n,d=d0,f=f,t=t,fo=fo,to=to,best={a:(bd([S[j][d][a] for j,d in enumerate(w)],a),[T[d][a] for d in w]) for a in ac}))
    print('places',P)
    print('INPUTS vs latest run, mean abs diff (mean signed diff) by lead days')
    for f in('T','rain','sun','w','g','snow'): print(f'  {f:5}',*[f"{k}: {np.mean(np.abs(I[f,k])):.1f} ({np.mean(I[f,k]):+.1f})" for k in(1,3,5,6,7)],sep=' | ')
    print('DAY SCORES vs latest run: n, mean abs diff, signed bias, p90 abs, label changed %, moved 2+ labels %')
    for a in ACT:
        for k in(1,2,3,4,5,6,7):
            if (a,k) in A:
                v=A[a,k];e=np.array([x-y for x,y,_ in v]);lb=[abs(label(x)-label(y)) for x,y,_ in v]
                print(f"  {a:8} lead {k}: n={len(v)} MAE {np.abs(e).mean():.1f} bias {e.mean():+.1f} p90 {np.percentile(np.abs(e),90):.0f} label {100*np.mean(np.array(lb)>0):.0f}% two+ {100*np.mean(np.array(lb)>1):.0f}%")
    print('per place day-score MAE / label change at lead 1,3,5,6')
    for a in ACT:
        for n in P:
            r=[[(x,y) for x,y,m in A.get((a,k),[]) if m==n] for k in(1,3,5,6)]
            if r[0]: print(f'  {a:8}{n:10}',*[f"{np.mean([abs(x-y) for x,y in q]):.1f}/{100*np.mean([label(x)!=label(y) for x,y in q]):.0f}%" for q in r])
    print('WEEK: weeks',len(Wk))
    for a in ACT:
        q=[w for w in Wk if a in w['f'] and (a!='ski' or w['d'][5:7] in('12','01','02','03','04'))]
        if q:
            e=np.array([w['f'][a]-w['t'][a] for w in q]);lb=np.mean([label(w['f'][a])!=label(w['t'][a]) for w in q])
            b=[w['best'][a] for w in q];loss=[max(z)-z[j] for j,z in b]
            print(f"  {a:8} n={len(q)} week MAE {np.abs(e).mean():.1f} bias {e.mean():+.1f} p90 {np.percentile(np.abs(e),90):.0f} label changed {100*lb:.0f}% | best day differs {100*np.mean([z[j]<max(z)-1e-9 for j,z in b]):.0f}%, points lost by going on forecast best day {np.mean(loss):.1f}")
    for nm,q in [('all',Wk)]+[(n,[w for w in Wk if w['n']==n]) for n in P]:
        if not q: continue
        ch=np.mean([w['fo']!=w['to'] for w in q]);top=np.mean([w['fo'][0]!=w['to'][0] for w in q]);rg=np.mean([w['t'][w['to'][0]]-w['t'][w['fo'][0]] for w in q])
        print(f"  order {nm}: n={len(q)} any change {100*ch:.0f}% top changed {100*top:.0f}% mean regret {rg:.1f}")
    pr=[(abs(w['f'][x]-w['f'][y]),(w['f'][x]-w['f'][y])*(w['t'][x]-w['t'][y])<0) for w in Wk for x,y in zip(w['fo'],w['fo'][1:])]
    print('  adjacent-pair flip rate by forecast gap:',' | '.join(f"{lo}-{hi}: {100*np.mean([z for g,z in pr if lo<=g<hi]):.0f}% (n={sum(lo<=g<hi for g,_ in pr)})" for lo,hi in((0,3),(3,5),(5,10),(10,15),(15,20),(20,100))))
    tot=sum(z for _,z in pr)
    for t in(3,5,8,10,15): print(f"  'close' if gap<{t}: marks {100*np.mean([g<t for g,_ in pr]):.0f}% of pairs, catches {100*sum(z for g,z in pr if g<t)/tot:.0f}% of flips")
    json.dump(Wk,open('weeks.json','w'))

import io,contextlib,json,re,random
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('valid.py').read())
print('duplicate report texts:',len(D)-len({r['Response'] for r in D}),'of',len(D),'| rows with both stated wind & surface label deduped:',len({(r['date'],r['w'],r['d'],r['surf']) for r in A}))
ang=lambda d,f=F:abs((d-f+180)%360-180)
def m2(a): # multiplier: 0.67 dead offshore, 1.0 at 120, 1.33 from 90 to onshore
    return band(a,[(90,1.33),(120,1.0),(150,.67)])
def m1(a): return 1+cosd(a)/3
days=sorted({r['date'] for r in A});half=set(days[:len(days)//2])
for nm,g in {'blind':lambda r:-r['w'],'cos rule':lambda r:-r['w']*m1(ang(r['d'])),'cross=onshore rule':lambda r:-r['w']*m2(ang(r['d']))}.items():
    f=lambda z:auc([g(r) for r in z],[r['surf'] for r in z])
    print(f"  {nm}: all {f(A):.2f} {boot(A,f)} first half {f([r for r in A if r['date'] in half]):.2f} second half {f([r for r in A if r['date'] not in half]):.2f}")
for lo,hi in((0,60),(60,90),(90,120),(120,150),(150,181)):
    q=[r for r in A if 19<=r['w']<37 and lo<=ang(r['d'])<hi];print(f'  19-37 km/h, {lo}-{hi} deg from facing: clean {sum(r["surf"] for r in q)}/{len(q)}')
for fc in (71,91,111,131,151,171,191):
    f=lambda z:auc([-r['w']*m2(ang(r['d'],fc)) for r in z],[r['surf'] for r in z]);print(f'  facing assumed {fc}: AUC {f(A):.2f}',end=';')
print()
# time-matched model wind: DAY=morning 06-10, NIGHT=afternoon 13-18
def dayrule(w0,w1,mf):
    X=day(wx,sea,F,1/3,w0,w1);eff={}
    for t,w,d in zip(wx['time'],wx['wind_speed_10m'],wx['wind_direction_10m']):
        if w is not None and w0<=int(t[11:13])<=w1: eff[t[:10]]=max(eff.get(t[:10],0),w*mf(ang(d)))
    return {d:dict(x,eff=eff[d]) for d,x in X.items()}
def score2(x):
    """onshore/cross get own published-number bands; via multiplier on the existing band"""
    return score(x['h'],x['p'],x['w'],x['eff'])
def score3(x): # stricter cap for effective wind, onshore blown out 19-28
    s=.5*band(x['h'],H)+.3*band(x['p'],P)+.2*band(x['eff'],[(10,100),(40,0)])
    s=min(s,band(x['h'],H),band(x['w'],[(25,100),(45,10)]),band(x['eff'],[(20,100),(37,30),(45,10)]))
    return min(s,25) if x['p']<5.5 else s
Tm={'DAY':dayrule(6,10,m2),'NIGHT':dayrule(13,18,m2)}
M=[dict(r,x=Tm[r['type']][r['date']]) for r in rows if r['date'] in Tm[r['type']]]
Y=[m for m in M if m['surf'] is not None];print('time-matched reports',len(M),'surface',len(Y))
S={'blind':lambda m:score(m['x']['h'],m['x']['p'],m['x']['w']),'rule,existing cap':lambda m:score2(m['x']),'rule,tighter cap':lambda m:score3(m['x'])}
for sub,Q in (('all',M),('Hs 0.6-2 m',[m for m in M if .6<=m['x']['h']<=2])):
    Yq=[m for m in Q if m['surf'] is not None]
    for n,g in S.items():
        f=lambda z:spear([g(m) for m in z],[m['rate'] for m in z]);u=lambda z:auc([g(m) for m in z],[m['surf'] for m in z])
        print(f'  {sub} {n}: overall words {f(Q):.2f} {boot(Q,f,200)} n={len(Q)}; clean/messy AUC of score {u(Yq):.2f} {boot(Yq,u,200)} n={len(Yq)}')
    u=lambda z:auc([-m['x']['w'] for m in z],[m['surf'] for m in z]);v=lambda z:auc([-m['x']['eff'] for m in z],[m['surf'] for m in z]);print(f'  {sub} wind only: blind {u(Yq):.2f} effective {v(Yq):.2f} gain {boot(Yq,lambda z:v(z)-u(z),200)}')
# impact of score3 at towns
from orient import T,diff
O=json.load(open('data/orient.json'))
lab=lambda s:3 if round(s)>=75 else 2 if round(s)>=50 else 1 if round(s)>=25 else 0
print('town facing(elev): Great% blind/rule/tight | mean|d| tight, >=10pt, label change, best day changed | days 19-28: off/other tight score | guide-facing label diff')
GU={'newquay':315,'biarritz':270,'santacruz':225,'bondi':157,'ericeira':315,'jbay':112,'hossegor':270,'barcelona':112}
for k in('newquay','biarritz','santacruz','bondi','ericeira','jbay','hossegor','barcelona','telaviv'):
    p=f'data/wx_{k}.json';p=p if os.path.exists(p) else WY+f'wx_{k}.json';W=json.load(open(p))['hourly'];se=json.load(open(f'data/sea_{k}.json'))['hourly'];e=O[k]['elev'][0]
    def mk(fc):
        X=day(W,se,fc);ef={}
        for t,w,d in zip(W['time'],W['wind_speed_10m'],W['wind_direction_10m']):
            if w is not None and d is not None and 8<=int(t[11:13])<=18: ef[t[:10]]=max(ef.get(t[:10],0),w*m2(diff(d,fc)))
        return {d:dict(x,eff=ef[d]) for d,x in X.items()}
    X=mk(e);K=sorted(X);b=[score(X[d]['h'],X[d]['p'],X[d]['w']) for d in K];r=[score2(X[d]) for d in K];t3=[score3(X[d]) for d in K];n=len(K);pc=lambda v:round(100*sum(v)/n)
    bd=lambda S,i:max(range(i,i+7),key=lambda j:(S[j],-j));wk=list(range(0,n-6,7))
    mid=[i for i in range(n) if 19<=X[K[i]]['w']<28];of=[t3[i] for i in mid if diff(X[K[i]]['d'],e)>=120];no=[t3[i] for i in mid if diff(X[K[i]]['d'],e)<120]
    gl='';
    if k in GU: Gx=mk(GU[k]);gl=pc([lab(score3(Gx[d]))!=lab(y) for d,y in zip(K,t3)])
    print(f"  {k} {e:.0f}: {pc([lab(x)==3 for x in b])}/{pc([lab(x)==3 for x in r])}/{pc([lab(x)==3 for x in t3])} | {sum(abs(x-y) for x,y in zip(b,t3))/n:.1f} {pc([abs(x-y)>=10 for x,y in zip(b,t3)])}% {pc([lab(x)!=lab(y) for x,y in zip(b,t3)])}% {sum(bd(b,i)!=bd(t3,i) for i in wk)}/{len(wk)} | {sum(of)/max(1,len(of)):.0f} (n={len(of)}) / {sum(no)/max(1,len(no)):.0f} (n={len(no)}) blind {sum(b[i] for i in mid)/max(1,len(mid)):.0f} | {gl}%")
def sx(w,a): return round(score3(dict(h=1.3,p=10,w=w,eff=w*m2(a))))
print('examples 1.3 m 10 s: wind: blind, onshore/cross, offshore',[(w,round(score(1.3,10,w)),sx(w,0),sx(w,180)) for w in(8,15,19,22,28,35,45)])
ne=json.load(open('dl_ne/ne10land.geojson'));cnt=lambda c:1 if isinstance(c[0],(int,float)) else sum(map(cnt,c));print('NE land vertices',sum(cnt(f['geometry']['coordinates']) for f in ne['features']))

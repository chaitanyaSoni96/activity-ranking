import json,os,math
from rules import *
from orient import T,TR,diff,xy
O=json.load(open('data/orient.json'))
KN={'newquay':(315,'Town Beach'),'biarritz':(270,'Grande Plage'),'santacruz':(225,'Cowells/The Point'),'bondi':(157,'Bondi'),'ericeira':(315,"Ribeira d'Ilhas"),'jbay':(112,'J-Bay'),'hossegor':(270,'La Graviere'),'barcelona':(112,'Barceloneta'),'huntington':(225,'Pier'),'telaviv':(286,'OSM beaches; no guide')}
def lab(s): s=round(s);return 'Great' if s>=75 else 'Good' if s>=50 else 'Fair' if s>=25 else 'Poor'
# directional-spread exposure: energy arriving with cos^2s spread, x cos(angle) refraction loss
def expo(th,s=8):
    n=d=0
    for a in range(-180,181,5):
        D=max(0,math.cos(math.radians(a/2)))**(2*s);d+=D;x=(th+a+180)%360-180
        if abs(x)<90: n+=D*math.cos(math.radians(x))
    return math.sqrt(n/d)
print('exposure height factor by angle',{a:round(expo(a)/expo(0),2) for a in(0,30,45,60,75,90,105,120,150,180)})
print('town|facing guide/elev|days|onshore% cross% offshore% at daily max wind|median blind->dir(elev)|Great% ->|mean abs change|>=10pt%|label change%|top3 days changed (weeks)|guide-vs-elev abs diff, label diff%|swell angle median, exposure: median score, Great%')
res={}
for k,(g,_) in KN.items():
    a=f'data/wx_{k}.json';b=WY+f'wx_{k}.json';a=a if os.path.exists(a) else b
    if not os.path.exists(a): print(k,'no wind');continue
    wx=json.load(open(a))['hourly'];sea=json.load(open(f'data/sea_{k}.json'))['hourly']
    e=O[k]['elev'][0];X=day(wx,sea,e);G=day(wx,sea,g);K=sorted(X);N=len(K)
    B=[score(X[d]['h'],X[d]['p'],X[d]['w']) for d in K];N1=[score(X[d]['h'],X[d]['p'],X[d]['w'],X[d]['eff']) for d in K];N2=[score(G[d]['h'],G[d]['p'],G[d]['w'],G[d]['eff']) for d in K]
    ex=[score(X[d]['h']*expo(diff(X[d]['wd'],e))/expo(0),X[d]['p'],X[d]['w'],X[d]['eff']) if X[d]['wd'] is not None else 0 for d in K]
    md=lambda v:sorted(v)[len(v)//2];pc=lambda v:round(100*sum(v)/len(v))
    an=[diff(X[d]['d'],e) for d in K]
    w3=0;wk=0
    for i in range(0,N-6,7):
        t=lambda S:max(range(i,i+7),key=lambda j:(S[j],-j));wk+=1;w3+=t(B)!=t(N1)
    dl=[y-x for x,y in zip(B,N1)]
    print(f"{k:10s} {g}/{e:.0f} (err {diff(g,e):.0f}) n={N} | on {pc([x<=60 for x in an])} cross {pc([60<x<120 for x in an])} off {pc([x>=120 for x in an])} | med {md(B):.0f}->{md(N1):.0f} Great {pc([round(x)>=75 for x in B])}->{pc([round(x)>=75 for x in N1])} | mean|d| {sum(map(abs,dl))/N:.1f} min {min(dl):.0f} max {max(dl):.0f} >=10pt {pc([abs(x)>=10 for x in dl])}% label {pc([lab(x)!=lab(y) for x,y in zip(B,N1)])}% bestday changed {w3}/{wk} | guide vs elev: mean {sum(abs(x-y) for x,y in zip(N1,N2))/N:.1f} label {pc([lab(x)!=lab(y) for x,y in zip(N1,N2)])}% | swell angle med {md([diff(X[d]['wd'],e) for d in K if X[d]['wd'] is not None]):.0f}, exposure: med {md(ex):.0f} Great {pc([round(x)>=75 for x in ex])} zero {pc([x<1 for x in ex])} | cell bearing off facing {diff(math.degrees(math.atan2(*xy(*T[k],*O[k]['cell'][:2])))%360,e):.0f}",flush=True)
    mid=[i for i in range(N) if 19<=X[K[i]]['w']<28]
    if mid: print(f"           19-28 km/h days n={len(mid)}: blind mean {sum(B[i] for i in mid)/len(mid):.0f}; offshore {[round(sum(N1[i] for i in mid if an[i]>=120)/max(1,sum(an[i]>=120 for i in mid)))]} (n={sum(an[i]>=120 for i in mid)}) onshore {[round(sum(N1[i] for i in mid if an[i]<=60)/max(1,sum(an[i]<=60 for i in mid)))]} (n={sum(an[i]<=60 for i in mid)})")
print('example h=1.3 p=10:',[(w,t,round(score(1.3,10,w)),round(score(1.3,10,w,w*(1+cosd(a)/3)))) for w in(8,15,22,28,35,45) for t,a in(('on',0),('cross',90),('off',180))])

import json,re,sys,math,random
sys.path.insert(0,'wind-year')
from lib import spear,auc
from rules import *
F=131 # from the Elevation API method, not tuned
D=json.load(open('dl_hf/all.json'))
_s=set();D=[r for r in D if not (r['Response'] in _s or _s.add(r['Response']))] # drop repeated texts
# lexicons fixed before any correlation was run
CL=r'\b(clean|cleaner|glassy|groomed|smooth|crisp|organized|lining up)\b';ME=r'\b(chop|choppy|bump|bumpy|messy|texture|textured|blown|jumbled|disorganized|disorganised|drifty|sloppy|white ?caps|victory at sea|junky|crumbly)\b'
SZ=[('flat|lake',.05),('toe',.1),('ankle',.15),('shin',.3),('knee',.5),('thigh',.75),('waist',1.0),('belly|stomach',1.1),('chest',1.3),('shoulder',1.5),('head|overhead',1.8)]
NEG=r"(not (?:a )?(?:whole )?(?:lot|much|really|anything)|n.t (?:a )?(?:whole )?(?:lot|much|really (?:much|anything))|unsurfable|no waves|flat|lake|nothing|micro|unrideable|not the best)";POS=r"\b(fun|great|good (?:wave|size|form|shape|conditions|surf)|solid|firing|pumping|perfect|awesome|excellent|epic)\b"
C16={n:i*22.5 for i,n in enumerate('N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW'.split())}
rows=[]
for r in D:
    t=r['Response'];l=t.lower();cl=len(re.findall(CL,l));me=len(re.findall(ME,l))
    cl-=len(re.findall(r"(?:not|n.t|isn.t|aren.t)[^.]{0,20}\b(?:clean|glassy)",l))
    surf=1 if cl>0 and me==0 else (0 if me>0 and cl<=0 else None)
    s=[v for w,v in SZ if re.search(r'\b(?:'+w+r')\b',l)]
    rate=len(re.findall(POS,l))-len(re.findall(NEG,l))
    m=re.search(r'(\d+(?:\.\d+)?)(?:\s*-\s*(\d+(?:\.\d+)?))?\+?\s*mph\s*(?:out of the |from the )?([NSEW]{1,3})\b',t);d=v=None
    if m: v=float(m[1])if not m[2] else (float(m[1])+float(m[2]))/2;d=m[3]
    else:
        m=re.search(r'\b([NSEW]{1,3})(?:/[NSEW]{1,3})?\b[^.]{0,25}?(\d+(?:\.\d+)?)(?:\s*-\s*(\d+(?:\.\d+)?))?\+?\s*mph',t,re.I)
        if m and m[1].isupper(): d=m[1];v=float(m[2])if not m[3] else (float(m[2])+float(m[3]))/2
    rows.append(dict(date=r['date'],type=r['type'],surf=surf,size=sum(s)/len(s) if s else None,rate=rate,w=v*1.609 if v and d in C16 else None,d=C16.get(d)))
json.dump(rows,open('data/labels.json','w'))
print('A) REPORTER-STATED wind vs surface words. facing',F)
A=[r for r in rows if r['w'] and r['surf'] is not None];print(' reports with wind+surface label',len(A),'days',len({r['date'] for r in A}))
def sec(d): x=abs((d-F+180)%360-180);return 'onshore' if x<=60 else 'cross' if x<120 else 'offshore'
for lo,hi in((0,10),(10,19),(19,28),(28,99)):
    print(f'  {lo}-{hi} km/h',{s:(lambda z:f"{sum(r['surf'] for r in z)}/{len(z)} clean")([r for r in A if sec(r['d'])==s and lo<=r['w']<hi]) for s in('offshore','cross','onshore')})
def boot(rs,f,n=500):
    random.seed(1);ds=sorted({r['date'] for r in rs});by={}
    for r in rs: by.setdefault(r['date'],[]).append(r)
    v=sorted(f([r for d in random.choices(ds,k=len(ds)) for r in by[d]]) for _ in range(n));return f'[{v[int(.025*n)]:.2f},{v[int(.975*n)]:.2f}]'
for nm,g in {'blind speed':lambda r:-r['w'],'eff k=1/3':lambda r:-r['w']*(1+cosd(r['d']-F)/3),'eff k=.5':lambda r:-r['w']*(1+.5*cosd(r['d']-F)),'eff k=.8':lambda r:-r['w']*(1+.8*cosd(r['d']-F)),'direction only':lambda r:-cosd(r['d']-F)}.items():
    f=lambda z:auc([g(r) for r in z],[r['surf'] for r in z]);print(f'  AUC clean vs messy, {nm}: {f(A):.2f} {boot(A,f)}')
print('B) MODEL INPUTS (Open-Meteo) vs text')
wx=json.load(open('data/wx_wrightsville.json'))['hourly'];sea=json.load(open('data/sea_wrightsville.json'))['hourly']
full=day(wx,sea,F)
M=[]
for r in rows:
    if r['date'] in full: M.append(dict(r,x=full[r['date']]))
print(' matched reports',len(M),'days',len({m['date'] for m in M}))
def sc(m,k): x=m['x'];return score(x['h'],x['p'],x['w'],None if k is None else x['eff'])
Z=[m for m in M if m['size'] is not None];f=lambda z:spear([m['x']['h'] for m in z],[m['size'] for m in z]);print(f' model wave height vs reported size words: n={len(Z)} rank corr {f(Z):.2f} {boot(Z,f)}')
f=lambda z:spear([band(m['x']['h'],H) for m in z],[m['size'] for m in z]);print(f'   height band score vs size {f(Z):.2f}')
for lo,hi in((0,.3),(.3,.6),(.6,1),(1,1.5),(1.5,2),(2,5)):
    q=[m for m in Z if lo<=m['x']['h']<hi];n=[m for m in M if lo<=m['x']['h']<hi]
    if q: print(f"   model Hs {lo}-{hi} m: n={len(q)} median reported size {sorted(m['size'] for m in q)[len(q)//2]:.2f} m; % reports net-negative {100*sum(m['rate']<0 for m in n)/len(n):.0f}, net-positive {100*sum(m['rate']>0 for m in n)/len(n):.0f}")
for k in(None,1): 
    f=lambda z:spear([sc(m,k) for m in z],[m['rate'] for m in z]);print(' overall words vs score',['blind','direction'][k==1],f'{f(M):.2f} {boot(M,f,200)}')
    Y=[m for m in M if m['surf'] is not None];f=lambda z:auc([-(m['x']['w'] if k is None else m['x']['eff']) for m in z],[m['surf'] for m in z]);print('   AUC clean/messy from model daily wind',f'n={len(Y)} {f(Y):.2f} {boot(Y,f,200)}')
f=lambda z:auc([sc(m,1) for m in z],[m['surf'] for m in z])-auc([sc(m,None) for m in z],[m['surf'] for m in z]);print(f'   AUC gain in SCORE from direction {f(Y):.2f} {boot(Y,f,200)}')
